# Broadway 2017–18 · allocating protected growth

The allocator and the issue-time menu issued exactly the same direct A probabilities on all 17,516 delayed-clock hours. Their measured audit loss difference was exactly zero on 4,150 observations. The full 4,151-hour audit range is **[0.00000000, 0.00000000] nats**. Every compatible completion gives the same primary gain.

The source and all 22 original forecasts were known when this retrospective comparison was registered. A is the City counter `nb`, B is `sb`, and busy means at least 25 recorded passages per hour. The archive has 17,515 complete pairs among 17,516 intended targets. The audit has 87 measured busy, 4,063 measured quiet and 1 unobserved A readings. Delayed feedback follows two monthly blocks and prompt feedback follows one. [Source custody](../source/CUSTODY.md) · [Registered scoring rules](../OUTCOMES_PROTOCOL.md) · [Reusable original scores](../../../round_26/evaluation/broadway_2017/RESULTS.md)

## What changed in the measured forecasts?

Positive nats mean lower allocator loss. The sharp interval uses both possible outcomes for each missing A reading, with the same outcome for both forecasts. An unmeasured period retains its interval and an undefined empirical price.

| Clock | Period | Measured | Missing | Measured gain | Quiet gain | Busy gain | Full range | Changed A, all hours |
|---|---|---|---|---|---|---|---|---|
| delayed | All | 4150 | 1 | 0.0000000 | 0.0000000 | 0.0000000 | [0.0000000, 0.0000000] | 0 |
| delayed | 2017 | 2086 | 1 | 0.0000000 | 0.0000000 | 0.0000000 | [0.0000000, 0.0000000] | 0 |
| delayed | 2018 | 2064 | 0 | 0.0000000 | 0.0000000 | 0.0000000 | [0.0000000, 0.0000000] | 0 |
| prompt | All | 4150 | 1 | 0.0000000 | 0.0000000 | 0.0000000 | [0.0000000, 0.0000000] | 0 |
| prompt | 2017 | 2086 | 1 | 0.0000000 | 0.0000000 | 0.0000000 | [0.0000000, 0.0000000] | 0 |
| prompt | 2018 | 2064 | 0 | 0.0000000 | 0.0000000 | 0.0000000 | [0.0000000, 0.0000000] | 0 |

Delayed had 0 favorable, 24 measured-zero, 0 adverse and 0 unmeasured months. On 4,150 measured audit hours the direct A probabilities matched exactly.

Prompt had 0 favorable, 24 measured-zero, 0 adverse and 0 unmeasured months. On 4,150 measured audit hours the direct A probabilities matched exactly.

[All 24 monthly and annual primary prices](primary_by_period.csv) · [All 276 pairwise and class-specific sharp gain bounds](paired_gains.csv.gz) · [Absolute raw class loss bounds](absolute_class_bounds.csv.gz) · [Original hourly completion witnesses](bounds_witness.csv.gz)

## Missing-outcome sensitivity

For each count of missing busy hours, the smallest and largest attainable gains sort the hourly differences between a busy and a quiet completion. A count with a negative lower endpoint permits a loss. A positive upper endpoint permits a gain. The table gives the first such count, including zero when appropriate. A dash means no such completion exists.

| Clock | Unknown set | Size | Allocator and menu differ | All quiet, nats | First possible loss | First possible gain | First zero endpoint |
|---|---|---|---|---|---|---|---|
| delayed | all_missing_audit | 1 | 0 | 0.00000000 | — | — | 0 |
| prompt | all_missing_audit | 1 | 0 | 0.00000000 | — | — | 0 |

[Every exact missing-busy count and its two endpoints](missing_cardinality.csv.gz) · [Original missing timestamp commitments](../source/verification.json)

## The grown model’s valuation and what received service

The menu pays for both original forecasts and selects the lower forecast-weighted loss on all intended hours of each issue. The allocator minimizes the same quantity under the top-K budget. Actual binary observations are excluded from this valuation. The field provides no generating-rate oracle.

