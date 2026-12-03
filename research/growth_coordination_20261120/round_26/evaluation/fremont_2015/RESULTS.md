# Fremont 2015–16 · protected growth forecasts

This previously studied deployment motivated the protection rule. On delayed feedback the casewise cap recovered 94.219 nats of the fully served candidate’s 100.314-nat loss against the bank. The bank still led it by 6.095 nats, and the uniform mixture led it by 3.404. On prompt feedback the uniform advantage grew to 6.762 nats. All 4,775 audit hours were measured.

A busy hour means at least 25 accepted passages in counter `fremont_bridge_sb`. The companion counter is `fremont_bridge_nb`. The City snapshot was preserved 2026-12-03 05:13:49 UTC. Both clocks covered 17,540 intended hours and 17,537 complete pairs. The date-defined audit contained 2,574 measured busy, 2,201 measured quiet and 0 missing A readings. A delayed release followed two monthly blocks and a prompt release followed one. All shifts were selected before settlement. [Source census](../../../round_25/evaluation/source/CENSUS.md) · [Field scoring protocol](../OUTCOMES_PROTOCOL.md)

## Registered comparisons

Positive gain equals comparator loss minus candidate loss. Class gains use the same measured A hours within each row. Full-audit endpoints range over all compatible assignments of missing labels. Each pair assigns the same label to both forecasts on an hour.

| Release | Candidate vs comparator | Measured gain, nats | Quiet | Busy | Nats / measured hour | Full-audit sharp range |
|---|---|---|---|---|---|---|
| delayed | casewise vs uniform | -3.404280 | +27.324357 | -30.728637 | -0.00071294 | [-3.404280, -3.404280] |
| delayed | subset_common vs hourly_common | -0.003802 | -0.000175 | -0.003627 | -0.00000080 | [-0.003802, -0.003802] |
| prompt | casewise vs uniform | -6.761607 | -8.205100 | +1.443494 | -0.00141604 | [-6.761607, -6.761607] |
| prompt | subset_common vs hourly_common | -0.011331 | -0.014490 | +0.003159 | -0.00000237 | [-0.011331, -0.011331] |

| Release | Year | Measured | Missing | Quiet gain | Busy gain | Total nats | Sharp range |
|---|---|---|---|---|---|---|---|
| delayed | 2015 | 2279 | 0 | +5.5128 | -10.2146 | -4.70188 | [-4.70188, -4.70188] |
| delayed | 2016 | 2496 | 0 | +21.8116 | -20.5140 | +1.29760 | [+1.29760, +1.29760] |
| prompt | 2015 | 2279 | 0 | 0.0000 | 0.0000 | 0.00000 | [0.00000, 0.00000] |
| prompt | 2016 | 2496 | 0 | -8.2051 | +1.4435 | -6.76161 | [-6.76161, -6.76161] |

Delayed had 8 positive, 5 measured-zero, 11 adverse and 0 unmeasured monthly primary comparisons. Adverse months were 2015-07 (-2.351), 2015-08 (-1.728), 2015-09 (-4.415), 2015-10 (-3.188), 2016-02 (-1.790), 2016-03 (-1.826), 2016-04 (-1.967), 2016-05 (-1.590), 2016-06 (-2.845), 2016-07 (-1.411), 2016-08 (-2.295).

Prompt had 0 positive, 20 measured-zero, 4 adverse and 0 unmeasured monthly primary comparisons. Adverse months were 2016-09 (-1.702), 2016-10 (-1.792), 2016-11 (-1.743), 2016-12 (-1.524).

[Both comparisons across all months and years](primary_by_period.csv) · [All 231 pairs and class gain bounds](paired_gains.csv.gz) · [Absolute raw class loss bounds](absolute_class_bounds.csv.gz) · [Missing-hour witnesses for the primary](bounds_witness.csv.gz)

## How much growth reached the forecast?

Full, partial and zero count only bank–candidate disagreements. The raw and issued gains below compare to the same bank on valid audit hours. The final columns count every intended hour. The label-fixed gains and the worst possible harm answer different questions.

