# HW7 Design Plan: Where Did 2024 Growth Come From?
MIS3060 Business Intelligence with AI | Amon Tadepalli

## 1. Audience and question
- **Audience:** Wildcat Capital's managing director, reading the report before a planning meeting, with no time for detail.
- **Question:** Where did 2024 AUM growth come from (markets or new money), and which client segments and regions drove it?
- **The 10-second conclusion:** AUM grew $2.08B (+19.6%) in 2024, and almost all of it (96%) was market change. Net new money added only $78M (0.7% organic growth). UHNW clients and the Northeast carried the market gain; Retail is the only tier where new money is about half of growth.

## 2. Wireframes
Labeled wireframes (every visual, its fields/measures, and the question it answers) are in `design/`:

| Page | File |
|---|---|
| Page 1: Growth Drivers | ![Page 1 wireframe](design/wireframe_page1.png) |
| Page 2: Segment Detail (drill-through) | ![Page 2 wireframe](design/wireframe_page2.png) |

The images are drawn by `design/make_wireframes.py` so the labels match the measure names in `powerbi/dax_01_define_measures.dax`.

## 3. Visual choices (Week 11 framework)
| ID | Visual | Data types | # measures | Analysis type | Why this form |
|---|---|---|---|---|---|
| P1 T1 | Insight title (text bound to `[Title Page 1]`) | text measure | 1 | headline | The answer in one sentence; recomputes when the slicers change |
| P1 K1–K4 | Cards: Ending AUM (+ AUM YoY % reference label), Net Flows, Market Change, Organic Growth Rate | 1 number each | 1 (K1: 2) | single value / comparison | A single headline number is not a chart; YoY gives the context for Ending AUM |
| P1 V1 | Waterfall: Dec 2023 AUM → net flows → market change → Dec 2024 AUM | 1 categorical (3 steps, disconnected `Bridge` table) + 1 currency | 1 (`Bridge Value`) | part-to-whole of a change (composition of change) | It is the only form that shows the start, each driver, and the end on one axis, so the reader sees that $78M is a sliver next to $2.01B |
| P1 V2 | Stacked bar by `dim_client[client_tier]` | 1 categorical (3) + 2 currency | 2 | comparison across categories + composition | Bars from zero compare tiers; the two segments show the split; horizontal so labels read; sorted by total change |
| P1 V3 | Stacked bar by `dim_advisor[region]` | 1 categorical (5) + 2 currency | 2 | same as V2 | Same encoding as V2 so the reader learns it once |
| P1 S1, S2 | Slicers: `dim_date[year]` (single, 2024), `dim_client[risk_profile]` (dropdown) | categorical | — | filter | Year is the question's frame; risk profile tests whether the story holds for each kind of client without duplicating the tier/region split |
| P2 K1–K5 | Cards: Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield (bps), AUM-Weighted Alpha (+ Alpha Signal reference label) | 1 number each | 1 (K5: 2) | single value | Profile of the segment at a glance |
| P2 V1 | Line chart: Ending AUM and Ending AUM LY by month | time (12 months) + 2 currency | 2 | trend over time + comparison | Time on x is a line; LY as a gray dashed line gives the comparison without a second axis |
| P2 V2 | Table: top 10 clients by Ending AUM, data bars + alpha font color | client attributes + 3 measures | 3 | ranking / lookup | Exact names and values are needed; data bars keep the ranking visual |

**Principles applied on both pages:** bars start at zero; every bar visual sorted by value; one accent color (`#1F5A99` blue) for net flows / the current year, everything else gray (`#B0B0B0`) or dark ink; blue vs gray passes colorblind separation (ΔE 29 protan, checked with a palette validator); the gray fails 3:1 contrast against white, so every gray bar carries a data label; no red/green pair; no dual axis; no 3-D, no pie.

## 4. Interaction plan
- **Slicers:** `dim_date[year]` (single select, saved with **2024**), `dim_client[risk_profile]` (multi-select dropdown, saved with all). Both filter every visual on Page 1 (default), and both carry to Page 2 through the drill-through.
- **Edited interactions (Page 1):**
  - V2 (tier) → V3 (region): **Filter** instead of the default Highlight, and V3 → V2 likewise. Highlighting a stacked bar shades both segments and is hard to read; filtering redraws the other split for the selected tier or region.
  - V2 and V3 → V1 waterfall: **Filter** (the waterfall then shows that tier's or region's bridge).
  - V2 and V3 → cards K1–K4 and T1: Filter (default, kept).
  - V1 (waterfall) → everything: **None**. Its categories are a disconnected table, so a click on it would otherwise filter nothing meaningful.
