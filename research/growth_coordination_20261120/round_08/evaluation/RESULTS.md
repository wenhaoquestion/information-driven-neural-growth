# What adding interaction terms changed on four public streams

The growing head beat four interactions selected during warm-up in Beijing, Jersey City and Italy. Warm selection won on I-94 by 21.62 nats and gave the lowest loss of all 15 models there. Against a head restricted to the same 45 main effects, all four growth differences were under 0.54 cumulative nat in absolute value. The strongest previous model beat growth on every stream. Beijing's strongest previous model was a search policy. Its strongest previous fixed model, the full one-feature bank with periodic sharing, also beat growth. These are four previously studied chronological replays. [Registered comparison](PROTOCOL.md) · [Prior-control verification](prior_controls.py)

## Forecast losses

Each cell gives total Bernoulli log loss over the entire post-cut path, in natural-log units. Lower is better. The new full model fits 990 pair coefficients per route. The previous full bank fits separate one-feature experts and combines their probabilities. The previous four-bit additive head fits four selected main effects. Its data-dependent selection and training differ from round eight's four **pair** coefficients on top of all main effects. [Source results and per-month totals](results.json) · [Earlier controls](../../round_07/evaluation/RESULTS.md)

| Model | I-94 traffic | Beijing PM2.5 | Jersey City trips | Italian CO |
|---|---:|---:|---:|---:|
| Growing pairs | 1,865.01 | 7,261.98 | 2,302.36 | 1,317.15 |
| Warm-fixed four pairs | 1,843.39 | 7,306.13 | 2,320.85 | 1,346.14 |
| All 45 main effects | 1,865.54 | 7,261.57 | 2,302.27 | 1,317.33 |
| Full 990 pairs | 6,682.42 | 21,859.26 | 7,695.64 | 6,267.56 |
| FTRL | 1,867.57 | 7,083.10 | 2,295.47 | 1,292.07 |
| Warm-selected four-bit additive | 1,849.78 | 7,051.18 | 2,310.42 | 1,294.94 |
| Fixed three-candidate bank | 1,863.91 | 7,070.43 | 2,313.33 | 1,284.27 |
| Fixed four-candidate bank | 1,863.49 | 7,071.24 | 2,313.28 | 1,284.38 |
| Fixed full bank | 1,862.95 | 7,049.34 | 2,284.27 | 1,269.10 |
| Fixed three-candidate bank with sharing | 1,860.58 | 7,066.49 | 2,299.90 | 1,282.63 |
| Fixed four-candidate bank with sharing | 1,860.88 | 7,067.93 | 2,299.59 | 1,282.81 |
| Fixed full bank with sharing | 1,862.76 | 7,040.54 | 2,266.27 | 1,267.46 |
| Dense search with sharing | 1,851.95 | 7,015.82 | 2,279.14 | 1,283.00 |
| Square search with sharing | 1,852.43 | 7,023.44 | 2,278.68 | 1,283.00 |
| Dense search with common sharing clock | 1,851.65 | 7,015.50 | 2,279.16 | 1,282.93 |

The first numerical column below is cumulative. The other columns give paired differences per 1,000 hours. G denotes growth and F4 denotes warm-fixed four pairs. “Prior best” is the preidentified four-bit additive head on I-94, dense common-clock search on Beijing, and full one-feature bank with sharing on Jersey City and Italian CO. [Unrounded paired differences](results.json)

| Stream | G−F4, nats | G−F4 | G−main | G−full | G−prior best | F4−main | F4−full | F4−prior best |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| I-94 traffic | +21.62 | +0.936 | -0.023 | -208.690 | +0.660 | -0.960 | -209.627 | -0.277 |
| Beijing PM2.5 | -44.15 | -1.111 | +0.010 | -367.468 | +6.205 | +1.122 | -366.356 | +7.316 |
| Jersey City trips | -18.48 | -1.055 | +0.005 | -307.905 | +2.060 | +1.060 | -306.850 | +3.116 |
| Italian CO | -28.99 | -6.567 | -0.040 | -1121.524 | +11.259 | +6.526 | -1114.958 | +17.825 |

Growth beat fixed four on every reached route in Beijing, Jersey City and Italy, including the 13 routes across those streams that admitted no pair. Fixed four lost to main on all three archives. I-94 route 8 accounted for +39.22 nats of the stream’s +21.62-nat growth deficit. The monthly breakdown shows variation within each stream. [Monthly and route summaries](results.json)

