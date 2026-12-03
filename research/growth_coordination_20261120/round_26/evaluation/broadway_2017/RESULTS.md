# Broadway 2017–18 · protected growth forecasts

The updating bank and the fully served growth forecast agreed on every intended hour. All four rules therefore issued the same probabilities, incurred zero excess and made identical shift assignments. The one missing audit reading cannot change the between-rule difference. This retrospective replay measures the cost of applying the rules on a window with zero growth exposure.

A busy hour means at least 25 accepted passages in counter `nb`. The companion counter is `sb`. The City snapshot was preserved 2026-12-03 05:45:40 UTC. Both clocks covered 17,516 intended hours and 17,515 complete pairs. The date-defined audit contained 87 measured busy, 4,063 measured quiet and 1 missing A readings. A delayed release followed two monthly blocks and a prompt release followed one. All shifts were selected before settlement. [Source census](../../../round_25/evaluation/source/CENSUS.md) · [Field scoring protocol](../OUTCOMES_PROTOCOL.md)

## Registered comparisons

Positive gain equals comparator loss minus candidate loss. Class gains use the same measured A hours within each row. Full-audit endpoints range over all compatible assignments of missing labels. Each pair assigns the same label to both forecasts on an hour.

| Release | Candidate vs comparator | Measured gain, nats | Quiet | Busy | Nats / measured hour | Full-audit sharp range |
|---|---|---|---|---|---|---|
| delayed | casewise vs uniform | 0.000000 | 0.000000 | 0.000000 | 0.00000000 | [0.000000, 0.000000] |
| delayed | subset_common vs hourly_common | 0.000000 | 0.000000 | 0.000000 | 0.00000000 | [0.000000, 0.000000] |
| prompt | casewise vs uniform | 0.000000 | 0.000000 | 0.000000 | 0.00000000 | [0.000000, 0.000000] |
| prompt | subset_common vs hourly_common | 0.000000 | 0.000000 | 0.000000 | 0.00000000 | [0.000000, 0.000000] |

| Release | Year | Measured | Missing | Quiet gain | Busy gain | Total nats | Sharp range |
|---|---|---|---|---|---|---|---|
| delayed | 2017 | 2086 | 1 | 0.0000 | 0.0000 | 0.00000 | [0.00000, 0.00000] |
| delayed | 2018 | 2064 | 0 | 0.0000 | 0.0000 | 0.00000 | [0.00000, 0.00000] |
| prompt | 2017 | 2086 | 1 | 0.0000 | 0.0000 | 0.00000 | [0.00000, 0.00000] |
| prompt | 2018 | 2064 | 0 | 0.0000 | 0.0000 | 0.00000 | [0.00000, 0.00000] |

Delayed had 0 positive, 24 measured-zero, 0 adverse and 0 unmeasured monthly primary comparisons.

Prompt had 0 positive, 24 measured-zero, 0 adverse and 0 unmeasured monthly primary comparisons.

[Both comparisons across all months and years](primary_by_period.csv) · [All 231 pairs and class gain bounds](paired_gains.csv.gz) · [Absolute raw class loss bounds](absolute_class_bounds.csv.gz) · [Missing-hour witnesses for the primary](bounds_witness.csv.gz)

## How much growth reached the forecast?

Full, partial and zero count only bank–candidate disagreements. The raw and issued gains below compare to the same bank on valid audit hours. The final columns count every intended hour. The label-fixed gains and the worst possible harm answer different questions.

