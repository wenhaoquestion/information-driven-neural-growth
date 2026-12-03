# Does modeling dependence help find one-direction-only hours at Thomas Street?

**Predecessor feasibility study.** The quarter-smoothed four-state model reduced joint log loss in both Thomas Street windows under both clocks. Its exclusive-event schedule recovered fewer observed hits than independence in three comparisons and tied in one. Under delayed release, it changed 315 of 1,746 selected hours in 2024–25 and 43 of 581 in January–August 2026. Both methods chose the same direction at every hour. These retrospective results describe one site and a fixed calendar model. The Elliott Bay study tests a different site and adaptive trees. [Round 19 specification](../BRIEF.md)

## What the schedules caught

An exclusive hit requires at least 25 pedestrian passages in the chosen direction and fewer than 25 in the other. A busy hit requires at least 25 in the chosen direction and allows both directions to be busy. The two exclusive schedules choose the same monthly number of shifts. “Changed hours” counts replacements once. The ordinary schedule ranks by the shared busy marginals and is identical for both models.

| Held-out window | Release | Shifts | Changed hours | Exclusive hits, joint / product | Busy hits on exclusive schedules, joint / product | Busy hits on ordinary schedule |
|---|---|---:|---:|---:|---:|---:|
| 2024–25 | Delayed | 1,746 | 315 | 563 / 573 | 1,110 / 1,229 | 1,643 |
| 2024–25 | Prompt | 1,746 | 242 | 567 / 580 | 1,155 / 1,226 | 1,651 |
| Jan–Aug 2026 | Delayed | 581 | 43 | 221 / 221 | 441 / 445 | 552 |
| Jan–Aug 2026 | Prompt | 581 | 62 | 220 / 228 | 437 / 436 | 552 |

Under delayed release the joint and product schedules both captured 483 exclusive hits on shared hours in 2024–25, and 215 in 2026. On the replaced hours they captured 80 versus 90 earlier and six apiece later. The calendar joint model had more, equal, or fewer monthly exclusive hits than the product in 10/6/8 of the earlier delayed months and 3/2/3 of the later ones. The prompt counts were 6/9/9 and 3/1/4. The ordinary schedule itself captured 203 and 59 exclusive hits in the delayed windows and 196 and 54 with prompt release. Both archival windows had complete north/south labels on every scored hour.

## Joint and marginal forecast loss

The two models have exactly equal marginal probabilities, including on both-busy and neither-busy hours. The product joint loss equals the sum of its two binary marginal losses on each observed pair. Values below are cumulative natural-log loss. The joint model's separate direction losses are also those shown in the last two columns.

| Held-out window | Release | Complete pairs | Four-state joint | Four-state product | Joint saving | North marginal | South marginal |
|---|---|---:|---:|---:|---:|---:|---:|
| 2024–25 | Delayed | 17,540 | 9,719.981 | 10,890.926 | 1,170.945 | 5,930.223 | 4,960.703 |
| 2024–25 | Prompt | 17,540 | 9,567.531 | 10,726.533 | 1,159.002 | 5,867.757 | 4,858.776 |
| Jan–Aug 2026 | Delayed | 5,831 | 2,954.724 | 3,431.086 | 476.361 | 1,847.327 | 1,583.759 |
| Jan–Aug 2026 | Prompt | 5,831 | 2,937.555 | 3,412.354 | 474.799 | 1,839.510 | 1,572.845 |

## Why direction is invariant and hours move

Write N and S for the joint base's north and south busy marginals, J for its both-busy probability, and C = J − NS for its within-hour covariance. Joint exclusive forecasts are N − J and S − J. The corresponding product forecasts are N − NS and S − NS. Each product forecast adds the same C, so all three direction comparisons, including ordinary busy, have the same signed difference N − S. The maximum product exclusive score at each hour equals the maximum joint exclusive score plus C. Differences in C across hours can therefore change the cutoff.

We computed both direction scores independently with exact rational arithmetic for all 4,608 calendar cell distributions across issues and clocks. Each model separately broke true probability ties with the common time/cardinal SHA-256 key. Across 46,742 clock-hours there were zero direction disagreements, including 4,682 delayed and 4,649 prompt direction ties. Forecast covariance was positive on every scored hour. The monthly Kth-hour comparisons quantify how much independence increased its estimated exclusive probability for that same candidate hour.

