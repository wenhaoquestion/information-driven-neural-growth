# Choosing which interaction to test on Seattle’s Fremont Bridge

The four-column residual score lowered cumulative loss by 2.961 nats against lexicographic 64 over 17,516 held-forward hours (-0.169 nats per 1,000). Fixed four-bit additive had the lowest loss, 2,422.08 nats. Exact nomination beat compressed by 1.480 nats, and the fixed four-bit additive head beat it by 18.925 nats while taking 6.30 µs/hour against 35.32. [Protocol](PROTOCOL.md) · [Forecasts and paired outcomes](results.json)

Each policy trained from scratch on 35,056 eligible hours in 2017–2020, then predicted whether the bridge counter would record at least 100 passages in each eligible 2021–2022 hour. There were 6,092 positive and 11,424 negative hours. The replay assumes that each valid observation became available immediately after the hour closed. The clock, missing-lag handling and 45 predictors were shared. [Source coverage and verification](source/README.md)

## All 14 policies

Negative paired differences favor compressed nomination. Loss uses stable Bernoulli log likelihood from retained logits for the nine new-policy implementations and the native interior probabilities for the five historical controls. Each control was refitted from the same warm dates. Runtime is median forecast plus update time per scored hour, aggregated within each of three rotated passes. [All costs](costs.csv) · [Timing passes](timing.json)

| Policy | Total loss, nats | Compressed − policy, nats | Per 1,000 hours | Mean absolute probability change vs compressed | Native µs/hour |
| --- | --- | --- | --- | --- | --- |
| Lexicographic 64 | 2,443.967 | -2.961 | -0.169 | 0.00065 | 30.18 |
| Lexicographic early rejection | 2,443.893 | -2.886 | -0.165 | 0.00072 | 31.39 |
| Fixed permutation | 2,444.070 | -3.063 | -0.175 | 0.00065 | 29.54 |
| Four-column compressed score | 2,441.007 | +0.000 | +0.000 | 0.00000 | 35.32 |
| Exact residual score | 2,439.527 | +1.480 | +0.084 | 0.00051 | 33.13 |
| Main effects only | 2,445.376 | -4.369 | -0.249 | 0.00048 | 20.21 |
| Warm-selected four pairs | 2,456.324 | -15.317 | -0.874 | 0.00583 | 22.22 |
| All 990 pairs | 7,940.235 | -5499.229 | -313.955 | 0.05833 | 34.70 |
| Rank-one factorization machine | 2,450.002 | -8.996 | -0.514 | 0.00312 | 27.80 |
| FTRL | 2,447.462 | -6.455 | -0.369 | 0.02912 | 4.07 |
| Calendar/lag table | 2,549.350 | -108.343 | -6.185 | 0.04081 | 7.66 |
| Full one-feature bank with sharing | 2,433.824 | +7.183 | +0.410 | 0.02618 | 28.43 |
| Fixed four-bit additive | 2,422.081 | +18.925 | +1.080 | 0.02271 | 6.30 |
| Dense common-clock search | 2,442.486 | -1.479 | -0.084 | 0.02641 | 33.76 |

The full fixed one-feature bank and the four-bit additive control both improved on compressed nomination. The fixed rank-one machine beat the exhaustive 990-pair fit but lost to all five growth policies. Its result measures the frozen architecture, initialization, regularization and optimizer jointly. [Fixed factor model](../prototype/FACTOR.md)

## Where the paired result came from

Each value is compressed minus the named comparator in cumulative nats. Annual totals sum the constituent monthly paired differences. The route table uses the leaves frozen at the warm cut. [Unrounded monthly and route results](results.json)

| Period or route | Hours | Lexicographic 64 | Fixed permutation | Exact residual score | Rank-one factorization machine | Calendar/lag table |
| --- | --- | --- | --- | --- | --- | --- |
| 2021 | 8758 | -0.060 | -0.379 | +0.041 | -4.532 | -107.211 |
| 2022 | 8758 | -2.901 | -2.684 | +1.439 | -4.464 | -1.132 |
| Route 8 | 937 | +0.979 | +0.000 | +0.000 | -1.733 | -15.934 |
| Route 9 | 5090 | +0.000 | +0.000 | +0.000 | -0.736 | -54.548 |
| Route 10 | 3430 | +0.000 | +0.000 | +0.000 | -0.453 | -3.445 |
| Route 11 | 160 | +0.000 | +0.000 | +0.000 | +0.250 | +1.921 |
| Route 12 | 1356 | +0.000 | +0.000 | +0.000 | -0.690 | -0.981 |
| Route 14 | 567 | +0.000 | +0.000 | +0.000 | +0.004 | -1.218 |
| Route 15 | 929 | -0.058 | -0.058 | -0.058 | -0.389 | +5.788 |
| Route 16 | 1573 | +0.437 | +1.306 | +2.368 | -1.181 | -44.956 |
| Route 18 | 552 | -3.448 | -3.481 | +0.000 | -3.829 | +0.730 |
| Route 19 | 2266 | +0.000 | +0.000 | +0.000 | +1.196 | +9.902 |
| Route 20 | 656 | -0.871 | -0.830 | -0.830 | -1.436 | -5.601 |

