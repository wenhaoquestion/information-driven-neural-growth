# Chief Sealth Trail northbound forecasts, 2017–20

**Primary result unavailable.** The archive supplied no valid northbound reading among 8,615 prescribed audit hours. The audit mask covered 359 local dates. There were zero observed busy targets and zero observed quiet targets. The class contributions, total measured gain and nats per reading are undefined. The sharp unguarded-minus-guarded gain over every completion of these hours is **[0.000, 0.000] nats**. The two issued paths therefore have equal loss under every compatible completion. [Registered estimand and missingness rule](OUTCOMES_PROTOCOL.md)

A busy target required at least 25 directly recorded northbound pedestrian passages in an hour. A calendar-day hash withheld northbound readings from every learner on the same dates. No scored southbound readings reached a learner. The two clocks use identical targets and different release histories. All signed forecast gains use comparator loss minus candidate loss; positive favors the candidate. [Registered score and assignments](OUTCOMES_PROTOCOL.md) · [Counter coverage and validation](source/README.md)

Across all 35,056 target hours the archive supplied 0 usable north readings and 0 usable south readings. North source reasons were absent (29,921), invalid_pedestrian_direction (5,135). A table dash denotes an unavailable measurement. A zero-width interval can still be established by comparing the issued probabilities or assignments on the same physical states. [Source custody and coverage](source/README.md)


## What changed when a split had to beat its parent

Both primary policies search the same candidate set and can serve the same historically fitted unsplit parent. A split review closes on the whole split versus incumbent at ±ln(20), or after four authoritative releases. When the split clears the upper boundary, the guarded arm also requires ln(10) of fresh gain over the fitted parent. If the split is declined, either primary rule can serve the original parent refit when its own gain over the incumbent reaches ln(20). A structural rejection can thus change the forecasts through a refit.

| Clock | Candidate | Comparator | Withheld gain, nats | Busy contribution | Quiet contribution | All-valid north gain | North Δ hits | Exclusive Δ hits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | guarded | unguarded | — | — | — | — | — | — |
| delayed | guarded_no_fallback | unguarded_no_fallback | — | — | — | — | — | — |
| delayed | guarded | guarded_no_fallback | — | — | — | — | — | — |
| delayed | unguarded | unguarded_no_fallback | — | — | — | — | — | — |
| delayed | guarded | previous | — | — | — | — | — | — |
| delayed | guarded | root | — | — | — | — | — | — |
| delayed | guarded | bank | — | — | — | — | — | — |
| delayed | guard × fallback | interaction | — | — | — | — | — | — |
| prompt | guarded | unguarded | — | — | — | — | — | — |
| prompt | guarded_no_fallback | unguarded_no_fallback | — | — | — | — | — | — |
| prompt | guarded | guarded_no_fallback | — | — | — | — | — | — |
| prompt | unguarded | unguarded_no_fallback | — | — | — | — | — | — |
| prompt | guarded | previous | — | — | — | — | — | — |
| prompt | guarded | root | — | — | — | — | — | — |
| prompt | guarded | bank | — | — | — | — | — | — |
| prompt | guard × fallback | interaction | — | — | — | — | — | — |

The interaction is the guard’s gain when fallback is enabled minus its gain when fallback is disabled. Its bounds use one shared outcome for all four paths at each hour. A whole-deployment contrast includes later differences in search history. [All 105 pairwise north gains by class](north_gains.csv) · [Factorial forecast gains and bounds](factorial_north_gains.csv) · [Factorial shift effects](factorial_shift_gains.csv)

## Source coverage and yearly results

| Year | Hours | North known | South known | Both known | North zeros | Audit hours | Valid audit | Audit busy | Audit quiet | Delayed gain | Prompt gain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2017 | 8758 | 0 | 0 | 0 | 0 | 2304 | 0 | 0 | 0 | — | — |
| 2018 | 8758 | 0 | 0 | 0 | 0 | 2111 | 0 | 0 | 0 | — | — |
| 2019 | 8758 | 0 | 0 | 0 | 0 | 1968 | 0 | 0 | 0 | — | — |
| 2020 | 8782 | 0 | 0 | 0 | 0 | 2232 | 0 | 0 | 0 | — | — |

A recorded zero remains a quiet reading. A naturally missing count has neither class. South contributes to joint assessment even though it was administratively hidden from each learner. [Availability by source reason, north/south and month](availability.csv) · [Monthly source states and budgets](coverage.csv)

