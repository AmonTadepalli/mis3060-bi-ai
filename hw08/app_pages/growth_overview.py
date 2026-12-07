"""Growth Overview: rebuilds Assignment 7 Page 1 ("Where did 2024 growth come from?")."""
import pandas as pd
import streamlit as st

from wildcat import charts
from wildcat.metrics import aum_trend, growth_split, money, pct, year_rows

ctx = st.session_state["ctx"]
year, seg = ctx["year"], ctx["seg"]

st.title("Growth Overview")
st.caption(ctx["caption"])

if seg.empty or year_rows(seg, year)["n_clients"].sum() == 0:
    st.warning("No clients match these filters. Choose at least one client tier and one region in the sidebar.")
    st.stop()

g = growth_split(seg, year)

# ── Insight title ───────────────────────────────────────────────────────────
if pd.isna(g["ending_aum_ly"]):
    st.subheader(f"AUM ended {year} at {money(g['ending_aum'])}; {year} is the first year, so there is no "
                 "prior year to split growth into flows and markets.")
else:
    change = g["ending_aum"] - g["ending_aum_ly"]
    if change > 0 and g["market_change"] >= 0 and g["net_flows"] >= 0:
        share = g["market_change"] / change
        st.subheader(f"AUM grew {money(change)} ({pct(g['aum_yoy_pct'])}) in {year}: markets drove "
                     f"{share:.0%} of it, net new money {'only ' if share >= 0.75 else ''}{1 - share:.0%}.")
    else:
        verb = "grew" if change >= 0 else "fell"
        st.subheader(f"AUM {verb} {money(abs(change))} ({pct(g['aum_yoy_pct'])}) in {year}: market change of "
                     f"{money(g['market_change'])} against {money(g['net_flows'])} of net new money.")

# ── KPI cards ───────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
c1.metric("Ending AUM", money(g["ending_aum"]),
          delta=None if pd.isna(g["aum_yoy_pct"]) else f"{pct(g['aum_yoy_pct'])} vs {year - 1}",
          border=True)
c2.metric("Net Flows", money(g["net_flows"]), help="Deposits − Withdrawals, summed over the year", border=True)
c3.metric("Market Change", money(g["market_change"]),
          help="(Ending AUM − Ending AUM LY) − Net Flows. Everything that is not new money: "
               "returns, fees, dividends, and clients who left.", border=True)
c4.metric("Organic Growth", pct(g["organic_growth"], 2), help="Net Flows ÷ Ending AUM LY", border=True)

# ── Flows vs market ─────────────────────────────────────────────────────────
if pd.isna(g["ending_aum_ly"]):
    st.info(f"The bridge and the tier / region split need a prior year. Pick {year + 1} or later.")
else:
    st.plotly_chart(
        charts.bridge(g, year, f"Dec {year - 1} → Dec {year}: market change dwarfs net new money"),
        width="stretch")

    def split(dim: str) -> pd.DataFrame:
        rows = []
        for member, part in seg.groupby(dim):
            s = growth_split(part, year)
            if not pd.isna(s["ending_aum_ly"]):
                rows.append({dim: member, "net_flows": s["net_flows"], "market_change": s["market_change"]})
        return pd.DataFrame(rows)

    by_tier, by_region = split("client_tier"), split("region")
    left, right = st.columns(2)
    if not by_tier.empty:
        top = by_tier.assign(t=by_tier.net_flows + by_tier.market_change).sort_values("t").iloc[-1]
        newest = by_tier.sort_values("net_flows").iloc[-1]
        left.plotly_chart(charts.split_bars(
            by_tier, "client_tier",
            f"{top.client_tier} carried the market gain; {newest.client_tier} brought the most new money"),
            width="stretch")
    if not by_region.empty:
        top = by_region.assign(t=by_region.net_flows + by_region.market_change).sort_values("t").iloc[-1]
        right.plotly_chart(charts.split_bars(
            by_region, "region", f"{top.region} led the {year} change by region"), width="stretch")

# ── AUM trend ───────────────────────────────────────────────────────────────
trend = aum_trend(seg)
peak = trend.idxmax()
st.plotly_chart(charts.aum_line(
    trend, year, f"AUM by month, {trend.index.min():%Y}–{trend.index.max():%Y}: peak {money(trend.max())} in {peak:%b %Y}; {year} highlighted"),
    width="stretch")
st.caption("Each point is one month's balance (sum across clients in that month). AUM is never summed across months.")