Compressed nomination beat lexicographic 64 in 16 of 24 months and tied in 4. Its most favorable monthly difference was -0.761 nats in 2022-07. Its least favorable was +0.349 in 2022-04. Nearly all of the net improvement came in 2022. Route 18 alone contributed −3.448 nats, while routes 8 and 16 together contributed +1.416. The counts describe this one chronological replay.

## Nominations, confirmation and trained influence

All five policies start with a warm main-effects head, a filtered dictionary and up to four permanent pairs per route. The three new policies share the opening pair. Permutation walks a predetermined random order. Compressed nomination decodes scores from four fixed sign projections; exact nomination maintains a residual score for every admissible pair. The two score-based methods use their own past forecast errors. Each nomination starts a cold five-offset confirmation on the next local visit. A completed 64-observation likelihood ratio of at least 10 is required to admit. Only the inherited early policy can abandon before 64 observations. [Search rules](../prototype/API.md)

| Policy | Nominations | Distinct IDs nominated | Eligible pool range | Closed tests | Early exits | Open tests/observations | Probe visits | Capacity-stopped visits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lexicographic 64 | 279 | 206 | 61–317 | 268 | 0 | 11/364 | 17516 | 0 |
| Lexicographic early rejection | 293 | 218 | 61–317 | 282 | 42 | 11/317 | 17516 | 0 |
| Fixed permutation | 279 | 227 | 61–317 | 268 | 0 | 11/364 | 17516 | 0 |
| Four-column compressed score | 279 | 129 | 60–317 | 268 | 0 | 11/364 | 17516 | 0 |
| Exact residual score | 279 | 128 | 61–317 | 268 | 0 | 11/364 | 17516 | 0 |

<details>
<summary>Eligible pool size at every nomination</summary>

Cells give pool size × number of nominations. The three new controls exclude the most recently tested pair when an alternative remains.

| Policy | Pool-size histogram |
| --- | --- |
| Lexicographic 64 | 61×7, 62×4, 76×6, 77×3, 91×13, 92×2, 107×36, 157×80, 166×12, 167×13, 199×22, 217×15, 242×9, 249×3, 317×54 |
| Lexicographic early rejection | 61×4, 62×9, 76×6, 77×3, 91×14, 92×2, 106×3, 107×42, 157×80, 166×12, 167×13, 199×23, 217×15, 242×9, 249×4, 317×54 |
| Fixed permutation | 61×10, 62×1, 76×8, 77×1, 91×14, 92×1, 106×35, 107×1, 156×79, 157×1, 165×11, 166×13, 167×1, 198×21, 199×1, 216×14, 217×1, 241×8, 242×1, 248×2, 249×1, 316×53, 317×1 |
| Four-column compressed score | 60×6, 61×4, 62×1, 75×5, 76×3, 77×1, 91×14, 92×1, 106×35, 107×1, 156×79, 157×1, 166×24, 167×1, 198×21, 199×1, 215×8, 216×6, 217×1, 241×8, 242×1, 248×2, 249×1, 316×53, 317×1 |
| Exact residual score | 61×10, 62×1, 75×5, 76×3, 77×1, 91×14, 92×1, 106×35, 107×1, 156×79, 157×1, 165×14, 166×10, 167×1, 198×21, 199×1, 216×14, 217×1, 241×8, 242×1, 248×2, 249×1, 316×53, 317×1 |

</details>

| Policy | Admissions/available slots | Exact rank gains | Later term-visits | First update delay | First ≥10⁻¹² effect delay | No later ≥10⁻¹² effect | Positive ablated loss Δ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Lexicographic 64 | 4/44 | 4 | 2310 | 1 | 2 | 0 | 3 |
| Lexicographic early rejection | 5/44 | 5 | 2206 | 1 | 2 | 0 | 3 |
| Fixed permutation | 1/44 | 1 | 741 | 1 | 2 | 0 | 0 |
| Four-column compressed score | 3/44 | 3 | 1305 | 1 | 2 | 0 | 1 |
| Exact residual score | 2/44 | 2 | 1293 | 1 | 2 | 0 | 0 |

