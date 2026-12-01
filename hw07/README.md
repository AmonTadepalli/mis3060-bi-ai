# HW7: Where Did 2024 Growth Come From? A Two-Page Wildcat Dashboard
MIS3060 Business Intelligence with AI | Amon Tadepalli

A two-page Power BI report that splits Wildcat Capital's 2024 AUM growth into net new money and market change, by client tier and advisor region, with a drill-through segment page; every number is reconciled to an independent pandas calculation.

**Answer in one line:** AUM grew $2.08B (+19.6%) to $12.73B in 2024; market change was $2.01B (96%) and net flows $77.5M (4%, organic growth 0.7%). UHNW clients and the Northeast carried the market gain; Retail brought 57% of the new money.

## Structure
```
hw07/
├── README.md                      this file: structure, how to run, Claude Code findings, extract check, filter audit
├── design_plan.md                 Part A (audience, wireframes, visual choices, interactions, prototypes) + A.6 formatting measures
├── executive_summary.md           Part F summary + audit table
├── .gitignore                     re-includes the deliverable CSVs; keeps data/clean/ local
├── design/
│   ├── wireframe_page1.png        labeled wireframe, Page 1
│   ├── wireframe_page2.png        labeled wireframe, Page 2
│   ├── make_wireframes.py         draws the two wireframes
│   └── prototypes/                Claude's options for the flows-vs-market split
│       ├── option_a_waterfall.png
│       ├── option_b_stacked_bar.png
│       ├── option_c_100pct_stacked.png
│       ├── option_d_clustered_by_year.png
│       ├── make_prototypes.py     draws the 4 options from data/growth_extract.csv
│       └── first_render/          Claude's first draft of the same 4 images (the "$" label bug, design_plan.md)
├── scripts/
│   ├── 00_make_extract.py         Part A.5: builds data/growth_extract.csv from the clean CSVs
│   └── 01_reconcile_kpis.py       Part D: pandas KPIs vs reports/powerbi_values.csv, plus the extract check
├── data/
│   ├── growth_extract.csv         75 rows: year × client tier × region
│   └── README.md                  balance vs flow for every column
├── powerbi/
│   ├── BUILD_STEPS.md             click path for both pages in Power BI Desktop, with expected numbers
│   ├── dax_01_define_measures.dax every measure (KPIs, Market Change, titles, alt text, colors) in one DEFINE block
│   └── dax_02_export_values.dax   query that returns reports/powerbi_values.csv (47 rows)
├── dashboard/
│   ├── hw07.pbix                  the report (built from ICE12.pbix)
│   ├── page1.png                  Page 1, slicers and Filters pane visible
│   └── page2.png                  Page 2 after drilling through on UHNW
├── reports/
│   ├── powerbi_values.csv         measure, slice, value (exported from DAX query view)
│   ├── pandas_values.csv          measure, slice, pandas_value
│   ├── kpi_reconciliation.csv     measure, slice, powerbi_value, pandas_value, abs_diff, match
│   └── extract_check.csv          growth_extract 2024 rows summed to tier / region vs the pandas KPIs
└── claude/
    ├── prompts.md                 prompts used for the Claude Desktop steps
    ├── design_critique.md         Part E log
    └── before.png / after.png     one accepted critique change (to add with Part E; not in the folder yet)
```

### Status
| Deliverable | Status |
|---|---|
| `design_plan.md`, `design/` wireframes, `design/prototypes/` | done (section 6 "final DAX / what I changed" to fill after building) |
| `scripts/00_make_extract.py`, `data/growth_extract.csv`, `data/README.md` | done |
| `scripts/01_reconcile_kpis.py`, `reports/pandas_values.csv`, `reports/extract_check.csv` | done |
| `powerbi/` DAX and build steps | done |
| `dashboard/hw07.pbix`, `page1.png`, `page2.png` | done (built 2026-11-30) |
| `reports/powerbi_values.csv`, `reports/kpi_reconciliation.csv` | done: 47 of 47 match |
| `claude/design_critique.md`, `before.png`, `after.png` | **TO DO (Amon)**: screenshots are ready; run prompt C in Claude Desktop |
| `executive_summary.md` | draft; audit table verified against the reconciliation, final voice edit still to do |

