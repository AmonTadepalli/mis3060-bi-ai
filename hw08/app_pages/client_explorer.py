"""Client Explorer: new in Assignment 8 (Power BI had only the top-10 client table on Page 2)."""
import pandas as pd
import streamlit as st

from wildcat import charts
from wildcat.metrics import money, pct

ctx = st.session_state["ctx"]
year, clients = ctx["year"], ctx["clients"]

st.title("Client Explorer")
st.caption(ctx["caption"])

rows = clients[clients["year"] == year]
if rows.empty:
    st.warning("No clients match these filters. Choose at least one client tier and one region in the sidebar.")
    st.stop()

# Each client's last snapshot in the year (AUM is a balance: one month, never a sum)
latest = rows.sort_values("month").groupby("client_id").tail(1)

# ── Page filters (this page only) ───────────────────────────────────────────
f1, f2, f3 = st.columns([2, 2, 1])
profiles = sorted(latest["risk_profile"].unique())
pick_profiles = f1.multiselect("Risk profile", profiles, default=profiles, key="ce_profiles")
max_m = float(latest["aum"].max() / 1e6)
lo, hi = f2.slider("AUM range ($M, last month in year)", 0.0, round(max_m + 0.1, 1),
                   (0.0, round(max_m + 0.1, 1)), step=0.1, key="ce_aum")
no_suspect = f3.checkbox("Exclude suspect returns", value=True, key="ce_suspect",
                         help="Drops clients whose last-month return is flagged is_return_suspect = 1")

view = latest[latest["risk_profile"].isin(pick_profiles) & latest["aum"].between(lo * 1e6, hi * 1e6)]
if no_suspect:
    view = view[view["is_return_suspect"] == 0]
if view.empty:
    st.warning("No clients match these filters. Widen the AUM range or add a risk profile.")
    st.stop()

view = view.sort_values("aum", ascending=False)
beat = (view["active_alpha_ytd"] > 0).mean()
st.subheader(f"{len(view):,} clients hold {money(view['aum'].sum())}; {beat:.0%} beat their benchmark in {year}")

table = view[["client_id", "client_name", "client_tier", "risk_profile", "advisor_name", "region", "benchmark",
              "aum", "return_ytd", "benchmark_return_ytd", "active_alpha_ytd", "is_return_suspect"]].copy()
st.dataframe(
    table.assign(aum=table["aum"] / 1e6, return_ytd=table["return_ytd"] * 100,
                 benchmark_return_ytd=table["benchmark_return_ytd"] * 100,
                 active_alpha_ytd=table["active_alpha_ytd"] * 100,
                 is_return_suspect=table["is_return_suspect"].astype(bool)),
    hide_index=True, width="stretch", height=380,
    column_config={
        "client_id": st.column_config.NumberColumn("ID", format="%d"),
        "client_name": "Client", "client_tier": "Tier", "risk_profile": "Risk profile",
        "advisor_name": "Advisor", "region": "Region", "benchmark": "Benchmark",
        "aum": st.column_config.NumberColumn("AUM ($M)", format="$%.2fM"),
        "return_ytd": st.column_config.NumberColumn("Return YTD", format="%.1f%%"),
        "benchmark_return_ytd": st.column_config.NumberColumn("Benchmark YTD", format="%.1f%%"),
        "active_alpha_ytd": st.column_config.NumberColumn("Alpha YTD", format="%+.1f%%"),
        "is_return_suspect": st.column_config.CheckboxColumn("Suspect return"),
    })
st.download_button("Download this list (CSV)", table.to_csv(index=False).encode("utf-8"),
                   file_name=f"wildcat_clients_{year}.csv", mime="text/csv", icon=":material/download:")

# ── One client in detail ────────────────────────────────────────────────────
st.divider()
labels = view["client_name"] + " · #" + view["client_id"].astype(str) + " · " + view["aum"].map(money)
pick = st.selectbox("Client detail (sorted by AUM)", labels.tolist(), key="ce_client")
cid = int(view.iloc[labels.tolist().index(pick)]["client_id"])
hist = rows[rows["client_id"] == cid].sort_values("month")
last = hist.iloc[-1]

st.subheader(f"{last['client_name']} ({last['client_tier']}, {last['risk_profile']}): "
             f"{pct(last['return_ytd'])} vs {pct(last['benchmark_return_ytd'])} for the {last['benchmark']} in {year}")
k1, k2, k3, k4 = st.columns(4)
k1.metric("AUM", money(last["aum"]), help=f"Balance at {last['month']:%b %Y}", border=True)
k2.metric("Return YTD", pct(last["return_ytd"]), border=True)
k3.metric("Benchmark YTD", pct(last["benchmark_return_ytd"]), border=True)
k4.metric("Alpha YTD", pct(last["active_alpha_ytd"]), delta="beat benchmark" if last["active_alpha_ytd"] > 0
          else "behind benchmark", delta_color="off", border=True)
st.caption(f"Advisor: {last['advisor_name']} ({last['region']})")

if hist["is_return_suspect"].any():
    st.warning(f"{int(hist['is_return_suspect'].sum())} of this client's {year} months are flagged "
               "is_return_suspect = 1. Treat the return line with caution.")
st.plotly_chart(charts.return_vs_benchmark(hist, f"Return vs {last['benchmark']}, {year} (year to date)"),
                width="stretch")
