# HW7 Power BI build steps (about 90 minutes)

Everything here happens in Power BI Desktop (Apporto). The DAX is already written in this folder, so nothing needs typing by hand except the Bridge table. Expected numbers come from `reports/pandas_values.csv`; if Power BI shows something different, stop and check before going on.

## 1. Open and save
1. Open `ICE12.pbix`. **File → Save as** `hw07/dashboard/hw07.pbix`.
2. If the CSV paths break (Apporto drive letter), **Transform data → Data source settings → Change source** for each table to your local `Wildcat Capital Clean` folder.

## 2. Bridge table (for the waterfall)
**Modeling → New table**, paste:
```DAX
Bridge =
DATATABLE (
    "Step", STRING, "Order", INTEGER,
    { { "Start: prior-year AUM", 1 }, { "Net flows", 2 }, { "Market change", 3 } }
)
```
Select `Bridge[Step]` → **Column tools → Sort by column → Order**. Do not relate it to anything (it is disconnected on purpose).

## 3. Add all measures at once
1. **DAX query view** → new tab → paste the whole of `dax_01_define_measures.dax` → **Run**.
   The result row should read: Ending AUM **12,729,572,078.86**, Ending AUM LY **10,644,971,737**, Net Flows **77,513,055.26**, Market Change **2,007,087,286.60**, and the title "AUM grew $2.08B in 2024 (+19.6%): markets +$2.01B, net new money +$0.08B".