**Delayed months.** 0 positive, 0 negative, 0 tied, 48 unavailable. Positive months: none. Negative months: none. Unavailable: 2017-01, 2017-02, 2017-03, 2017-04, 2017-05, 2017-06, 2017-07, 2017-08, 2017-09, 2017-10, 2017-11, 2017-12, 2018-01, 2018-02, 2018-03, 2018-04, 2018-05, 2018-06, 2018-07, 2018-08, 2018-09, 2018-10, 2018-11, 2018-12, 2019-01, 2019-02, 2019-03, 2019-04, 2019-05, 2019-06, 2019-07, 2019-08, 2019-09, 2019-10, 2019-11, 2019-12, 2020-01, 2020-02, 2020-03, 2020-04, 2020-05, 2020-06, 2020-07, 2020-08, 2020-09, 2020-10, 2020-11, 2020-12. [All monthly gains and both classes](north_gains.csv)

**Prompt months.** 0 positive, 0 negative, 0 tied, 48 unavailable. Positive months: none. Negative months: none. Unavailable: 2017-01, 2017-02, 2017-03, 2017-04, 2017-05, 2017-06, 2017-07, 2017-08, 2017-09, 2017-10, 2017-11, 2017-12, 2018-01, 2018-02, 2018-03, 2018-04, 2018-05, 2018-06, 2018-07, 2018-08, 2018-09, 2018-10, 2018-11, 2018-12, 2019-01, 2019-02, 2019-03, 2019-04, 2019-05, 2019-06, 2019-07, 2019-08, 2019-09, 2019-10, 2019-11, 2019-12, 2020-01, 2020-02, 2020-03, 2020-04, 2020-05, 2020-06, 2020-07, 2020-08, 2020-09, 2020-10, 2020-11, 2020-12. [All monthly gains and both classes](north_gains.csv)

## Fifteen policies on the same original targets

Lower loss is better. North-only shifts earn a hit whenever north is busy. Exclusive shifts require exactly one direction to be busy and the observer assigned to that direction. The hit columns use known north outcomes and complete pairs, respectively. The full ranges in the CSV retain further information from partial readings.

| Policy | D raw audit loss range | P raw audit loss range | D all-north loss range | D joint loss range | D raw north hits | D raw exclusive hits |
| --- | --- | --- | --- | --- | --- | --- |
| guarded | [5.7, 69,834.5] | [5.7, 69,834.5] | [22.1, 286,027.8] | [2,196.9, 324,330.1] | [0, 3,490] | [0, 3,490] |
| unguarded | [5.7, 69,834.5] | [5.7, 69,834.5] | [22.1, 286,027.8] | [2,196.9, 324,330.1] | [0, 3,490] | [0, 3,490] |
| guarded_no_fallback | [5.7, 69,834.5] | [5.7, 69,834.5] | [22.1, 286,027.8] | [2,196.9, 324,330.1] | [0, 3,490] | [0, 3,490] |
| unguarded_no_fallback | [5.7, 69,834.5] | [5.7, 69,834.5] | [22.1, 286,027.8] | [2,196.9, 324,330.1] | [0, 3,490] | [0, 3,490] |
| previous | [5.7, 69,834.5] | [5.7, 69,834.5] | [22.1, 286,027.8] | [2,196.9, 324,330.1] | [0, 3,490] | [0, 3,490] |
| root | [5.7, 69,834.5] | [5.7, 69,834.5] | [22.1, 286,027.8] | [2,196.9, 324,330.1] | [0, 3,490] | [0, 3,490] |
| immediate | [5.7, 69,834.5] | [5.7, 69,834.5] | [22.1, 286,027.8] | [2,196.9, 324,330.1] | [0, 3,490] | [0, 3,490] |
| warm_root | [5.7, 69,834.5] | [5.7, 69,834.5] | [22.1, 286,027.8] | [2,196.9, 324,330.1] | [0, 3,490] | [0, 3,490] |
| warm_tree | [5.7, 69,834.5] | [5.7, 69,834.5] | [22.1, 286,027.8] | [2,196.9, 324,330.1] | [0, 3,490] | [0, 3,490] |
| topology | [5.7, 69,834.5] | [5.7, 69,834.5] | [22.1, 286,027.8] | [2,196.9, 324,330.1] | [0, 3,490] | [0, 3,490] |
| bank | [30.1, 55,470.9] | [30.1, 55,470.9] | [116.5, 227,571.7] | [2,291.3, 265,874.0] | [0, 3,490] | [0, 3,490] |
| base | [25.5, 56,931.8] | [25.5, 56,931.8] | [98.6, 233,520.4] | [2,273.5, 271,822.6] | [0, 3,490] | [0, 3,490] |
| pooled | [46.0, 47,338.9] | [46.0, 47,338.9] | [182.1, 193,484.5] | [2,356.9, 231,786.7] | [0, 3,490] | [0, 3,490] |
| month | [34.0, 52,347.1] | [34.0, 52,347.1] | [133.3, 214,350.7] | [2,308.1, 252,652.9] | [0, 3,490] | [0, 3,490] |
| rolling | [5,971.5, 5,971.5] | [5,971.5, 5,971.5] | [24,299.0, 24,299.0] | [26,144.6, 144,818.5] | [0, 3,490] | [0, 3,490] |