| Release | Rule | Raw vs bank | Issued vs bank | Issued vs raw | Changed eligible audit hours | Originals agree | Full | Partial | Zero |
|---|---|---|---|---|---|---|---|---|---|
| delayed | casewise | 0.0000 | 0.0000 | 0.0000 | 0 | 17516 | 0 | 0 | 0 |
| delayed | uniform | 0.0000 | 0.0000 | 0.0000 | 0 | 17516 | 0 | 0 | 0 |
| delayed | subset_common | 0.0000 | 0.0000 | 0.0000 | 0 | 17516 | 0 | 0 | 0 |
| delayed | hourly_common | 0.0000 | 0.0000 | 0.0000 | 0 | 17516 | 0 | 0 | 0 |
| prompt | casewise | 0.0000 | 0.0000 | 0.0000 | 0 | 17516 | 0 | 0 | 0 |
| prompt | uniform | 0.0000 | 0.0000 | 0.0000 | 0 | 17516 | 0 | 0 | 0 |
| prompt | subset_common | 0.0000 | 0.0000 | 0.0000 | 0 | 17516 | 0 | 0 | 0 |
| prompt | hourly_common | 0.0000 | 0.0000 | 0.0000 | 0 | 17516 | 0 | 0 | 0 |

[Native growth histories and changed hours](../FIELD_PATHS.md) · [Observed gains by class, possible raw gain/harm and realized movement per original issue](exposure.csv.gz)

## Risk on a common set of hours

The allowance is ln(1.05), or 0.0487901642 nats per hour. Casewise, uniform and hourly-common constrain each binary outcome individually. Subset-common constrains the sum of the K largest prices on each issued panel, K = max(1, floor(N/10)). The table compares the issued forecast to the bank on identical, measured audit timestamps. Its worst total allows each binary label to vary. The observed excess uses the actual labels. A negative observed excess favors the transformed forecast.

| Release | Rule | Largest single-hour harm | Exact audit worst, nats | Size-only worst, nats | Allowance × audit size | Observed excess | Months with 0 < valid < K | Empty months |
|---|---|---|---|---|---|---|---|---|
| delayed | casewise | 0.00000000 | 0.000 | 0.000 | 202.479 | 0.0000 | 1 | 0 |
| delayed | uniform | 0.00000000 | 0.000 | 0.000 | 202.479 | 0.0000 | 1 | 0 |
| delayed | subset_common | 0.00000000 | 0.000 | 0.000 | 202.479 | 0.0000 | 1 | 0 |
| delayed | hourly_common | 0.00000000 | 0.000 | 0.000 | 202.479 | 0.0000 | 1 | 0 |
| prompt | casewise | 0.00000000 | 0.000 | 0.000 | 202.479 | 0.0000 | 1 | 0 |
| prompt | uniform | 0.00000000 | 0.000 | 0.000 | 202.479 | 0.0000 | 1 | 0 |
| prompt | subset_common | 0.00000000 | 0.000 | 0.000 | 202.479 | 0.0000 | 1 | 0 |
| prompt | hourly_common | 0.00000000 | 0.000 | 0.000 | 202.479 | 0.0000 | 1 | 0 |

For the shorter measured audit sets the general K-or-larger guarantee did not apply. These are their exact sums and independently attainable size-only maxima.

| Release | Month | Valid / K | Exact worst | Worst at this size | Allowance × size |
|---|---|---|---|---|---|
| delayed | 2017-12 | 48 / 74 | 0.000000 | 0.000000 | 2.341928 |
| prompt | 2017-12 | 48 / 74 | 0.000000 | 0.000000 | 2.341928 |

For the common-weight arms, the following ranges cover all 24 original scored issues. Each bound was reconstructed from both possible binary outcomes of the rounded, emitted probability.

| Release | Rule | Smallest weight | Largest weight | Binding issues | Largest emitted cost minus cap (nats) |
|---|---|---|---|---|---|
| delayed | hourly_common | 1.000000 | 1.000000 | 0 | -0.0488 |
| delayed | subset_common | 1.000000 | 1.000000 | 0 | -3.27 |
| prompt | hourly_common | 1.000000 | 1.000000 | 0 | -0.0488 |
| prompt | subset_common | 1.000000 | 1.000000 | 0 | -3.27 |

The size-only total adds each issue’s largest prices for its actual audit size. Each exact total uses that issue’s particular timestamps. The separate records cover all intended audit hours, valid classes, each policy’s two selected sets, and intersections and unions for principal comparisons. An empty set has zero total and an undefined mean. The reconstructed binary excesses agree with the original issued prices to an absolute tolerance of 1.2×10⁻¹³ plus a relative tolerance of 2×10⁻¹¹. [Every set and its source-compatible interval](same_set_budgets.csv.gz) · [Annual and total subset budgets](budget_totals.csv.gz) · [Risk maxima, roots, residuals and sort/search work](issue_risk.csv.gz)