- **Drill-through:** Page 2 has `dim_client[client_tier]` in the drill-through well, **Keep all filters = On**, and `dim_advisor[region]` as an optional second drill field. Right-click a tier bar in V2 (or a tier inside a V3 bar) → Drill through → Segment Detail. The back button (top-left) returns.
- **Tooltip:** V2 and V3 add `[Net Flows Share of Growth]` to the tooltip, so hovering a bar shows that Retail's growth is 52% new money vs under 1% for UHNW.

## 5. Prototype with Claude (before Power BI)
### Extract
- `scripts/00_make_extract.py` builds `data/growth_extract.csv` (75 rows: 5 years × 3 tiers × 5 regions) with pandas from the same clean CSVs as Assignment 6. Columns and their balance/flow labels are in `data/README.md`. What Claude Code flagged in the script is in `README.md`.
- 2024 firm totals from the extract: Ending AUM $12,729,572,078.86, Ending AUM LY $10,644,971,737.00, Net Flows $77,513,055.26, Market Change $2,007,087,286.60.

### Options Claude produced
Claude was given `data/growth_extract.csv` and `data/README.md` and asked for at least three Power BI–available options for the flows-vs-market split. It drew four (`design/prototypes/`, script `make_prototypes.py`):

| Option | Image | Week 11 reading |
|---|---|---|
| A. Waterfall (firm bridge) | ![A](design/prototypes/option_a_waterfall.png) | Composition of a **change** between two balances. Shows start, drivers and end on one zero-based axis. Best for the headline question; it cannot show tiers or regions without small multiples. |
| B. Stacked bar by tier and by region ($) | ![B](design/prototypes/option_b_stacked_bar.png) | Comparison across categories + composition. Magnitudes are comparable (UHNW $1.58B vs Retail $0.09B), but the blue segment is a sliver everywhere except Retail. |
| C. 100% stacked bar (share of growth) | ![C](design/prototypes/option_c_100pct_stacked.png) | Composition only. Makes Retail's 52% new-money share pop, but hides that Retail's whole change is $86M against UHNW's $1.58B; would mislead an MD about where the dollars are. |
| D. Clustered column by year | ![D](design/prototypes/option_d_clustered_by_year.png) | Trend of two flows. Good context (2022 market change was −$0.78B while new money was steady), but it is about years, not 2024's drivers, and Page 1 is filtered to one year. |

### Decision
- **Build A (waterfall) for the firm-level split** and **B (stacked bar) for the tier and region splits.** A answers "markets or new money?" with the start and end balances visible; B keeps dollar magnitudes comparable across segments, which C throws away. C's insight (Retail is the new-money tier) is kept as the tooltip measure `[Net Flows Share of Growth]` and in V2's dynamic title. D is left out of the dashboard because the question is about 2024; it is used in the executive summary as context.
- **Power BI limitation for A:** the built-in waterfall colors by Increase / Decrease / Total, not per step, so net flows and market change share one color. I set Increase = gray and Total = dark and rely on the data labels and the title to name the drivers. The accent color is used on V2/V3, where it is per series.

### What Claude got wrong
- **Labels with `$` broke in the first render.** Claude's first draft formatted labels like `$8.1M new · $1.57B market`, and matplotlib treated text between two `$` signs as math, so labels rendered as italic run-together text (“8.1*Mnew*·1.57B”) and the waterfall title lost its spaces. Kept as evidence in `design/prototypes/first_render/`. Fixed by escaping `$`.
- **Negative currency was formatted as `$-0.78B`** in option D. Fixed to `-$0.78B`.
- **Option D's legend sat on top of the 2021 bar label**, and option C's legend lost its gray swatch against the gray bar. Both legends moved below the plot.
- **Balances across years:** Claude did *not* add `ending_aum` across years in these prototypes; every chart filters to 2024 or plots only flows (`net_flows`, `market_change`) by year. Checked by recomputing each label from the CSV. `data/README.md` warns that summing `ending_aum` over all 75 rows gives $50.8B, four times the real balance.

> If your instructor expects the prototypes to come from a Claude **Desktop** session, upload `data/growth_extract.csv` and `data/README.md` there with the prompt in `claude/prompts.md`, save its images over these, and update this section. Do not keep these labeled as Desktop output if they were not.