| Clock | Menu casewise | Menu subset-common | Allocator paths (issues) | Different A hours | Candidate-valued gain over menu | Largest numerical gap bound | Largest repair cost |
|---|---|---|---|---|---|---|---|
| delayed | 24 | 0 | neutral 24 | 0 | 0.00000000 | 0.0000000 | 0.0000000 |
| prompt | 24 | 0 | neutral 24 | 0 | 0.00000000 | 0.0000000 | 0.0000000 |

| Clock | Equal-cap tests passed | Equal-cap tests failed | Repaired issues | Repair steps | Above declared gap target | Fallback reasons and counts |
|---|---|---|---|---|---|---|
| delayed | 0 | 0 | 0 | 0 | 0 | none |
| prompt | 0 | 0 | 0 | 0 | 0 | none |

| Clock | Rule | Bank and growth agree | Full correction | Partial | No move on disagreement | Measured gain over bank | Raw growth gain over bank |
|---|---|---|---|---|---|---|---|
| delayed | allocator | 17516 | 0 | 0 | 0 | 0.00000 | 0.00000 |
| delayed | menu | 17516 | 0 | 0 | 0 | 0.00000 | 0.00000 |
| prompt | allocator | 17516 | 0 | 0 | 0 | 0.00000 | 0.00000 |
| prompt | menu | 17516 | 0 | 0 | 0 | 0.00000 | 0.00000 |

| Clock | Hours | Greater allocator charge | Smaller charge | Equal charge | Extra worst-charge nats | Removed worst-charge nats |
|---|---|---|---|---|---|---|
| delayed | all | 0 | 0 | 17516 | 0.00000 | 0.00000 |
| delayed | audit_valid | 0 | 0 | 4150 | 0.00000 | 0.00000 |
| delayed | audit_missing | 0 | 0 | 1 | 0.00000 | 0.00000 |
| prompt | all | 0 | 0 | 17516 | 0.00000 | 0.00000 |
| prompt | audit_valid | 0 | 0 | 4150 | 0.00000 | 0.00000 |
| prompt | audit_missing | 0 | 0 | 1 | 0.00000 | 0.00000 |

[Monthly reallocation of worst-case charges](allocation_movement.csv) · [All original-issue valuations versus all 24 alternatives](valuation.csv.gz) · [Emitted risks, 75-digit paired objective checks, solver paths and work](issue_risk.csv.gz) · [Service and class exposure](exposure.csv.gz) · [Native field paths](../FIELD_PATHS.md)

## Protection on the same hours

The allowance is ln(1.05) nats per hour for sets with at least K members, where K=max(1, floor(N/10)) on each original issue. For a specified set, add the maximum of the two actual binary excess losses at each selected timestamp. For any set of its size, add the largest prices in that issue. Below K, an exact set can still have a small cost even though the general average guarantee does not apply.

| Clock | Rule | Worst single hour | Largest top-K excess above allowance | Actual valid audit worst | Size-only valid audit worst | Intended audit worst | Observed own excess vs bank | Short valid sets | Empty sets |
|---|---|---|---|---|---|---|---|---|---|
| delayed | allocator | 0.00000000 | -3.26894 | 0.0000 | 0.0000 | 0.0000 | 0.000000 | 1 | 0 |
| delayed | menu | 0.00000000 | -3.26894 | 0.0000 | 0.0000 | 0.0000 | 0.000000 | 1 | 0 |
| prompt | allocator | 0.00000000 | -3.26894 | 0.0000 | 0.0000 | 0.0000 | 0.000000 | 1 | 0 |
| prompt | menu | 0.00000000 | -3.26894 | 0.0000 | 0.0000 | 0.0000 | 0.000000 | 1 | 0 |