| Stream | Months growth beat fixed four | Most favorable month, nats | Least favorable month, nats | Grow−same-state pair ablation, nats | Grow−independently trained main, nats |
|---|---:|---:|---:|---:|---:|
| I-94 traffic | 10 / 33 | 2016-11 (-7.60) | 2016-02 (+6.36) | -0.064 | -0.535 |
| Beijing PM2.5 | 43 / 57 | 2010-04 (-7.20) | 2011-10 (+2.90) | +0.247 | +0.407 |
| Jersey City trips | 17 / 24 | 2022-01 (-3.29) | 2021-09 (+0.71) | +0.501 | +0.090 |
| Italian CO | 7 / 8 | 2004-09 (-7.95) | 2005-04 (+0.08) | -0.334 | -0.177 |

Zeroing all active pair coefficients at issue time keeps the rest of the growing model at its actual trained values. The independently trained main model follows its own gradient and accumulator history. These two columns therefore answer different questions about the same observations. [Ablation definition and chronology](account.py)

The 990-pair head had the highest loss on every path. It used the same scalar learning rate as the 45-main-effects head, with updates along 1,036 coordinates per label. Its binary64 probabilities rounded to exactly one on 951, 761, 118 and 241 examples respectively. The loss uses the retained logit and charges the full penalty on confident errors. A separately fixed dimension-scaled step removed 88.5–91.4% of its excess over main. The scaled head still lost to each sparse policy on all four streams. [Independent step-size study and counts](../checks/scale_report.md)

## Membership, capacity and actual changes in forecasts

Each route independently probes one pair ID for 64 visits and admits it after a completed block with log likelihood ratio at least ln(10). An entire 990-pair sweep would take 63,360 visits to that route. The number of distinct IDs below is the union across routes. Summed reviews include repeated tests of a given ID on different routes. A partially observed final block contributes to work and cannot admit. [Registered search rule](registration/prototype_protocol.md) · [Calendar opportunity bounds](../checks/coverage.md)

| Stream | Warm routes | Complete reviews | Distinct pairs probed / reviewed anywhere | Growth fills / slots | Rank gains, growth / fixed four | Open partial probes | Visits after route filled |
|---|---:|---:|---:|---:|---:|---:|---:|
| I-94 traffic | 6 | 357 | 120 / 119 | 3 / 24 | 0 / 16 | 6 | 0 |
| Beijing PM2.5 | 5 | 619 | 276 / 275 | 2 / 20 | 0 / 15 | 5 | 0 |
| Jersey City trips | 7 | 271 | 139 / 138 | 2 / 28 | 1 / 8 | 7 | 0 |
| Italian CO | 6 | 66 | 29 / 28 | 1 / 24 | 0 / 16 | 6 | 0 |

Eight of 96 available route slots filled across 1,313 completed reviews. Each of the 24 routes ended with an open, incomplete probe. No route filled its capacity or completed the 990-pair sweep. Across the 7,776 feasible combinations of hour, month, day class and lag state, seven admitted terms were products of nested hour thresholds. For thresholds a < b and signed indicators, their product is exactly 1 − zₐ + zᵦ. Only Jersey City route 6 added a new independent column, the product of hour ≥2 and Saturday. Zeroing its coefficient on each of its 3,846 subsequent forecasts would have reduced loss by 0.327 nat. The warm-fixed rosters added 55 independent directions across 96 selected terms. Exact rational rank certificates agree with the floating-point grid check at tolerance 10⁻⁸. [Integer identities and exact route ranks](rank_verification.json) · [Grid construction](novelty.py)

Each admission occurs **after** the closing label. Adding a zero coefficient preserves the forecast function at that boundary. The first subsequent same-route forecast carries that zero. Its label can train the new coefficient, whose first possible forecast effect comes on the second subsequent visit. The comparison with main uses its independently trained trajectory. [Transition and gradient check](../checks/coverage.md) · [Growth and warm forecast ledgers](ledgers)

