# Broadway 2019–20 · protected growth forecasts

On the registered two-month feedback clock, the casewise cap saved **0.158 nats** against the uniform mixture over 2,976 measured audit hours. All of that difference arose on 96 quiet hours in December 2020. Across *all* 4,175 intended audit hours the sharp gain interval was **[−13.487, +0.304] nats**. The available observations leave the sign unresolved. Both shift designs selected identical assignments.

A busy hour means at least 25 accepted passages in counter `nb`. The companion counter is `sb`. The City snapshot was preserved 2026-12-03 06:07:15 UTC. Both clocks covered 17,540 intended hours and 12,453 complete pairs. The date-defined audit contained 66 measured busy, 2,910 measured quiet and 1,199 missing A readings. A delayed release followed two monthly blocks and a prompt release followed one. All shifts were selected before settlement. [Source census](../source/CENSUS.md) · [Field scoring protocol](../OUTCOMES_PROTOCOL.md)

The full native correction was zero through August 2020. September–December used a single global log-odds correction, −0.50 delayed or −0.25 prompt. Neither clock served an hour-specific split. Each lowered the bank probability on 2,927 hours and copied it on 14,613. September–November had no accepted readings, leaving just 96 measured audit hours where the bank and candidate differed. The archive also has no observations for February or July 2019 or July–August 2020. The archive records 425 consecutive northbound zeros beginning on December 1. All 17,516 warm hours reconcile by timestamp to the earlier frozen edition. [Full source chronology](../source/CENSUS.md) · [Original native issues](native/issues.jsonl.gz)

## Registered comparisons

Positive gain equals comparator loss minus candidate loss. Class gains use the same measured A hours within each row. Full-audit endpoints range over all compatible assignments of missing labels. Each pair assigns the same label to both forecasts on an hour.

| Release | Candidate vs comparator | Measured gain, nats | Quiet | Busy | Nats / measured hour | Full-audit sharp range |
|---|---|---|---|---|---|---|
| delayed | casewise vs uniform | +0.157551 | +0.157551 | 0.000000 | +0.00005294 | [-13.486609, +0.304250] |
| delayed | subset_common vs hourly_common | 0.000000 | 0.000000 | 0.000000 | 0.00000000 | [-0.000084, +0.000001] |
| prompt | casewise vs uniform | +0.189669 | +0.189669 | 0.000000 | +0.00006373 | [-17.255379, +0.587403] |
| prompt | subset_common vs hourly_common | 0.000000 | 0.000000 | 0.000000 | 0.00000000 | [-0.000066, +0.000001] |

| Release | Year | Measured | Missing | Quiet gain | Busy gain | Total nats | Sharp range |
|---|---|---|---|---|---|---|---|
| delayed | 2019 | 1920 | 432 | 0.0000 | 0.0000 | 0.00000 | [0.00000, 0.00000] |
| delayed | 2020 | 1056 | 767 | +0.1576 | 0.0000 | +0.15755 | [-13.48661, +0.30425] |
| prompt | 2019 | 1920 | 432 | 0.0000 | 0.0000 | 0.00000 | [0.00000, 0.00000] |
| prompt | 2020 | 1056 | 767 | +0.1897 | 0.0000 | +0.18967 | [-17.25538, +0.58740] |

Delayed had 1 positive, 16 measured-zero, 0 adverse and 7 unmeasured monthly primary comparisons. Unmeasured months were 2019-02, 2019-07, 2020-07, 2020-08, 2020-09, 2020-10, 2020-11.

Prompt had 1 positive, 16 measured-zero, 0 adverse and 7 unmeasured monthly primary comparisons. Unmeasured months were 2019-02, 2019-07, 2020-07, 2020-08, 2020-09, 2020-10, 2020-11.

[Both comparisons across all months and years](primary_by_period.csv) · [All 231 pairs and class gain bounds](paired_gains.csv.gz) · [Absolute raw class loss bounds](absolute_class_bounds.csv.gz) · [Missing-hour witnesses for the primary](bounds_witness.csv.gz)

## How much growth reached the forecast?

Full, partial and zero count only bank–candidate disagreements. The raw and issued gains below compare to the same bank on valid audit hours. The final columns count every intended hour. The label-fixed gains and the worst possible harm answer different questions.

