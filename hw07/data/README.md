# `growth_extract.csv`

Built by `scripts/00_make_extract.py` with pandas from the 8 Wildcat Capital Clean CSVs (the same files the Assignment 6 script reads, kept locally in `hw06/data/clean/`). Power BI is not used to make it.

**Grain:** one row per **year × client tier × region**: 5 years (2020–2024) × 3 tiers (HNW, Retail, UHNW) × 5 regions (Mid-Atlantic, Midwest, Northeast, Southeast, West) = **75 rows**. Every combination is present.

| Column | Type | Meaning | Can it be added across years? |
|---|---|---|---|
| `year` | key | calendar year (`dim_date[year]`) | n/a |
| `client_tier` | key | `dim_client[client_tier]` via `client_id` | n/a |
| `region` | key | `dim_advisor[region]` via the fact table's `advisor_id` (the Power BI relationship) | n/a |
| `ending_aum` | **balance** | AUM on the December snapshot of the year (dated `YYYY-12-01`), summed over the slice's clients | **No.** Point-in-time; it adds across tiers and regions on one date, never across years |
| `ending_aum_ly` | **balance** | `ending_aum` of the same slice one year earlier. **Blank for 2020** (no 2019 in the data) | **No** |
| `net_flows` | **flow** | Deposits − Withdrawals over the calendar year (`fact_transactions[txn_type]`) | Yes |
| `market_change` | **flow** | `ending_aum − ending_aum_ly − net_flows`. **Blank for 2020** | Yes (2021 onward) |

## How to use it correctly
- To get a firm or tier or region total **for one year**, filter to that year first, then sum. Summing `ending_aum` over all 75 rows gives $50.8B, four times the real December 2024 balance of $12.73B. That is the "naive SUM" trap from HW6.
- `ending_aum_ly + net_flows + market_change = ending_aum` holds on every row from 2021 on, so the three parts can be stacked as a bridge (waterfall).
- `market_change` is a **residual**, not a measured return. It is everything that moved AUM besides net new money: investment performance, plus advisory fees, dividends and any other cash effect inside the accounts.

## 2024 totals (firm, from this file)
| ending_aum | ending_aum_ly | net_flows | market_change |
|---:|---:|---:|---:|
| 12,729,572,078.86 | 10,644,971,737.00 | 77,513,055.26 | 2,007,087,286.60 |

## Notes
- Region uses the advisor on the fact row (`fact_portfolio_snapshot[advisor_id]` for balances, `fact_transactions[advisor_id]` for flows), the same relationships the Power BI model uses. In this data no client changes advisor, so this matches `dim_client[advisor_id]` as well.
- Net flows include 278 deposits and 238 withdrawals flagged `is_post_departure_txn = 1`, because the `Net Flows` measure does not exclude them.
- Amounts are rounded to cents.
