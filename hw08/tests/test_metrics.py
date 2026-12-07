"""Tests for wildcat.metrics against the verified Assignment 6 / Assignment 7 values.

Truth sources (all reconciled Power BI = pandas, see README):
  hw06/reports/measure_reconciliation.csv   92 rows, all match
  hw07/reports/kpi_reconciliation.csv       47 rows, all match
  hw06/powerbi/measures.md (b)               Effective Fee Rate 2024 = 45.5323 bps

Run from hw08/:  pytest -q
"""
import math

import pandas as pd
import pytest

from wildcat.data import build_monthly, client_snapshots, load_tables
from wildcat import metrics as M

CENT = 0.01        # currency tolerance (same as Assignments 6 and 7)
RATIO = 1e-4       # ratio / bps tolerance


@pytest.fixture(scope="module")
def tables():
    return load_tables()


@pytest.fixture(scope="module")
def monthly(tables):
    return build_monthly(tables)


@pytest.fixture(scope="module")
def y2024(monthly):
    return M.year_rows(monthly, 2024)


# ── data layer ──────────────────────────────────────────────────────────────
def test_monthly_grain(monthly):
    """month x tier x advisor = 60 x 3 x 25 = 4,500 rows, one row per key."""
    assert len(monthly) == 4500
    assert not monthly.duplicated(["month", "client_tier", "advisor_id"]).any()


def test_client_snapshots_has_explorer_columns(tables):
    cs = client_snapshots(tables)
    assert len(cs) == len(tables["fact_portfolio_snapshot"])          # no fan-out from the joins
    for col in ["client_name", "client_tier", "risk_profile", "advisor_name", "region", "benchmark"]:
        assert cs[col].notna().all(), col


# ── 2024 firm KPIs (ICE 13 Checkpoint 2b / Assignment 6) ────────────────────
def test_2024_firm_kpis(y2024):
    assert M.ending_aum(y2024) == pytest.approx(12_729_572_078.86, abs=CENT)
    assert M.total_fees(y2024) == pytest.approx(48_714_005.93, abs=CENT)
    assert M.net_flows(y2024) == pytest.approx(77_513_055.26, abs=CENT)
    assert M.effective_fee_rate_bps(y2024) == pytest.approx(45.5323, abs=RATIO)
    assert M.fee_yield_bps(y2024) == pytest.approx(43.154344109, abs=RATIO)
    assert M.ending_clients(y2024) == 2325


def test_2024_growth_split(monthly):
    g = M.growth_split(monthly, 2024)
    assert g["ending_aum_ly"] == pytest.approx(10_644_971_737.00, abs=CENT)
    assert g["aum_yoy_pct"] == pytest.approx(0.19582957976434, abs=RATIO)
    assert g["market_change"] == pytest.approx(2_007_087_286.60, abs=CENT)
    assert g["organic_growth"] == pytest.approx(0.00728165909455, abs=RATIO)
    # the split adds back up to the change in the balance
    assert g["net_flows"] + g["market_change"] == pytest.approx(g["ending_aum"] - g["ending_aum_ly"], abs=CENT)


def test_2022_market_change_is_negative_and_formats_sign_first(monthly):
    g = M.growth_split(monthly, 2022)
    assert g["market_change"] == pytest.approx(-777_716_973.41, abs=CENT)
    assert M.money(g["market_change"]) == "-$777.7M"


# ── segments ────────────────────────────────────────────────────────────────
def test_uhnw_tier_2024(monthly):
    uhnw = monthly[monthly["client_tier"] == "UHNW"]
    g = M.growth_split(uhnw, 2024)
    y = M.year_rows(uhnw, 2024)
    assert g["ending_aum"] == pytest.approx(9_647_598_426.64, abs=CENT)
    assert g["net_flows"] == pytest.approx(8_101_601.39, abs=CENT)
    assert g["market_change"] == pytest.approx(1_572_474_887.34, abs=CENT)
    assert M.ending_clients(y) == 244
    assert M.fee_yield_bps(y) == pytest.approx(36.142212849272, abs=RATIO)
    assert M.weighted_alpha(y) == pytest.approx(0.0140966252527, abs=RATIO)
    assert M.alpha_signal(M.weighted_alpha(y)) == "In line"


