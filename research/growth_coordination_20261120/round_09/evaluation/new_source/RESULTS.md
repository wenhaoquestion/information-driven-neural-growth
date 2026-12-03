# Seattle Fremont Bridge results

Early rejection examined more candidates on both dictionaries and slightly increased log loss over the complete two-year deployment. Raw early cost **0.070 nat** more than raw 64. Filtered early cost **0.189 nat** more than filtered 64. All four policies still ran a shadow probe on every one of the 17,540 hours. The raw 64-visit rule had the lowest total loss, **2,440.933 nats**, only 0.033 nat below main effects alone. [Registered source and comparisons](PROTOCOL.md) · [Machine-readable results](results.json)

The target was at least 100 combined sensor passages per hour. The 2017–2018 warm fit retained 17,516 hours. The separate 2019–2020 Seattle deployment retained 17,540 hours and 6,596 positive events. The source definition, threshold, cut, eleven policies, DST exclusions and fallback were registered before downloading observations. The catalogue and public response were captured during this study. These data describe a historical replay with immediate label feedback, including 2020. [City catalogue](https://data.seattle.gov/Transportation/Fremont-Bridge-Combined-Bicycle-and-Scooter-Counte/65db-xm6k) · [Source coverage and sample digest](README.md) · [Time-stamped source registration](source_lock.json)

## Forecast loss and decisions

Each probability was issued before its label. The seven interaction-study heads use stable binary log loss from retained logits. Four previously specified contextual controls were retrained on the Seattle warm state. At the descriptive alert threshold p ≥ 0.5, the table counts forecasted high-volume hours, false alerts, missed high-volume hours, and hours when the decision differed from the separately trained main head. Both mistakes carry one unit of cost. [Chronological ledger](ledgers/seattle.csv.gz) · [Historical control definitions](controls.py)

| Policy | Cumulative nats | Nats / 1,000 hours | Loss minus main, nats | Alerts | False alerts | Misses | Alerts differing from main |
|---|---:|---:|---:|---:|---:|---:|---:|
| Raw 64 | 2,440.933 | 139.164 | -0.033 | 6550 | 501 | 547 | 1 |
| Raw early | 2,441.003 | 139.168 | +0.037 | 6549 | 500 | 547 | 2 |
| Filtered 64 | 2,441.123 | 139.175 | +0.158 | 6549 | 500 | 547 | 0 |
| Filtered early | 2,441.312 | 139.185 | +0.347 | 6550 | 500 | 546 | 7 |
| Main effects | 2,440.965 | 139.166 | +0.000 | 6549 | 500 | 547 | 0 |
| Warm-fixed four pairs | 2,452.764 | 139.838 | +11.799 | 6551 | 505 | 550 | 154 |
| Full 990 pairs | 8,591.394 | 489.817 | +6150.429 | 6603 | 603 | 596 | 690 |
| FTRL | 2,634.855 | 150.220 | +193.889 | 6621 | 576 | 551 | 500 |
| Warm four-bit additive | 2,454.221 | 139.921 | +13.256 | 6502 | 485 | 579 | 363 |
| Full one-feature bank with sharing | 2,580.130 | 147.100 | +139.165 | 6553 | 527 | 570 | 450 |
| Dense one-feature search, common clock | 2,506.286 | 142.890 | +65.321 | 6523 | 490 | 563 | 392 |

| Registered contrast | Cumulative nats | Nats / 1,000 hours |
|---|---:|---:|
| Raw early − raw 64 | +0.069961 | +0.003989 |
| Filtered early − filtered 64 | +0.189292 | +0.010792 |
| Filtered 64 − raw 64 | +0.190407 | +0.010856 |
| Filtered early − raw early | +0.309738 | +0.017659 |
| Filtered duration effect − raw duration effect | +0.119331 | +0.006803 |

At p ≥0.5, filtered 64 agreed with main on every alert. Filtered early changed seven decisions and incurred one fewer total error than main. Its first changed decision was February 18, 2020 at 10:00 Pacific time. Raw 64 changed just one, on July 17, 2020 at 06:00 Pacific time. These threshold decisions and cumulative probability scores answer different operational questions. [Issued decisions and timestamps](ledgers/seattle.csv.gz)

Warm selection of four pair terms cost 11.799 nats versus main over deployment. Its 32 terms added 24 independent directions across the eight warm routes. The prior four-bit additive head was the strongest of the four historical controls at 2,454.221 nats. The 990-pair head reached 8,591.394 nats. The common scalar training rule updated 1,036 coefficients per reached full-pair route on each label. This comparison tests the registered full head at its stated learning rate. [Rosters, incremental ranks and loss](results.json)

## Where the search time went

A raw route starts with 990 possible signed products. Filtering removes products already expressible by the intercept and the 45 signed main effects over that route’s known feasible input grid. Each completed test ends in early dismissal at ages 8–63, terminal rejection at age 64, or admission at age 64. The abandonment fraction uses all completed actual tests as its denominator. An open terminal probe has consumed observations and has no decision yet. [Search exposure and evidence](../exposure.py) · [Static filtering](../filtering.py)

| Policy | Tests started | Completed | Abandoned | Abandonment | Full rejects | Admissions | Distinct IDs started anywhere | Distinct IDs completed anywhere | Open / accrued hours | Unused of 32 slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Raw 64 | 278 | 271 | 0 | 0.0% | 270 | 1 | 80 | 79 | 7 / 196 | 31 |
| Raw early | 296 | 289 | 53 | 18.3% | 234 | 2 | 80 | 79 | 7 / 117 | 30 |
| Filtered 64 | 278 | 271 | 0 | 0.0% | 270 | 1 | 202 | 199 | 7 / 196 | 31 |
| Filtered early | 293 | 286 | 50 | 17.5% | 233 | 3 | 215 | 212 | 7 / 156 | 29 |

The 53 raw dismissals took 27–61 labels apiece, with median 43. The 50 filtered dismissals took 31–63, also with median 43. Raw early completed 18 more route-local tests than raw 64 yet reached the same union of 79 fully reviewed IDs. Filtered early completed 15 more tests than filtered 64 and widened its union from 199 to 212 IDs. None of the four policies exhausted a route’s four slots or completed an entire candidate dictionary on a route. [Full test histories and terminal windows](results.json)

Each route row gives scored hours, filtered dictionary size, completed tests under each policy, and signed early-minus-fixed loss within each dictionary. Route visits are disjoint. A count of completed tests includes a dismissed candidate.

| Route | Scored hours | Eligible filtered IDs | Raw 64 | Raw early | Filtered 64 | Filtered early | Raw duration Δ nats | Filtered duration Δ nats |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 7 | 3235 | 182 | 50 | 65 | 50 | 63 | +0.0700 | +0.1256 |
| 8 | 960 | 92 | 15 | 15 | 15 | 15 | +0.0000 | +0.0000 |
| 9 | 5057 | 157 | 79 | 79 | 79 | 79 | +0.0000 | +0.0000 |
| 10 | 3060 | 317 | 47 | 47 | 47 | 47 | +0.0000 | +0.0000 |
| 11 | 170 | 249 | 2 | 4 | 2 | 3 | +0.0000 | +0.0000 |
| 12 | 1450 | 199 | 22 | 23 | 22 | 23 | +0.0000 | +0.0000 |
| 13 | 2388 | 242 | 37 | 37 | 37 | 37 | +0.0000 | +0.0637 |
| 14 | 1220 | 242 | 19 | 19 | 19 | 19 | +0.0000 | +0.0000 |

## New coefficients and later forecast influence

| Policy | Admissions | New rank directions | Redundant against earlier span | Never influenced p by ≥10⁻¹² | Raised loss vs zeroing learned coefficient |
|---|---:|---:|---:|---:|---:|
| Raw 64 | 1 | 0 | 1 | 0 | 1 |
| Raw early | 2 | 0 | 2 | 0 | 2 |
| Filtered 64 | 1 | 1 | 0 | 0 | 1 |
| Filtered early | 3 | 3 | 0 | 0 | 2 |

The raw arms admitted only algebraically dependent columns. Filtering admitted one independent direction under fixed duration and three under early rejection. All of those terms eventually changed a forecast. Removing a coefficient from a single issued forecast holds the other weights and history fixed. Positive cumulative differences mean including that term raised loss on its actual later observations. These three diagnostics can overlap. The source identifies neither a unique true interaction nor a harmful or helpful causal intervention. [Exact rank and term ablations](results.json)

| Policy | Route | Pair ID | Closing local time | Visit | log E₅ | First update visit | First exact effect visit | First ≥10⁻¹² visit | First ≥10⁻¹² local time | Later uses | Included−ablated nats |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Raw 64 | 9 | 46 | 2020-03-14T00:00:00-07:00 | 3008 | 3.519 | 3009 | 3010 | 3012 | 2020-03-14T04:00:00-07:00 | 2049 | +0.0263 |
| Raw early | 9 | 46 | 2020-03-14T00:00:00-07:00 | 3008 | 3.519 | 3009 | 3010 | 3012 | 2020-03-14T04:00:00-07:00 | 2049 | +0.0263 |
| Raw early | 7 | 53 | 2020-10-06T14:00:00-07:00 | 2734 | 5.876 | 2735 | 2736 | 2736 | 2020-10-07T11:00:00-07:00 | 501 | +0.1425 |
| Filtered 64 | 9 | 121 | 2020-03-14T00:00:00-07:00 | 3008 | 3.603 | 3009 | 3010 | 3011 | 2020-03-14T03:00:00-07:00 | 2049 | +0.1375 |
| Filtered early | 13 | 443 | 2020-01-16T10:00:00-08:00 | 1201 | 3.181 | 1202 | 1203 | 1203 | 2020-01-16T19:00:00-08:00 | 1187 | -0.0190 |
| Filtered early | 9 | 121 | 2020-03-14T00:00:00-07:00 | 3008 | 3.603 | 3009 | 3010 | 3011 | 2020-03-14T03:00:00-07:00 | 2049 | +0.1375 |
| Filtered early | 7 | 481 | 2020-04-01T14:00:00-07:00 | 2002 | 4.169 | 2003 | 2004 | 2004 | 2020-04-02T12:00:00-07:00 | 1233 | +0.1785 |

Admission preserved the parent prediction at the boundary because the new coefficient entered at zero. On route 9 the first later label trained both versions of their admitted term at local visit 3,009. Raw pair 46 first crossed the probability-effect threshold at 3,012, filtered pair 121 at 3,011. Small effects can remain below the numerical reporting threshold for several visits. [All admissions and exact effect times](admissions.csv)

## Commissioning and serving cost

| Policy | Warm fit, s | Filter construction, s | Forecast µs/hour | Update µs/hour | Total µs/hour | End coefficients | Peak retained array bytes | Served products | Shadow products |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Raw 64 | 0.1725 | 0.0000 | 16.83 | 12.87 | 29.70 | 369 | 3,352 | 2,049 | 17,540 |
| Raw early | 0.1733 | 0.0000 | 16.16 | 14.29 | 30.45 | 370 | 3,376 | 2,550 | 17,540 |
| Filtered 64 | 0.1746 | 0.1582 | 16.28 | 12.92 | 29.20 | 369 | 30,232 | 2,049 | 17,540 |
| Filtered early | 0.1743 | 0.1582 | 16.39 | 14.55 | 31.03 | 371 | 30,280 | 4,469 | 17,540 |
| Main effects | 0.1712 | 0.0000 | 10.17 | 9.76 | 19.94 | 368 | 3,008 | 0 | 0 |
| Warm-fixed four pairs | 0.8222 | 0.0000 | 11.33 | 10.59 | 21.94 | 400 | 3,776 | 70,160 | 0 |
| Full 990 pairs | 0.3276 | 0.0000 | 17.42 | 11.61 | 29.03 | 8288 | 193,088 | 17,364,600 | 0 |

Wall times are medians of three rotated numerical passes on this host, excluding shared data preparation, source verification, ledgers and audits. Each filtered standalone policy pays its entire 0.1582 s dictionary construction. The separate traced construction pass peaked at 7,308,065 additional bytes, including receipts and working arrays. The retained coordinate list consumed 26,880 bytes and is already included in each filtered model’s peak column. Construction evaluated 7,920 route–pair classifications over 7,776 grid states, materialized 7,698,240 pair products and certified 6,240 redundancies. It retained 1,680 route–candidate entries. [Filter operations, classification and checks](results.json) · [Seven-head cost table](costs.csv) · [Measured time and workspace](timing.json)

All four growers paid 17,540 shadow products, 87,700 offset forecasts and 87,700 evidence updates. Raw early added 15,249 stopping checks and 60,996 nonzero offset terms. Filtered early added 15,262 checks and 61,048 terms. Raw 64, raw early, filtered 64 and filtered early used 279, 297, 279 and 294 evidence resets. In the same order they served 2,049, 2,550, 2,049 and 4,469 pair products and trained a coefficient on every served product. No route saved future shadow work by filling its capacity. Both early rules spent more time per deployed row than the matched 64-visit rule. [Head operations and per-route histories](results.json)

Warm fixed-four selection used 17,516 pre-label main probabilities, 17,340,840 pair products and 86,704,200 pair-offset evidence additions. Symmetry of signed products reduced the likelihood computations to five per row, or 87,580 values, while each alternative still received its own evidence update. Selection retained a 332,640-byte evidence/index workspace, an additional 3,008-byte temporary backbone, and 6,305,760 bytes of copied input arrays. A fresh four-pair fit then replayed every warm row and made 70,064 pair coefficient updates. Full jointly trained every one of the 990 terms from warm row one, for 17,340,840 warm updates. [Warm selectors and cost](results.json) · [Saved pre-label warm path](ledgers/seattle_warm.csv.gz)

| Contextual model | Warm fit/init, s | Forecast µs/hour | Update µs/hour | Retained peak numeric bytes¹ | Candidate updates | Additive slope updates |
|---|---:|---:|---:|---:|---:|---:|
| FTRL | 0.0520 | 0.97 | 2.05 | 8,208 | 0 | 0 |
| Warm four-bit additive | 0.1438 | 3.01 | 2.28 | 512 | 0 | 70,160 |
| Full one-feature bank with sharing | 0.0001 | 16.18 | 7.80 | 32,584 | 789,300 | 0 |
| Dense one-feature search, common clock | 0.0002 | 19.22 | 11.70 | 3,584 | 69,136 | 0 |

¹ FTRL uses a Python tag dictionary. Its value is a numeric-payload lower bound of three float64 values per tag, excluding object, key and table memory. Its shared timing comes from one instrumented pass covering all source hours. The other three controls use three rotated passes in their own benchmark. Their constructor times exclude the shared warm router and FTRL. Across both phases FTRL read and updated 280,448 tags and ended with 342 distinct coordinates. The warm router used 788,220 candidate updates. [Contextual numerical kernels and accounting](controls.py) · [Timing passes](timing.json)

## Calendar path and verification

The table compares each early policy with its matched fixed duration in chronological calendar months, with running cumulative differences from the first deployment hour. A negative value favors early rejection. Rows through 2019 precede the first admission on every policy. Reaching more candidates can change review counts without changing served loss while all pair coefficients remain zero.

| Seattle month | Hours | Raw monthly Δ | Raw cumulative Δ | Filtered monthly Δ | Filtered cumulative Δ |
|---|---:|---:|---:|---:|---:|
| 2019-01 | 744 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| 2019-02 | 672 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| 2019-03 | 743 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| 2019-04 | 720 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| 2019-05 | 744 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| 2019-06 | 720 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| 2019-07 | 744 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| 2019-08 | 744 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| 2019-09 | 720 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| 2019-10 | 744 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| 2019-11 | 719 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| 2019-12 | 744 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |
| 2020-01 | 744 | +0.0000 | +0.0000 | +0.0119 | +0.0119 |
| 2020-02 | 696 | +0.0000 | +0.0000 | -0.0326 | -0.0206 |
| 2020-03 | 743 | +0.0000 | +0.0000 | +0.0664 | +0.0457 |
| 2020-04 | 720 | +0.0000 | +0.0000 | +0.0498 | +0.0955 |
| 2020-05 | 744 | +0.0000 | +0.0000 | -0.1495 | -0.0540 |
| 2020-06 | 720 | +0.0000 | +0.0000 | -0.0061 | -0.0601 |
| 2020-07 | 744 | +0.0000 | +0.0000 | +0.1558 | +0.0956 |
| 2020-08 | 744 | +0.0000 | +0.0000 | -0.0067 | +0.0890 |
| 2020-09 | 720 | +0.0000 | +0.0000 | -0.1106 | -0.0217 |
| 2020-10 | 744 | -0.0076 | -0.0076 | +0.0218 | +0.0001 |
| 2020-11 | 719 | +0.0429 | +0.0353 | -0.0364 | -0.0363 |
| 2020-12 | 744 | +0.0347 | +0.0700 | +0.2256 | +0.1893 |

A separate UTC-grid reconstruction checked all 35,056 warm and deployment input tuples and labels. A further CSV summation reproduced all eleven cumulative loss totals, all monthly and route totals, all paired growth contrasts to less than 10⁻⁹ nat, every threshold action count, and the realized probe, stop-check, served-product and admission counts. Three rotated central replays matched on the fourteen-value per-row probability/logit digest and work counters. The City publishes these data monthly. Archive feedback after each hour, the 100-passage decision threshold and the measured timing are study assumptions. The result is specific to this counter, calendar window and feedback model. [Source verification](source_verification.json) · [Results and digests](results.json) · [Primary ledger](ledgers/seattle.csv.gz)
