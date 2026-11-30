"""HW7 Part D: reconcile every 2024 KPI on the Growth Drivers dashboard to an independent pandas calculation.

Extends hw06/scripts/01_reconcile_measures.py (same measure logic, same columns, same tolerances),
adding a region filter, Net Flows / Total Fees / Market Change, and the extract check.

Pandas side reads only the clean CSVs (hw06/data/clean/, as in Assignment 6). Power BI values come
from reports/powerbi_values.csv (columns: measure, slice, value), exported with
powerbi/dax_02_export_values.dax in DAX query view.

Slices (all 2024):
  "2024"                 every Page 1 card at the firm level
  "2024 | <tier>"        flows / market split for each client tier (Page 1), plus the Page 2 cards
                         for PAGE2_TIER
  "2024 | <region>"      flows / market split for each region (Page 1)
  "2022"                 Net Flows and Market Change, quoted as context in the executive summary

Writes:
  reports/pandas_values.csv        measure, slice, pandas_value (written even before Power BI values exist)
  reports/kpi_reconciliation.csv   measure, slice, powerbi_value, pandas_value, abs_diff, match
  reports/extract_check.csv        2024 rows of data/growth_extract.csv summed to tier / region vs pandas

Run from the repo root:  python hw07/scripts/01_reconcile_kpis.py   (exits 1 on any mismatch)
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
HW = ROOT / "hw07"
DATA = ROOT / "hw06" / "data" / "clean"      # same source files as Assignment 6
REPORTS = HW / "reports"
EXTRACT = HW / "data" / "growth_extract.csv"

YEAR = 2024
PAGE2_TIER = "UHNW"   # the tier used for the Page 2 drill-through cards

# ── Load (pandas side never touches Power BI output) ────────────────────────
if not (DATA / "fact_portfolio_snapshot.csv").exists():
    sys.exit(f"Clean CSVs not found in {DATA}. Put the 8 Wildcat Capital Clean CSVs there.")
snap = pd.read_csv(DATA / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"])
fees = pd.read_csv(DATA / "fact_fees.csv", parse_dates=["fee_date"])
txns = pd.read_csv(DATA / "fact_transactions.csv", parse_dates=["txn_date"])
clients = pd.read_csv(DATA / "dim_client.csv")
advisors = pd.read_csv(DATA / "dim_advisor.csv")
dates = pd.read_csv(DATA / "dim_date.csv", parse_dates=["date"])

# Tier via client_id -> dim_client; region via each fact's own advisor_id -> dim_advisor (the model's relationships)
tier_of = clients.set_index("client_id")["client_tier"]
region_of = advisors.set_index("advisor_id")["region"]
for df in (snap, fees, txns):
    df["client_tier"] = df["client_id"].map(tier_of)
    df["region"] = df["advisor_id"].map(region_of)

DATE_MIN, DATE_MAX = dates["date"].min(), dates["date"].max()

KIND = {
    "Ending AUM": "currency", "Ending AUM LY": "currency", "AUM YoY %": "ratio",
    "Net Flows": "currency", "Market Change": "currency", "Organic Growth Rate": "ratio",
    "Total Fees": "currency", "Ending Clients": "count", "Avg AUM per Client": "currency",
    "Fee Yield (bps)": "ratio", "AUM-Weighted Alpha": "ratio", "Alpha Signal": "text",
    "Top 10 Client Share": "ratio",
}
TOL = {"currency": 0.01, "ratio": 0.0001, "count": 0.0}


# ── A filter context = a date window plus an optional tier and region ───────
class Ctx:
    def __init__(self, start, end, tier=None, region=None):
        self.start, self.end = pd.Timestamp(start), pd.Timestamp(end)
        self.tier, self.region = tier, region

    def rows(self, df, date_col):
        m = df[date_col].between(self.start, self.end)
        if self.tier is not None:
            m &= df["client_tier"] == self.tier
        if self.region is not None:
            m &= df["region"] == self.region
        return df[m]

    def shift(self, years=0):
        """Mimic SAMEPERIODLASTYEAR: shift the window, keep only dates that exist in dim_date."""
        off = pd.DateOffset(years=years)
        return Ctx(max(self.start + off, DATE_MIN), min(self.end + off, DATE_MAX), self.tier, self.region)


def last_snapshot(ctx):
    """LASTNONBLANK(dim_date[date], COUNTROWS(fact_portfolio_snapshot)): rows on the last date with data."""
    s = ctx.rows(snap, "snapshot_date")
    return s if s.empty else s[s["snapshot_date"] == s["snapshot_date"].max()]


def blank_div(n, d):
    """DIVIDE(n, d): blank (NaN) when the denominator is blank or 0."""
    if d is None or pd.isna(d) or d == 0 or pd.isna(n):
        return np.nan
    return n / d


# ── Measures (same logic as HW6, plus Market Change) ───────────────────────
def ending_aum(ctx):
    s = last_snapshot(ctx)
    return s["aum"].sum() if len(s) else np.nan


def ending_aum_ly(ctx):
    return ending_aum(ctx.shift(years=-1))


def aum_yoy(ctx):
    ly = ending_aum_ly(ctx)
    return blank_div(ending_aum(ctx) - ly, ly)


def net_flows(ctx):
    t = ctx.rows(txns, "txn_date")
    if t.empty:
        return np.nan
    dep = t.loc[t["txn_type"] == "Deposit", "amount"].sum()
    wd = t.loc[t["txn_type"] == "Withdrawal", "amount"].sum()
    return dep - wd


def market_change(ctx):
    """( [Ending AUM] - [Ending AUM LY] ) - [Net Flows]; blank when there is no prior year."""
    ly = ending_aum_ly(ctx)
    if pd.isna(ly):
        return np.nan
    flows = net_flows(ctx)
    return ending_aum(ctx) - ly - (0.0 if pd.isna(flows) else flows)  # DAX treats a blank flow as 0


def organic_growth(ctx):
    return blank_div(net_flows(ctx), ending_aum_ly(ctx))


def total_fees(ctx):
    f = ctx.rows(fees, "fee_date")
    return f["amount"].sum() if len(f) else np.nan


def ending_clients(ctx):
    s = last_snapshot(ctx)
    return float(s["client_id"].nunique()) if len(s) else np.nan


def avg_aum_per_client(ctx):
    return blank_div(ending_aum(ctx), ending_clients(ctx))


def fee_yield_bps(ctx):
    s = ctx.rows(snap, "snapshot_date")
    return blank_div(total_fees(ctx) * 12 * 10_000, s["aum"].sum() if len(s) else np.nan)


def weighted_alpha(ctx):
    s = last_snapshot(ctx)
    s = s[s["is_return_suspect"] == 0]
    return blank_div((s["aum"] * s["active_alpha_ytd"]).sum(), s["aum"].sum()) if len(s) else np.nan


def alpha_signal(ctx):
    a = weighted_alpha(ctx)
    if pd.isna(a):
        return ""
    return "Outperforming" if a >= 0.02 else "Lagging" if a <= -0.02 else "In line"


def top10_share(ctx):
    s = last_snapshot(ctx)
    if s.empty:
        return np.nan
    by_client = s.groupby("client_id")["aum"].sum().sort_values(ascending=False)
    top = by_client[by_client >= by_client.iloc[min(9, len(by_client) - 1)]]  # TOPN keeps ties
    return blank_div(top.sum(), by_client.sum())


MEASURES = {
    "Ending AUM": ending_aum, "Ending AUM LY": ending_aum_ly, "AUM YoY %": aum_yoy,
    "Net Flows": net_flows, "Market Change": market_change, "Organic Growth Rate": organic_growth,
    "Total Fees": total_fees, "Ending Clients": ending_clients, "Avg AUM per Client": avg_aum_per_client,
    "Fee Yield (bps)": fee_yield_bps, "AUM-Weighted Alpha": weighted_alpha, "Alpha Signal": alpha_signal,
    "Top 10 Client Share": top10_share,
}

# ── Required slices (2024) ──────────────────────────────────────────────────
PAGE1_CARDS = ["Ending AUM", "Ending AUM LY", "AUM YoY %", "Net Flows", "Market Change",
               "Organic Growth Rate", "Total Fees"]
SPLIT = ["Ending AUM", "Ending AUM LY", "Net Flows", "Market Change"]          # per tier and per region
PAGE2_CARDS = ["Ending Clients", "Avg AUM per Client", "Fee Yield (bps)",       # plus SPLIT for that tier
               "AUM-Weighted Alpha", "Alpha Signal", "Top 10 Client Share"]

tiers = sorted(clients["client_tier"].dropna().unique())       # from the data, not hard-coded
regions = sorted(advisors["region"].dropna().unique())
if PAGE2_TIER not in tiers:
    sys.exit(f"PAGE2_TIER {PAGE2_TIER!r} is not a tier in dim_client: {tiers}")
start, end = f"{YEAR}-01-01", f"{YEAR}-12-31"

plan = [(m, str(YEAR), Ctx(start, end)) for m in PAGE1_CARDS]
for t in tiers:
    plan += [(m, f"{YEAR} | {t}", Ctx(start, end, tier=t)) for m in SPLIT]
plan += [(m, f"{YEAR} | {PAGE2_TIER}", Ctx(start, end, tier=PAGE2_TIER)) for m in PAGE2_CARDS]
for r in regions:
    plan += [(m, f"{YEAR} | {r}", Ctx(start, end, region=r)) for m in SPLIT]
# Context row quoted in the executive summary (2022, the down year)
plan += [(m, "2022", Ctx("2022-01-01", "2022-12-31")) for m in ["Net Flows", "Market Change"]]

pandas_vals = pd.DataFrame(
    [{"measure": m, "slice": sl, "pandas_value": MEASURES[m](ctx)} for m, sl, ctx in plan]
)
assert not pandas_vals.duplicated(["measure", "slice"]).any(), "a tier and a region share a name"
REPORTS.mkdir(exist_ok=True)
pandas_vals.to_csv(REPORTS / "pandas_values.csv", index=False)
print(f"pandas: {len(pandas_vals)} values -> reports/pandas_values.csv")

# ── Extract check (Part D.3): growth_extract.csv 2024 rows summed to tier / region vs pandas ──
if EXTRACT.exists():
    ext = pd.read_csv(EXTRACT)
    ext = ext[ext["year"] == YEAR]
    col = {"Ending AUM": "ending_aum", "Ending AUM LY": "ending_aum_ly",
           "Net Flows": "net_flows", "Market Change": "market_change"}
    pv = pandas_vals.set_index(["measure", "slice"])["pandas_value"]
    rows = []
    for dim, members in (("client_tier", tiers), ("region", regions)):
        for mem in members:
            part = ext[ext[dim] == mem]
            for measure, c in col.items():
                e = part[c].sum(min_count=1)
                p = pv.get((measure, f"{YEAR} | {mem}"), np.nan)
                diff = abs(e - p)
                rows.append({"dimension": dim, "member": mem, "measure": measure,
                             "extract_value": e, "pandas_value": p, "abs_diff": diff,
                             "match": bool(diff <= 0.01 + 1e-9)})   # extract is rounded to cents
    ext_chk = pd.DataFrame(rows)
    ext_chk.to_csv(REPORTS / "extract_check.csv", index=False)
    n_ext_bad = int((~ext_chk["match"]).sum())
    print(f"extract check: {len(ext_chk)} rows, {len(ext_chk) - n_ext_bad} match -> reports/extract_check.csv")
else:
    n_ext_bad = 0
    print("data/growth_extract.csv not found: run 00_make_extract.py for the extract check.")

# ── Compare with Power BI ───────────────────────────────────────────────────
pbi_path = REPORTS / "powerbi_values.csv"
if not pbi_path.exists():
    sys.exit("reports/powerbi_values.csv not found: export it from DAX query view, then re-run.")

pbi = pd.read_csv(pbi_path, sep=None, engine="python", dtype=str, keep_default_na=False)
pbi.columns = [c.strip().strip("[]").lower() for c in pbi.columns]  # DAX headers come as [measure]
pbi["measure"] = pbi["measure"].str.strip()
pbi["slice"] = pbi["slice"].str.strip()

rec = pandas_vals.merge(pbi.rename(columns={"value": "powerbi_value"}),
                        on=["measure", "slice"], how="outer", indicator=True)


def compare(row):
    kind = KIND.get(row["measure"], "ratio")
    pv, dv = row["powerbi_value"], row["pandas_value"]
    if row["_merge"] != "both":
        return pd.Series({"abs_diff": np.nan, "match": False})
    if kind == "text":
        pv = "" if pd.isna(pv) else str(pv).strip()
        return pd.Series({"abs_diff": np.nan, "match": pv == (dv or "")})
    pv_num = pd.to_numeric(pv, errors="coerce") if str(pv).strip() else np.nan  # "" = BLANK()
    if pd.isna(pv_num) and pd.isna(dv):
        return pd.Series({"abs_diff": 0.0, "match": True})
    if pd.isna(pv_num) or pd.isna(dv):
        return pd.Series({"abs_diff": np.nan, "match": False})
    diff = abs(pv_num - dv)
    return pd.Series({"abs_diff": diff, "match": diff <= TOL[kind] + 1e-9})


rec[["abs_diff", "match"]] = rec.apply(compare, axis=1)
missing = rec[rec["_merge"] != "both"]
rec = rec[["measure", "slice", "powerbi_value", "pandas_value", "abs_diff", "match"]]
rec.to_csv(REPORTS / "kpi_reconciliation.csv", index=False)

n_bad = int((~rec["match"]).sum())
print(f"reconciliation: {len(rec)} rows, {len(rec) - n_bad} match, {n_bad} mismatch "
      f"-> reports/kpi_reconciliation.csv")
if len(missing):
    print("rows present on only one side:")
    print(missing[["measure", "slice", "_merge"]].to_string(index=False))
if n_bad:
    print(rec[~rec["match"]].to_string(index=False))
sys.exit(1 if (n_bad or n_ext_bad) else 0)
