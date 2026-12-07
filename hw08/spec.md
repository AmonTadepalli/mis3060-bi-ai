# HW8 App Spec: Wildcat Capital Insights
MIS3060 Business Intelligence with AI | Amon Tadepalli

**The managing director's request:** "Give us one app where we can see how the firm, each advisor and each client is doing, and trust the numbers."

The design spec is my Assignment 7 Power BI report (`hw07/dashboard/hw07.pbix`), two pages: **Growth Drivers** and the **Segment Detail** drill-through. Screenshots are in `design/`; the page-by-page map is in `design/powerbi_to_streamlit_map.md`.

## 1. Users and questions
| Page | Who opens it | The one question it answers |
|---|---|---|
| **Growth Overview** | Managing director, before a planning meeting | Where did this year's AUM growth come from: markets or net new money, and which tiers and regions drove it? |
| **Advisor Explorer** | MD and regional heads (advisor reviews) | Which advisors manage the most, and is anyone pricing well above or below the firm's fee rate? |
| **Client Explorer** | Advisors, before client meetings; compliance | Which clients match a profile, and is a given client beating their benchmark? |
| **About** | Anyone who wants to trust a number | How is each KPI defined, what are the data's limits, and how was the summary checked? |

## 2. Design from Power BI
Screenshots: `design/powerbi_page1_growth_drivers.png`, `design/powerbi_page2_segment_detail.png`. Legend: **Same** = rebuilt as in Power BI, **Add** = new in Streamlit, **Change** = done differently (with why).

### Power BI Page 1 "Growth Drivers" → Streamlit **Growth Overview**
| Power BI visual | Streamlit element | Status |
|---|---|---|
| Dynamic insight title (`[Title Page 1]`) | `st.subheader` built from `growth_split()` | Same (wording adapts to up years, down years like 2022, and 2020 with no prior year) |
| Cards K1–K4: Ending AUM (+ YoY), Net Flows, Market Change, Organic Growth | `st.metric` × 4, YoY as the delta on Ending AUM, `help=` holds each definition | Same |
| Waterfall: Dec LY AUM → net flows → market change → Dec AUM | Plotly bar "bridge" (`charts.bridge`) | **Change:** `go.Waterfall` colours by increase/decrease only, so a manual bar bridge is used to keep net flows in the accent blue and market change gray, as in Power BI |
| Stacked bar by client tier | Plotly horizontal stacked bar, sorted by total change | Same; **Change:** net flows value moved into the axis label because the blue slice is too thin to hold text |
| Stacked bar by region | Same chart type for regions | Same |
| Slicers: year (single), risk profile | Sidebar `selectbox` Year + `multiselect` Client tier and Region (shared) | **Change:** tier and region become shared filters (the MD asked for one app across pages); risk profile moves to the Client Explorer, where it is a client attribute |
| Market Change footnote text box | `help=` on the card + About page "Data limitations" | Same content |
| — | AUM trend line, all months with the selected year highlighted | **Add** (assignment requires an AUM trend) |
| — | Caption with the active filters on every page | **Add** |

### Power BI Page 2 "Segment Detail" (drill-through on a tier) → Streamlit **Advisor Explorer** (+ Client Explorer)
| Power BI visual | Streamlit element | Status |
|---|---|---|
| Drill-through on a tier bar | Sidebar tier filter + `selectbox` drill into one advisor | **Change:** Streamlit has no right-click drill-through; the shared filter plus a selectbox gives the same path, one level deeper (advisor) |
| Cards: Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield, AUM-Weighted Alpha + Alpha Signal | `st.metric` × 4 for the selected advisor: Ending AUM (+YoY), Clients, Fee rate (+gap vs firm), Alpha (+signal) | Same measures, per advisor |
| Line: Ending AUM vs Ending AUM LY by month | Plotly line, this year blue vs last year gray dashed | Same |
| Table: top 10 clients (data bars, alpha font colour) | `st.dataframe` with `st.column_config` (no pandas Styler) | Same |
| — | Advisor scorecard table: Ending AUM, share (progress bar), clients, YoY, net flows, fee rate, **gap vs firm** and flag | **Add** |
| — | Client Explorer: risk profile / AUM range / exclude-suspect filters, client list, **CSV download**, one-client return vs benchmark | **Add** |
| — | About page (definitions, limitations, audited summary) | **Add** |
| — | `tests/test_metrics.py`: 25 pytest checks against Assignment 6/7 values | **Add** |

## 3. Data plan
Two cached tables, built once in `wildcat/data.py` and cached by `@st.cache_data` in `streamlit_app.py`:

| Table | Grain | Rows | Used by |
|---|---|---:|---|
| `build_monthly()` | month × client tier × advisor (region via advisor) | 4,500 | Growth Overview, Advisor Explorer (scorecard, KPIs, trend) |
| `client_snapshots()` | client × month, with name, tier, risk profile, advisor, region, benchmark name | 129,547 | Advisor Explorer (top 10 clients), Client Explorer |

**Balances (last month in the selection, never summed across months):** `aum` → Ending AUM, Ending AUM LY; `n_clients` → Ending Clients; `alpha_num` / `alpha_den` → AUM-weighted alpha (December-only, suspect returns excluded); a client's `aum`, `return_ytd`, `benchmark_return_ytd`, `active_alpha_ytd` (YTD values are as-of a month, so the last month is used too).

**Flows (summed over the selection):** `fees`, `fee_basis`, `deposits`, `withdrawals`, `net_flows` (= Deposits − Withdrawals only).

**Rates (recomputed from sums, never averaged):** AUM YoY %, Organic Growth = Net Flows ÷ Ending AUM LY, Effective Fee Rate = fees × 12 × 10,000 ÷ Σ aum_basis, Fee Yield = fees × 12 × 10,000 ÷ Σ monthly AUM, weighted alpha = Σ alpha_num ÷ Σ alpha_den. **Derived:** Market Change = (Ending AUM − Ending AUM LY) − Net Flows. 2020 has no prior year → NaN ("n/a"), never 0.

## 4. Shared state
| Filter | Where | Key | Scope |
|---|---|---|---|
| Year (default 2024) | sidebar, `streamlit_app.py` | `year` | every page |
| Client tier (default all) | sidebar | `tiers` | every page |
| Region (default all) | sidebar | `regions` | every page |
| Advisor to drill into | Advisor Explorer | `advisor_pick` | that page |
| Risk profile, AUM range, exclude suspect returns | Client Explorer | `ce_profiles`, `ce_aum`, `ce_suspect` | that page |
| Client to show in detail | Client Explorer | `ce_client` | that page |

The sidebar lives in the entry file, so it renders on every page and its keyed values persist in `st.session_state` when the user switches pages. The entry file filters `monthly` by tier and region only (all years kept, so every page can compute last year) and hands pages a `ctx` dict through `st.session_state["ctx"]`. Every page prints `ctx["caption"]` and stops with `st.warning` + `st.stop()` when the selection is empty.