| Stream | First discrepancy from separately trained main (≥10⁻¹²) | Deployment hour index | Warm route | Local visit |
|---|---:|---:|---:|---:|
| I-94 traffic | 2016-02-05T12:00:00 | 542 | 5 | 66 |
| Beijing PM2.5 | 2010-05-30T11:00:00 | 1419 | 3 | 706 |
| Jersey City trips | 2021-12-21T07:00:00-05:00 | 8502 | 11 | 450 |
| Italian CO | 2005-01-21T23:00:00 | 2755 | 6 | 898 |

All eight admissions first trained on the next local label. Every coefficient changed its forecast by at least 10⁻¹² on the second later route visit. The timestamps show why waiting two local visits can take much longer than two calendar hours. For Jersey City’s first admission, the route returned once per day on December 20 and 21. Six terms increased their own same-state ablation loss over subsequent visits and two reduced it. A rank-dependent term can influence predictions because gradient updates along two equivalent representations follow different parameter paths.

<details>
<summary>Admission times, pairs, later uses and term-level ablations</summary>

| Stream | Route | Pair ID | Main indices | Closing time | Local visit | Log BF | Later uses | First training update | First effect ≥10⁻¹² | Local visit of effect | Loss vs zeroing this term, nats |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| I-94 traffic | 5 | 0 | (0, 1) | 2016-02-05T10:00:00 | 64 | 2.487 | 7595 | 2016-02-05T11:00:00 | 2016-02-05T12:00:00 | 66 | +0.688 |
| I-94 traffic | 8 | 18 | (0, 19) | 2016-05-29T23:00:00 | 1216 | 3.259 | 6225 | 2016-05-30T06:00:00 | 2016-05-30T07:00:00 | 1,218 | -0.607 |
| I-94 traffic | 8 | 61 | (1, 19) | 2017-05-31T23:00:00 | 3968 | 3.851 | 3473 | 2017-06-01T06:00:00 | 2017-06-01T20:00:00 | 3,970 | +0.374 |
| Beijing PM2.5 | 3 | 10 | (0, 11) | 2010-05-30T09:00:00 | 704 | 3.170 | 16901 | 2010-05-30T10:00:00 | 2010-05-30T11:00:00 | 706 | +0.204 |
| Beijing PM2.5 | 7 | 53 | (1, 11) | 2012-02-15T20:00:00 | 3456 | 3.034 | 5708 | 2012-02-15T21:00:00 | 2012-02-15T22:00:00 | 3,458 | +0.043 |
| Jersey City trips | 11 | 6 | (0, 7) | 2021-12-19T09:00:00-05:00 | 448 | 4.906 | 580 | 2021-12-20T07:00:00-05:00 | 2021-12-21T07:00:00-05:00 | 450 | +0.173 |
| Jersey City trips | 6 | 77 | (1, 35) | 2022-05-04T17:00:00-04:00 | 4992 | 3.041 | 3846 | 2022-05-04T18:00:00-04:00 | 2022-05-04T19:00:00-04:00 | 4,994 | +0.327 |
| Italian CO | 6 | 13 | (0, 14) | 2005-01-21T21:00:00 | 896 | 2.517 | 295 | 2005-01-21T22:00:00 | 2005-01-21T23:00:00 | 898 | -0.334 |

Each loss difference removes only the named coefficient from the issued growing forecast on every later visit. Negative means the learned term reduced same-state loss. These single-term differences can overlap and do not add up to the growth-versus-main comparison.

</details>

<details>
<summary>Every warm route, terminal probe and signed primary loss difference</summary>