## 6. Claude-assisted formatting measures (added after building Page 1)
Two kinds of formatting measures are used: **dynamic insight titles** (Title → fx → Field value) on Page 1, and a **font color measure** (Conditional formatting → Font color → Field value) on Page 2's top 10 table.

### Claude's draft
Claude (this session) drafted both measures; they are in `powerbi/dax_01_define_measures.dax` as `Title Tier` (plus `Title Page 1`, `Title Bridge`, `Title Region`) and `Alpha Font Color`.
```DAX
Title Tier =
VAR tbl = ADDCOLUMNS ( ALLSELECTED ( dim_client[client_tier] ), "@mc", [Market Change], "@nf", [Net Flows] )
VAR topMC = TOPN ( 1, tbl, [@mc], DESC )
VAR topNF = TOPN ( 1, tbl, [@nf], DESC )
RETURN
    IF (
        ISBLANK ( [Market Change] ),
        "Growth by client tier",
        MAXX ( topMC, dim_client[client_tier] ) & " drove the market gain ("
            & FORMAT ( MAXX ( topMC, [@mc] ) / 1e9, "$#,0.00" ) & "B); "
            & MAXX ( topNF, dim_client[client_tier] ) & " brought the most new money ("
            & FORMAT ( MAXX ( topNF, [@nf] ) / 1e6, "$#,0.0" ) & "M)"
    )

Alpha Font Color =
VAR a = [AUM-Weighted Alpha]
RETURN SWITCH ( TRUE (), ISBLANK ( a ), BLANK (), a >= 0.02, "#1F5A99", a <= -0.02, "#C2571A", "#595959" )
```
Expected 2024 title (from the pandas values): **"UHNW drove the market gain ($1.57B); Retail brought the most new money ($44.2M)"**.

Design choices already in the draft: a fallback title when there is no prior year (2020), so it never prints "$0.00B" as an insight; blue/orange/gray instead of green/red for color-vision safety; a `BLANK ()` branch so a client with no usable alpha gets no color.

### Final DAX and what I changed
The measures were applied exactly as drafted (`powerbi/dax_01_define_measures.dax`), and every 2024 title was checked against its visual in Power BI:
- Page 1 headline: "AUM grew $2.08B in 2024 (+19.6%): markets +$2.01B, net new money +$0.08B"
- Waterfall: "Net new money explains only 4% of the $2.08B change" (bars 10.64 → +0.08 → +2.01 → 12.73)
- Tier bars: "UHNW drove the market gain ($1.57B); Retail brought the most new money ($44.2M)", matching the bars (UHNW $1,572.5M market change, Retail $44.2M net flows)
- Region bars: "Northeast led on both: $0.70B market gain and $32.2M new money"
- Page 2 (UHNW): "Top 10 UHNW clients hold 8.1% of the segment's AUM"; the alpha colors are blue for 2.66%, 2.90%, 3.49% and 2.22%, gray for the rest (including −0.71%, which is inside ±2%)

**What testing other years showed.** I computed what each title would say for 2023, 2022 and 2021 from `data/growth_extract.csv`. 2023 and 2021 read correctly (2023 also exercises the second branch of `Title Region`: "Northeast drove the market gain; Mid-Atlantic brought the most new money"). **2022 does not**, because AUM fell and market change was negative:
- `Title Tier` would say "Retail drove the market gain ($-0.07B)", but every tier lost value to markets (Retail lost the least).
- `Title Region` would say "Midwest drove the market gain", which is technically true (+$0.02B) but hides that the firm lost $0.78B.
- `Title Bridge` would say "Net new money explains only -11% of the $-0.70B change", a meaningless share of a negative change.

So I rewrote those three measures to handle a negative year. For 2021–2024 they return exactly the same text as before.

