# One additional month of label delay changed 141 Fremont alerts

On the 2019–2020 Fremont Bridge archive, delaying monthly feedback by one additional calendar month raised the 72-cell calendar baseline's log loss by **124.69 nats** across **17,540 hours**, or **7.11 nats per 1,000 hours**. At a probability threshold of 0.5 the delay added 71 alerts and removed 70. The near-identical total alert counts conceal **49 additional false alarms and 48 additional misses**. [All 24 monthly panels](calendar_results.json) · [Forecasts and settled outcomes](calendar_panels.csv.gz)

| Assumed training history for each monthly panel | Loss, nats | Nats per 1,000 | Alerts | False alarms | Misses |
|---|---:|---:|---:|---:|---:|
| Rolling, through preceding month | 6,588.18 | 375.61 | 6,625 | 1,707 | 1,678 |
| Rolling, through two months before issue | 6,712.87 | 382.72 | 6,626 | 1,756 | 1,726 |
| Frozen through November 2018 | 6,952.53 | 396.38 | 6,790 | 1,791 | 1,597 |
| Frozen through December 2018 | 6,907.46 | 393.81 | 6,163 | 1,473 | 1,906 |

The same forecast rule applies to all four histories. In each local hour × weekday/Saturday/Sunday cell, the estimated probability is (positive count + ½)/(valid count + 1). Each entire target-month panel is issued at simulated month-start, before learning any of its labels. The optimistic clock assumes that the preceding month's full file is available at that boundary. For January 2019, this gives the prompt model 17,516 valid training observations through December 2018. The extra-month clock gives it 16,772 through November. Each frozen control starts with the exact same history as its respective rolling version. [Pre-scoring protocol](calendar_protocol.md) · [Protocol hash and source pins](calendar_lock.json)

The delay cost 54.94 nats in 2019 and 69.75 in 2020. The delayed version had higher loss in 21 of 24 months. Of its 71 new alerts, 17 coincided with events and 54 with non-events. Of the 70 alerts it removed, 65 coincided with events and five with non-events. Freezing the November commissioning state cost 239.66 nats relative to delayed rolling across the two years, despite saving 54.56 nats in 2019 itself. Freezing the December state cost 319.27 nats relative to prompt rolling. [Breakdowns and all six paired contrasts](calendar_results.json)

All 24 simulated panels covered every unambiguous, existent target hour. Of 17,544 nominal local wall hours, two spring times did not exist and two fall times were ambiguous under the registered rule. All 17,540 intended hours had a valid archived settlement, including 6,596 threshold events. A separate UTC-calendar and raw-CSV reconstruction reproduced all 70,160 scenario probabilities exactly, all 24 panel hashes and all six action-switch contingency tables. Its maximum monthly or full-period loss discrepancy was below 7.3 × 10⁻¹² nats. [Verification receipt](calendar_verification.json)

These are retrospective release scenarios. The pinned 2017–2020 edition was acquired in November 2026. Contemporary month-by-month release versions and actual forecast-issue receipts are unavailable. The pre-month-noon design in the availability note would exclude the prior month's final hours even under the optimistic release convention. [Source receipt](../../round_09/evaluation/new_source/source_receipt.json) · [Availability audit](availability.md)

```sh
.venv/bin/python -B research/growth_coordination_20261120/round_10/checks/calendar_scenarios.py
.venv/bin/python -B research/growth_coordination_20261120/round_10/checks/calendar_verify.py
```
