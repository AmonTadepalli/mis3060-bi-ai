# AI Use Log: HW8
MIS3060 | Amon Tadepalli

How I worked: **describe → run → check → understand → save**, with the five-part prompt recipe (who I am · goal · data · business rules · how to work with me). The build ran in Claude Code against my repo; every number was checked by `pytest` against my Assignment 6/7 reconciliations, and every page was checked by looking at a screenshot. The errors below are the ones those checks caught.

---

## Prompt 1: Data layer and metrics module (Claude Code)
**Prompt (five parts):**
> *Who I am:* MIS3060 student; Assignment 7 is a two-page Power BI growth report, reconciled 47/47 to pandas (`hw07/reports/kpi_reconciliation.csv`).
> *Goal:* split my ICE 13 `wildcat_data.py` into `wildcat/data.py` (load + `build_monthly()` + `client_snapshots()`) and `wildcat/metrics.py` (KPI functions, no Streamlit).
> *Data:* the six Wildcat Clean CSVs in `hw08/data/wildcat/`; the column names are in `hw07/scripts/01_reconcile_kpis.py`.
> *Business rules:* AUM is a balance (last month, never summed across months); flows and fees summed; rates from sums; net flows = Deposits − Withdrawals only; suspect returns out of alpha; 2020 has no prior year (NaN). Monthly grain = month × tier × advisor = 4,500 rows.
> *How to work with me:* reuse the HW7 measure logic exactly; show me 2024 firm and UHNW values before writing tests.

**What I used:** the two-file split, the full month × tier × advisor grid (so empty cells are 0, not missing), `alpha_num`/`alpha_den` with suspects zeroed, `last_month_rows()` as the LASTNONBLANK equivalent, `growth_split()`.
**What I changed:** asked for the data path to be built from `Path(__file__).resolve().parent.parent` (data.py sits one folder below `hw08/`), and for `effective_fee_rate_bps` to use `aum_basis` (the ICE 9 / Assignment 6 definition, 45.53 bps) and a separate `fee_yield_bps` on monthly AUM (43.15 bps), because the two differ by the 1,684 unbilled client-months.
**Check:** the first run printed 2024 Ending AUM $12,729,572,078.86, Net Flows $77,513,055.26, Market Change $2,007,087,286.60, UHNW clients 244, all equal to the HW7 reconciliation.

## Prompt 2: Tests against the verified values (Claude Code)
**Prompt:**
> Write `tests/test_metrics.py` that calls only `wildcat.metrics`. Assert the 2024 firm KPIs (ICE 13 Checkpoint 2b), the 2024 growth split, one tier and every region (values from `hw07/reports/kpi_reconciliation.csv`), a trap test that Ending AUM is not the sum of monthly AUM, a trap that suspect returns are excluded from alpha, the 2020 no-prior-year case, the empty selection, `money()` for negatives and NaN, and the alpha thresholds. Tolerances: 0.01 for currency, 0.0001 for ratios and bps (same as Assignment 6).

**What I used:** all 25 tests. **What I changed:** added the 2022 test so a negative Market Change has to print as `-$777.7M`, not `$-777.7M`.
**Check:** `pytest -q` → 25 passed (output in README).

## Prompt 3: The four pages from my Power BI screenshots (Claude Code, screenshot-to-page)
**Prompt:**
> Here are my Assignment 7 page screenshots (`design/powerbi_page1_growth_drivers.png`, `..._page2_segment_detail.png`) and `hw07/design_plan.md`. Rebuild Page 1 as the Growth Overview in Streamlit (insight title, 4 cards, flows-vs-market bridge, split by tier **and** region, AUM trend), then an Advisor Explorer (scorecard with gap vs firm + flag, `selectbox` drill: KPIs, trend, top 10 clients), a Client Explorer (risk profile / AUM range / exclude suspect filters, list + CSV download, one-client return vs benchmark) and an About page. Shared sidebar filters with `key=`, a caption with the active filters on every page, `st.warning` + `st.stop()` for empty selections, `width="stretch"`, `st.column_config` (no Styler), one accent colour `#1F5A99`, bars sorted from zero.

**What I used:** the page structure, the manual bar bridge (keeps net flows blue and market change gray, which `go.Waterfall` cannot), the scorecard and drill-down.
**What I changed (after looking at the screenshots):**
- Plotly's SI tick format printed the axis as **$14G** instead of $14B. Replaced with `money_axis()`, which labels ticks with the same `money()` format as the cards.
- The net-flows value inside the thin blue bar slice rendered sideways and unreadable; moved it into the axis label ("Northeast / $32.2M new money").
- The advisor flag used ±5 bps and flagged **nobody** in 2024 (gaps run −3.4 to +8.2 bps). Checked the distribution, set it to ±2 bps (6 above, 2 below).
- Negative net flows showed as **$-0.3M** in the scorecard (printf format); the column now shows plain $M numbers with the sign first.

## Prompt 4: Audited summary for the managing director (Claude Code)
**Prompt:**
> Using only these verified 2024 numbers (Ending AUM $12.73B, LY $10.64B, YoY +19.6%, Market Change $2.01B, Net Flows $77.5M, Organic Growth 0.73%, UHNW market change $1.57B, Northeast $703.1M, Retail net flows $44.2M and organic growth 9.87%, fees $48.7M, effective fee rate 45.53 bps, AUM-weighted alpha 1.448% "In line"), write a 120–150 word summary for the managing director. No number that is not in this list.

**What I used:** the draft, 129 words (inside the 120–150 limit). Derived figures were recomputed before use: 96% = 2.007 ÷ 2.085 of the change, 57% = 44.2 ÷ 77.5 of net flows.
**What I changed:** Reworded the closing takeaway to name Retail as a concrete priority for expanding new-money inflows.
**Audit:** every number maps to a metric function and a test or reconciliation row (table on the About page).

## Prompt 5: Claude Code review of the whole `hw08/` folder
**Prompt:**
> Review `hw08/` for correctness of balances vs flows, caching, empty states, stale widget state, and deployment readiness on Streamlit Community Cloud. List findings with severity; I will decide fix / won't fix.

Findings and decisions are in `README.md` → "Claude Code review".

---

## Errors Claude made that my checks caught
| # | Error | Caught by | Fix |
|---|---|---|---|
| 1 | **The audited summary rendered as LaTeX math.** `st.markdown` treats a pair of `$` signs as math, so "$12.73B under management, up $2.08B" became italic run-together text with the dollar amounts missing. | Looking at the About page screenshot (`screenshots/4_about.png`, first take) | Escape `$` before `st.markdown` (`SUMMARY.replace("$", "\\$")`) |
| 2 | The tick-label clean-up wrote the regex back-reference `\1` as a control character (`\x01`), so axis labels came out as "$500\x01". | Printing `money_axis()` tick labels before re-running the app | Replaced the replacement string with `lambda m: m.group(1)` |
| 3 | Axis labels in SI units ($14G for $14B). | Screenshot of the Growth Overview | `money_axis()` |
| 4 | ±5 bps flag threshold flagged 0 of 25 advisors. | Checking the gap distribution in pandas | ±2 bps |
| 5 | Smoke test failed with `ModuleNotFoundError: wildcat` under `AppTest`. `streamlit run` adds the script's folder to `sys.path`; the test harness does not. | Running the app smoke test | Run the smoke test with `PYTHONPATH=.`; the app itself was fine |