All measured raw scores and coverage rates in this table are unavailable. These columns give each policy’s individually attainable extremes, in nats or hits as labeled. A difference of individual endpoints generally fails to give the paired bound.

D is two-block delayed feedback and P is one-block prompt feedback. The fixed stump bank, immediate grower, warm controls, single root and updating quarter, pooled, month and rolling calendars all face the same withheld dates. [Full scores, rates, classes and bounds](north_scores.csv) · [Joint scores](joint_scores.csv) · [Every plan’s hit exposure and identification bounds](shift_coverage.csv)

**Delayed unchanged forecasts.** guarded, unguarded, guarded_no_fallback, unguarded_no_fallback, previous, root, immediate, warm_root, warm_tree, topology shared the guarded model’s exact north probabilities on every issued hour. For those paths, the paired direct gain is zero under every compatible label sequence. The raw loss of each individual path remains unmeasured.

**Delayed controls.** No empirical predictor ranking is available. The ranges below identify which comparisons can change sign with the unseen outcomes.

| Comparator (positive favors guarded) | Different issued north probabilities | Observed gain | Full audit gain, nats | Full north Δ hits | Full exclusive Δ hits |
| --- | --- | --- | --- | --- | --- |
| unguarded | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| guarded_no_fallback | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| unguarded_no_fallback | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| previous | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| root | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| immediate | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| warm_root | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| warm_tree | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| topology | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| bank | 35056 | — | [-14,363.60, 24.42] | [-713, 713] | [-193, 193] |
| base | 35056 | — | [-12,902.70, 19.80] | [0, 0] | [-130, 130] |
| pooled | 35056 | — | [-22,495.60, 40.25] | [-1,288, 1,288] | [-101, 101] |
| month | 35056 | — | [-17,498.67, 39.51] | [-915, 915] | [-211, 211] |
| rolling | 35056 | — | [-63,863.08, 5,965.75] | [-2,596, 2,596] | [-3,490, 3,490] |

**Prompt unchanged forecasts.** guarded, unguarded, guarded_no_fallback, unguarded_no_fallback, previous, root, immediate, warm_root, warm_tree, topology shared the guarded model’s exact north probabilities on every issued hour. For those paths, the paired direct gain is zero under every compatible label sequence. The raw loss of each individual path remains unmeasured.

**Prompt controls.** No empirical predictor ranking is available. The ranges below identify which comparisons can change sign with the unseen outcomes.

| Comparator (positive favors guarded) | Different issued north probabilities | Observed gain | Full audit gain, nats | Full north Δ hits | Full exclusive Δ hits |
| --- | --- | --- | --- | --- | --- |
| unguarded | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| guarded_no_fallback | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| unguarded_no_fallback | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| previous | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| root | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| immediate | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| warm_root | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| warm_tree | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| topology | 0 | — | [0.00, 0.00] | [0, 0] | [0, 0] |
| bank | 35056 | — | [-14,363.60, 24.42] | [-713, 713] | [-193, 193] |
| base | 35056 | — | [-12,902.70, 19.80] | [0, 0] | [-130, 130] |
| pooled | 35056 | — | [-22,495.60, 40.25] | [-1,288, 1,288] | [-101, 101] |
| month | 35056 | — | [-17,498.67, 39.51] | [-915, 915] | [-211, 211] |
| rolling | 35056 | — | [-63,863.08, 5,965.75] | [-2,596, 2,596] | [-3,490, 3,490] |