| Release | Rule | Raw vs bank | Issued vs bank | Issued vs raw | Changed eligible audit hours | Originals agree | Full | Partial | Zero |
|---|---|---|---|---|---|---|---|---|---|
| delayed | casewise | -100.3140 | -6.0950 | +94.2190 | 3863 | 3623 | 4922 | 8995 | 0 |
| delayed | uniform | -100.3140 | -2.6908 | +97.6233 | 3863 | 3623 | 0 | 13917 | 0 |
| delayed | subset_common | -100.3140 | -4.8378 | +95.4762 | 3863 | 3623 | 0 | 13917 | 0 |
| delayed | hourly_common | -100.3140 | -4.8340 | +95.4800 | 3863 | 3623 | 0 | 13917 | 0 |
| prompt | casewise | -23.0469 | -7.7382 | +15.3087 | 840 | 14613 | 993 | 1934 | 0 |
| prompt | uniform | -23.0469 | -0.9766 | +22.0703 | 840 | 14613 | 0 | 2927 | 0 |
| prompt | subset_common | -23.0469 | -4.5537 | +18.4932 | 840 | 14613 | 0 | 2927 | 0 |
| prompt | hourly_common | -23.0469 | -4.5423 | +18.5045 | 840 | 14613 | 0 | 2927 | 0 |

[Native growth histories and changed hours](../FIELD_PATHS.md) · [Observed gains by class, possible raw gain/harm and realized movement per original issue](exposure.csv.gz)

## Risk on a common set of hours

The allowance is ln(1.05), or 0.0487901642 nats per hour. Casewise, uniform and hourly-common constrain each binary outcome individually. Subset-common constrains the sum of the K largest prices on each issued panel, K = max(1, floor(N/10)). The table compares the issued forecast to the bank on identical, measured audit timestamps. Its worst total allows each binary label to vary. The observed excess uses the actual labels. A negative observed excess favors the transformed forecast.

| Release | Rule | Largest single-hour harm | Exact audit worst, nats | Size-only worst, nats | Allowance × audit size | Observed excess | Months with 0 < valid < K | Empty months |
|---|---|---|---|---|---|---|---|---|
| delayed | casewise | 0.04879016 | 141.320 | 188.476 | 232.973 | +6.0950 | 0 | 0 |
| delayed | uniform | 0.03056255 | 32.052 | 73.287 | 232.973 | +2.6908 | 0 | 0 |
| delayed | subset_common | 0.04888313 | 72.448 | 164.741 | 232.973 | +4.8378 | 0 | 0 |
| delayed | hourly_common | 0.04879016 | 72.412 | 164.658 | 232.973 | +4.8340 | 0 | 0 |
| prompt | casewise | 0.04879016 | 29.473 | 40.984 | 232.973 | +7.7382 | 0 | 0 |
| prompt | uniform | 0.01058649 | 5.379 | 8.695 | 232.973 | +0.9766 | 0 | 0 |
| prompt | subset_common | 0.04907168 | 24.957 | 40.426 | 232.973 | +4.5537 | 0 | 0 |
| prompt | hourly_common | 0.04879016 | 24.912 | 40.345 | 232.973 | +4.5423 | 0 | 0 |

For the common-weight arms, the following ranges cover all 24 original scored issues. Each bound was reconstructed from both possible binary outcomes of the rounded, emitted probability.

| Release | Rule | Smallest weight | Largest weight | Binding issues | Largest emitted cost minus cap (nats) |
|---|---|---|---|---|---|
| delayed | hourly_common | 0.075334 | 1.000000 | 19 | 0 |
| delayed | subset_common | 0.075338 | 1.000000 | 19 | -1.33e-15 |
| prompt | hourly_common | 0.215331 | 1.000000 | 4 | 0 |
| prompt | subset_common | 0.215370 | 1.000000 | 4 | -3.33e-14 |

The size-only total adds each issue’s largest prices for its actual audit size. Each exact total uses that issue’s particular timestamps. The separate records cover all intended audit hours, valid classes, each policy’s two selected sets, and intersections and unions for principal comparisons. An empty set has zero total and an undefined mean. The reconstructed binary excesses agree with the original issued prices to an absolute tolerance of 1.2×10⁻¹³ plus a relative tolerance of 2×10⁻¹¹. [Every set and its source-compatible interval](same_set_budgets.csv.gz) · [Annual and total subset budgets](budget_totals.csv.gz) · [Risk maxima, roots, residuals and sort/search work](issue_risk.csv.gz)

