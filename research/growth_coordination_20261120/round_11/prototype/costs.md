# What the birth gate costs

Each of 24 paired seeds supplied 384 warm labels and 12,288 scored visits to one route with 12 signed features. The warm law already contained AB. The strong shift added a second disjoint interaction at scored visit 2,049. Work here includes warm training, every scored forecast and its subsequent update. Entries are means per seed. All nine learned heads made 152,064 main-slope updates and materialized 299,520 signed feature values including the second validation pass. The base read one supplied probability per scored visit. [Registered protocol](PROTOCOL.md) · [Per-seed counts](results/resources.json)

## Strong disjoint shift

| Policy | Factor coordinates trained, warm / lifetime | Served pair products, lifetime | Exact score entries updated | Confirmation components | State at cut / peak, B | Final optimizer, B |
|---|---|---|---|---|---|---|
| Selected birth | 4,608 / 277,056 | 0 | 123,552 | 9,360 | 2,060 / 2,212 | 200.0 |
| Blind birth | 4,608 / 277,056 | 0 | 123,552 | 9,360 | 1,994 / 2,146 | 200.0 |
| Explicit birth | 4,608 / 152,064 | 10,416 | 123,552 | 9,360 | 1,994 / 1,994 | 112.0 |
| Rank one | 4,608 / 152,064 | 0 | 0 | 0 | 304 / 304 | 104.0 |
| Dense rank two | 9,216 / 304,128 | 0 | 0 | 0 | 496 / 496 | 200.0 |
| Singleton at cut | 4,608 / 299,520 | 0 | 0 | 0 | 496 / 496 | 200.0 |
| Exact four-slot grower | 0 / 0 | 27,064 | 780,560 | 59,133 | 1,802 / 1,866 | 8.0 |
| Linear | 0 / 0 | 0 | 0 | 0 | 112 / 112 | 8.0 |
| Normalized exhaustive | 0 / 0 | 836,352 | 0 | 0 | 1,696 / 1,696 | 8.0 |
| Supplied base | 0 / 0 | 0 | 0 | 0 | 0 / 0 | 0.0 |

Selected birth saved 27,072 factor-coordinate updates per seed relative to dense rank two. It spent 123,552 signed pair products on nomination, updated the same number of scores, and ranked 1,836 candidate magnitudes. Rank one avoided all nomination and confirmation work. At the same reviews, the explicit arm made 10,416 updates to one new coefficient per seed. Selected made 124,992 updates to its new factor coordinates across those visits. The original four-slot grower updated 780,560 score entries per seed. Each score-entry update also reads one freshly computed signed pair product. Forecast coefficient updates are counted separately.

The selected arm made 66 endpoint-bit draws per route at commissioning. Blind and cut selected one coordinate after reading 132 endpoint indices. Cut released the 1,056-byte pair table after installation. The original exact grower and three birth gates retained their tables. Peak state measures persistent array payloads, which exclude Python containers and temporary arrays.

## Search duration by shift

| Shift | Births / 24 | Censored | Pre-onset births | Mean visit among births | Mean live labels, all | Mean exact entries, all | Mean subsequent labels among births | Original exact entries after matched birth, among births |
|---|---|---|---|---|---|---|---|---|
| Strong disjoint CD | 24 | 0 | 6 | 1,872.0 | 1,872.0 | 123,552 | 10,416.0 | 657,008 |
| Weak disjoint CD | 24 | 0 | 6 | 2,101.3 | 2,101.3 | 138,688 | 10,186.7 | 586,608 |
| Linear C | 15 | 9 | 6 | 4,872.5 | 7,653.3 | 505,120 | 7,415.5 | 482,381 |
| Reverse AB | 24 | 0 | 6 | 1,837.3 | 1,837.3 | 121,264 | 10,450.7 | 689,216 |
| Stationary | 15 | 9 | 6 | 3,426.1 | 6,749.3 | 445,456 | 8,861.9 | 582,912 |

The closing label contributes to the residual statistic and confirmation. On each route, selected, blind and explicit then stop nomination and use zero subsequent exact-score updates. Each censored path trains all 66 residual scores for 12,288 visits, or 811,008 score entries. The four-slot grower can continue searching after its last observed admission until capacity or the end of observation. [Per-seed exposure and conditional denominators](results/resources.json)

## Elapsed time and temporary allocations

