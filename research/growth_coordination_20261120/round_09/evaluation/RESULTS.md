# Search duration and pair filtering on four historical deployments

Early rejection reduced cumulative log loss on 1 of four archives with the raw dictionary (Italian CO) and on 2 with the filtered dictionary (I-94, Jersey City). Holding the duration fixed, filtering improved 1 of four 64-visit comparisons and 2 of four early-rejection comparisons. The preidentified strongest earlier head beat every growing policy on 4 of four streams. These are paired historical replays of 84,738 forecast hours. [Registration](PROTOCOL.md) · [Full numerical results](results.json)

## Predictive loss

Cumulative natural-log loss uses the issued pre-label logits. Smaller values are better. Raw 64 and the three current fixed heads reproduced their round-eight probabilities and logits row by row. Earlier controls use their original forecast records. [Forecast ledgers](ledgers/) · [Earlier control provenance](../../round_08/evaluation/RESULTS.md)

| Policy | I-94 | Beijing | Jersey City | Italian CO |
| --- | --- | --- | --- | --- |
| Raw 64 | 1,865.01 | 7,261.98 | 2,302.36 | 1,317.15 |
| Raw early | 1,865.81 | 7,262.42 | 2,302.47 | 1,317.13 |
| Filtered 64 | 1,865.61 | 7,261.17 | 2,302.48 | 1,317.68 |
| Filtered early | 1,865.33 | 7,263.13 | 2,301.21 | 1,317.88 |
| Main effects only | 1,865.54 | 7,261.57 | 2,302.27 | 1,317.33 |
| Warm-selected four pairs | 1,843.39 | 7,306.13 | 2,320.85 | 1,346.14 |
| All 990 pairs | 6,682.42 | 21,859.26 | 7,695.64 | 6,267.56 |
| FTRL baseline | 1,867.57 | 7,083.10 | 2,295.47 | 1,292.07 |
| Fixed four-bit additive | 1,849.78 | 7,051.18 | 2,310.42 | 1,294.94 |
| Fixed three-feature bank | 1,863.91 | 7,070.43 | 2,313.33 | 1,284.27 |
| Fixed four-feature bank | 1,863.49 | 7,071.24 | 2,313.28 | 1,284.38 |
| Fixed full feature bank | 1,862.95 | 7,049.34 | 2,284.27 | 1,269.10 |
| Fixed three-feature bank with sharing | 1,860.58 | 7,066.49 | 2,299.90 | 1,282.63 |
| Fixed four-feature bank with sharing | 1,860.88 | 7,067.93 | 2,299.59 | 1,282.81 |
| Fixed full feature bank with sharing | 1,862.76 | 7,040.54 | 2,266.27 | 1,267.46 |
| Dense search with sharing | 1,851.95 | 7,015.82 | 2,279.14 | 1,283.00 |
| Square search with sharing | 1,852.43 | 7,023.44 | 2,278.68 | 1,283.00 |
| Dense search with common sharing clock | 1,851.65 | 7,015.50 | 2,279.16 | 1,282.93 |

Each contrast below is cumulative nats followed by nats per 1,000 scored hours in parentheses. A negative sign favors the first policy in the column. The interaction subtracts the raw duration contrast from the filtered duration contrast.

| Stream (hours) | Early − 64, raw | Early − 64, filtered | Filtered − raw, 64 | Filtered − raw, early | Interaction |
| --- | --- | --- | --- | --- | --- |
| I-94 (23,084) | +0.80 (+0.035) | -0.28 (-0.012) | +0.60 (+0.026) | -0.47 (-0.021) | -1.08 (-0.047) |
| Beijing (39,724) | +0.44 (+0.011) | +1.95 (+0.049) | -0.80 (-0.020) | +0.71 (+0.018) | +1.51 (+0.038) |
| Jersey City (17,516) | +0.10 (+0.006) | -1.27 (-0.073) | +0.11 (+0.006) | -1.26 (-0.072) | -1.37 (-0.078) |
| Italian CO (4,414) | -0.03 (-0.006) | +0.20 (+0.046) | +0.52 (+0.119) | +0.75 (+0.171) | +0.23 (+0.052) |