## Equal-budget shift choices

Each policy assigned floor(N/10) distinct hours monthly. The A-only plan aimed for a busy A reading. The exclusive plan aimed for exactly one busy direction and chose the direction as well as the hour. The result covers scheduled detections; staffing and safety effects were unobserved.

| Release | Candidate / comparator | Plan | Quota | Measured shifts | Hits | Candidate-only hours | Opposite field on shared hour | Hit gain | Sharp range |
|---|---|---|---|---|---|---|---|---|---|
| delayed | casewise / uniform | a | 1746 | 1746 / 1746 | 1691 / 1703 | 188 | 0 | -12 | [-12, -12] |
| delayed | casewise / uniform | exclusive | 1746 | 1746 / 1746 | 195 / 208 | 157 | 0 | -13 | [-13, -13] |
| delayed | subset_common / hourly_common | a | 1746 | 1746 / 1746 | 1703 / 1703 | 0 | 0 | 0 | [0, 0] |
| delayed | subset_common / hourly_common | exclusive | 1746 | 1746 / 1746 | 205 / 205 | 0 | 0 | 0 | [0, 0] |
| prompt | casewise / uniform | a | 1746 | 1746 / 1746 | 1707 / 1707 | 0 | 0 | 0 | [0, 0] |
| prompt | casewise / uniform | exclusive | 1746 | 1745 / 1745 | 230 / 230 | 22 | 0 | 0 | [0, 0] |
| prompt | subset_common / hourly_common | a | 1746 | 1746 / 1746 | 1707 / 1707 | 0 | 0 | 0 | [0, 0] |
| prompt | subset_common / hourly_common | exclusive | 1746 | 1745 / 1745 | 230 / 230 | 0 | 0 | 0 | [0, 0] |

The loss guarantee compares the two forecasts on a common set of hours. Different shifts can change the number of hits in either direction. [Every original assignment and tie key](schedules.csv.gz) · [Paired switches and hit bounds by period](shift_comparisons.csv.gz) · [Budget-edge ties](schedule_ties.csv.gz)

## All 22 policies

Lower losses rank higher. Competition ranks use the unrounded values on the common valid audit sample. The joint column in the supporting table uses every complete pair in the period. [Loss and calibration tables for all dates, audit dates and non-audit dates](policy_scores.csv.gz) · [All score groups, ten calibration bins, joint marginals and detailed shifts](score_groups.json.gz)

Delayed base led casewise by 138.984 nats (casewise rank 12 of 22). Prompt bank led casewise by 7.738 nats (casewise rank 7 of 22).

