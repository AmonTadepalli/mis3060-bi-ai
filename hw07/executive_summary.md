# Executive Summary: Where Did 2024 Growth Come From?
MIS3060 Business Intelligence with AI | Amon Tadepalli

> **Status: DRAFT.** Written by Claude from the independently computed pandas values (`reports/pandas_values.csv`). Before submitting: (1) run the reconciliation and confirm every row matches Power BI, (2) give Claude the **verified** numbers per Part F and compare its draft with this one, (3) rewrite in your own voice, (4) change "pending" to "correct" / "corrected" in the audit table, and (5) delete this note.

## Summary (≈180 words)
Wildcat Capital's assets under management rose **$2.08B in 2024**, from $10.64B to **$12.73B (+19.6%)**. Markets, not new money, did almost all of the work: **market change added $2.01B (96% of the increase)**, while **net new money added only $77.5M (4%)**, an **organic growth rate of 0.7%**.

By client tier, **UHNW clients drove the market gain**: their market change of $1.57B is 78% of the firm's, yet they brought in just $8.1M of net new money. **Retail is the exception**: it contributed $44.2M, 57% of all net flows, and about half (52%) of Retail's growth came from new money. HNW sits in between.

By region, the **Northeast led on both measures**: $703M of market change and $32.2M of new money, 35% of the firm's growth, followed by the Mid-Atlantic (30%). New money explains under 5% of growth in every region.

The implication is that 2024's growth is market-dependent. In 2022, market change was −$0.78B. Treat Market Change as a residual: it also absorbs fees, dividends and other account cash, so it overstates pure investment performance.

## Audit table
Every number and claim above → the measure and the reconciliation row (`reports/kpi_reconciliation.csv`, measure | slice) that supports it. Derived figures show their arithmetic.

| # | Claim in the summary | Measure(s) | Reconciliation row(s) | Status |
|---|---|---|---|---|
| 1 | AUM rose $2.08B in 2024 | Ending AUM − Ending AUM LY | Ending AUM \| 2024 (12,729,572,078.86) − Ending AUM LY \| 2024 (10,644,971,737.00) = 2,084,600,341.86 | pending |
| 2 | from $10.64B to $12.73B | Ending AUM LY, Ending AUM | Ending AUM LY \| 2024; Ending AUM \| 2024 | pending |
| 3 | +19.6% | AUM YoY % | AUM YoY % \| 2024 (0.19583) | pending |
| 4 | Market change added $2.01B | Market Change | Market Change \| 2024 (2,007,087,286.60) | pending |
| 5 | 96% of the increase | Market Change ÷ AUM Change | 2,007,087,286.60 ÷ 2,084,600,341.86 = 0.963 (rows 1, 4) | pending |
| 6 | Net new money added $77.5M (4%) | Net Flows; Net Flows Share of Growth | Net Flows \| 2024 (77,513,055.26); 77.51M ÷ 2,084.60M = 0.037 | pending |
| 7 | Organic growth rate 0.7% | Organic Growth Rate | Organic Growth Rate \| 2024 (0.00728) | pending |
| 8 | UHNW market change $1.57B | Market Change | Market Change \| 2024 \| UHNW (1,572,474,887.34) | pending |
| 9 | 78% of the firm's market change | Market Change | 1,572,474,887.34 ÷ 2,007,087,286.60 = 0.783 | pending |
| 10 | UHNW net new money $8.1M | Net Flows | Net Flows \| 2024 \| UHNW (8,101,601.39) | pending |
| 11 | Retail contributed $44.2M, 57% of all net flows | Net Flows | Net Flows \| 2024 \| Retail (44,184,047.61) ÷ Net Flows \| 2024 (77,513,055.26) = 0.570 | pending |
| 12 | 52% of Retail's growth came from new money | Net Flows Share of Growth (tooltip) | 44,184,047.61 ÷ (44,184,047.61 + Market Change \| 2024 \| Retail 41,472,801.61) = 0.516 | pending |
| 13 | HNW sits in between | Net Flows, Market Change | Net Flows \| 2024 \| HNW (25.2M), Market Change \| 2024 \| HNW (393.1M): share 6% vs 52% and 0.5% | pending |
| 14 | Northeast: $703M market change, $32.2M new money | Market Change, Net Flows | Market Change \| 2024 \| Northeast (703,081,496.10); Net Flows \| 2024 \| Northeast (32,200,393.44) | pending |
| 15 | Northeast 35% of growth; Mid-Atlantic 30% | Market Change + Net Flows by region | (703.08M + 32.20M) ÷ 2,084.60M = 0.353; (598.80M + 22.19M) ÷ 2,084.60M = 0.298 | pending |
| 16 | New money is under 5% of growth in every region | Net Flows ÷ (Net Flows + Market Change) | 5 region rows each: Mid-Atlantic 3.6%, Midwest 3.0%, Northeast 4.4%, Southeast 3.4%, West 2.7% | pending (Claude's first wording said "3–4%"; corrected because West is 2.7%) |
| 17 | In 2022 market change was −$0.78B | Market Change | Market Change \| 2022 (−777,716,973.41) | pending |
| 18 | Market Change is a residual that also absorbs fees, dividends and account cash (**limitation**) | Market Change definition | `data/README.md`; caveat on Page 1 | stated limitation |

## Limitations
- **Market Change is not investment return.** It is `(Ending AUM − Ending AUM LY) − Net Flows`, so advisory fees debited from accounts, dividends and any other cash movement land in it.
- **Net Flows include 516 deposits and withdrawals flagged `is_post_departure_txn`**, because the measure does not exclude them.
- **Regions are advisor regions**, not client locations: a client's AUM follows its advisor's `dim_advisor[region]`.
- **2020 has no prior year**, so Market Change and Organic Growth are blank there.
