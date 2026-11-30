# Part E: Design critique with Claude
MIS3060 Business Intelligence with AI | Amon Tadepalli

> **TO DO (Amon):** this log needs real screenshots of the built pages, so it cannot be filled in before the report exists. Give Claude Desktop `dashboard/page1.png`, `dashboard/page2.png`, the audience and the question with prompt C in `claude/prompts.md`. Then fill the table with **at least five** of its suggestions, your decision and reason, and one claim Claude made that was wrong. Save the before/after screenshots of one accepted change as `claude/before.png` and `claude/after.png`. Delete this note when done.

**Inputs given to Claude:** `dashboard/page1.png`, `dashboard/page2.png`; audience = Wildcat Capital's managing director; question = "Where did 2024 AUM growth come from (markets or new money), and which client segments and regions drove it?"; the Week 11 checklist (prompt C).

**Claude's top three changes (verbatim):**
1. *(paste)*
2. *(paste)*
3. *(paste)*

## Suggestions and decisions
| # | Claude's suggestion | Page / visual | Decision | Reason |
|---|---|---|---|---|
| 1 | | | accept / adapt / reject | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

### Things worth checking in Claude's critique
These are the places a critique of this design is most likely to go wrong; use them to judge Claude's claims, do not paste them as Claude's words.
- It may call the gray Market Change bars "low contrast" and suggest a second bright color. That would break the one-accent rule; the data labels already carry the values.
- It may suggest a 100% stacked bar for tiers. That was considered and rejected in `design_plan.md` (it hides that Retail's whole change is $86M vs UHNW's $1.58B).
- It may misread the waterfall's first bar as an increase in 2024 (it is the starting balance) or say the bars "don't add up" because of rounding in the labels.
- It may say the waterfall colors net flows and market change differently. Power BI's built-in waterfall cannot; check the screenshot.
- It may claim the trend chart on Page 2 shows five years. With Keep all filters on, it shows the selected year's months against last year.

## One claim Claude made that was wrong
*(Quote the claim, then show from the screenshot, the model or `reports/kpi_reconciliation.csv` why it is wrong.)*

## Before / after (one accepted change)
**Change:** *(describe)*

| Before | After |
|---|---|
| ![before](before.png) | ![after](after.png) |