| Clock | Rule | Month with short audit | Valid / K | Fixed-set worst | Size-only worst | Allowance × size |
|---|---|---|---|---|---|---|
| delayed | allocator | 2017-12 | 48 / 74 | 0.0000000 | 0.0000000 | 2.3419279 |
| delayed | menu | 2017-12 | 48 / 74 | 0.0000000 | 0.0000000 | 2.3419279 |
| prompt | allocator | 2017-12 | 48 / 74 | 0.0000000 | 0.0000000 | 2.3419279 |
| prompt | menu | 2017-12 | 48 / 74 | 0.0000000 | 0.0000000 | 2.3419279 |

[Min/max fixed-set charges at every size 0 through N](size_envelopes.csv.gz) · [Every actual fixed set, class, schedule union, intersection and difference](same_set_budgets.csv.gz) · [Annual and whole-window budgets](budget_totals.csv.gz)

## Equal-budget shifts

The A-busy plan picks the highest direct A probabilities. The exclusive plan chooses one direction based on the larger exactly-one-direction probability. The quota is floor(N/10) distinct hours per month. Unknown labels preserve both possibilities at an eligible physical timestamp. The loss guarantee on a fixed set does not guarantee more hits across different selections.

| Clock | Plan | Quota | Observed allocator / menu shifts | Observed hits | Allocator-only hours | Opposite direction on shared hours | Hit gain | Sharp range |
|---|---|---|---|---|---|---|---|---|
| delayed | a | 1744 | 1744 / 1744 | 380 / 380 | 0 | 0 | 0 | [0, 0] |
| delayed | exclusive | 1744 | 1744 / 1744 | 530 / 530 | 0 | 0 | 0 | [0, 0] |
| prompt | a | 1744 | 1744 / 1744 | 380 / 380 | 0 | 0 | 0 | [0, 0] |
| prompt | exclusive | 1744 | 1744 / 1744 | 534 / 534 | 0 | 0 | 0 | [0, 0] |

[Every assigned hour, probability, original tie key and direction](schedules.csv.gz) · [All shift comparisons](shift_comparisons.csv.gz) · [Budget-edge ties](schedule_ties.csv.gz)

## Strong controls and operating cost

The lowest delayed audit loss was 185.4335 nats for guarded. In the table, a positive candidate-valued gain means the allocator has lower cross entropy under the grown model than the named alternative. The raw domain_direct forecast may exceed the registered risk budget. Ranks use unrounded absolute measured losses on the same valid audit hours.

