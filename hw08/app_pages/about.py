"""About: KPI definitions, data limitations, and the audited AI-assisted summary (Part F.3)."""
import pandas as pd
import streamlit as st

ctx = st.session_state["ctx"]

st.title("About this app")
st.caption(ctx["caption"] + " · the summary below is fixed to 2024, all tiers and regions")

st.markdown(
    "Wildcat Capital Insights rebuilds the Assignment 7 Power BI report (*Where did 2024 growth come from?*) "
    "as a Streamlit app and adds advisor and client drill-downs. Every KPI is a plain Python function in "
    "`wildcat/metrics.py`, tested against the verified Assignment 6 and 7 values in `tests/test_metrics.py`."
)

# ── Audited summary (static text: no live API call) ─────────────────────────
st.header("2024 summary for the managing director")
st.info("**AI-assisted and audited.** Drafted by Claude from the verified 2024 numbers, edited by Amon "
        "Tadepalli, and every figure checked against the metric function and test listed below.",
        icon=":material/fact_check:")
SUMMARY = """
Wildcat Capital ended 2024 with **$12.73B** under management, up **$2.08B (+19.6%)** from $10.64B.
Almost all of that gain came from markets: **market change added $2.01B**, about 96% of the increase,
while **net new money was only $77.5M**, an organic growth rate of **0.7%**. UHNW clients carried most of
the market gain ($1.57B) and the Northeast led the regions ($703.1M). Retail is the exception: it brought
**$44.2M of net flows, 57% of the firm's new money**, and grew organically by 9.9%. The firm earned
**$48.7M in fees**, an effective rate of **45.5 bps** on billed assets, and client portfolios beat their
benchmarks by **1.45 points** (AUM-weighted), which we rate as *in line*. The takeaway: 2024 growth was
market performance, making Retail a concrete priority for expanding new-money inflows.
"""
# st.markdown treats a pair of "$" as LaTeX math: escape them so $12.73B ... $2.08B stays text
st.markdown(SUMMARY.replace("$", "\\$"))

AUDIT = pd.DataFrame([
    ("$12.73B Ending AUM", "ending_aum / growth_split", "test_2024_firm_kpis; HW7 rec. row 'Ending AUM, 2024'"),
    ("$10.64B Ending AUM LY", "growth_split['ending_aum_ly']", "test_2024_growth_split"),
    ("+$2.08B, +19.6%", "growth_split: ending − LY; aum_yoy_pct", "test_2024_growth_split (0.19583)"),
    ("$2.01B market change (96%)", "growth_split['market_change']", "test_2024_growth_split; HW7 rec. 'Market Change, 2024'"),
    ("$77.5M net flows, 0.7% organic", "net_flows; growth_split['organic_growth']", "test_2024_firm_kpis; test_2024_growth_split"),
    ("UHNW $1.57B market change", "growth_split (tier = UHNW)", "test_uhnw_tier_2024"),
    ("Northeast $703.1M", "growth_split (region = Northeast)", "test_region_split_2024[Northeast]"),
    ("Retail $44.2M, 57%, 9.9%", "growth_split (tier = Retail)", "HW7 rec. 'Net Flows, 2024 | Retail'; HW6 'Organic Growth Rate, 2024 | Retail'"),
    ("$48.7M fees", "total_fees", "test_2024_firm_kpis"),
    ("45.5 bps effective fee rate", "effective_fee_rate_bps", "test_2024_firm_kpis (45.5323)"),
    ("1.45 pts alpha, in line", "weighted_alpha; alpha_signal", "test_trap_weighted_alpha_excludes_suspect_returns"),
], columns=["Number in the summary", "Metric function", "Test or reconciliation row"])
st.dataframe(AUDIT, hide_index=True, width="stretch", height=35 * (len(AUDIT) + 1) + 3)

# ── KPI definitions ─────────────────────────────────────────────────────────
st.header("KPI definitions")
DEFS = pd.DataFrame([
    ("Ending AUM", "Balance", "Sum of AUM in the last month of the selection that has data. Never summed across months."),
    ("Ending AUM LY", "Balance", "Ending AUM for the same segment one year earlier. Blank (n/a) for 2020."),
    ("AUM YoY %", "Rate", "(Ending AUM − Ending AUM LY) ÷ Ending AUM LY."),
    ("Net Flows", "Flow", "Deposits − Withdrawals, summed over the selection. Buys, sells, dividends and fees are not flows."),
    ("Market Change", "Derived", "(Ending AUM − Ending AUM LY) − Net Flows: everything that is not new money."),
    ("Organic Growth", "Rate", "Net Flows ÷ Ending AUM LY."),
    ("Total Fees", "Flow", "Sum of fact_fees amount."),
    ("Effective Fee Rate", "Rate", "Fees × 12 × 10,000 ÷ sum of billed aum_basis (bps): the price on billed assets."),
    ("Fee Yield", "Rate", "Fees × 12 × 10,000 ÷ sum of monthly AUM (bps): revenue per dollar managed."),
    ("Ending Clients", "Balance", "Clients holding AUM in the last month of the selection."),
    ("AUM-Weighted Alpha", "Rate", "Σ(AUM × active_alpha_ytd) ÷ Σ AUM at the last month, rows with is_return_suspect = 1 excluded."),
    ("Alpha Signal", "Label", "Outperforming if alpha ≥ +2.0 pts, Lagging if ≤ −2.0 pts, otherwise In line."),
    ("Gap vs firm", "Rate", "Advisor effective fee rate − firm effective fee rate under the same filters; flagged at ±2 bps."),
], columns=["KPI", "Type", "Definition"])
st.dataframe(DEFS, hide_index=True, width="stretch", height=35 * (len(DEFS) + 1) + 3)

# ── Data limitations ────────────────────────────────────────────────────────
st.header("Data limitations")
st.markdown("""
- **Synthetic data.** Wildcat Capital is a teaching dataset (Clean version, Assignments 4–7): 2,500 clients,
  25 advisors, monthly snapshots January 2020 to December 2024. Patterns are illustrative, not real market results.
- **Market Change is a residual.** It is whatever moved AUM that was not a deposit or withdrawal: investment returns,
  but also fees taken from accounts, dividends paid out, and the balances of clients who left. It is not a pure
  investment return, and it has no value for 2020 (no prior year).
- **Suspect returns.** 148 of the 2,325 December 2024 snapshots are flagged `is_return_suspect = 1`, with alphas
  from −121% to +7,134%. They are excluded from AUM-weighted alpha (1.45% without them, 1.67% with them) and can be
  hidden on the Client Explorer; their AUM still counts in every balance.
- **Missing fee rows.** 1,684 client-months in 2024 have a balance but no fee row, so Fee Yield (43.2 bps) is lower
  than the Effective Fee Rate (45.5 bps) on billed assets.
- **Advisor and region** come from each fact row's own `advisor_id`, as in the Power BI model; a client whose advisor
  changed counts under the advisor on that month's row.
""")
