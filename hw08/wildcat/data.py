"""Load the Wildcat Capital Clean CSVs and build the aggregated tables the app uses.

No Streamlit code here: streamlit_app.py wraps these functions in @st.cache_data, so every page
reads the same cached tables and never touches the raw facts again.

Grain of the two app tables:
  build_monthly()     month x client tier x advisor (60 x 3 x 25 = 4,500 rows); balances and flows
                      side by side, the KPI functions in metrics.py decide how to roll them up.
  client_snapshots()  one row per client per month (129,547 rows), for the Client Explorer.
"""
from pathlib import Path

import pandas as pd

# data.py sits in hw08/wildcat/, so the CSVs are one folder up: hw08/data/wildcat/
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "wildcat"

DATE_COLS = {
    "fact_portfolio_snapshot": ["snapshot_date"],
    "fact_fees": ["fee_date"],
    "fact_transactions": ["txn_date"],
}
TABLES = ["dim_advisor", "dim_client", "dim_benchmark",
          "fact_portfolio_snapshot", "fact_fees", "fact_transactions"]


def load_tables(data_dir: Path = DATA_DIR) -> dict[str, pd.DataFrame]:
    """Read the six Wildcat Clean CSVs into a dict of DataFrames keyed by table name."""
    data_dir = Path(data_dir)
    missing = [t for t in TABLES if not (data_dir / f"{t}.csv").exists()]
    if missing:
        raise FileNotFoundError(f"Missing {missing} in {data_dir}")
    return {t: pd.read_csv(data_dir / f"{t}.csv", parse_dates=DATE_COLS.get(t, []))
            for t in TABLES}


def _advisor_lookup(tables: dict) -> pd.DataFrame:
    """advisor_id -> advisor_name, region."""
    adv = tables["dim_advisor"].copy()
    adv["advisor_name"] = adv["first_name"] + " " + adv["last_name"]
    return adv[["advisor_id", "advisor_name", "region"]]


def build_monthly(tables: dict) -> pd.DataFrame:
    """Month x client tier x advisor table: AUM balance, client count, alpha parts, fees and flows.

    Tier comes from the client (dim_client); advisor and region from each fact row's own advisor_id,
    the same relationships as the Assignment 5-7 Power BI model.
      aum, n_clients            balances: valid for one month only, never summed across months
      alpha_num, alpha_den      sum(aum x active_alpha_ytd) and sum(aum), is_return_suspect = 0 only
      fees, fee_basis           sum of fact_fees amount and aum_basis (flows, summed)
      deposits, withdrawals     sum of Deposit / Withdrawal amounts (flows); net_flows = deposits - withdrawals
    """
    tier_of = tables["dim_client"].set_index("client_id")["client_tier"]

    snap = tables["fact_portfolio_snapshot"].copy()
    snap["month"] = snap["snapshot_date"].dt.to_period("M").dt.to_timestamp()
    snap["client_tier"] = snap["client_id"].map(tier_of)
    ok = snap["is_return_suspect"] == 0
    snap["alpha_num"] = (snap["aum"] * snap["active_alpha_ytd"]).where(ok, 0.0)
    snap["alpha_den"] = snap["aum"].where(ok, 0.0)
    keys = ["month", "client_tier", "advisor_id"]
    s = snap.groupby(keys).agg(aum=("aum", "sum"), n_clients=("client_id", "nunique"),
                               alpha_num=("alpha_num", "sum"), alpha_den=("alpha_den", "sum"))

    fees = tables["fact_fees"].copy()
    fees["month"] = fees["fee_date"].dt.to_period("M").dt.to_timestamp()
    fees["client_tier"] = fees["client_id"].map(tier_of)
    f = fees.groupby(keys).agg(fees=("amount", "sum"), fee_basis=("aum_basis", "sum"))

    tx = tables["fact_transactions"]
    tx = tx[tx["txn_type"].isin(["Deposit", "Withdrawal"])].copy()   # net flows: Deposits - Withdrawals only
    tx["month"] = tx["txn_date"].dt.to_period("M").dt.to_timestamp()
    tx["client_tier"] = tx["client_id"].map(tier_of)
    t = (tx.pivot_table(index=keys, columns="txn_type", values="amount", aggfunc="sum")
           .rename(columns={"Deposit": "deposits", "Withdrawal": "withdrawals"}))

    # Full grid so every advisor/tier has a row in every month (0 for no activity)
    grid = pd.MultiIndex.from_product(
        [sorted(snap["month"].unique()), sorted(tier_of.dropna().unique()),
         sorted(tables["dim_advisor"]["advisor_id"].unique())], names=keys)
    m = pd.DataFrame(index=grid).join(s).join(f).join(t).fillna(0.0).reset_index()
    m["n_clients"] = m["n_clients"].astype(int)
    m["net_flows"] = m["deposits"] - m["withdrawals"]
    m["year"] = m["month"].dt.year
    m = m.merge(_advisor_lookup(tables), on="advisor_id", how="left")
    cols = ["month", "year", "client_tier", "advisor_id", "advisor_name", "region", "aum", "n_clients",
            "alpha_num", "alpha_den", "fees", "fee_basis", "deposits", "withdrawals", "net_flows"]
    return m[cols].sort_values(["month", "client_tier", "advisor_id"]).reset_index(drop=True)


def client_snapshots(tables: dict) -> pd.DataFrame:
    """Client-month rows with client name, tier, risk profile, advisor, region and benchmark name."""
    cl = tables["dim_client"].copy()
    cl["client_name"] = cl["first_name"] + " " + cl["last_name"]
    bm = tables["dim_benchmark"].rename(columns={"name": "benchmark"})[["benchmark_id", "benchmark"]]

    snap = tables["fact_portfolio_snapshot"].copy()
    snap["month"] = snap["snapshot_date"].dt.to_period("M").dt.to_timestamp()
    out = (snap.merge(cl[["client_id", "client_name", "client_tier", "risk_profile"]], on="client_id", how="left")
               .merge(_advisor_lookup(tables), on="advisor_id", how="left")
               .merge(bm, on="benchmark_id", how="left"))
    cols = ["month", "year", "client_id", "client_name", "client_tier", "risk_profile", "advisor_id",
            "advisor_name", "region", "benchmark", "aum", "return_ytd", "benchmark_return_ytd",
            "active_alpha_ytd", "is_return_suspect"]
    return out[cols].sort_values(["client_id", "month"]).reset_index(drop=True)