| Window and release | Mean C at joint cutoff | Mean C at product cutoff | Sum of extra C on product-selected hours | Joint model's expected hit advantage on its own hours | Product model's expected hit advantage on its own hours |
|---|---:|---:|---:|---:|---:|
| 2024–25 delayed | 0.10758 | 0.12694 | 26.395 | 12.119 | 14.276 |
| 2024–25 prompt | 0.10971 | 0.11098 | 18.530 | 8.986 | 9.544 |
| 2026 delayed | 0.08794 | 0.11176 | 1.562 | 1.120 | 0.442 |
| 2026 prompt | 0.10734 | 0.10027 | 3.028 | 1.126 | 1.903 |

The first two columns average equally over months; the Kth hour can differ between the schedules. Each model maximizes its own sum of exclusive probabilities under the monthly budget. Subtracting these sums on the two chosen sets shows that their two nonnegative expected advantages add to the covariance sum on the product schedule minus that on the joint schedule. The program verifies this identity exactly each month. The expected advantages use fitted probabilities. The first table counts actual hits.

## Source, fitting, timing and storage

The archived Round 18 source reader verified the original Round 17 January 2022–December 2025 edition and Round 18 January–August 2026 edition by SHA-256. It retained the original local grid, direction validity and DST exclusions. Of 17,516 intended warm hours in 2022–23, 15,729 had complete pairs and 1,787 had both directions missing. Before issuing month t, each clock added only complete pairs from the release due at t. January 2024 therefore used 14,985 complete pairs through November 2023 on the delayed clock and 15,729 through December on the prompt clock. The same counts continued across January 2026. That issue used history through November and December 2025, respectively. [Earlier source verification](../../round_17/evaluation/source/source_verification.json) · [Continuation verification](../../round_18/evaluation/source/source_verification.json)

Each of 72 local hour × weekday/Saturday/Sunday cells keeps four pooled and four state counts per calendar quarter. With counts nₖ and n pooled, and mₖ and m for the issue quarter, the base probability of state k is **[mₖ(n+2) + 16(2nₖ+1)] / [(m+32)(n+2)]**. This is the registered two-stage shrinkage. The code checks it against direct evaluation for each cell and issue. The induced pooled marginal has one pseudo-observation per binary class, which differs from the earlier Thomas Street binary calendar's half-observation per class.

The implementation maintains 1,440 count slots per clock, equivalent to 11,520 bytes if packed as 64-bit integers, exclusive of pending data, working predictions, hash keys and forecasts. Pooled counts can also be recovered by summing the quarters. The product calculation shares the same counts. Each complete release needs two counter increments. Across the 32 scored issues per clock, delayed/prompt inspected 39,399/40,143 released hours, applied 37,612/38,356 complete-pair updates, formed 2,304 four-state distributions apiece, and ranked 70,113 hour records apiece across three schedules. Each schedule sorts H preferred-direction records per issue, using O(H log H) comparisons and O(H) ranking space. The audit retained the retrospective source grid and schedule arrays in memory.

One instrumented Python 3.12.14 run on arm64 macOS spent 1.70 s reconstructing, verifying and preparing the shared source. Delayed/prompt seconds were 0.007/0.007 updating counts, 0.065/0.065 building and checking both distributions, 0.280/0.277 ranking three schedules, and 0.044/0.043 scoring and checking them. These are joint audit timings with exact arithmetic and verification work. They exclude final output serialization. No tree fitting enters these measurements.

The monthly CSV includes last available release, training pair counts, exact-schedule hashes, hits on shared and replaced hours, covariance and probability at each cutoff, number tied there, score gap to the next hour, selection-weighted covariances and losses. State counts reproduce the earlier independent joint-outcome audit. From the repository root run `.venv/bin/python research/growth_coordination_20261120/round_19/checks/dependence_thomas.py`. [Monthly table](dependence_thomas.csv) · [Summary and hashes](dependence_thomas.json) · [Reproducible code](dependence_thomas.py) · [Earlier joint-state audit](../../round_18/checks/paired_headroom.md)
