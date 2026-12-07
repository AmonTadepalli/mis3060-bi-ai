# HW8: Wildcat Capital Insights (Streamlit)
MIS3060 Business Intelligence with AI | Amon Tadepalli

**App URL:** _TODO: paste the public Streamlit Community Cloud URL here after deploying (main file `hw08/streamlit_app.py`)_

My Assignment 7 Power BI report (*Where did 2024 growth come from?*) rebuilt as a four-page Streamlit app on the Wildcat Capital Clean data, extended with advisor and client drill-downs. Every KPI is a plain function in `wildcat/metrics.py`, tested against my verified Assignment 6/7 values.

**Answer in one line (2024, all clients):** AUM grew $2.08B (+19.6%) to $12.73B; market change was $2.01B (96%) and net new money $77.5M (organic growth 0.73%).

## Pages
| Page | What it answers | Assignment 7 page |
|---|---|---|
| **Growth Overview** | Where did the year's growth come from (markets vs net new money), by tier and by region, and how has AUM trended? | **Replaces** Page 1 Growth Drivers (cards, waterfall, tier and region splits) and adds the AUM trend |
| **Advisor Explorer** | How does each advisor compare (AUM, clients, fee rate gap vs firm, alpha)? Drill into one: KPIs, this year vs last, top 10 clients | **Extends** Page 2 Segment Detail from a tier down to each advisor |
| **Client Explorer** | Which clients fit a profile (risk, AUM range, suspect returns out), download the list; is one client beating their benchmark? | **Extends** Page 2's top-10 client table to every client (new) |
| **About** | KPI definitions, data limitations, the AI-assisted and audited 2024 summary | New (definitions and the Market Change footnote lived in the .pbix) |

Sidebar filters **Year, Client tier, Region** apply to every page and persist across pages (`key=` in `st.session_state`); every page states them in a caption. Details: `spec.md`; Power BI → Streamlit map and side-by-side image: `design/`.

## Structure
```
hw08/
├── streamlit_app.py        entry: page config, cached load, shared sidebar, st.navigation
├── app_pages/              growth_overview.py · advisor_explorer.py · client_explorer.py · about.py
├── wildcat/
│   ├── data.py             load_tables(), build_monthly() (4,500 rows), client_snapshots()
│   ├── metrics.py          KPI functions + money/pct/bps (no Streamlit)
│   └── charts.py           Plotly figures (accent #1F5A99, grays, $B/$M axes)
├── tests/test_metrics.py   25 pytest checks against Assignment 6/7 values
├── conftest.py             empty: lets pytest import wildcat/
├── data/wildcat/           the six Clean CSVs (dim_advisor, dim_client, dim_benchmark, fact_portfolio_snapshot, fact_fees, fact_transactions)
├── design/                 Power BI page screenshots, powerbi_to_streamlit_map.md, side_by_side_growth.png (+ make_side_by_side.py)
├── screenshots/            one per app page, 2024 default filters
├── .streamlit/config.toml  theme (copied to the repo root for Community Cloud)
├── requirements.txt · .gitignore · spec.md · README.md
└── claude/ai_use_log.md
```

## Run locally and test
From the repo root, in PowerShell (Python 3.11+):
```powershell
python -m venv .venv; .venv\Scripts\Activate.ps1
pip install -r hw08/requirements.txt pytest
streamlit run hw08/streamlit_app.py
```
Tests, from `hw08/`:
```powershell
cd hw08; pytest -q
```
```
.........................                                                [100%]
25 passed in 5.68s
```
All file paths are built from `__file__`, so the app runs the same from the repo root, from `hw08/`, and on Community Cloud.

## App check: on-screen numbers vs Assignment 6 and the Power BI report
Filters: Year 2024, all tiers, all regions (Power BI: year 2024, all risk profiles). Screens: `screenshots/1_growth_overview.png`, `design/powerbi_page1_growth_drivers.png`, side by side in `design/side_by_side_growth.png`.

