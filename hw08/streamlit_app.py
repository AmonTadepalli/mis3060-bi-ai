"""Wildcat Capital Insights: entry point.

Page config, load data once (cached), the shared sidebar filters, and st.navigation.
Run from the repo root or hw08/:  streamlit run hw08/streamlit_app.py
"""
import streamlit as st

from wildcat.data import build_monthly, client_snapshots, load_tables

st.set_page_config(page_title="Wildcat Capital Insights", page_icon=":bar_chart:", layout="wide")


@st.cache_data(show_spinner="Loading Wildcat Capital data...")
def get_data():
    """Read the six CSVs once per server and return the two app tables (cached)."""
    tables = load_tables()
    return build_monthly(tables), client_snapshots(tables)


monthly, clients = get_data()

# ── Shared sidebar filters (key= keeps them in st.session_state across pages) ──
years = sorted(monthly["year"].unique().tolist())
tiers = sorted(monthly["client_tier"].unique().tolist())
regions = sorted(monthly["region"].unique().tolist())

with st.sidebar:
    st.header("Filters")
    st.selectbox("Year", years, index=years.index(2024) if 2024 in years else len(years) - 1, key="year")
    st.multiselect("Client tier", tiers, default=tiers, key="tiers")
    st.multiselect("Region", regions, default=regions, key="regions")
    st.caption("These filters apply to every page.")

sel_tiers = st.session_state["tiers"]
sel_regions = st.session_state["regions"]


def _label(chosen, all_values):
    return "All" if set(chosen) == set(all_values) else (", ".join(chosen) if chosen else "none")


# Segment filter only (all years kept, so every page can compute "last year")
seg = monthly[monthly["client_tier"].isin(sel_tiers) & monthly["region"].isin(sel_regions)]
seg_clients = clients[clients["client_tier"].isin(sel_tiers) & clients["region"].isin(sel_regions)]

st.session_state["ctx"] = {
    "year": st.session_state["year"],
    "monthly": monthly,
    "seg": seg,
    "clients": seg_clients,
    "caption": (f"Filters: Year **{st.session_state['year']}** · Client tier **{_label(sel_tiers, tiers)}**"
                f" · Region **{_label(sel_regions, regions)}**"),
}

pg = st.navigation([
    st.Page("app_pages/growth_overview.py", title="Growth Overview", icon=":material/trending_up:", default=True),
    st.Page("app_pages/advisor_explorer.py", title="Advisor Explorer", icon=":material/person_search:"),
    st.Page("app_pages/client_explorer.py", title="Client Explorer", icon=":material/groups:"),
    st.Page("app_pages/about.py", title="About", icon=":material/info:"),
])
pg.run()
