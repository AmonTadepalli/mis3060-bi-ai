"""HW7 Part A.5: build data/growth_extract.csv with pandas, independently of Power BI.

Reads the same 8 Wildcat Capital Clean CSVs that the Assignment 6 script reads
(hw06/data/clean/, local only). Override with:  python hw07/scripts/00_make_extract.py --data <folder>

Grain: one row per year x client tier x region (5 x 3 x 5 = 75 rows). Every combination is kept,
even one with no data, so the grain is always complete.

Columns (see data/README.md for balance vs flow):
  year, client_tier, region     keys
  ending_aum      BALANCE  sum of aum on the last snapshot date of that year with data in the slice
                           (the December snapshot, dated YYYY-12-01), mirroring [Ending AUM]'s LASTNONBLANK
  ending_aum_ly   BALANCE  the same balance one year earlier; blank for the first year in the data
  net_flows       FLOW     Deposits - Withdrawals over the calendar year, mirroring [Net Flows]
  market_change   FLOW     ending_aum - ending_aum_ly - net_flows; blank when ending_aum_ly is blank

Region follows the Power BI relationships, not dim_client:
  fact_portfolio_snapshot[advisor_id] -> dim_advisor  (for the balances)
  fact_transactions[advisor_id]       -> dim_advisor  (for the flows)
Client tier comes from fact_*[client_id] -> dim_client[client_tier].

Run from the repo root:  python hw07/scripts/00_make_extract.py
"""
from pathlib import Path
import argparse
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
HW = ROOT / "hw07"
DEFAULT_DATA = ROOT / "hw06" / "data" / "clean"   # same source files as Assignment 6
OUT = HW / "data" / "growth_extract.csv"

parser = argparse.ArgumentParser()
parser.add_argument("--data", type=Path, default=DEFAULT_DATA, help="folder with the 8 clean CSVs")
args = parser.parse_args()
DATA = args.data
if not (DATA / "fact_portfolio_snapshot.csv").exists():
    sys.exit(f"Clean CSVs not found in {DATA}. Put the 8 Wildcat Capital Clean CSVs there or pass --data.")

# ── Load ────────────────────────────────────────────────────────────────────
snap = pd.read_csv(DATA / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"])
txns = pd.read_csv(DATA / "fact_transactions.csv", parse_dates=["txn_date"])
clients = pd.read_csv(DATA / "dim_client.csv")
advisors = pd.read_csv(DATA / "dim_advisor.csv")
dates = pd.read_csv(DATA / "dim_date.csv", parse_dates=["date"])

# ── Attach tier and region exactly as the model's relationships do ──────────
tier_of = clients.set_index("client_id")["client_tier"]
region_of = advisors.set_index("advisor_id")["region"]
for df in (snap, txns):
    df["client_tier"] = df["client_id"].map(tier_of)
    df["region"] = df["advisor_id"].map(region_of)

# An unmatched key would land on Power BI's (Blank) member; stop rather than drop it silently.
for name, df in (("fact_portfolio_snapshot", snap), ("fact_transactions", txns)):
    unmatched = df["client_tier"].isna() | df["region"].isna()
    if unmatched.any():
        sys.exit(f"{name}: {int(unmatched.sum())} rows have no client tier or region; fix keys first.")

# Calendar years come from dim_date (the slicer's values), not from the facts.
snap["year"] = snap["snapshot_date"].dt.year
txns["year"] = txns["txn_date"].dt.year
years = sorted(dates["year"].unique())
tiers = sorted(clients["client_tier"].dropna().unique())
regions = sorted(advisors["region"].dropna().unique())
KEYS = ["year", "client_tier", "region"]

# ── ending_aum: LASTNONBLANK per slice, i.e. the last snapshot date in that year x tier x region ──
last_date = snap.groupby(KEYS)["snapshot_date"].transform("max")
ending = (snap[snap["snapshot_date"] == last_date]
          .groupby(KEYS)
          .agg(ending_aum=("aum", "sum"), snapshot_date=("snapshot_date", "max"))
          .reset_index())

# ── net_flows: Deposits - Withdrawals, summed over the calendar year ────────
flows = txns[txns["txn_type"].isin(["Deposit", "Withdrawal"])].copy()
flows["signed"] = np.where(flows["txn_type"] == "Deposit", flows["amount"], -flows["amount"])
flows = flows.groupby(KEYS)["signed"].sum().rename("net_flows").reset_index()

# ── Full 75-row grid, then attach the pieces ───────────────────────────────
grid = pd.MultiIndex.from_product([years, tiers, regions], names=KEYS).to_frame(index=False)
out = grid.merge(ending, on=KEYS, how="left").merge(flows, on=KEYS, how="left")

# ending_aum_ly: the same slice's ending balance one year earlier (SAMEPERIODLASTYEAR).
prior = ending[KEYS + ["ending_aum"]].rename(columns={"ending_aum": "ending_aum_ly"})
prior["year"] = prior["year"] + 1
out = out.merge(prior, on=KEYS, how="left")

# First year in dim_date: there is no prior year, so LY and market_change stay blank (row is kept).
first_year = years[0]
out.loc[out["year"] == first_year, "ending_aum_ly"] = np.nan
# A slice with no transactions has zero net flows, but only if it has a balance to explain.
out["net_flows"] = out["net_flows"].where(out["net_flows"].notna() | out["ending_aum"].isna(), 0.0)
out["market_change"] = out["ending_aum"] - out["ending_aum_ly"] - out["net_flows"]  # NaN if LY is NaN

# ── Sanity checks ──────────────────────────────────────────────────────────
assert len(out) == len(years) * len(tiers) * len(regions) == 75, f"expected 75 rows, got {len(out)}"
assert not out.duplicated(KEYS).any(), "duplicate year x tier x region rows"
not_dec = out[out["snapshot_date"].notna() & (out["snapshot_date"].dt.month != 12)]
if len(not_dec):
    print("WARNING: these slices have no December snapshot; ending_aum uses their last month:")
    print(not_dec[KEYS + ["snapshot_date"]].to_string(index=False))

# The firm-level December balance must equal the sum of the 15 tier x region balances
# (balances add across tiers and regions within one date, never across years).
for y in years:
    firm = snap.loc[snap["snapshot_date"] == snap.loc[snap["year"] == y, "snapshot_date"].max(), "aum"].sum()
    parts = out.loc[out["year"] == y, "ending_aum"].sum()
    assert abs(firm - parts) < 0.01, f"{y}: firm Ending AUM {firm:,.2f} != sum of slices {parts:,.2f}"

cols = ["year", "client_tier", "region", "ending_aum", "ending_aum_ly", "net_flows", "market_change"]
out = out[cols].sort_values(KEYS).reset_index(drop=True)
OUT.parent.mkdir(parents=True, exist_ok=True)
out.round(2).to_csv(OUT, index=False)

print(f"{len(out)} rows -> {OUT.relative_to(ROOT)}")
y24 = out[out["year"] == 2024]
print(f"2024 firm: ending_aum {y24['ending_aum'].sum():,.2f} | ending_aum_ly {y24['ending_aum_ly'].sum():,.2f} | "
      f"net_flows {y24['net_flows'].sum():,.2f} | market_change {y24['market_change'].sum():,.2f}")