## Equal-budget shift choices

Each policy assigned floor(N/10) distinct hours monthly. The A-only plan aimed for a busy A reading. The exclusive plan aimed for exactly one busy direction and chose the direction as well as the hour. The result covers scheduled detections; staffing and safety effects were unobserved.

| Release | Candidate / comparator | Plan | Quota | Measured shifts | Hits | Candidate-only hours | Opposite field on shared hour | Hit gain | Sharp range |
|---|---|---|---|---|---|---|---|---|---|
| delayed | casewise / uniform | a | 1744 | 1744 / 1744 | 380 / 380 | 0 | 0 | 0 | [0, 0] |
| delayed | casewise / uniform | exclusive | 1744 | 1744 / 1744 | 530 / 530 | 0 | 0 | 0 | [0, 0] |
| delayed | subset_common / hourly_common | a | 1744 | 1744 / 1744 | 380 / 380 | 0 | 0 | 0 | [0, 0] |
| delayed | subset_common / hourly_common | exclusive | 1744 | 1744 / 1744 | 530 / 530 | 0 | 0 | 0 | [0, 0] |
| prompt | casewise / uniform | a | 1744 | 1744 / 1744 | 380 / 380 | 0 | 0 | 0 | [0, 0] |
| prompt | casewise / uniform | exclusive | 1744 | 1744 / 1744 | 534 / 534 | 0 | 0 | 0 | [0, 0] |
| prompt | subset_common / hourly_common | a | 1744 | 1744 / 1744 | 380 / 380 | 0 | 0 | 0 | [0, 0] |
| prompt | subset_common / hourly_common | exclusive | 1744 | 1744 / 1744 | 534 / 534 | 0 | 0 | 0 | [0, 0] |

The loss guarantee compares the two forecasts on a common set of hours. Different shifts can change the number of hits in either direction. [Every original assignment and tie key](schedules.csv.gz) · [Paired switches and hit bounds by period](shift_comparisons.csv.gz) · [Budget-edge ties](schedule_ties.csv.gz)

## All 22 policies

Lower losses rank higher. Competition ranks use the unrounded values on the common valid audit sample. The joint column in the supporting table uses every complete pair in the period. [Loss and calibration tables for all dates, audit dates and non-audit dates](policy_scores.csv.gz) · [All score groups, ten calibration bins, joint marginals and detailed shifts](score_groups.json.gz)

Delayed guarded led casewise by 11.615 nats (casewise rank 7 of 22). Prompt guarded led casewise by 1.973 nats (casewise rank 4 of 22).