```DAX
Title Bridge =
VAR chg = [AUM Change]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( chg ), "Growth bridge needs a prior year",
        chg >= 0,
            "Net new money explains only " & FORMAT ( [Net Flows Share of Growth], "0%" ) & " of the "
                & FORMAT ( chg / 1e9, "$#,0.00" ) & "B change",
        "AUM fell " & FORMAT ( -chg / 1e9, "$#,0.00" ) & "B: markets "
            & FORMAT ( [Market Change] / 1e9, "+$#,0.00;-$#,0.00" ) & "B, net new money "
            & FORMAT ( [Net Flows] / 1e6, "+$#,0.0;-$#,0.0" ) & "M"
    )

Title Tier =
VAR tbl = ADDCOLUMNS ( ALLSELECTED ( dim_client[client_tier] ), "@mc", [Market Change], "@nf", [Net Flows] )
VAR topMC = TOPN ( 1, tbl, [@mc], DESC )
VAR lowMC = TOPN ( 1, tbl, [@mc], ASC )
VAR topNF = TOPN ( 1, tbl, [@nf], DESC )
VAR newMoney = MAXX ( topNF, dim_client[client_tier] ) & " brought the most new money ("
    & FORMAT ( MAXX ( topNF, [@nf] ) / 1e6, "$#,0.0" ) & "M)"
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( [Market Change] ), "Growth by client tier",
        MAXX ( topMC, [@mc] ) > 0,
            MAXX ( topMC, dim_client[client_tier] ) & " drove the market gain ("
                & FORMAT ( MAXX ( topMC, [@mc] ) / 1e9, "$#,0.00" ) & "B); " & newMoney,
        "Every tier lost value to markets; " & MAXX ( lowMC, dim_client[client_tier] ) & " lost most ("
            & FORMAT ( -MAXX ( lowMC, [@mc] ) / 1e9, "$#,0.00" ) & "B); " & newMoney
    )

Title Region =
VAR tbl = ADDCOLUMNS ( ALLSELECTED ( dim_advisor[region] ), "@mc", [Market Change], "@nf", [Net Flows] )
VAR topMC = TOPN ( 1, tbl, [@mc], DESC )
VAR lowMC = TOPN ( 1, tbl, [@mc], ASC )
VAR topNF = TOPN ( 1, tbl, [@nf], DESC )
VAR rMC = MAXX ( topMC, dim_advisor[region] )
VAR rNF = MAXX ( topNF, dim_advisor[region] )
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( [Market Change] ), "Growth by advisor region",
        [Market Change] < 0,
            "Markets cost " & FORMAT ( -[Market Change] / 1e9, "$#,0.00" ) & "B; "
                & MAXX ( lowMC, dim_advisor[region] ) & " lost most ("
                & FORMAT ( -MAXX ( lowMC, [@mc] ) / 1e9, "$#,0.00" ) & "B); "
                & rNF & " brought the most new money",
        rMC = rNF,
            rMC & " led on both: " & FORMAT ( MAXX ( topMC, [@mc] ) / 1e9, "$#,0.00" )
                & "B market gain and " & FORMAT ( MAXX ( topNF, [@nf] ) / 1e6, "$#,0.0" ) & "M new money",
        rMC & " drove the market gain; " & rNF & " brought the most new money"
    )
```
Expected 2022 titles after the change: "AUM fell $0.70B: markets -$0.78B, net new money +$75.6M"; "Every tier lost value to markets; UHNW lost most ($0.55B); Retail brought the most new money ($49.3M)"; "Markets cost $0.78B; Northeast lost most ($0.37B); Southeast brought the most new money". 2020 shows the fallback titles ("Growth bridge needs a prior year", "Growth by client tier", "Growth by advisor region").

| Change | Why |
|---|---|
| `Title Bridge`, `Title Tier`, `Title Region` get a negative-year branch (above) | In 2022 the drafts called a loss a "market gain" and printed a −11% share of a negative change. 2021–2024 text is unchanged |
| Data bars on the Top 10 table use a light tint of the theme blue instead of #1F5A99 | Black values on dark blue bars were unreadable |
| Page 1 cards use a custom format code (`$#,0.00`, `$#,0.0` for Net Flows) | The new Card visual applies display units on its own; the code fixes the decimals ($12.73bn, $77.5M) |
| Page 2's five KPIs are one multi-value Card, with `[Alpha Signal]` as the reference label on the alpha value | Keeps them aligned in one row; `[Alt Page 2 Cards]` already describes all five |
| Waterfall → other visuals left at the default interaction instead of None | `Bridge` is disconnected, so a click on it filters nothing either way |
| Top 10 table: totals off, larger font (values 14, headers 13) | A total row of the top 10 would look like the segment total; the default 10.5 pt was too small at report size |
| `Title Top 10` reads "Top 10 UHNW clients…" even with no tier filter | Not changed: the firm's 10 largest clients are all UHNW, so `SELECTEDVALUE` returns UHNW. The page is only reached by drill-through, where one tier is always selected |

Verified in Power BI on 2026-11-30: the three measures were updated through DAX query view (Update model), and an `EVALUATE` over `dim_date[year]` returned the expected titles for 2020 (fallbacks), 2021, 2022 (the negative-year branch above) and 2023, with 2024 unchanged.