| Policy | Delayed loss | Rank | Brier | Expected busy | Prompt loss | Rank | Brier | Expected busy |
|---|---|---|---|---|---|---|---|---|
| base | 1,473.3629 | 1 | 0.09357 | 2,616.0 | 1,402.8347 | 13 | 0.09100 | 2,615.3 |
| root | 1,495.9306 | 2 | 0.09497 | 2,596.9 | 1,527.6332 | 16 | 0.10025 | 2,583.4 |
| month | 1,500.6654 | 3 | 0.09498 | 2,622.4 | 1,478.3532 | 15 | 0.09429 | 2,621.8 |
| unguarded | 1,539.8665 | 4 | 0.09776 | 2,712.9 | 1,377.7700 | 6 | 0.08831 | 2,548.3 |
| immediate | 1,541.0017 | 5 | 0.09808 | 2,600.5 | 1,376.7535 | 5 | 0.08928 | 2,599.1 |
| guarded | 1,542.6263 | 6 | 0.09780 | 2,707.0 | 1,380.8928 | 8 | 0.08824 | 2,542.8 |
| global | 1,594.9914 | 7 | 0.10126 | 2,622.6 | 1,395.2241 | 9 | 0.09017 | 2,650.3 |
| bank | 1,606.2516 | 8 | 0.10163 | 2,657.0 | 1,372.1772 | 1 | 0.08899 | 2,638.0 |
| uniform | 1,608.9424 | 9 | 0.10180 | 2,654.6 | 1,373.1538 | 2 | 0.08904 | 2,638.6 |
| hourly_common | 1,611.0856 | 10 | 0.10197 | 2,652.3 | 1,376.7196 | 3 | 0.08923 | 2,640.7 |
| subset_common | 1,611.0894 | 11 | 0.10197 | 2,652.3 | 1,376.7309 | 4 | 0.08923 | 2,640.7 |
| casewise | 1,612.3466 | 12 | 0.10225 | 2,629.6 | 1,379.9154 | 7 | 0.08944 | 2,643.3 |
| domain_staged | 1,616.8582 | 13 | 0.10202 | 2,613.0 | 1,395.2241 | 9 | 0.09017 | 2,650.3 |
| staged | 1,616.8582 | 13 | 0.10202 | 2,613.0 | 1,395.2241 | 9 | 0.09017 | 2,650.3 |
| pooled | 1,687.1390 | 15 | 0.10817 | 2,610.3 | 1,644.1217 | 18 | 0.10643 | 2,609.7 |
| domain_direct | 1,706.5656 | 16 | 0.10777 | 2,607.4 | 1,395.2241 | 9 | 0.09017 | 2,650.3 |
| direct | 1,706.5656 | 16 | 0.10777 | 2,607.4 | 1,415.2484 | 14 | 0.09083 | 2,653.1 |
| fixed_pair | 1,991.4527 | 18 | 0.12124 | 2,610.8 | 1,577.4256 | 17 | 0.09837 | 2,617.7 |
| fixed_stump | 2,008.5506 | 19 | 0.12294 | 2,616.6 | 1,645.9081 | 19 | 0.10433 | 2,615.9 |
| domain_fixed_pair | 2,069.5374 | 20 | 0.12384 | 2,639.0 | 1,653.0965 | 20 | 0.10291 | 2,621.3 |
| band | 2,109.0592 | 21 | 0.12585 | 2,631.6 | 1,664.5549 | 21 | 0.10404 | 2,617.9 |
| rolling | 3,420.1697 | 22 | 0.26120 | 2,576.0 | 3,305.2015 | 22 | 0.24944 | 2,583.2 |

## Operational cost

One deployable protected path requires the calendar, updating bank, underlying direct growth learner and a single stateless issuing rule. Each of the four protected paths uses the same learning trajectory. The last two columns separate peak Python-visible allocations from incremental transform time. Numeric component peaks in the CSV are upper bounds obtained by summing component maxima.

Each protected full issue price adds this replay’s transform time to the original R25 standalone growth, bank and calendar measurement. Release time uses the original native replay. The two measured component peaks give an upper estimate when added. No historical model was refit for pricing.

| Release | Policy | Issue µs / intended hour | Release µs / intended hour | Peak MB or component upper estimate | Incremental issue µs / hour¹ |
|---|---|---|---|---|---|
| delayed | casewise | 26.687 | 0.668 | 3.089 | 5.720 |
| delayed | uniform | 26.686 | 0.668 | 3.092 | 5.719 |
| delayed | subset_common | 29.192 | 0.668 | 3.102 | 8.225 |
| delayed | hourly_common | 26.793 | 0.668 | 3.092 | 5.826 |
| delayed | domain_direct | 20.967 | 0.668 | 2.838 | 20.407 |
| delayed | bank | 1.337 | 0.595 | 2.664 | 0.000 |
| prompt | casewise | 51.949 | 0.638 | 3.169 | 1.242 |
| prompt | uniform | 51.959 | 0.638 | 3.172 | 1.252 |
| prompt | subset_common | 52.516 | 0.638 | 3.182 | 1.809 |
| prompt | hourly_common | 51.987 | 0.638 | 3.173 | 1.280 |
| prompt | domain_direct | 50.707 | 0.638 | 2.922 | 50.123 |
| prompt | bank | 0.567 | 0.485 | 2.611 | 0.000 |

¹ For a protected rule the increment is just the transform. For a native residual or bank it is the native incremental component. Archive I/O, schedule selection, exact subset reconstruction and score checking are priced or recorded separately. [All 22 policies and timing scopes](costs.csv) · [Schedule ranking](ranking_costs.csv) · [Actual native and transform work](work_counts.csv.gz) · [Archive storage](storage.csv) · [Original numerical commitments](transform_receipt.json)