## Which shifts changed?

| Clock | Period | Plan | Shifts/path | Identical slot | Reversed on shared hour | Hours unique to each | Reversal Δ | Changed-hour Δ | Observed Δ hits | Full Δ range |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | All | north | 3490 | 3490 | 0 | 0 | +0 | +0 | — | [0, 0] |
| delayed | All | exclusive | 3490 | 3490 | 0 | 0 | +0 | +0 | — | [0, 0] |
| delayed | 2017 | north | 872 | 872 | 0 | 0 | +0 | +0 | — | [0, 0] |
| delayed | 2017 | exclusive | 872 | 872 | 0 | 0 | +0 | +0 | — | [0, 0] |
| delayed | 2018 | north | 872 | 872 | 0 | 0 | +0 | +0 | — | [0, 0] |
| delayed | 2018 | exclusive | 872 | 872 | 0 | 0 | +0 | +0 | — | [0, 0] |
| delayed | 2019 | north | 872 | 872 | 0 | 0 | +0 | +0 | — | [0, 0] |
| delayed | 2019 | exclusive | 872 | 872 | 0 | 0 | +0 | +0 | — | [0, 0] |
| delayed | 2020 | north | 874 | 874 | 0 | 0 | +0 | +0 | — | [0, 0] |
| delayed | 2020 | exclusive | 874 | 874 | 0 | 0 | +0 | +0 | — | [0, 0] |
| prompt | All | north | 3490 | 3490 | 0 | 0 | +0 | +0 | — | [0, 0] |
| prompt | All | exclusive | 3490 | 3490 | 0 | 0 | +0 | +0 | — | [0, 0] |
| prompt | 2017 | north | 872 | 872 | 0 | 0 | +0 | +0 | — | [0, 0] |
| prompt | 2017 | exclusive | 872 | 872 | 0 | 0 | +0 | +0 | — | [0, 0] |
| prompt | 2018 | north | 872 | 872 | 0 | 0 | +0 | +0 | — | [0, 0] |
| prompt | 2018 | exclusive | 872 | 872 | 0 | 0 | +0 | +0 | — | [0, 0] |
| prompt | 2019 | north | 872 | 872 | 0 | 0 | +0 | +0 | — | [0, 0] |
| prompt | 2019 | exclusive | 872 | 872 | 0 | 0 | +0 | +0 | — | [0, 0] |
| prompt | 2020 | north | 874 | 874 | 0 | 0 | +0 | +0 | — | [0, 0] |
| prompt | 2020 | exclusive | 874 | 874 | 0 | 0 | +0 | +0 | — | [0, 0] |

Each month supplied floor(H/10) shifts for H intended hours, with at most one direction on each hour. Both plans in a comparison see the same unknown physical state, allowing identical choices to cancel on missing hours. The archive evaluates planned observation coverage; it contains no staffed counterfactual. [Original assignments](schedule.csv.gz) · [Every policy’s decision on every physical hour](shift_choices.csv.gz) · [All paired shifts and bounds](shift_gains.csv) · [Directional contributions](directional_shift_gains.csv) · [Extremizing states](bounds_witness.csv.gz)

**Delayed joint score.** With no complete pair, the measured joint gain is unavailable. Over all intended hours the sharp range was [0.000, 0.000]. All within-clock forecast paths preserved the same south conditional on north; the checked maximum absolute four-state discrepancy for the primary pair was 0 nats. [All joint gains](joint_gains.csv)

**Prompt joint score.** With no complete pair, the measured joint gain is unavailable. Over all intended hours the sharp range was [0.000, 0.000]. All within-clock forecast paths preserved the same south conditional on north; the checked maximum absolute four-state discrepancy for the primary pair was 0 nats. [All joint gains](joint_gains.csv)

## Changes in service and deployment costs

| Clock | Policy | Reviews | Scored rankings | Splits served | Fallbacks served | Ordinary refits | Merges | Months with distinct leaf offsets | Terminal upper crossings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | guarded | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | unguarded | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | guarded_no_fallback | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | unguarded_no_fallback | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | previous | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | root | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | immediate | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | guarded | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | unguarded | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | guarded_no_fallback | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | unguarded_no_fallback | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | previous | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | root | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | immediate | 0 | 48 | 0 | 0 | 0 | 0 | 0 | 0 |