| Release | Rule | Raw vs bank | Issued vs bank | Issued vs raw | Changed eligible audit hours | Originals agree | Full | Partial | Zero |
|---|---|---|---|---|---|---|---|---|---|
| delayed | casewise | +1.3457 | +0.2259 | -1.1198 | 96 | 14613 | 0 | 2927 | 0 |
| delayed | uniform | +1.3457 | +0.0683 | -1.2773 | 96 | 14613 | 0 | 2927 | 0 |
| delayed | subset_common | +1.3457 | +0.1727 | -1.1729 | 96 | 14613 | 0 | 2927 | 0 |
| delayed | hourly_common | +1.3457 | +0.1727 | -1.1729 | 96 | 14613 | 0 | 2927 | 0 |
| prompt | casewise | +0.7345 | +0.2259 | -0.5087 | 96 | 14613 | 0 | 2927 | 0 |
| prompt | uniform | +0.7345 | +0.0362 | -0.6983 | 96 | 14613 | 0 | 2927 | 0 |
| prompt | subset_common | +0.7345 | +0.1626 | -0.5719 | 96 | 14613 | 0 | 2927 | 0 |
| prompt | hourly_common | +0.7345 | +0.1626 | -0.5719 | 96 | 14613 | 0 | 2927 | 0 |

[Native growth histories and changed hours](../FIELD_PATHS.md) · [Observed gains by class, possible raw gain/harm and realized movement per original issue](exposure.csv.gz)

## Risk on a common set of hours

The allowance is ln(1.05), or 0.0487901642 nats per hour. Casewise, uniform and hourly-common constrain each binary outcome individually. Subset-common constrains the sum of the K largest prices on each issued panel, K = max(1, floor(N/10)). The table compares the issued forecast to the bank on identical, measured audit timestamps. Its worst total allows each binary label to vary. The observed excess uses the actual labels. A negative observed excess favors the transformed forecast.

| Release | Rule | Largest single-hour harm | Exact audit worst, nats | Size-only worst, nats | Allowance × audit size | Observed excess | Months with 0 < valid < K | Empty months |
|---|---|---|---|---|---|---|---|---|
| delayed | casewise | 0.04879016 | 4.684 | 4.684 | 145.200 | -0.2259 | 1 | 7 |
| delayed | uniform | 0.01891381 | 1.774 | 1.816 | 145.200 | -0.0683 | 1 | 7 |
| delayed | subset_common | 0.04879037 | 4.574 | 4.684 | 145.200 | -0.1727 | 1 | 7 |
| delayed | hourly_common | 0.04879016 | 4.574 | 4.684 | 145.200 | -0.1727 | 1 | 7 |
| prompt | casewise | 0.04879016 | 4.684 | 4.684 | 145.200 | -0.2259 | 1 | 7 |
| prompt | uniform | 0.01058868 | 0.988 | 1.016 | 145.200 | -0.0362 | 1 | 7 |
| prompt | subset_common | 0.04879047 | 4.552 | 4.684 | 145.200 | -0.1626 | 1 | 7 |
| prompt | hourly_common | 0.04879016 | 4.552 | 4.684 | 145.200 | -0.1626 | 1 | 7 |

For the shorter measured audit sets the general K-or-larger guarantee did not apply. These are their exact sums and independently attainable size-only maxima.

| Release | Month | Valid / K | Exact worst | Worst at this size | Allowance × size |
|---|---|---|---|---|---|
| delayed | 2020-05 | 72 / 74 | 0.000000 | 0.000000 | 3.512892 |
| prompt | 2020-05 | 72 / 74 | 0.000000 | 0.000000 | 3.512892 |

For the common-weight arms, the following ranges cover all 24 original scored issues. Each bound was reconstructed from both possible binary outcomes of the rounded, emitted probability.

| Release | Rule | Smallest weight | Largest weight | Binding issues | Largest emitted cost minus cap (nats) |
|---|---|---|---|---|---|
| delayed | hourly_common | 0.121027 | 1.000000 | 4 | -1.39e-17 |
| delayed | subset_common | 0.121027 | 1.000000 | 4 | -1.78e-15 |
| prompt | hourly_common | 0.215287 | 1.000000 | 4 | -3.47e-17 |
| prompt | subset_common | 0.215288 | 1.000000 | 4 | -2.22e-15 |

