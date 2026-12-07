"""KPI functions for the Wildcat app. Plain pandas: no Streamlit code in this file.

Every function takes a slice of the build_monthly() table (already filtered by the caller) and
returns one number. The definitions mirror the Assignment 6 DAX measures behind the Assignment 7
Power BI report, and tests/test_metrics.py checks them against those verified values.

Business rules (unchanged from ICE 13):
  * AUM is a balance: take the last month in the selection that has data, never sum across months.
  * Flows and fees are summed.
  * Rates are recomputed from sums, never averaged.
  * Net flows = Deposits - Withdrawals only.
  * No prior year (2020) -> NaN, not zero.
"""
import math

import numpy as np
import pandas as pd

ALPHA_OUTPERFORM = 0.02    # weighted alpha >= +2.0 points  -> "Outperforming"
ALPHA_LAG = -0.02          # weighted alpha <= -2.0 points  -> "Lagging"; in between -> "In line"


# ── helpers ────────────────────────────────────────────────────────────────
def _div(n, d) -> float:
    """DIVIDE(n, d): NaN when either side is missing or the denominator is 0."""
    if n is None or d is None or pd.isna(n) or pd.isna(d) or d == 0:
        return np.nan
    return float(n) / float(d)


def last_month_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Rows of the last month in df that holds any client (LASTNONBLANK on the snapshot)."""
    held = df[df["n_clients"] > 0]
    if held.empty:
        return held
    return held[held["month"] == held["month"].max()]


def year_rows(df: pd.DataFrame, year: int) -> pd.DataFrame:
    """Rows of df in one calendar year."""
    return df[df["year"] == year]


# ── ICE 13 KPIs ────────────────────────────────────────────────────────────
def ending_aum(df: pd.DataFrame) -> float:
    """Ending AUM = sum of AUM in the last month with data (a balance, never summed across months)."""
    last = last_month_rows(df)
    return float(last["aum"].sum()) if len(last) else np.nan


def total_fees(df: pd.DataFrame) -> float:
    """Total Fees = sum of fee amounts in the selection (a flow)."""
    return float(df["fees"].sum()) if len(df) else np.nan


def net_flows(df: pd.DataFrame) -> float:
    """Net Flows = sum of Deposits - sum of Withdrawals in the selection (a flow)."""
    return float(df["deposits"].sum() - df["withdrawals"].sum()) if len(df) else np.nan


def effective_fee_rate_bps(df: pd.DataFrame) -> float:
    """Effective Fee Rate (bps) = fees x 12 x 10,000 / sum of billed aum_basis (price on billed assets)."""
    if df.empty:
        return np.nan
    return _div(df["fees"].sum() * 12 * 10_000, df["fee_basis"].sum())


# ── new for Assignment 8 ───────────────────────────────────────────────────
def ending_clients(df: pd.DataFrame) -> float:
    """Ending Clients = clients holding AUM in the last month with data."""
    last = last_month_rows(df)
    return float(last["n_clients"].sum()) if len(last) else np.nan


def fee_yield_bps(df: pd.DataFrame) -> float:
    """Fee Yield (bps) = fees x 12 x 10,000 / sum of monthly AUM (revenue per dollar managed)."""
    if df.empty:
        return np.nan
    return _div(df["fees"].sum() * 12 * 10_000, df["aum"].sum())


def weighted_alpha(df: pd.DataFrame) -> float:
    """AUM-Weighted Alpha = sum(aum x active_alpha_ytd) / sum(aum) in the last month, suspect returns excluded."""
    last = last_month_rows(df)
    if last.empty:
        return np.nan
    return _div(last["alpha_num"].sum(), last["alpha_den"].sum())


def alpha_signal(alpha: float) -> str:
    """Alpha Signal: Outperforming if alpha >= +2.0 pts, Lagging if <= -2.0 pts, else In line; n/a if missing."""
    if alpha is None or pd.isna(alpha):
        return "n/a"
    if alpha >= ALPHA_OUTPERFORM:
        return "Outperforming"
    if alpha <= ALPHA_LAG:
        return "Lagging"
    return "In line"


def growth_split(df: pd.DataFrame, year: int) -> dict:
    """Growth split for one year: Ending AUM, Ending AUM LY, YoY %, Net Flows, Market Change, Organic Growth.

    df must hold every year (filtered by segment only), so the prior year is available.
    Market Change = (Ending AUM - Ending AUM LY) - Net Flows; Organic Growth = Net Flows / Ending AUM LY.
    The first year has no prior year: LY, YoY, Market Change and Organic Growth are NaN.
    """
    end = ending_aum(year_rows(df, year))
    ly = ending_aum(year_rows(df, year - 1))
    flows = net_flows(year_rows(df, year))
    flows0 = 0.0 if pd.isna(flows) else flows
    market = np.nan if pd.isna(ly) or pd.isna(end) else (end - ly) - flows0
    return {
        "ending_aum": end,
        "ending_aum_ly": ly,
        "aum_yoy_pct": _div(end - ly, ly) if not pd.isna(ly) else np.nan,
        "net_flows": flows,
        "market_change": market,
        "organic_growth": _div(flows, ly),
    }


def aum_trend(df: pd.DataFrame) -> pd.Series:
    """AUM by month (sum across segments within each month; each point is one month's balance)."""
    return df.groupby("month")["aum"].sum()


# ── formatting ─────────────────────────────────────────────────────────────
def money(x) -> str:
    """Format dollars compactly: $12.73B, $77.5M, $1.2K; sign first (-$1.2M); NaN -> n/a."""
    if x is None or (isinstance(x, float) and math.isnan(x)) or pd.isna(x):
        return "n/a"
    sign = "-" if x < 0 else ""
    a = abs(float(x))
    if a >= 1e9:
        return f"{sign}${a / 1e9:,.2f}B"
    if a >= 1e6:
        return f"{sign}${a / 1e6:,.1f}M"
    if a >= 1e3:
        return f"{sign}${a / 1e3:,.1f}K"
    return f"{sign}${a:,.0f}"


def pct(x, digits: int = 1) -> str:
    """Format a ratio as a percent (0.1958 -> 19.6%); NaN -> n/a."""
    return "n/a" if x is None or pd.isna(x) else f"{x * 100:.{digits}f}%"


def bps(x) -> str:
    """Format basis points (45.53 -> 45.5 bps); NaN -> n/a."""
    return "n/a" if x is None or pd.isna(x) else f"{x:.1f} bps"