| Stream | Route | Visits | Reviews | Distinct probed | Final pair IDs | Unused slots | Open ID (visits) | Grow−fixed four, nats |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| I-94 traffic | 5 | 7659 | 119 | 120 | 0 | 3 | 119 (43) | -11.37 |
| I-94 traffic | 6 | 594 | 9 | 10 | — | 4 | 9 (18) | -6.04 |
| I-94 traffic | 7 | 5816 | 90 | 91 | — | 4 | 90 (56) | +0.01 |
| I-94 traffic | 8 | 7441 | 116 | 117 | 18,61 | 2 | 116 (17) | +39.22 |
| I-94 traffic | 9 | 817 | 12 | 13 | — | 4 | 12 (49) | +3.81 |
| I-94 traffic | 10 | 757 | 11 | 12 | — | 4 | 11 (53) | -4.02 |
| Beijing PM2.5 | 3 | 17605 | 275 | 276 | 10 | 3 | 275 (5) | -4.77 |
| Beijing PM2.5 | 5 | 3358 | 52 | 53 | — | 4 | 52 (30) | -6.43 |
| Beijing PM2.5 | 6 | 2306 | 36 | 37 | — | 4 | 36 (2) | -7.07 |
| Beijing PM2.5 | 7 | 9164 | 143 | 144 | 53 | 3 | 143 (12) | -19.98 |
| Beijing PM2.5 | 8 | 7291 | 113 | 114 | — | 4 | 113 (59) | -5.90 |
| Jersey City trips | 3 | 3466 | 54 | 55 | — | 4 | 54 (10) | -1.49 |
| Jersey City trips | 6 | 8838 | 138 | 139 | 77 | 3 | 138 (6) | -1.69 |
| Jersey City trips | 7 | 2007 | 31 | 32 | — | 4 | 31 (23) | -1.37 |
| Jersey City trips | 8 | 765 | 11 | 12 | — | 4 | 11 (61) | -1.77 |
| Jersey City trips | 10 | 614 | 9 | 10 | — | 4 | 9 (38) | -2.65 |
| Jersey City trips | 11 | 1028 | 16 | 17 | 6 | 3 | 16 (4) | -9.09 |
| Jersey City trips | 12 | 798 | 12 | 13 | — | 4 | 12 (30) | -0.41 |
| Italian CO | 5 | 1821 | 28 | 29 | — | 4 | 28 (29) | -9.35 |
| Italian CO | 6 | 1191 | 18 | 19 | 13 | 3 | 18 (39) | -4.62 |
| Italian CO | 7 | 375 | 5 | 6 | — | 4 | 5 (55) | -2.96 |
| Italian CO | 8 | 844 | 13 | 14 | — | 4 | 13 (12) | -4.87 |
| Italian CO | 9 | 52 | 0 | 1 | — | 4 | 0 (52) | -2.24 |
| Italian CO | 10 | 131 | 2 | 3 | — | 4 | 2 (3) | -4.94 |

</details>

## What each fit and deployment cost

During commissioning, every warm row carried its historical FTRL forecast issued before the label. The four-pair selector then obtained the current warm-main logit and probability before learning that row. Each label produced the saved residual y−p and a Bernoulli log likelihood ratio for each candidate offset relative to that issued forecast. The selector ranked pair evidence separately within each frozen warm route, resolved ties at 12 decimal places in lexicographic order, discarded the selection backbone, and replayed the same warm rows to fit the chosen four jointly with all main effects. The main and growing policies each used one main-only fit. Full trained all 990 pairs on all warm labels from its first row. [Warm receipt and independent ranking implementation](run.py) · [Warm ledgers](ledgers)

| Stream | Warm rows | Products screened | Offset likelihoods computed | Pair-offset additions | Route × pairs ranked | Four-pair refit updates | Scores + pair indices, bytes | Copied warm inputs, bytes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| I-94 traffic | 17,491 | 17,316,090 | 87,455 | 86,580,450 | 5,940 | 69,964 | 253,440 | 6,296,760 |
| Beijing PM2.5 | 2,033 | 2,012,670 | 10,165 | 10,063,350 | 4,950 | 8,132 | 213,840 | 731,880 |
| Jersey City trips | 17,540 | 17,364,600 | 87,700 | 86,823,000 | 6,930 | 70,160 | 293,040 | 6,314,400 |
| Italian CO | 3,257 | 3,224,430 | 16,285 | 16,122,150 | 5,940 | 13,028 | 253,440 | 1,172,520 |

Positive and negative signed products reverse the same five likelihoods. Computing five alternative likelihood values once per row still costs 990 sign products, 1,980 operand reads and 4,950 separate log-evidence additions on that row. The final four-pair replay accounts for its own coefficient updates. Model comparisons share the FTRL forecast and the final warm router. Their input preparation and audit work are outside the head timings. [Operation definitions](../prototype/pair_head.py) · [Per-route warm residual and evidence summaries](results.json)