The size-only total adds each issue’s largest prices for its actual audit size. Each exact total uses that issue’s particular timestamps. The separate records cover all intended audit hours, valid classes, each policy’s two selected sets, and intersections and unions for principal comparisons. An empty set has zero total and an undefined mean. The reconstructed binary excesses agree with the original issued prices to an absolute tolerance of 1.2×10⁻¹³ plus a relative tolerance of 2×10⁻¹¹. [Every set and its source-compatible interval](same_set_budgets.csv.gz) · [Annual and total subset budgets](budget_totals.csv.gz) · [Risk maxima, roots, residuals and sort/search work](issue_risk.csv.gz)

## Equal-budget shift choices

Each policy assigned floor(N/10) distinct hours monthly. The A-only plan aimed for a busy A reading. The exclusive plan aimed for exactly one busy direction and chose the direction as well as the hour. The result covers scheduled detections; staffing and safety effects were unobserved.

| Release | Candidate / comparator | Plan | Quota | Measured shifts | Hits | Candidate-only hours | Opposite field on shared hour | Hit gain | Sharp range |
|---|---|---|---|---|---|---|---|---|---|
| delayed | casewise / uniform | a | 1746 | 1240 / 1240 | 258 / 258 | 0 | 0 | 0 | [0, 0] |
| delayed | casewise / uniform | exclusive | 1746 | 1240 / 1240 | 257 / 257 | 0 | 0 | 0 | [0, 0] |
| delayed | subset_common / hourly_common | a | 1746 | 1240 / 1240 | 258 / 258 | 0 | 0 | 0 | [0, 0] |
| delayed | subset_common / hourly_common | exclusive | 1746 | 1240 / 1240 | 257 / 257 | 0 | 0 | 0 | [0, 0] |
| prompt | casewise / uniform | a | 1746 | 1240 / 1240 | 256 / 256 | 0 | 0 | 0 | [0, 0] |
| prompt | casewise / uniform | exclusive | 1746 | 1240 / 1240 | 272 / 272 | 0 | 0 | 0 | [0, 0] |
| prompt | subset_common / hourly_common | a | 1746 | 1240 / 1240 | 256 / 256 | 0 | 0 | 0 | [0, 0] |
| prompt | subset_common / hourly_common | exclusive | 1746 | 1240 / 1240 | 272 / 272 | 0 | 0 | 0 | [0, 0] |

The loss guarantee compares the two forecasts on a common set of hours. Different shifts can change the number of hits in either direction. [Every original assignment and tie key](schedules.csv.gz) · [Paired switches and hit bounds by period](shift_comparisons.csv.gz) · [Budget-edge ties](schedule_ties.csv.gz)

## All 22 policies

Lower losses rank higher. Competition ranks use the unrounded values on the common valid audit sample. The joint column in the supporting table uses every complete pair in the period. [Loss and calibration tables for all dates, audit dates and non-audit dates](policy_scores.csv.gz) · [All score groups, ten calibration bins, joint marginals and detailed shifts](score_groups.json.gz)

Delayed month led casewise by 10.358 nats (casewise rank 9 of 22). Prompt month led casewise by 13.605 nats (casewise rank 9 of 22).

