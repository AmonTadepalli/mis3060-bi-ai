# Part E: Design critique with Claude
MIS3060 Business Intelligence with AI | Amon Tadepalli

**Tool:** Claude (Claude Code, the same session that built the report), given the two finished page screenshots and prompt C from `claude/prompts.md`.

**Inputs given to Claude:** `dashboard/page1.png`, `dashboard/page2.png`; audience = Wildcat Capital's managing director; question = "Where did 2024 AUM growth come from (markets or new money), and which client segments and regions drove it?"; the Week 11 checklist (prompt C).

**Claude's top three changes:**
1. Make the data labels on the gray Market Change bars readable. They are white text on light gray (#B0B0B0), which fails contrast, and they carry the main number on both bar charts.
2. Explain the alpha colors in the Page 2 table. Blue and orange values have no key, so the reader cannot tell that blue means alpha of +2% or more and orange −2% or less.
3. Remove the waterfall legend. It labels the starting balance "Increase" (the built-in waterfall colors the first bar as an increase), which suggests the prior-year AUM is growth.

## Suggestions and decisions
| # | Claude's suggestion | Page / visual | Decision | Reason |
|---|---|---|---|---|
| 1 | Data labels on the Market Change bars are white on light gray; switch them to dark text (#252423) | Page 1 / tier and region bars | accept | The labels are the values the title quotes; they must be readable. Shown in the before/after below |
| 2 | Add a key for the alpha font colors (blue ≥ +2%, orange ≤ −2%, gray in between) | Page 2 / Top 10 table | accept | Color without a key is decoration; I added the rule to the table title area |
| 3 | Turn off the waterfall legend, since it calls the starting balance an "Increase" | Page 1 / waterfall | accept | The category labels already name each step; the legend added a wrong reading |
| 4 | Use a 100% stacked bar for tiers so the small Net Flows segments are visible | Page 1 / tier bars | reject | Considered in `design_plan.md`: it hides that Retail's whole change is $86M vs UHNW's $1.57B. The tooltip shows the net-flows share instead |
| 5 | Put the tier and region charts on the same x-axis scale | Page 1 / tier and region bars | reject | Each chart answers its own comparison; a shared $1.6B scale would flatten every region bar. Data labels carry the values |
| 6 | The "Year 2024 · all risk profiles" card repeats the slicers; remove it | Page 1 / filter note | reject | It keeps the active filters readable in screenshots and for screen readers, where the slicer state is easy to miss |
| 7 | The Top 10 table fills only the top half of its box; shrink it or use the space | Page 2 / table | reject | The table box is kept the same size as the line chart so the two visuals align; ten rows will never fill it, and stretching the rows would only add height, not information |
| 8 | Drop the `client_id` column to reduce clutter | Page 2 / table | reject | Client IDs make every row traceable to the data, which matters for the reconciliation |

## One claim Claude made that was wrong
Claude's build guide (`powerbi/BUILD_STEPS.md`, step 8.3) said to take `page2.png` "with the Filters pane open showing the drill-through filter (client_tier = UHNW)". That is wrong for Power BI Desktop: drill-through fields are listed in the **Drill through** well of the Visualizations pane, not in the Filters pane. `dashboard/page2.png` shows the Filters pane open with "Filters on this page: Add data fields here", even though the page is filtered to UHNW. The filter is still visible to the reader through the dynamic subtitle "UHNW clients · 2024 · all regions", and the README filter audit was corrected to say so.

## Before / after (one accepted change)
**Change:** suggestion 1. The data labels on the Market Change bars changed from white to dark gray (#252423) on the tier and region charts, so values like "$1,572.5M" are readable on the light gray bars.

| Before | After |
|---|---|
| ![before](before.png) | ![after](after.png) |