2. Click **Update model: Add new measures** above `DEFINE`. "Overwrite" for Total Fees, Net Flows, Ending AUM and AUM-Weighted Alpha is expected (ICE12's AUM-Weighted Alpha averaged every month and kept suspect returns; the HW6 version reconciled).
3. Delete the old ICE12 measures you do not use if you want a clean list (optional; none of them is on these pages).

## 4. Format the measures (Measure tools)
| Measures | Format |
|---|---|
| Ending AUM, Ending AUM LY, Net Flows, Market Change, AUM Change, Bridge Value, Avg AUM per Client, Total Fees | Currency, 0 decimals; on cards set display units to Billions (Ending AUM) / Millions (Net Flows) |
| AUM YoY %, Organic Growth Rate, AUM-Weighted Alpha, Top 10 Client Share, Net Flows Share of Growth | Percentage, 1 decimal (Organic Growth 2 decimals) |
| Ending Clients | Whole number, thousands separator |
| Fee Yield (bps) | Decimal, 1 decimal |

## 5. Theme
**View → Themes → Customize current theme**: first data color `#1F5A99`, second `#B0B0B0`, text `#252423`. Font Segoe UI.

## 6. Page 1: Growth Drivers
Rename the page **Growth Drivers**. Canvas 16:9. Follow `design/wireframe_page1.png`.

| ID | Build | Format |
|---|---|---|
| T1 | **Card (new)** or Text box → value `[Title Page 1]` | No category label, 18 pt, left aligned. Alt text: "Page headline: " + fx `[Title Page 1]` |
| S1 | Slicer `dim_date[year]`, Tile or Dropdown, **Single select = On** | Select **2024** before saving. Alt text (static): "Year slicer, 2024 selected" |
| S2 | Slicer `dim_client[risk_profile]`, Dropdown, Select all | Alt text (static): "Risk profile slicer, all profiles selected" |
| K1 | Card (new): `[Ending AUM]`; **Reference label** → `[AUM YoY %]`, title "vs last year" | Display units Billions, 2 decimals. Alt text fx → `[Alt Card Ending AUM]` |
| K2 | Card: `[Net Flows]` (Millions, 1 decimal) | Alt text fx → `[Alt Card Net Flows]` |
| K3 | Card: `[Market Change]` (Billions, 2 decimals) | Alt text fx → `[Alt Card Market Change]` |
| K4 | Card: `[Organic Growth Rate]` | Alt text fx → `[Alt Card Organic Growth]` |
| V1 | **Waterfall**: Category `Bridge[Step]`, Y `[Bridge Value]` | Sort by Order ascending. Columns: Increase `#B0B0B0`, Decrease `#C2571A`, Total `#2B2B2B`. Data labels on (Billions, 2 dec). Y axis starts at 0. Title → fx → `[Title Bridge]`. Alt text fx → `[Alt Bridge]` |
| V2 | **Stacked bar**: Y `dim_client[client_tier]`, X `[Net Flows]` then `[Market Change]`; Tooltips add `[Net Flows Share of Growth]` | Sort by Market Change descending. Net Flows `#1F5A99`, Market Change `#B0B0B0`. Data labels on (Millions, 1 dec). Legend top. Title fx → `[Title Tier]`. Alt text fx → `[Alt Tier]` |
| V3 | **Stacked bar**: Y `dim_advisor[region]`, same X, tooltip, colors | Title fx → `[Title Region]`. Alt text fx → `[Alt Region]` |
| C1 | Text box with the caveat (or a Card bound to `[Market Change Caveat]`), plus a small card bound to `[Filter Note]` | 10 pt gray. Alt text (static): the caveat text |

Alt text lives at **Format visual → General → Alt text**; click **fx → Format style: Field value → What field should we base this on: the Alt measure**.

### Edited interactions
Select V2 → **Format → Edit interactions**: on V3 and V1 click the **Filter** icon (not Highlight). Select V3 → on V2 and V1 click **Filter**. Select V1 → click **None** on every other visual. Turn Edit interactions off.

### Checks (2024)
- Waterfall: 10.64B → +0.08B → +2.01B → total 12.73B.
- Tier bars: UHNW 8.1M / 1,572.5M; HNW 25.2M / 393.1M; Retail 44.2M / 41.5M.
- Region bars: Northeast 32.2M / 703.1M; Mid-Atlantic 22.2M / 598.8M; Southeast 16.8M / 479.3M; West 4.6M / 167.3M; Midwest 1.8M / 58.7M.

## 7. Page 2: Segment Detail (drill-through)
New page **Segment Detail**. Follow `design/wireframe_page2.png`.
1. With no visual selected, in **Visualizations → Build → Drill through**: drag `dim_client[client_tier]` in; **Keep all filters = On**. Optionally also drag `dim_advisor[region]`. Power BI adds a back button top-left; keep it (Alt text: "Back to Growth Drivers").
2. Title text box "Segment detail" and a Card bound to `[Subtitle Page 2]` underneath (Alt text fx → `[Subtitle Page 2]`).
3. Cards: `[Ending AUM]`, `[Ending Clients]`, `[Avg AUM per Client]`, `[Fee Yield (bps)]`, `[AUM-Weighted Alpha]` with Reference label `[Alpha Signal]`. Alt text fx on each → `[Alt Page 2 Cards]` (one measure describes all five).
4. **Line chart**: X `dim_date[month_name]` (sort by `dim_date[month]`: select month_name → Column tools → Sort by column → month), Y `[Ending AUM]` and `[Ending AUM LY]`. Colors: Ending AUM `#1F5A99`, LY `#B0B0B0` dashed. Y axis from 0. Title fx → `[Title Trend]`. Alt text fx → `[Alt Trend]`.
5. **Table**: `dim_client[client_id]`, `first_name`, `last_name`, `risk_profile`, `[Ending AUM]`, `[AUM YoY %]`, `[AUM-Weighted Alpha]`.
   - Filters on this visual → `client_id` → **Top N**, Show items Top **10**, By value `[Ending AUM]` → Apply.
   - Sort by Ending AUM descending.
   - Cell elements → Ending AUM → **Data bars** On (bar color `#1F5A99`).
   - Cell elements → AUM-Weighted Alpha → **Font color** → fx → Format style **Field value** → `[Alpha Font Color]`.
   - Title fx → `[Title Top 10]`. Alt text fx → `[Alt Top 10]`.
   - Totals → **Off** (a total row of the top 10 would look like the segment total).
   - Check: the title must read **8.1%** for UHNW 2024. If it reads 100%, the title is using `[Top 10 Client Share]` instead of `[Segment Top 10 Share]`.

### Check (drill on UHNW, 2024)
Ending AUM 9,647,598,426.64 · Ending Clients 244 · Avg AUM per Client 39,539,337.81 · Fee Yield 36.14 bps · AUM-Weighted Alpha 1.41% "In line" · Top 10 share 8.1%.

## 8. Save state and screenshots
1. Go to Page 1, make sure the year slicer shows **2024** and the filter pane is expanded, **Save**.
2. `dashboard/page1.png`: screenshot Page 1 with the **Filters pane open** and slicers visible.
3. Right-click the **UHNW** bar → Drill through → Segment Detail. `dashboard/page2.png`: screenshot with the Filters pane open showing the drill-through filter (client_tier = UHNW) and the carried year filter.

## 9. Export the values (Part D)
1. DAX query view → new tab → paste `dax_02_export_values.dax` → Run (47 rows).
2. **Copy table** (with headers) → paste into `hw07/reports/powerbi_values.csv`. Tab-separated is fine.
3. In VS Code: `python hw07/scripts/01_reconcile_kpis.py` → expect **47 rows, 47 match** and **extract check 32 of 32**.

## 10. Filter audit (for README)
Open the Filters pane on each page and each visual and confirm the list in `README.md` (Filter audit) is exactly what you see. Fix the README if not.