The preidentified historical comparator is the four-bit additive model on I-94, dense common-clock search in Beijing, and the full feature bank with sharing in Jersey City and Italy. Each value below is growth minus its comparator in nats per 1,000 hours. The monthly counts include all calendar months in each deployment. [Monthly and route totals](results.json)

| Stream | Policy | vs main | vs fixed four | vs full pairs | vs earlier best | Months early beat 64 |
| --- | --- | --- | --- | --- | --- | --- |
| I-94 | Raw 64 | -0.023 | +0.936 | -208.690 | +0.660 | — |
| I-94 | Raw early | +0.011 | +0.971 | -208.656 | +0.694 | 9/33 |
| I-94 | Filtered 64 | +0.003 | +0.963 | -208.664 | +0.686 | — |
| I-94 | Filtered early | -0.009 | +0.951 | -208.676 | +0.674 | 15/33 |
| Beijing | Raw 64 | +0.010 | -1.111 | -367.468 | +6.205 | — |
| Beijing | Raw early | +0.021 | -1.100 | -367.457 | +6.216 | 17/57 |
| Beijing | Filtered 64 | -0.010 | -1.132 | -367.488 | +6.185 | — |
| Beijing | Filtered early | +0.039 | -1.083 | -367.439 | +6.234 | 14/57 |
| Jersey City | Raw 64 | +0.005 | -1.055 | -307.905 | +2.060 | — |
| Jersey City | Raw early | +0.011 | -1.049 | -307.900 | +2.066 | 7/24 |
| Jersey City | Filtered 64 | +0.011 | -1.049 | -307.899 | +2.067 | — |
| Jersey City | Filtered early | -0.061 | -1.121 | -307.972 | +1.994 | 10/24 |
| Italian CO | Raw 64 | -0.040 | -6.567 | -1121.524 | +11.259 | — |
| Italian CO | Raw early | -0.046 | -6.573 | -1121.530 | +11.253 | 1/8 |
| Italian CO | Filtered 64 | +0.078 | -6.448 | -1121.406 | +11.377 | — |
| Italian CO | Filtered early | +0.124 | -6.402 | -1121.360 | +11.423 | 3/8 |

## What the search reached

Each route starts with the same learned main effects. Every eligible probe pays for five offset predictions and evidence updates per observation. On visits 8–63, early rejection closes the probe when the average cumulative likelihood ratio of the four nonzero offsets is ≤1/16. All policies require 64 observations and five-offset average likelihood ratio ≥10 to admit. A closing label can only affect later forecasts. The 64-visit rules perform zero early threshold checks. [Thresholds and cost rules](PROTOCOL.md)

Distinct IDs are unions across routes. Completed tests include early abandonments, full rejections and admissions. Open probes/visits give their count and total observed unfinished visits. The last column counts skipped resident visits and visits after reaching capacity.