A closed review has service only if a later original issue actually used its chosen tree. When no review occurred, first-service loss and the gain attributable to a parent test are unavailable. [All reviews](review_service.csv) · [Prospective stages](stage_service.csv) · [Served trees](state_runs.csv) · [Same-history candidate, incumbent and parent](split_parent.csv) · [Eligible support](fit_support.csv)

Neither primary path nominated a split, reached a structural close, invoked a fallback, or first served a proposed change on either clock. The original exposure count for each of those events is zero. The unavailable first-service comparison cannot distinguish a useful rejection from a missed split. [Support for every searched proposal](fit_support.csv)

[Review, fallback and first-service audit](MECHANISM.md) follows each proposal through closure, actual service or terminal qualification. It distinguishes decisions the opposite rule would have made on the same original review from those reached later on different histories.

| Policy | D first scored issue ms | D issue µs/hour | D release µs/hour | P issue µs/hour | P release µs/hour | D numeric peak upper MiB | D traced peak MiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| guarded | 6.11 | 0.673 | 0.151 | 0.705 | 0.159 | 1.776 | 12.750 |
| unguarded | 5.94 | 0.830 | 0.164 | 0.668 | 0.149 | 1.776 | 12.751 |
| guarded_no_fallback | 5.85 | 0.805 | 0.165 | 0.693 | 0.169 | 1.776 | 12.751 |
| unguarded_no_fallback | 6.03 | 0.774 | 0.167 | 0.692 | 0.157 | 1.776 | 12.750 |
| previous | 5.93 | 0.677 | 0.174 | 0.687 | 0.157 | 1.776 | 12.751 |
| root | 5.95 | 0.844 | 0.184 | 0.664 | 0.178 | 1.776 | 12.752 |
| immediate | 6.11 | 0.843 | 0.159 | 0.716 | 0.191 | 1.776 | 12.752 |
| warm_root | 5.56 | 0.412 | 0.149 | 0.417 | 0.146 | 1.776 | 12.751 |
| warm_tree | 8.81 | 0.953 | 0.266 | 0.491 | 0.137 | 1.776 | 12.750 |
| topology | 8.53 | 0.863 | 0.259 | 0.816 | 0.215 | 1.776 | 12.757 |
| bank | 0.43 | 0.635 | 0.243 | 0.599 | 0.242 | 0.278 | 2.328 |
| base | 0.06 | 0.094 | 0.053 | 0.099 | 0.053 | 0.018 | 0.146 |
| pooled | 0.07 | 0.105 | 0.116 | 0.106 | 0.053 | 0.014 | 0.183 |
| month | 0.07 | 0.122 | 0.070 | 0.119 | 0.061 | 0.027 | 0.197 |
| rolling | 0.06 | 0.356 | 0.073 | 0.102 | 0.046 | 0.012 | 0.182 |

Three reordered standalone replays reproduced the original probability digests. First assessed issue time includes warm commissioning. Release time includes terminal settlement. A separate traced pass measures Python-visible allocations. Adding head and calendar state maxima gives an upper bound on simultaneous numeric state. Model, schedule and assessor work have different scopes. [All native work, parent forecasts, decision counters, commissioning and state](costs.csv) · [Separate schedule sorts and common tie hashes](schedule_costs.csv) · [Measured standalone deployments](standalone_costs.json)

| Clock | Path | New operating parent forecasts | New audit parent forecasts | New operating parent loss rows | New audit parent loss rows | Incremental subtractions | Operating dispositions | Assessor dispositions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | guarded | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | unguarded | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | guarded_no_fallback | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | unguarded_no_fallback | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| delayed | previous | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | guarded | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | unguarded | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | guarded_no_fallback | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | unguarded_no_fallback | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| prompt | previous | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Reusing an existing parent forecast can require less new work than the number of nominal parent comparisons suggests. These realized counters separate the deployed rule from the extra alternatives archived for assessment. The full pricing table also includes warm/cut work, bytes, bank contractions and first-service comparisons. A replay with no structural reviews can price the ongoing model but cannot measure the runtime effect of adjudicating an actual additional hurdle. [Audit file sizes outside learner state](audit_storage.json)

Rebuild this report after original scoring, structural analysis and native pricing.

```sh
python3 -B research/growth_coordination_20261120/round_22/evaluation/make_report.py
```

[Original label-free forecasts with exact north probabilities](panels.csv.gz) · [Original execution receipt](execution_receipt.json) · [All numerical outcomes](results.json)