Each new coefficient starts at zero after the closing label. The delays above count subsequent visits to its own route. A probability effect is measured by zeroing only this coefficient in the otherwise identical state. Positive inclusion-minus-ablation loss means that keeping the coefficient increased subsequent cumulative loss on that same fitted path. The exact rank test checks each term against the intercept, all main effects and earlier additions over the whole feasible route grid. The bridge counts supply the threshold-crossing outcomes. The true interactions remain unknown. [All admissions and first effects](admissions.csv) · [Rank receipts](results.json)

| Compressed admission time | Route | Signed predicate pair | Further route visits | Inclusion − ablation, nats |
| --- | --- | --- | --- | --- |
| 2021-09-05T18:00:00-07:00 | 15 | 19 × 28 | 545 | +0.052 |
| 2021-09-18T17:00:00-07:00 | 18 | 17 × 34 | 360 | -3.812 |
| 2021-11-06T16:00:00-07:00 | 20 | 15 × 28 | 400 | -0.657 |

All three compressed admissions added a genuine dimension. On route 18 the interaction joined hour ≥18 and working day. Its later inclusion improved same-state loss by 3.812 nats across 360 visits. On route 15 the added direction slightly increased loss. Single-coefficient ablations use the trained growing trajectory; a separately trained comparator can follow different parameter updates.

## What each policy paid

| Policy | Statistic labels | Sketch updates | Exact score updates | Mask reads | Scores ranked | Pairs decoded | Decoder dot terms | Permutation ID reads | Served pair products | Shadow offset forecasts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lexicographic 64 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2310 | 87580 |
| Lexicographic early rejection | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2206 | 87580 |
| Fixed permutation | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 268 | 741 | 87580 |
| Four-column compressed score | 17516 | 3152880 | 0 | 49132 | 48845 | 48845 | 390760 | 0 | 1305 | 87580 |
| Exact residual score | 17516 | 0 | 3209464 | 49132 | 48845 | 0 | 0 | 0 | 1293 | 87580 |

The compressed estimator stored 15,840 bytes of learned statistics and 15,840 bytes of fixed random signs. Exact scores occupied 15,088 bytes. Compressed scoring used 3,152,880 projection terms and 3,152,880 outer products during updates, then 390,760 dot-product terms for nominations. Exact updates used 3,209,464 sign products. The two policies incurred 35.32 and 33.13 µs per hour respectively; lexicographic 64 used 30.18 µs.

| Policy | Explicit pair coefs | Retained numeric B | Peak retained B | Head warm s | Filter s | Forecast µs | Update µs | Traced warm peak B | Traced deploy peak above warm B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lexicographic 64 | 4 | 34,848 | 34,848 | 0.3450 | 0.2158 | 16.86 | 13.37 | 73,322 | 24,560 |
| Lexicographic early rejection | 5 | 34,872 | 34,872 | 0.3457 | 0.2158 | 16.64 | 14.75 | 73,306 | 25,326 |
| Fixed permutation | 1 | 51,750 | 51,750 | 0.3465 | 0.2158 | 16.54 | 13.00 | 101,112 | 24,366 |
| Four-column compressed score | 3 | 68,390 | 68,390 | 0.3474 | 0.2158 | 16.54 | 18.78 | 121,224 | 67,325 |
| Exact residual score | 2 | 51,774 | 51,774 | 0.3469 | 0.2158 | 16.38 | 16.74 | 100,376 | 38,331 |
| Main effects only | 0 | 4,136 | 4,136 | 0.3434 | 0.0000 | 10.26 | 9.94 | 17,047 | 2,397 |
| Warm-selected four pairs | 44 | 5,192 | 5,192 | 2.0745 | 0.0000 | 11.62 | 10.67 | 20,033,262 | 2,408 |
| All 990 pairs | 10890 | 265,496 | 265,496 | 0.8103 | 0.0000 | 20.37 | 14.32 | 366,845 | 19,222 |
| Rank-one factorization machine | 0 | 12,056 | 12,056 | 0.5623 | 0.0000 | 11.50 | 16.30 | 32,125 | 2,797 |
| FTRL | — | ≥8,232 | — | 0.0963 | 0.0000 | 1.53 | 2.60 | — | — |
| Calendar/lag table | — | 25,520 | 25,520 | 0.2197 | 0.0000 | 5.48 | 2.18 | — | — |
| Full one-feature bank with sharing | — | 44,656 | 44,656 | 0.0001 | 0.0000 | 20.02 | 8.41 | — | — |
| Fixed four-bit additive | — | 704 | 704 | 0.3063 | 0.0000 | 3.61 | 2.67 | — | — |
| Dense common-clock search | — | 4,592 | 4,928 | 0.0004 | 0.0000 | 20.74 | 12.91 | — | — |