| Policy | Delayed audit loss | Rank | Valued gain vs policy | Brier | Prompt audit loss | Rank | Valued gain vs policy | Brier |
|---|---|---|---|---|---|---|---|---|
| guarded | 185.43353 | 1 | +27.783665 | 0.01281 | 186.15982 | 1 | +25.676154 | 0.01278 |
| unguarded | 185.43353 | 1 | +27.783665 | 0.01281 | 186.15982 | 1 | +25.676154 | 0.01278 |
| root | 187.19254 | 3 | +23.751175 | 0.01284 | 190.64903 | 17 | +18.073890 | 0.01307 |
| base | 187.59101 | 4 | +27.299848 | 0.01281 | 187.79154 | 3 | +25.289467 | 0.01278 |
| month | 192.87718 | 5 | +52.361280 | 0.01309 | 192.56941 | 18 | +54.887532 | 0.01307 |
| immediate | 196.11482 | 6 | +19.543272 | 0.01372 | 190.52632 | 16 | +20.122555 | 0.01332 |
| allocator | 197.04826 | 7 | 0.000000 | 0.01372 | 188.13323 | 4 | 0.000000 | 0.01289 |
| menu | 197.04826 | 7 | 0.000000 | 0.01372 | 188.13323 | 4 | 0.000000 | 0.01289 |
| casewise | 197.04826 | 7 | 0.000000 | 0.01372 | 188.13323 | 4 | 0.000000 | 0.01289 |
| uniform | 197.04826 | 7 | 0.000000 | 0.01372 | 188.13323 | 4 | 0.000000 | 0.01289 |
| subset_common | 197.04826 | 7 | 0.000000 | 0.01372 | 188.13323 | 4 | 0.000000 | 0.01289 |
| hourly_common | 197.04826 | 7 | 0.000000 | 0.01372 | 188.13323 | 4 | 0.000000 | 0.01289 |
| domain_direct | 197.04826 | 7 | 0.000000 | 0.01372 | 188.13323 | 4 | 0.000000 | 0.01289 |
| direct | 197.04826 | 7 | 0.000000 | 0.01372 | 188.13323 | 4 | 0.000000 | 0.01289 |
| domain_staged | 197.04826 | 7 | 0.000000 | 0.01372 | 188.13323 | 4 | 0.000000 | 0.01289 |
| staged | 197.04826 | 7 | 0.000000 | 0.01372 | 188.13323 | 4 | 0.000000 | 0.01289 |
| global | 197.04826 | 7 | 0.000000 | 0.01372 | 188.13323 | 4 | 0.000000 | 0.01289 |
| bank | 197.04826 | 7 | 0.000000 | 0.01372 | 188.13323 | 4 | 0.000000 | 0.01289 |
| pooled | 210.18295 | 19 | +69.499240 | 0.01441 | 209.11367 | 23 | +86.029407 | 0.01431 |
| fixed_stump | 220.12722 | 20 | +64.690571 | 0.01568 | 195.29925 | 19 | +23.713463 | 0.01343 |
| fixed_pair | 224.85081 | 21 | +76.160898 | 0.01617 | 200.07643 | 20 | +46.381616 | 0.01408 |
| band | 225.42998 | 22 | +78.475463 | 0.01617 | 202.94949 | 21 | +47.713644 | 0.01426 |
| domain_fixed_pair | 225.82023 | 23 | +77.237604 | 0.01617 | 202.94949 | 21 | +47.713644 | 0.01426 |
| rolling | 441.35473 | 24 | +976.281857 | 0.02066 | 427.91122 | 24 | +987.375139 | 0.02055 |

[Absolute prices, competition ranks and calibration](policy_scores.csv.gz) · [Complete scored groups, joint prices, all calibration bins and all 276 pairs](score_groups.json.gz)

The two standalone estimates add the newly measured issue-only algorithm to one copy of the original calendar, updating bank and growth learner. The menu’s incremental measurement runs both original options. Both rules retain zero bytes between issues. Earlier policies retain their original measurement scopes. The peak allocation sum is a component upper estimate; retrospective score and schedule processing are measured separately.

| Clock | Policy | Full issue µs / hour | Release µs / hour | Increment µs / hour | Peak MB or component upper estimate |
|---|---|---|---|---|---|
| delayed | allocator | 83.121 | 0.819 | 18.277 | 3.061 |
| delayed | menu | 65.116 | 0.819 | 0.271 | 3.090 |
| delayed | casewise | 64.904 | 0.819 | 0.059 | 3.040 |
| delayed | subset_common | 64.901 | 0.819 | 0.057 | 3.040 |
| delayed | domain_direct | 64.845 | 0.819 | 63.040 | 2.967 |
| delayed | bank | 0.557 | 2.319 | 0.000 | 2.659 |
| prompt | allocator | 75.811 | 0.739 | 23.506 | 3.010 |
| prompt | menu | 52.568 | 0.739 | 0.263 | 3.040 |
| prompt | casewise | 52.364 | 0.739 | 0.058 | 2.989 |
| prompt | subset_common | 52.362 | 0.739 | 0.057 | 2.989 |
| prompt | domain_direct | 52.305 | 0.739 | 51.700 | 2.916 |
| prompt | bank | 0.554 | 0.452 | 0.000 | 2.607 |

[All standalone prices and their scopes](costs.csv) · [Native incremental timing](incremental_costs.json) · [Component estimates](allocation_costs.json) · [Ranking work](ranking_costs.csv) · [Solver and assessment work](work_counts.csv.gz) · [Separate archive sizes](storage.csv) · [Issuance receipt](allocation_receipt.json)