## How to run
The clean CSVs stay local, in the same place Assignment 6 reads them: put the 8 `Wildcat Capital Clean` CSVs in `hw06/data/clean/`. From the repo root, with the venv active:
```
python hw07/scripts/00_make_extract.py            # ~2 s; writes data/growth_extract.csv (75 rows)
python hw07/scripts/01_reconcile_kpis.py          # ~3 s; writes pandas_values, extract_check, kpi_reconciliation
python hw07/design/prototypes/make_prototypes.py  # optional: redraws the 4 prototype images
python hw07/design/make_wireframes.py             # optional: redraws the wireframes
```
`00_make_extract.py --data <folder>` reads the CSVs from another folder. `01_reconcile_kpis.py` exits 1 on any mismatch, and also when `reports/powerbi_values.csv` does not exist yet (it still writes `pandas_values.csv` and `extract_check.csv` first).

**Tolerances (same as Assignment 6):** 0.01 for currency, 0.0001 for ratios and bps, exact for client counts and the Alpha Signal text; blank on both sides is a match.

**What is reconciled (47 rows, all 2024 unless stated):**
- Page 1 cards, firm level: Ending AUM, Ending AUM LY, AUM YoY %, Net Flows, Market Change, Organic Growth Rate, Total Fees.
- Flows / market split for each tier (HNW, Retail, UHNW) and each region (Mid-Atlantic, Midwest, Northeast, Southeast, West): Ending AUM, Ending AUM LY, Net Flows, Market Change.
- Page 2 cards for **UHNW**: Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield (bps), AUM-Weighted Alpha, Alpha Signal, Top 10 Client Share.
- 2022 Net Flows and Market Change (quoted in the executive summary).

## Reconciliation result
**47 rows, 47 match, 0 mismatch.** `reports/powerbi_values.csv` was exported from DAX query view with `powerbi/dax_02_export_values.dax` and compared with `reports/pandas_values.csv` by `scripts/01_reconcile_kpis.py` (`reports/kpi_reconciliation.csv`). The largest gap is $0.0000107 on firm-level Market Change 2024 (Power BI 2,007,087,286.59999 vs pandas 2,007,087,286.6000006), which is floating-point noise far inside the 0.01 tolerance. Together with the extract check below, extract = pandas = Power BI for every reconciled slice.

## Extract check (Part D.3)
`01_reconcile_kpis.py` sums the 2024 rows of `data/growth_extract.csv` to each tier and each region and compares them with the pandas KPI rows for the same slices (`reports/extract_check.csv`).

**Result: 32 of 32 match** (3 tiers + 5 regions × Ending AUM, Ending AUM LY, Net Flows, Market Change; largest gap under $0.01, from rounding the extract to cents). The pandas KPI side computes each slice directly from the clean CSVs, not from the extract, so the check is independent. Because the same slices are reconciled to Power BI in `kpi_reconciliation.csv`, a full match there closes the loop extract = pandas = Power BI.

Firm totals from the extract for 2024 also equal the firm KPIs: Ending AUM 12,729,572,078.86, Ending AUM LY 10,644,971,737.00, Net Flows 77,513,055.26, Market Change 2,007,087,286.60.

## Claude Code review findings
Both scripts were written and reviewed in a Claude Code session, including negative tests on scratch copies of the data.

