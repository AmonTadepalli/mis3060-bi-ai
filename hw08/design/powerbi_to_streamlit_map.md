# Power BI → Streamlit map
Assignment 7 report (`hw07/dashboard/hw07.pbix`) → Assignment 8 app. Full visual-by-visual tables are in `../spec.md` section 2.

| Assignment 7 page | Screenshot | Streamlit page(s) | App screenshot |
|---|---|---|---|
| Page 1 Growth Drivers | `powerbi_page1_growth_drivers.png` | Growth Overview (rebuild) | `../screenshots/1_growth_overview.png` |
| Page 2 Segment Detail (drill-through on a tier) | `powerbi_page2_segment_detail.png` | Advisor Explorer (extends the drill-through to advisors), Client Explorer (extends the top-10 table to every client) | `../screenshots/2_advisor_explorer.png`, `../screenshots/3_client_explorer.png` |
| — (footnote and measure definitions lived in the .pbix) | — | About | `../screenshots/4_about.png` |

| Power BI element | Streamlit element |
|---|---|
| Card | `st.metric` (with `delta=` for YoY / gap, `help=` for the definition) |
| Slicer | sidebar widget with `key=` (shared) or a page widget (page-specific) |
| Waterfall, stacked bar, line | Plotly (`wildcat/charts.py`), `width="stretch"` |
| Table / matrix | `st.dataframe` + `st.column_config` |
| Report page | `st.Page` in `st.navigation` |
| Drill-through | sidebar filter + `selectbox` drill |
| DAX measure | function in `wildcat/metrics.py`, tested in `tests/test_metrics.py` |
| Theme JSON (`#1F5A99` accent, grays) | `.streamlit/config.toml` (`primaryColor = "#1F5A99"`) + the same colours in `charts.py` |

**Side-by-side:** `side_by_side_growth.png` (Power BI Page 1 left, Streamlit Growth Overview right, both 2024, all tiers / regions / risk profiles). Rebuild it with `python design/make_side_by_side.py` after retaking `screenshots/1_growth_overview.png`.