| Stream | Policy | Probe visits | Served pair products | Distinct IDs started/completed | Closed tests | Early exits (% closed) | Full rejections | Open probes/visits | Early checks | Skip/stopped visits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| I-94 | Raw 64 | 23,084 | 17,293 | 120/119 | 357 | 0 (0.0%) | 354 | 6/236 | 0 | 0/0 |
| I-94 | Raw early | 23,084 | 13,780 | 120/119 | 359 | 11 (3.1%) | 346 | 6/277 | 20,181 | 0/0 |
| I-94 | Filtered 64 | 23,084 | 7,970 | 262/257 | 357 | 0 (0.0%) | 355 | 6/236 | 0 | 0/0 |
| I-94 | Filtered early | 23,084 | 6,184 | 264/259 | 359 | 11 (3.1%) | 347 | 6/249 | 20,181 | 0/0 |
| Beijing | Raw 64 | 39,724 | 22,609 | 276/275 | 619 | 0 (0.0%) | 617 | 5/108 | 0 | 0/0 |
| Beijing | Raw early | 39,724 | 16,901 | 276/275 | 694 | 196 (28.2%) | 497 | 5/174 | 34,335 | 0/0 |
| Beijing | Filtered 64 | 39,724 | 27,655 | 299/298 | 619 | 0 (0.0%) | 615 | 5/108 | 0 | 0/0 |
| Beijing | Filtered early | 39,724 | 26,466 | 304/303 | 693 | 191 (27.6%) | 498 | 4/107 | 34,351 | 0/0 |
| Jersey City | Raw 64 | 17,516 | 4,426 | 139/138 | 271 | 0 (0.0%) | 269 | 7/172 | 0 | 0/0 |
| Jersey City | Raw early | 17,516 | 4,411 | 139/138 | 283 | 38 (13.4%) | 243 | 7/201 | 15,242 | 0/0 |
| Jersey City | Filtered 64 | 17,516 | 919 | 181/178 | 271 | 0 (0.0%) | 270 | 7/172 | 0 | 0/0 |
| Jersey City | Filtered early | 17,516 | 1,431 | 190/186 | 282 | 39 (13.8%) | 241 | 7/196 | 15,251 | 0/0 |
| Italian CO | Raw 64 | 4,414 | 295 | 29/28 | 66 | 0 (0.0%) | 65 | 6/190 | 0 | 0/0 |
| Italian CO | Raw early | 4,414 | 303 | 38/37 | 76 | 33 (43.4%) | 41 | 6/135 | 3,801 | 0/0 |
| Italian CO | Filtered 64 | 4,414 | 1,705 | 54/49 | 66 | 0 (0.0%) | 64 | 6/190 | 0 | 0/0 |
| Italian CO | Filtered early | 4,414 | 652 | 62/57 | 74 | 24 (32.4%) | 49 | 6/176 | 3,808 | 0/0 |

Across 84,738 forecast hours each policy evaluated one shadow per row, for 423,690 offset forecasts and as many evidence updates. Raw early closed 1,412 tests versus 1,313 for raw 64. Filtered early closed 1,408 versus 1,313 for filtered 64. Advancing after rejection increased candidate coverage, while each early arm performed more than 73,500 extra threshold checks. Early rejection took longer per forecast-plus-update on every archive under both dictionaries. [Costs and timing](costs.csv)

## Which admissions added a direction?

A pair was attainable for immediate admission when the policy actually reached visit 64 on its test. The first count below includes distinct route–pair combinations that reached this point and were outside that route’s original main-effect span. For admissions, exact rank is recalculated against the main effects and all earlier additions in order. Positive ablation loss means including that coefficient increased cumulative loss on the subsequent forecasts when all other fitted weights were held fixed. The archive supplies no ground-truth interaction labels. Redundancy, no later measured effect and positive ablation loss are separate proxies and may overlap. [Exact filter cross-check](filter_crosscheck.json) · [Exact incremental rank implementation](filtering.py)

| Stream | Policy | Attainable novel pairs | Filled/slots | Rank gains | Dependent fills | No later effect ≥10⁻¹² | Positive ablation loss | Visits to first effect ≥10⁻¹² |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| I-94 | Raw 64 | 80 | 3/24 | 0 | 3 | 0 | 2 | 2 |
| I-94 | Raw early | 80 | 2/24 | 0 | 2 | 0 | 2 | 2 |
| I-94 | Filtered 64 | 357 | 2/24 | 2 | 0 | 0 | 1 | 2 |
| I-94 | Filtered early | 348 | 1/24 | 1 | 0 | 0 | 1 | 2 |
| Beijing | Raw 64 | 215 | 2/20 | 0 | 2 | 0 | 2 | 2 |
| Beijing | Raw early | 180 | 1/20 | 0 | 1 | 0 | 1 | 2 |
| Beijing | Filtered 64 | 619 | 4/20 | 4 | 0 | 0 | 2 | 2 |
| Beijing | Filtered early | 502 | 4/20 | 4 | 0 | 0 | 3 | 2 |
| Jersey City | Raw 64 | 63 | 2/28 | 1 | 1 | 0 | 2 | 2 |
| Jersey City | Raw early | 63 | 2/28 | 1 | 1 | 0 | 2 | 2 |
| Jersey City | Filtered 64 | 271 | 1/28 | 1 | 0 | 0 | 1 | 2 |
| Jersey City | Filtered early | 243 | 2/28 | 2 | 0 | 0 | 1 | 2 |
| Italian CO | Raw 64 | 0 | 1/24 | 0 | 1 | 0 | 0 | 2 |
| Italian CO | Raw early | 0 | 2/24 | 0 | 2 | 0 | 0 | 2 |
| Italian CO | Filtered 64 | 66 | 2/24 | 2 | 0 | 0 | 2 | 2 |
| Italian CO | Filtered early | 50 | 1/24 | 1 | 0 | 0 | 1 | 2 |