The separate matched fixture has two 12-feature routes, 384 total warm rows and 2,048 scored rows. Times are medians from three serial rotations. Scratch is the maximum traced allocation above both call endpoints from a separate pass. These bytes omit untraced native library allocations. The main resource receipt also gives measured times for every registered seed, where concurrent workers affect elapsed costs.

| Policy | Warm, ms | Forecast, µs | Update, µs | Warm scratch, B | Forecast scratch, B | Update scratch, B |
|---|---|---|---|---|---|---|
| Selected birth | 5.82 | 17.44 | 23.78 | 4,328 | 1,340 | 1,712 |
| Blind birth | 6.93 | 14.69 | 20.27 | 1,786 | 1,340 | 1,712 |
| Explicit birth | 5.82 | 17.68 | 25.50 | 1,048 | 1,340 | 1,712 |
| Rank one | 5.64 | 8.85 | 13.53 | 188 | 966 | 1,002 |
| Dense rank two | 16.85 | 12.84 | 21.61 | 1,096 | 966 | 1,002 |
| Singleton at cut | 5.82 | 12.83 | 23.04 | 5,292 | 966 | 1,002 |
| Exact four-slot grower | 3.46 | 20.50 | 19.73 | 0 | 1,469 | 1,576 |
| Linear | 3.29 | 8.21 | 8.43 | 787 | 1,037 | 1,002 |
| Normalized exhaustive | 4.13 | 12.23 | 11.17 | 2,296 | 1,542 | 1,352 |
| Supplied base | 0.00 | 0.06 | 0.00 | 0 | 64 | 0 |

On the matched fixture the selected arm took 41.22 µs per forecast/update pair versus 34.46 for dense rank two, 43.19 for explicit birth, 22.38 for rank one and 40.23 for exact growth. Each figure sums the two displayed phase medians. [Timing and traced allocation scope](timing.json)

## Seattle continuation

The historical replay warmed on 52,572 eligible hours from the two pinned 2017–2022 editions, then scored 17,529 hours in 2023–2024. Of 13 routes, 1 opened and 12 reached the horizon without a qualifying review. Across routes, the gated heads updated 2,568,290 exact score entries through local birth or censoring and zero after birth. Selected trained its second factor on 1,620 subsequent labels. The three gates and cut paid the common pair filter construction when deployed individually, as did the original exact grower. It cost 0.200 s for this router. Head commissioning and scored inference below exclude the common upstream FTRL/router when applicable. Forecast plus update is the median of paired timing passes. [Full public cost attribution](../evaluation/RESULTS.md)

| Policy | Head warm, s | Filter, s | Median forecast + update, µs/hour | Final state, B | Peak state, B | Traced warm peak, B | Scored peak above warm, B |
|---|---|---|---|---|---|---|---|
| Selected birth | 0.867 | 0.200 | 41.70 | 77,118 | 77,118 | 141,659 | 26,258 |
| Blind birth | 0.858 | 0.200 | 39.11 | 64,248 | 64,248 | 124,888 | 26,258 |
| Explicit birth | 0.848 | 0.200 | 38.41 | 63,544 | 63,568 | 123,989 | 25,442 |
| Rank one | 0.847 | 0.000 | 27.25 | 14,248 | 14,248 | 36,957 | 2,829 |
| Dense rank two | 1.207 | 0.000 | 34.69 | 23,608 | 23,608 | 61,182 | 3,277 |
| Singleton at cut | 0.857 | 0.200 | 33.76 | 23,608 | 23,608 | 112,341 | 3,381 |
| Exact four-slot grower | 0.523 | 0.200 | 35.11 | 54,232 | 54,232 | 100,186 | 37,269 |
| Linear | 0.530 | 0.000 | 20.60 | 4,888 | 4,888 | 20,283 | 2,557 |
| Normalized exhaustive | 1.236 | 0.000 | 35.81 | 313,768 | 313,768 | 416,509 | 19,382 |
| FTRL | 0.147 | 0.000 | 3.36 | ≥8,328 | — | — | — |
| Warm additive four | 0.463 | 0.000 | 5.45 | 832 | 832 | — | — |
| Full shared bank | 0.000 | 0.000 | 23.86 | 52,704 | 52,704 | — | — |

Selected used 77,118 persistent numerical bytes at the end, compared with 23,608 for dense rank two, 63,544 for explicit birth, 14,248 for rank one and 54,232 for exact growth. The continued search on untriggered routes contributes work throughout the window. The selected head kept the exact-score tables and its endpoint assignment arrays after triggering on one route. [Public timing](../evaluation/timing.json) · [Public allocations](../evaluation/allocations.json)