| Policy | Delayed loss | Rank | Brier | Expected busy | Prompt loss | Rank | Brier | Expected busy |
|---|---|---|---|---|---|---|---|---|
| month | 142.0143 | 1 | 0.01427 | 72.7 | 142.0080 | 1 | 0.01428 | 72.5 |
| pooled | 143.4813 | 2 | 0.01363 | 82.9 | 143.3301 | 2 | 0.01363 | 82.5 |
| base | 147.4417 | 3 | 0.01503 | 70.7 | 147.5573 | 3 | 0.01500 | 70.9 |
| domain_direct | 151.2525 | 4 | 0.01517 | 80.5 | 155.1043 | 4 | 0.01526 | 80.8 |
| direct | 151.2525 | 4 | 0.01517 | 80.5 | 155.1043 | 4 | 0.01526 | 80.8 |
| domain_staged | 151.2525 | 4 | 0.01517 | 80.5 | 155.1043 | 4 | 0.01526 | 80.8 |
| staged | 151.2525 | 4 | 0.01517 | 80.5 | 155.1043 | 4 | 0.01526 | 80.8 |
| global | 151.2525 | 4 | 0.01517 | 80.5 | 155.1043 | 4 | 0.01526 | 80.8 |
| casewise | 152.3723 | 9 | 0.01530 | 81.3 | 155.6130 | 9 | 0.01532 | 81.2 |
| subset_common | 152.4254 | 10 | 0.01531 | 81.3 | 155.6762 | 10 | 0.01533 | 81.2 |
| hourly_common | 152.4254 | 10 | 0.01531 | 81.3 | 155.6762 | 10 | 0.01533 | 81.2 |
| uniform | 152.5298 | 12 | 0.01532 | 81.4 | 155.8026 | 12 | 0.01534 | 81.3 |
| bank | 152.5981 | 13 | 0.01533 | 81.4 | 155.8388 | 14 | 0.01535 | 81.4 |
| root | 152.6937 | 14 | 0.01565 | 73.6 | 155.8065 | 13 | 0.01555 | 82.6 |
| immediate | 155.4622 | 15 | 0.01535 | 80.8 | 157.3135 | 15 | 0.01516 | 80.7 |
| guarded | 158.2001 | 16 | 0.01623 | 78.5 | 160.3861 | 17 | 0.01611 | 86.8 |
| unguarded | 161.8378 | 17 | 0.01648 | 80.1 | 159.4080 | 16 | 0.01582 | 83.8 |
| fixed_stump | 168.6262 | 18 | 0.01708 | 95.6 | 165.2053 | 18 | 0.01625 | 86.0 |
| fixed_pair | 174.4111 | 19 | 0.01765 | 101.5 | 167.2707 | 19 | 0.01647 | 86.1 |
| band | 175.5667 | 20 | 0.01760 | 99.2 | 169.4945 | 21 | 0.01655 | 85.1 |
| domain_fixed_pair | 175.9824 | 21 | 0.01767 | 100.7 | 168.1509 | 20 | 0.01655 | 84.5 |
| rolling | 392.3727 | 22 | 0.02998 | 133.9 | 390.4449 | 22 | 0.02992 | 129.6 |

## Operational cost

One deployable protected path requires the calendar, updating bank, underlying direct growth learner and a single stateless issuing rule. Each of the four protected paths uses the same learning trajectory. The last two columns separate peak Python-visible allocations from incremental transform time. Numeric component peaks in the CSV are upper bounds obtained by summing component maxima.

The full values below come from independent, live four-component replays. Three rotated timing passes and one separate allocation pass reconciled all original issue hashes and native work. The component-sum estimate remains separately recorded. [Unrounded integrated prices and work](full_standalone.json)

| Release | Policy | Issue µs / intended hour | Release µs / intended hour | Peak MB or component upper estimate | Incremental issue µs / hour¹ |
|---|---|---|---|---|---|
| delayed | casewise | 38.702 | 0.538 | 2.914 | 1.241 |
| delayed | uniform | 38.598 | 0.554 | 2.914 | 1.170 |
| delayed | subset_common | 39.338 | 0.559 | 2.914 | 1.705 |
| delayed | hourly_common | 39.434 | 0.566 | 2.914 | 1.182 |
| delayed | domain_direct | 36.698 | 0.549 | 2.970 | 36.120 |
| delayed | bank | 0.569 | 0.420 | 2.660 | 0.000 |
| prompt | casewise | 47.634 | 0.583 | 2.831 | 1.147 |
| prompt | uniform | 46.831 | 0.601 | 2.831 | 1.095 |
| prompt | subset_common | 47.042 | 0.585 | 2.831 | 1.586 |
| prompt | hourly_common | 47.481 | 0.609 | 2.830 | 1.130 |
| prompt | domain_direct | 43.866 | 0.546 | 2.913 | 43.270 |
| prompt | bank | 0.558 | 0.392 | 2.608 | 0.000 |

¹ For a protected rule the increment is just the transform. For a native residual or bank it is the native incremental component. Archive I/O, schedule selection, exact subset reconstruction and score checking are priced or recorded separately. [All 22 policies and timing scopes](costs.csv) · [Schedule ranking](ranking_costs.csv) · [Actual native and transform work](work_counts.csv.gz) · [Archive storage](storage.csv) · [Original numerical commitments](transform_receipt.json)