Every growth policy pays the static dictionary’s 0.2158 s, 7,698,240 grid products, 30,176 retained ID bytes and 7,151,944 separately traced construction peak bytes. Retained IDs are included in its state. Warm-selected four screened 34,705,440 pair cases. Sign symmetry reduced actual offset likelihood evaluations to 175,280 while it still made 173,527,200 evidence additions before refitting. The full model fitted all 990 pairs from the first warm row. [Detailed cost table](costs.csv) · [Timing and filter measurements](timing.json)

The declared explicit workspace bounds for sketch updates and nominations are 1,832 and 32,864 bytes. The corresponding exact-score bounds are 3,170 and 7,584 bytes. Byte columns describe numeric buffers; the FTRL figure is a numeric lower bound. Historical controls were timed in a separate three-pass run. The nine new heads also received separate untimed allocation measurements. Deployment peak above the fitted baseline includes both state growth and workspace. [Traced allocations](allocations.json)

The fixed calendar/lag table reached seven cells per hour and updated eight posterior mixing weights. Across 122,612 scored cell visits, 122,587 already had history and 25 were first visits. It occupied 1,385 of 2,458 count cells by the end. FTRL used the global eight-tag clock. The full-share, additive and common-clock controls used the fitted routing architecture. [Historical control work](results.json)

## Forecast differences and alert decisions

| Compared with compressed | Hours differing by ≥10⁻¹² | First such hour | Mean absolute Δp | Maximum absolute Δp | Hour of maximum |
| --- | --- | --- | --- | --- | --- |
| Lexicographic 64 | 2636 | 2021-05-31T20:00:00-07:00 | 0.00065 | 0.12109 | 2022-11-30T17:00:00-08:00 |
| Fixed permutation | 2042 | 2021-09-11T12:00:00-07:00 | 0.00065 | 0.10183 | 2022-10-20T19:00:00-07:00 |
| Exact residual score | 1875 | 2021-09-11T12:00:00-07:00 | 0.00051 | 0.09101 | 2022-08-01T21:00:00-07:00 |
| Rank-one factorization machine | 17516 | 2021-01-01T00:00:00-08:00 | 0.00312 | 0.56825 | 2022-09-11T19:00:00-07:00 |
| Calendar/lag table | 17516 | 2021-01-01T00:00:00-08:00 | 0.04081 | 0.78673 | 2021-06-02T10:00:00-07:00 |

| Probability threshold | Policy | Alerts | False alarms | Misses | Switches vs compressed | Illustrative cost |
| --- | --- | --- | --- | --- | --- | --- |
| 0.20 | Four-column compressed score | 7035 | 1139 | 196 | 0 | 384.6 |
| 0.20 | Lexicographic 64 | 7034 | 1140 | 198 | 19 | 386.4 |
| 0.20 | Calendar/lag table | 6986 | 1123 | 229 | 697 | 407.8 |
| 0.50 | Four-column compressed score | 6057 | 508 | 543 | 0 | 525.5 |
| 0.50 | Lexicographic 64 | 6053 | 506 | 545 | 6 | 525.5 |
| 0.50 | Calendar/lag table | 5979 | 510 | 623 | 656 | 566.5 |
| 0.80 | Four-column compressed score | 5189 | 183 | 1086 | 0 | 363.6 |
| 0.80 | Lexicographic 64 | 5187 | 182 | 1087 | 4 | 363.0 |
| 0.80 | Calendar/lag table | 4892 | 121 | 1321 | 569 | 361.0 |

At 0.50, compressed nomination and lexicographic 64 changed six alert decisions and had identical illustrative cost. At 0.20 compressed nomination lowered cost by 1.8 units; at 0.80 it raised cost by 0.6. The calendar table incurred greater cumulative log loss than compressed nomination, yet had lower illustrative cost at 0.80. The practical choice depends on the cost of false alarms and missed busy hours.

All thresholds use the same 17,516 hours, 6,092 with at least 100 passages and 11,424 below 100. The cost is t × false alarms + (1−t) × misses at threshold t. Monetary and staffing costs are unknown. The decision analysis retains period-specific outcomes and switches for all policies. [Decision analysis](DECISIONS.md) · [All forecast and decision counts](results.json)

An independent reconstruction checked all 245,224 policy-hour forecasts. A second execution in an isolated project reproduced the full results and both chronological ledgers byte for byte. The first run's final integrity check detected a documentation appendix added to the shared API guide. The repeat used the exact pre-score copy. [Numerical verification](verification.json) · [Isolated repeat](reproduction.json) · [Integrity record](registration/REPLAY_NOTE.md)