| Script | What was flagged | What I did |
|---|---|---|
| 00_make_extract.py | `ending_aum` must use the last snapshot date **per slice** (LASTNONBLANK), not a global "December" filter, or it will not match Power BI for a slice that lacks December | Kept per-slice last date, and added a printed warning listing any slice whose last snapshot is not December. Negative test: deleting Retail × Midwest's Dec-2024 rows printed the warning and the firm-total assertion stopped the script |
| 00_make_extract.py | Region must come from the advisor on the **fact row** (the model's relationships), not `dim_client[advisor_id]` | Fixed: balances use `fact_portfolio_snapshot[advisor_id]`, flows use `fact_transactions[advisor_id]`. In this data no client changes advisor, so both give the same result today |
| 00_make_extract.py | An `advisor_id` or `client_id` missing from the dimensions would land in Power BI's "(Blank)" row but be silently dropped by a pandas merge | Fixed: the script exits with a message if any fact row has no tier or region. Negative test: setting one transaction's advisor to 999 exited 1 |
| 00_make_extract.py | A slice with a balance but no transactions would get `net_flows = NaN` and therefore a blank `market_change` | Fixed: such a slice gets 0 net flows; a slice with no balance and no flows stays blank |
| 00_make_extract.py | The grid must keep all 75 rows even if a combination has no data | Fixed: built from the full year × tier × region product, with an assertion on 75 rows and no duplicates |
| 00_make_extract.py / DAX | In DAX, `( [Ending AUM] - BLANK() ) - [Net Flows]` is **not blank** for 2020, so the assignment's Market Change would show "Ending AUM − Net Flows" as market change for the first year, while the extract leaves it blank | Changed the measure to return BLANK when `[Ending AUM LY]` is blank. For 2021–2024 it is exactly the assignment's formula, so 2024 is unaffected |
| 01_reconcile_kpis.py | Tier and region slices share the label format `2024 \| <member>`; a tier named like a region would collide | Kept the format (same as Assignment 6) and added an assertion that no (measure, slice) pair is duplicated |
| 01_reconcile_kpis.py | Market Change in pandas must treat a blank Net Flows as 0, as DAX does, but a blank LY as blank | Fixed in `market_change()` |
| 01_reconcile_kpis.py | Negative test: changed one Power BI value by $5, nudged Ending AUM by $0.004, removed one row, saved tab-separated with `[measure]` headers | No change needed: the $5 row and the missing row failed, the $0.004 nudge passed (inside 0.01), the tab/bracket format was read, and the script exited 1 |
| dax_01 (`Title Top 10`, `Alt Top 10`) | The Page 2 table's visual-level **Top N = 10** filter also applies to the table's title and alt text measures, so `[Top 10 Client Share]` there would read 100% (top 10 of the top 10) | Fixed: added `[Segment Top 10 Share]` = `CALCULATE ( [Top 10 Client Share], REMOVEFILTERS ( dim_client[client_id] ) )` and used it in both |

## Filter audit
Checked against the built file on 2026-11-30. Drill-through on UHNW gives Ending AUM $9.65bn, 244 clients, Avg AUM $39.54M, Fee Yield 36.1 bps, AUM-Weighted Alpha 1.41% "In line", Top 10 share 8.1%, all equal to the reconciled values (Filters pane on each page and each visual). The screenshots show the Filters pane open: there are no page- or report-level filters on either page; the year and risk profile are visible slicers on Page 1, and the Page 2 drill-through filter is named in its subtitle.

### Page 1: Growth Drivers
| Level | Filter / interaction | Changes a number silently? |
|---|---|---|
| Report | none | — |
| Page | none | — |
| Slicer | `dim_date[year]` = 2024 (single select, visible) | No: visible on the page, named in the title and `[Filter Note]` |
| Slicer | `dim_client[risk_profile]` = all (visible dropdown) | No: visible, named in `[Filter Note]` |
| Visual (all) | only the fields on each visual, all "(All)"; no Top N, no value filters | No |
| Waterfall | `Bridge[Step]` (disconnected table) all 3 steps | No: the table filters only the `[Bridge Value]` SWITCH, not the model |
| Interaction | Tier bar ↔ Region bar: **Filter** (default was Highlight) | No: a click outlines the selected bar and every title rewrites itself for the selection |
| Interaction | Tier / Region bar → Waterfall: **Filter** | No: the waterfall's title and labels update |
| Interaction | Waterfall → all: left at the default (Filter) | No: `Bridge` has no relationships, so a click on a bridge step filters nothing on the other visuals |

### Page 2: Segment Detail
| Level | Filter / interaction | Changes a number silently? |
|---|---|---|
| Report | none | — |
| Page (drill-through) | `dim_client[client_tier]` = the tier drilled on (e.g. UHNW); optional `dim_advisor[region]` | No: named in the dynamic subtitle `[Subtitle Page 2]` ("UHNW clients · 2024 · all regions"). Power BI Desktop lists it in the Drill through well of the Visualizations pane, not in the Filters pane, so `page2.png` shows it through the subtitle |
| Carried (Keep all filters) | `dim_date[year]` = 2024, `dim_client[risk_profile]` from Page 1, any cross-filter selection active at drill time | **Risk:** a cross-filter from a clicked region bar is carried too. Mitigated: the subtitle shows the region when one is filtered; year shown in subtitle and titles |
| Visual: Top 10 table | `dim_client[client_id]` Top N = 10 by `[Ending AUM]` | Affects only the rows shown. The title/alt-text share uses `[Segment Top 10 Share]`, which removes this filter, so it is not silently 100% |
| Visual: Ending AUM / Clients / Avg AUM / Fee Yield / Alpha (one multi-value card), line chart | none beyond the page filters | No |
| Interaction | defaults (no edits) | No |

## Power BI notes
- Built from `ICE12.pbix`. Its `AUM-Weighted Alpha` (all months, suspect returns kept) is replaced by the HW6 version (last snapshot, suspects excluded), which reconciled in Assignment 6.
- `Market Change` returns BLANK when there is no prior year (see Claude Code findings); otherwise it is `( [Ending AUM] - [Ending AUM LY] ) - [Net Flows]`.
- `dashboard/hw07.pbix` should be about 22 MB (ICE12 is 21.9 MB), under GitHub's 100 MB limit, so it is committed here. If it ever exceeds 100 MB, upload it to Brightspace and say so here.