@pytest.mark.parametrize("region, ending, flows, market", [
    ("Northeast", 4_530_738_631.38, 32_200_393.44, 703_081_496.10),
    ("Mid-Atlantic", 3_763_923_872.00, 22_187_226.96, 598_795_967.58),
    ("Southeast", 3_064_446_334.69, 16_770_096.18, 479_273_300.29),
    ("West", 1_014_663_659.95, 4_556_108.98, 167_274_901.02),
    ("Midwest", 355_799_580.84, 1_799_229.70, 58_661_621.61),
])
def test_region_split_2024(monthly, region, ending, flows, market):
    g = M.growth_split(monthly[monthly["region"] == region], 2024)
    assert g["ending_aum"] == pytest.approx(ending, abs=CENT)
    assert g["net_flows"] == pytest.approx(flows, abs=CENT)
    assert g["market_change"] == pytest.approx(market, abs=CENT)


# ── traps ───────────────────────────────────────────────────────────────────
def test_trap_ending_aum_is_not_sum_of_monthly_aum(y2024):
    """AUM is a balance: summing 12 month-ends gives $135.46B, about 10.6x the real $12.73B."""
    naive = y2024["aum"].sum()
    assert naive == pytest.approx(135_459_843_783.73, abs=CENT)          # Assignment 6 "AUM (naive SUM)"
    assert M.ending_aum(y2024) != pytest.approx(naive)
    assert M.ending_aum(y2024) == pytest.approx(y2024.loc[y2024["month"] == "2024-12-01", "aum"].sum())


def test_trap_weighted_alpha_excludes_suspect_returns(tables, y2024):
    """Including is_return_suspect = 1 rows would give 1.668%; the measure is 1.448%."""
    assert M.weighted_alpha(y2024) == pytest.approx(0.01447994680056, abs=RATIO)
    s = tables["fact_portfolio_snapshot"]
    dec = s[s["snapshot_date"] == "2024-12-01"]
    with_suspects = (dec["aum"] * dec["active_alpha_ytd"]).sum() / dec["aum"].sum()
    assert with_suspects == pytest.approx(0.01668, abs=1e-4)
    assert M.weighted_alpha(y2024) != pytest.approx(with_suspects, abs=1e-3)


def test_first_year_has_no_prior_year(monthly):
    g = M.growth_split(monthly, 2020)
    assert g["ending_aum"] == pytest.approx(8_130_190_789.37, abs=CENT)
    for k in ["ending_aum_ly", "aum_yoy_pct", "market_change", "organic_growth"]:
        assert math.isnan(g[k]), f"{k} should be NaN (no prior year), not {g[k]}"
    assert M.money(g["market_change"]) == "n/a"


# ── empty selections and formatting ─────────────────────────────────────────
def test_empty_selection_returns_nan_not_zero(monthly):
    empty = monthly.iloc[0:0]
    assert math.isnan(M.ending_aum(empty))
    assert math.isnan(M.effective_fee_rate_bps(empty))
    assert math.isnan(M.weighted_alpha(empty))
    assert M.alpha_signal(M.weighted_alpha(empty)) == "n/a"


@pytest.mark.parametrize("value, text", [
    (12_729_572_078.86, "$12.73B"), (77_513_055.26, "$77.5M"), (-1_200_000, "-$1.2M"),
    (950, "$950"), (float("nan"), "n/a"), (None, "n/a"),
])
def test_money_format(value, text):
    assert M.money(value) == text


@pytest.mark.parametrize("alpha, signal", [(0.02, "Outperforming"), (0.0199, "In line"),
                                           (-0.02, "Lagging"), (0.0, "In line")])
def test_alpha_signal_thresholds(alpha, signal):
    assert M.alpha_signal(alpha) == signal