Across the two raw policies, 2 of 15 admissions added a direction. Across the two filtered policies, all 17 did. Every one of the 32 policy-specific additions first trained on its next route visit and produced a probability change of at least 10⁻¹² on the second. Twelve of the 17 filtered additions increased loss relative to zeroing that coefficient on subsequent forecasts. One reached direction can therefore have an adverse measured contribution. The event ledger supplies every pair, route, threshold, timestamp, remaining visits and signed ablation difference. [All admissions](admissions.csv)

## Commissioning, memory and execution time

Each static filter evaluates all 990 pairs across the 7,776 feasible grid inputs, costing 7,698,240 grid products per archive. The four routers retained 6,075 of 23,760 route–pair combinations with zero ambiguous classifications. The independent integer check agreed with every decision. Filter construction includes routing, numerical projection, exact checks and list creation. Each filtered policy below pays the full construction time as a standalone policy. [Filter receipt](filter_crosscheck.json) · [All cost fields](costs.csv)

| Stream | Policy | Pair coefficients | All parameters | Retained/peak state B | Dictionary B within state | Commission s, head + filter | Forecast µs | Update µs | Total µs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| I-94 | Raw 64 | 3 | 279 | 2,568/2,568 | 0 | 0.167 + 0.000 | 16.70 | 13.26 | 29.95 |
| I-94 | Raw early | 2 | 278 | 2,544/2,544 | 0 | 0.169 + 0.000 | 16.28 | 14.73 | 31.02 |
| I-94 | Filtered 64 | 2 | 278 | 24,240/24,240 | 21,696 | 0.169 + 0.156 | 16.64 | 12.95 | 29.69 |
| I-94 | Filtered early | 1 | 277 | 24,216/24,216 | 21,696 | 0.169 + 0.156 | 16.14 | 14.33 | 30.47 |
| I-94 | Main effects only | 0 | 276 | 2,256/2,256 | 0 | 0.167 + 0.000 | 10.19 | 9.72 | 19.91 |
| I-94 | Warm-selected four pairs | 24 | 300 | 2,832/2,832 | 0 | 0.817 + 0.000 | 10.95 | 10.38 | 21.33 |
| I-94 | All 990 pairs | 5940 | 6216 | 144,816/144,816 | 0 | 0.323 + 0.000 | 17.00 | 11.37 | 28.37 |
| Beijing | Raw 64 | 2 | 232 | 2,128/2,128 | 0 | 0.020 + 0.000 | 16.73 | 13.27 | 30.00 |
| Beijing | Raw early | 1 | 231 | 2,104/2,104 | 0 | 0.020 + 0.000 | 16.27 | 14.52 | 30.79 |
| Beijing | Filtered 64 | 4 | 234 | 32,944/32,944 | 30,768 | 0.022 + 0.157 | 16.77 | 13.50 | 30.26 |
| Beijing | Filtered early | 4 | 234 | 32,944/32,944 | 30,768 | 0.022 + 0.157 | 16.40 | 14.84 | 31.25 |
| Beijing | Main effects only | 0 | 230 | 1,880/1,880 | 0 | 0.020 + 0.000 | 10.07 | 9.66 | 19.73 |
| Beijing | Warm-selected four pairs | 20 | 250 | 2,360/2,360 | 0 | 0.096 + 0.000 | 11.02 | 10.41 | 21.43 |
| Beijing | All 990 pairs | 4950 | 5180 | 120,680/120,680 | 0 | 0.038 + 0.000 | 16.99 | 11.40 | 28.39 |
| Jersey City | Raw 64 | 2 | 324 | 2,960/2,960 | 0 | 0.171 + 0.000 | 16.43 | 12.75 | 29.16 |
| Jersey City | Raw early | 2 | 324 | 2,960/2,960 | 0 | 0.170 + 0.000 | 16.02 | 14.17 | 30.19 |
| Jersey City | Filtered 64 | 1 | 323 | 26,824/26,824 | 23,888 | 0.173 + 0.167 | 16.37 | 12.70 | 29.07 |
| Jersey City | Filtered early | 2 | 324 | 26,848/26,848 | 23,888 | 0.172 + 0.167 | 16.05 | 14.21 | 30.26 |
| Jersey City | Main effects only | 0 | 322 | 2,632/2,632 | 0 | 0.170 + 0.000 | 10.08 | 9.59 | 19.67 |
| Jersey City | Warm-selected four pairs | 28 | 350 | 3,304/3,304 | 0 | 0.819 + 0.000 | 11.11 | 10.38 | 21.47 |
| Jersey City | All 990 pairs | 6930 | 7252 | 168,952/168,952 | 0 | 0.328 + 0.000 | 17.03 | 11.34 | 28.37 |
| Italian CO | Raw 64 | 1 | 277 | 2,520/2,520 | 0 | 0.032 + 0.000 | 16.48 | 12.62 | 29.10 |
| Italian CO | Raw early | 2 | 278 | 2,544/2,544 | 0 | 0.031 + 0.000 | 15.97 | 14.11 | 30.08 |
| Italian CO | Filtered 64 | 2 | 278 | 23,392/23,392 | 20,848 | 0.033 + 0.154 | 16.40 | 13.16 | 29.56 |
| Italian CO | Filtered early | 1 | 277 | 23,368/23,368 | 20,848 | 0.033 + 0.154 | 16.02 | 14.20 | 30.23 |
| Italian CO | Main effects only | 0 | 276 | 2,256/2,256 | 0 | 0.032 + 0.000 | 9.92 | 9.65 | 19.56 |
| Italian CO | Warm-selected four pairs | 24 | 300 | 2,832/2,832 | 0 | 0.154 + 0.000 | 11.10 | 10.45 | 21.49 |
| Italian CO | All 990 pairs | 5940 | 6216 | 144,816/144,816 | 0 | 0.060 + 0.000 | 17.03 | 11.45 | 28.48 |