| Stream | Hours | Growth served products | Growth shadow products | Component forecasts and evidence updates, each | Evidence resets | Hours serving ≥1 pair | Fixed-four served products | Full served products |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| I-94 traffic | 23,084 | 17,293 | 23,084 | 115,420 | 363 | 13,820 | 92,336 | 22,853,160 |
| Beijing PM2.5 | 39,724 | 22,609 | 39,724 | 198,620 | 624 | 22,609 | 158,896 | 39,326,760 |
| Jersey City trips | 17,516 | 4,426 | 17,516 | 87,580 | 278 | 4,426 | 70,064 | 17,340,840 |
| Italian CO | 4,414 | 295 | 4,414 | 22,070 | 72 | 295 | 17,656 | 4,369,860 |

Every deployment head reads all 45 bits to predict and validates all 45 at update. Each serves an intercept and 45 learned main slopes per route and updates a scalar squared-gradient accumulator after each label. Fixed-four and full each update one coefficient per served product, with products cached in the forecast ticket. A growth probe adds two operand reads plus five offset component forecasts and five evidence additions. The shadow never enters the issued forecast. The resets column includes the initial evidence arrays and post-review preparations. [Per-head operation counts and route state](results.json)

The next table gives **learned coefficients / retained numeric array bytes at end / peak retained numeric array bytes** across all commissioned routes. Coefficient counts include intercepts and slopes. Retained arrays also cover accumulators, pair indices, and any live five-offset evidence. The source, shared FTRL, router, Python metadata, short-lived tickets and fitting workspace have separate scopes. [Numerical-state accounting](../prototype/pair_head.py)

| Stream | Growing pairs | Warm-fixed four pairs | All 45 main effects | Full 990 pairs |
|---|---:|---:|---:|---:|
| I-94 traffic | 279 / 2,568 / 2,568 | 300 / 2,832 / 2,832 | 276 / 2,256 / 2,256 | 6,216 / 144,816 / 144,816 |
| Beijing PM2.5 | 232 / 2,128 / 2,128 | 250 / 2,360 / 2,360 | 230 / 1,880 / 1,880 | 5,180 / 120,680 / 120,680 |
| Jersey City trips | 324 / 2,960 / 2,960 | 350 / 3,304 / 3,304 | 322 / 2,632 / 2,632 | 7,252 / 168,952 / 168,952 |
| Italian CO | 277 / 2,520 / 2,520 | 300 / 2,832 / 2,832 | 276 / 2,256 / 2,256 | 6,216 / 144,816 / 144,816 |

Peak traced allocation during a separate commissioning pass, in MiB, was as follows. Inputs had already been prepared when tracing started. The warm-input copies in the screening table count just their numerical payload. Traced peaks also cover allocations for fitting, copying, ranking and evidence. These measurements cover traced allocations in the interpreter. [Allocation measurements](timing.json)

| Stream | Growing pairs | Warm-fixed four pairs | All 45 main effects | Full 990 pairs |
|---|---:|---:|---:|---:|
| I-94 traffic | 0.01 | 9.45 | 0.01 | 0.18 |
| Beijing PM2.5 | 0.01 | 1.27 | 0.01 | 0.15 |
| Jersey City trips | 0.01 | 9.52 | 0.01 | 0.20 |
| Italian CO | 0.01 | 1.95 | 0.01 | 0.18 |

Each timing cell below gives **total warm fit seconds / forecast µs per deployment hour / update µs per deployment hour**. These are medians of whole-pass averages over three order-rotated serial replays on one host. Fixed-four warm time includes exhaustive screening and refitting. Timing excludes source I/O, external routing, ledger construction and audits. A 990-way NumPy operation has a different wall-clock cost from 990 Python calls. [Pass order, raw times and ranges](timing.json)

| Stream | Growing pairs | Warm-fixed four pairs | All 45 main effects | Full 990 pairs |
|---|---:|---:|---:|---:|
| I-94 traffic | 0.167 / 16.38 / 12.93 | 0.816 / 10.66 / 10.38 | 0.169 / 9.44 / 9.10 | 0.322 / 16.76 / 11.26 |
| Beijing PM2.5 | 0.020 / 16.42 / 12.96 | 0.094 / 10.88 / 10.52 | 0.019 / 9.52 / 9.17 | 0.038 / 16.75 / 11.39 |
| Jersey City trips | 0.170 / 16.26 / 12.76 | 0.821 / 11.07 / 10.64 | 0.170 / 9.64 / 9.31 | 0.324 / 17.02 / 11.47 |
| Italian CO | 0.032 / 16.42 / 12.78 | 0.157 / 11.41 / 10.87 | 0.033 / 9.83 / 9.51 | 0.062 / 17.16 / 11.72 |

