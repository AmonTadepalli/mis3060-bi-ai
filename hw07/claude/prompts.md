# Prompts for the Claude Desktop steps

Copy these into Claude Desktop. Paste or attach exactly what each one lists, nothing else.

## A. Prototypes (Part A.5), attach `data/growth_extract.csv` and `data/README.md`
> I'm designing a Power BI Desktop report for Wildcat Capital's managing director. The question is: "Where did 2024 AUM growth come from, markets or new money, and which client segments and regions drove it?" The attached CSV is one row per year × client tier × region; the README labels each column as a balance or a flow. Propose at least three visual options for showing the 2024 split between net flows and market change, firm-wide and by tier and region. Each must be a visual that exists in Power BI Desktop (no custom visuals). For each option, draw a prototype image from the CSV, name the Power BI visual, and say what the reader would conclude in 10 seconds. Remember that `ending_aum` and `ending_aum_ly` are balances and must not be added across years.

Save the images to `design/prototypes/` and note anything Claude gets wrong in `design_plan.md` section 5.

## B. Formatting measure (Part B / Part A.6)
> In my Power BI model, `[Market Change]` and `[Net Flows]` are measures, and client tier is `dim_client[client_tier]`. Write a DAX measure for a dynamic visual title on a stacked bar chart of Net Flows and Market Change by client tier. The title should name the tier with the largest market change and the tier with the most net flows, with their values in $B and $M. It must not show a false insight when there is no prior year (Market Change is blank). Also write a font-color measure for `[AUM-Weighted Alpha]` in a table: ≥ 2% one color, ≤ −2% another, otherwise neutral, colorblind-safe, hex codes.

## C. Design critique (Part E), attach `dashboard/page1.png` and `dashboard/page2.png`
> These are the two pages of a Power BI report. Audience: Wildcat Capital's managing director. Question: "Where did 2024 AUM growth come from (markets or new money), and which client segments and regions drove it?" Page 2 is a drill-through on client tier. Critique both pages against this checklist: one clear message per visual; insight titles; correct chart type for the data; sorting; bars start at zero; one accent color and accessible colors; labels instead of legends where possible; clutter (gridlines, borders, decimals); consistent number formats; alignment and white space; the reader's 10-second conclusion. List every issue you find, then give your top three changes in priority order.

## D. Executive summary (Part F), paste the verified numbers as text (not a screenshot)
> Here are verified 2024 KPI values for Wildcat Capital (reconciled between Power BI and pandas): [paste the 2024 rows of reports/kpi_reconciliation.csv: measure, slice, powerbi_value]. Write a 150–200-word executive summary for the managing director that answers: "Where did 2024 growth come from, markets or new money, and which client segments and regions drove it?" Use only these numbers. Include one sentence on a limitation: Market Change is a residual (AUM change minus net flows) that includes fees, dividends and other cash effects, not just investment performance.
