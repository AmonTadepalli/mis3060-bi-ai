"""Advisor Explorer: extends Assignment 7 Page 2 (segment detail) down to each advisor."""
import pandas as pd
import streamlit as st

from wildcat import charts
from wildcat.metrics import (alpha_signal, bps, effective_fee_rate_bps, ending_aum, ending_clients,
                             growth_split, money, pct, weighted_alpha, year_rows)

GAP_FLAG_BPS = 2.0   # fee rate 2+ bps above / below the firm gets a flag (2024 gaps run -3.4 to +8.2)

ctx = st.session_state["ctx"]
year, seg, clients = ctx["year"], ctx["seg"], ctx["clients"]

st.title("Advisor Explorer")
st.caption(ctx["caption"])

cur = year_rows(seg, year)
if cur.empty or cur["n_clients"].sum() == 0:
    st.warning("No advisors have clients under these filters. Widen the client tier or region in the sidebar.")
    st.stop()

firm_rate = effective_fee_rate_bps(cur)
firm_aum = ending_aum(cur)

# ── Scorecard: one row per advisor ──────────────────────────────────────────
rows = []
for (adv_id, name, region), part in seg.groupby(["advisor_id", "advisor_name", "region"]):
    p = year_rows(part, year)
    if p["n_clients"].sum() == 0:
        continue
    g = growth_split(part, year)
    rate = effective_fee_rate_bps(p)
    gap = rate - firm_rate
    rows.append({
        "Advisor": name, "Region": region,
        "Ending AUM ($M)": g["ending_aum"] / 1e6,
        "Share of AUM": g["ending_aum"] / firm_aum,
        "Clients": int(ending_clients(p)),
        "AUM YoY %": g["aum_yoy_pct"] * 100,
        "Net Flows ($M)": g["net_flows"] / 1e6,
        "Fee rate (bps)": rate,
        "Gap vs firm (bps)": gap,
        "Flag": ("▲ above firm" if gap >= GAP_FLAG_BPS else "▼ below firm" if gap <= -GAP_FLAG_BPS
                 else "in line"),
        "Alpha %": weighted_alpha(p) * 100,
        "advisor_id": adv_id,
    })
score = pd.DataFrame(rows).sort_values("Ending AUM ($M)", ascending=False).reset_index(drop=True)

n_below = int((score["Flag"] == "▼ below firm").sum())
n_above = int((score["Flag"] == "▲ above firm").sum())
st.subheader(f"{len(score)} advisor{'s' if len(score) != 1 else ''} manage {money(firm_aum)} at a "
             f"{bps(firm_rate)} firm fee rate; {n_above} price at least {GAP_FLAG_BPS:.0f} bps above it "
             f"and {n_below} at least {GAP_FLAG_BPS:.0f} bps below")
st.dataframe(
    score.drop(columns="advisor_id"), hide_index=True, width="stretch", height=420,
    column_config={
        "Ending AUM ($M)": st.column_config.NumberColumn(format="$%.1fM"),
        "Share of AUM": st.column_config.ProgressColumn(format="percent", min_value=0.0,
                                                        max_value=float(score["Share of AUM"].max())),
        "Clients": st.column_config.NumberColumn(format="%d"),
        "AUM YoY %": st.column_config.NumberColumn(format="%.1f%%"),
        "Net Flows ($M)": st.column_config.NumberColumn(format="%.1f"),   # can be negative: no "$-0.3M"
        "Fee rate (bps)": st.column_config.NumberColumn(format="%.1f",
                                                        help="Fees × 12 × 10,000 ÷ billed aum_basis"),
        "Gap vs firm (bps)": st.column_config.NumberColumn(
            format="%+.1f", help=f"Advisor fee rate − firm fee rate ({bps(firm_rate)}) under the same filters"),
        "Flag": st.column_config.TextColumn(help=f"±{GAP_FLAG_BPS:.0f} bps from the firm rate"),
        "Alpha %": st.column_config.NumberColumn(format="%.2f%%",
                                                 help="AUM-weighted alpha at the last month, suspect returns excluded"),
    })
st.caption("Fee rate gaps mostly reflect client mix: Retail accounts pay far more per dollar than UHNW.")

# ── Drill into one advisor ──────────────────────────────────────────────────
st.divider()
choice = st.selectbox("Drill into an advisor", score["Advisor"] + " (" + score["Region"] + ")", key="advisor_pick")
adv = score.iloc[(score["Advisor"] + " (" + score["Region"] + ")").tolist().index(choice)]
part = seg[seg["advisor_id"] == adv["advisor_id"]]
p = year_rows(part, year)
g = growth_split(part, year)
alpha = weighted_alpha(p)

st.subheader(f"{adv['Advisor']}: {money(g['ending_aum'])} across {int(adv['Clients'])} clients, "
             f"fee rate {adv['Gap vs firm (bps)']:+.1f} bps vs firm")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Ending AUM", money(g["ending_aum"]),
          delta=None if pd.isna(g["aum_yoy_pct"]) else f"{pct(g['aum_yoy_pct'])} vs {year - 1}", border=True)
k2.metric("Clients", f"{int(adv['Clients']):,}", border=True)
k3.metric("Fee rate", bps(adv["Fee rate (bps)"]), delta=f"{adv['Gap vs firm (bps)']:+.1f} bps vs firm",
          delta_color="off", border=True)
k4.metric("AUM-weighted alpha", pct(alpha, 2), delta=alpha_signal(alpha), delta_color="off", border=True)

left, right = st.columns([3, 2])
this = part[part["year"] == year].groupby("month")["aum"].sum()
last = part[part["year"] == year - 1].groupby("month")["aum"].sum()
left.plotly_chart(charts.aum_line(this, year, f"{adv['Advisor']}'s AUM by month, {year} vs {year - 1}",
                                  ly=last if len(last) else None), width="stretch")

book = clients[(clients["advisor_id"] == adv["advisor_id"]) & (clients["year"] == year)]
book = book[book["month"] == book["month"].max()].nlargest(10, "aum")
right.markdown(f"**Top 10 clients by AUM, {book['month'].max():%b %Y}**" if len(book) else "**Top 10 clients**")
right.dataframe(
    book[["client_name", "client_tier", "aum", "active_alpha_ytd", "is_return_suspect"]].assign(
        aum=lambda d: d["aum"] / 1e6, active_alpha_ytd=lambda d: d["active_alpha_ytd"] * 100,
        is_return_suspect=lambda d: d["is_return_suspect"].astype(bool)),
    hide_index=True, width="stretch",
    column_config={
        "client_name": "Client", "client_tier": "Tier",
        "aum": st.column_config.NumberColumn("AUM ($M)", format="$%.2fM"),
        "active_alpha_ytd": st.column_config.NumberColumn("Alpha YTD", format="%.2f%%"),
        "is_return_suspect": st.column_config.CheckboxColumn("Suspect return"),
    })