| KPI | Streamlit (on screen) | Assignment 6 verified value | Assignment 7 Power BI card | Test |
|---|---|---|---|---|
| Ending AUM | $12.73B | $12,729,572,078.86 (`hw06/reports/measure_reconciliation.csv`) | $12.73bn | `test_2024_firm_kpis` |
| Net Flows | $77.5M | $77,513,055.26 (`hw07/reports/kpi_reconciliation.csv`) | $77.5M | `test_2024_firm_kpis` |
| Market Change | $2.01B | $2,007,087,286.60 (HW7 reconciliation) | $2.01bn | `test_2024_growth_split` |
| Organic Growth | 0.73% | 0.7282% (`Organic Growth Rate, 2024`) | 0.73% | `test_2024_growth_split` |

## Claude Code review (Part F.2)
Review of the whole `hw08/` folder: balances vs flows, caching, empty states, widget state, deployment.

| # | Finding | Decision |
|---|---|---|
| 1 | **About page:** `st.markdown` turned the `$…$` pairs in the summary into LaTeX math, so dollar amounts vanished. | **Fixed:** escape `$` before rendering. |
| 2 | **Advisor scorecard:** negative net flows printed as `$-0.3M` (printf format puts the sign after `$`). | **Fixed:** plain $M numbers with the sign first. |
| 3 | **Advisor flag** at ±5 bps flagged no advisor in 2024 (gaps −3.4 to +8.2 bps), so the column carried no information. | **Fixed:** ±2 bps; the threshold is a named constant and stated in the column help and on About. |
| 4 | **Charts:** Plotly SI ticks showed `$14G`; the thin net-flows slice held unreadable rotated text. | **Fixed:** `money_axis()` ticks ($10B, $500M); net flows moved into the axis label. |
| 5 | **Balances vs flows:** confirmed AUM, clients and alpha use `last_month_rows()` (never a sum across months), fees and flows are summed, rates come from sums; the trap tests guard this. Client Explorer uses each client's last month in the year. | No change needed. |
| 6 | **Caching:** `@st.cache_data` returns a copy of the 129,547-row client table on every rerun (~20 ms). `st.cache_resource` would avoid the copy. | **Won't fix:** the assignment asks for `cache_data`, the cost is small, and the copy protects the cache from a page mutating it. |
| 7 | **Empty states:** no tier or region selected, or no clients after the Client Explorer filters → `st.warning` + `st.stop()`; 2020 shows "n/a" and an info box instead of a bridge. Smoke-tested every page for 2020, 2022, no tiers, and Retail + Midwest. | No change needed. |
| 8 | **Widget state:** when the shared filters change, the Client Explorer AUM slider bounds change and Streamlit resets the slider to the full range. | **Won't fix:** resetting is the safe behaviour (a stale range could hide every client); noted here. |
| 9 | **Fee rate gap vs firm** mostly reflects client mix (2024 effective fee rate: Retail 88.0 bps, HNW 65.0, UHNW 38.1), not advisor pricing. | **Won't fix in the metric:** stated under the table; filter to one tier to compare like with like. |
| 10 | **Deployment:** requirements list every imported package with minimums; `.streamlit/config.toml` is copied to the repo root (Community Cloud only reads it there); CSVs are committed (largest 16.9 MB); `.gitignore` keeps `.venv/` out and re-includes `data/wildcat/*.csv` (the repo root ignores `*.csv`). | Fixed / done. |

## Known limitations
- Synthetic teaching data; Market Change is a residual (returns plus fees, dividends and departed clients), with no value for 2020.
- 148 December 2024 snapshots have suspect returns; they are excluded from alpha but still count in AUM.
- 1,684 client-months in 2024 have no fee row, so Fee Yield (43.2 bps) is below the Effective Fee Rate (45.5 bps).
- No right-click drill-through as in Power BI; the drill is a selectbox.
- The managing-director summary on About is static text for 2024 (no live API call), so it does not change with the filters.
- Community Cloud apps sleep after inactivity; the first load after waking takes ~10–20 s.