| Policy | Delayed loss | Rank | Brier | Expected busy | Prompt loss | Rank | Brier | Expected busy |
|---|---|---|---|---|---|---|---|---|
| guarded | 185.4335 | 1 | 0.01281 | 81.9 | 186.1598 | 1 | 0.01278 | 84.0 |
| unguarded | 185.4335 | 1 | 0.01281 | 81.9 | 186.1598 | 1 | 0.01278 | 84.0 |
| root | 187.1925 | 3 | 0.01284 | 79.9 | 190.6490 | 15 | 0.01307 | 79.4 |
| base | 187.5910 | 4 | 0.01281 | 83.5 | 187.7915 | 3 | 0.01278 | 84.2 |
| month | 192.8772 | 5 | 0.01309 | 86.4 | 192.5694 | 16 | 0.01307 | 86.3 |
| immediate | 196.1148 | 6 | 0.01372 | 86.3 | 190.5263 | 14 | 0.01332 | 90.2 |
| casewise | 197.0483 | 7 | 0.01372 | 85.5 | 188.1332 | 4 | 0.01289 | 88.7 |
| uniform | 197.0483 | 7 | 0.01372 | 85.5 | 188.1332 | 4 | 0.01289 | 88.7 |
| subset_common | 197.0483 | 7 | 0.01372 | 85.5 | 188.1332 | 4 | 0.01289 | 88.7 |
| hourly_common | 197.0483 | 7 | 0.01372 | 85.5 | 188.1332 | 4 | 0.01289 | 88.7 |
| domain_direct | 197.0483 | 7 | 0.01372 | 85.5 | 188.1332 | 4 | 0.01289 | 88.7 |
| direct | 197.0483 | 7 | 0.01372 | 85.5 | 188.1332 | 4 | 0.01289 | 88.7 |
| domain_staged | 197.0483 | 7 | 0.01372 | 85.5 | 188.1332 | 4 | 0.01289 | 88.7 |
| staged | 197.0483 | 7 | 0.01372 | 85.5 | 188.1332 | 4 | 0.01289 | 88.7 |
| global | 197.0483 | 7 | 0.01372 | 85.5 | 188.1332 | 4 | 0.01289 | 88.7 |
| bank | 197.0483 | 7 | 0.01372 | 85.5 | 188.1332 | 4 | 0.01289 | 88.7 |
| pooled | 210.1829 | 17 | 0.01441 | 91.8 | 209.1137 | 21 | 0.01431 | 91.7 |
| fixed_stump | 220.1272 | 18 | 0.01568 | 81.3 | 195.2993 | 17 | 0.01343 | 89.7 |
| fixed_pair | 224.8508 | 19 | 0.01617 | 83.7 | 200.0764 | 18 | 0.01408 | 97.0 |
| band | 225.4300 | 20 | 0.01617 | 84.0 | 202.9495 | 19 | 0.01426 | 93.7 |
| domain_fixed_pair | 225.8202 | 21 | 0.01617 | 83.2 | 202.9495 | 19 | 0.01426 | 93.7 |
| rolling | 441.3547 | 22 | 0.02066 | 93.8 | 427.9112 | 22 | 0.02055 | 94.6 |

## Operational cost

One deployable protected path requires the calendar, updating bank, underlying direct growth learner and a single stateless issuing rule. Each of the four protected paths uses the same learning trajectory. The last two columns separate peak Python-visible allocations from incremental transform time. Numeric component peaks in the CSV are upper bounds obtained by summing component maxima.

Each protected full issue price adds this replay’s transform time to the original R25 standalone growth, bank and calendar measurement. Release time uses the original native replay. The two measured component peaks give an upper estimate when added. No historical model was refit for pricing.

| Release | Policy | Issue µs / intended hour | Release µs / intended hour | Peak MB or component upper estimate | Incremental issue µs / hour¹ |
|---|---|---|---|---|---|
| delayed | casewise | 64.904 | 0.819 | 3.040 | 0.059 |
| delayed | uniform | 64.902 | 0.819 | 3.040 | 0.057 |
| delayed | subset_common | 64.901 | 0.819 | 3.040 | 0.057 |
| delayed | hourly_common | 64.900 | 0.819 | 3.040 | 0.055 |
| delayed | domain_direct | 64.845 | 0.819 | 2.967 | 63.040 |
| delayed | bank | 0.557 | 2.319 | 2.659 | 0.000 |
| prompt | casewise | 52.364 | 0.739 | 2.989 | 0.058 |
| prompt | uniform | 52.363 | 0.739 | 2.989 | 0.057 |
| prompt | subset_common | 52.362 | 0.739 | 2.989 | 0.057 |
| prompt | hourly_common | 52.361 | 0.739 | 2.989 | 0.055 |
| prompt | domain_direct | 52.305 | 0.739 | 2.916 | 51.700 |
| prompt | bank | 0.554 | 0.452 | 2.607 | 0.000 |

¹ For a protected rule the increment is just the transform. For a native residual or bank it is the native incremental component. Archive I/O, schedule selection, exact subset reconstruction and score checking are priced or recorded separately. [All 22 policies and timing scopes](costs.csv) · [Schedule ranking](ranking_costs.csv) · [Actual native and transform work](work_counts.csv.gz) · [Archive storage](storage.csv) · [Original numerical commitments](transform_receipt.json)