Median total forecast-plus-update time was 29.02–29.38 µs per case for growth, 21.04–22.35 µs for fixed four, 18.54–19.34 µs for main and 28.14–28.86 µs for full. The vectorized 990-pair head ran faster than growth on all four streams. Fixed four spent more time in warm screening and less on every deployment pass. [Total-call medians and raw measurements](timing.json)

For context, these figures give **forecast / update µs per hour** for the historical FTRL, four-bit additive and full shared-bank controls, followed by the current one-pass reconstruction of the historical dense common clock. The first three use archived measurements. The dense common clock reproduced every route-ordered forecast bit, admission, share transition and work count. Its timings come from a different run than the three rotated new-head passes. [Historical time sources and counts](prior_controls.py) · [Recorded timing by arm](timing.json)

| Stream | FTRL | Four-bit additive | Full bank with sharing | Dense common clock |
|---|---:|---:|---:|---:|
| I-94 traffic | 1.23 / 2.04 | 3.64 / 2.73 | 15.53 / 7.21 | 18.93 / 11.24 |
| Beijing PM2.5 | 1.31 / 2.13 | 3.70 / 2.84 | 15.85 / 7.38 | 18.62 / 11.04 |
| Jersey City trips | 1.07 / 2.08 | 3.80 / 2.91 | 15.85 / 7.40 | 18.49 / 10.90 |
| Italian CO | 1.85 / 2.02 | 3.59 / 2.75 | 15.76 / 7.33 | 18.66 / 11.18 |

The strongest prior heads also used different training operations. I-94’s four-bit additive head made 92,336 deployed slope updates and retained 384 numerical bytes. Its warm selector inspected 787,095 dictionary values and then refitted on 17,491 labels. Beijing’s dense common-clock bank made 156,784 candidate updates and 982,540 offset-weight updates including its incumbent, with 2,240 peak retained array bytes. The full shared bank made 788,220 candidate updates on Jersey City and 198,630 on Italian CO. Their peak retained arrays were 28,560 and 24,536 bytes respectively. These measures exclude shared FTRL and warm routing. [Prior resource records](results.json)

## Decisions and scope

An additional replay kept the two Jersey City admission times and replaced each pair with its projection onto the original main effects. It then retrained with its own subsequent predictions and gradients. The projected version reduced Jersey City loss by 0.565 nat relative to raw growth. This comparison isolates the extra direction under the recorded admission schedule. The 0.327-nat single-term ablation above holds the other fitted coefficients fixed at each forecast. [Projection replay](../checks/projection.md)

The supplementary decision analysis counts both false alerts and missed events at p ≥ 0.5, with unit cost for either error. It also locates the first alert changed by growth versus the separately trained main head. [Decision counts and timestamps](DECISIONS.md) · [Pre-deployment output note](registration/OUTPUT_NOTES.md)

On the controlled independent-input parity generator, all 24 growing models found the changed pair. Growth saved a mean 1,891.85 nats against warm-fixed four, while full saved 261.49 versus growth. With linear change or stationary labels, main had the lowest mean loss. The parity law creates a known population advantage of 0.263940 nats per changed visit for the correct interaction over the best main-only predictor. The four public streams have structured calendar and lag predicates with many exact dependencies and no labeled “true pair”. Their admission threshold measures short-block evidence against the issued forecast. Each field's number of false or causally valid admissions remains unidentified. [Controlled results](../prototype/README.md) · [Population and evidence bounds](../theory/README.md)

A second summation from the four released deployment CSVs reproduced all 60 whole-stream loss totals exactly and all monthly totals and paired contrasts within 10⁻⁸ nat. The same pass reconciled all 84,738 route visits, route-local admissions, subsequent coefficient uses, threshold decisions and 40,321 warm residuals against their four digests. The historical main implementation differed from the new main forecast by at most 4.45 × 10⁻¹⁶ in probability. The three timing passes emitted identical forecast and logit digests and deterministic operation counts. The separate source-based verifier traced all four new policies, their warm rankings and all prior comparators. [Independent verification receipt](verification.json) · [Warm and deployment ledgers](ledgers)