Head times are three-pass medians in rotated order. Total time is the median of each pass’s forecast plus update time. The separate traced filter pass includes grid, temporary allocations, receipt and index buffers. Its peak allocations were I-94 11.01 MiB, Beijing 8.57 MiB, Jersey City 7.46 MiB, Italian CO 10.84 MiB. The supervised fixed-four control first screens all 990 products on every warm row, evaluates five actual offset likelihoods using sign symmetry, makes 4,950 logical evidence updates per row, then refits from scratch. The full model trains all 990 pair coefficients from its first warm example. [Warm and deployment work](costs.csv) · [Timing passes](timing.json)

## Descriptive alerts at probability 0.5

Each cell gives false alarms / misses. Log loss remains the registered primary outcome. Compared with filtered 64, filtered early produced two fewer missed I-94 alerts at the same false-alarm count. In Italy the same change added two misses and left false alarms unchanged.

| Stream | Raw 64 | Raw early | Filtered 64 | Filtered early | Fixed four pairs | Earlier best |
| --- | --- | --- | --- | --- | --- | --- |
| I-94 | 359 / 305 | 359 / 303 | 358 / 303 | 358 / 301 | 348 / 294 | 348 / 318 |
| Beijing | 1,307 / 1,215 | 1,305 / 1,216 | 1,305 / 1,215 | 1,302 / 1,216 | 1,317 / 1,213 | 1,182 / 1,234 |
| Jersey City | 474 / 419 | 475 / 419 | 474 / 418 | 473 / 417 | 474 / 416 | 433 / 444 |
| Italian CO | 296 / 253 | 296 / 253 | 296 / 252 | 296 / 254 | 294 / 259 | 291 / 258 |

The chronological ledgers retain every probability, label, route, candidate, exit, weight and closing threshold. Monthly and route losses, event histories and open terminal windows are available at full precision. [Results](results.json) · [Ledgers](ledgers/) · [Report generation](make_report.py)

An independent replay reconstructed all four search paths and checked the stopping decisions, admission times, subsequent coefficients, exact rank changes and candidate work against the recorded forecasts. [Verification receipt](verification.json) · [Reproduction commands](README.md)
