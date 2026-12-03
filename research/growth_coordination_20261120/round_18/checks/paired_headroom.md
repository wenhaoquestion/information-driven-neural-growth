# How often could changing direction rescue a Thomas Street observation shift?

In January–August 2026, the delayed fixed reference missed the pedestrian threshold on 31 of its 581 scheduled shifts. Only **one** would have succeeded in the other direction at that same hour. At the other 30 hours neither direction reached 25 passages. For the quarter calendar, switching direction could recover three of its 30 misses. A different choice of hours could have recovered every miss in hindsight, even while keeping each forecast's original direction preference. These are ceilings on the recorded outcomes. They do not establish which hours a forecast could identify in advance.

## Outcomes on both sides of each hour

Both direction targets were settled at every intended hour in both archives. The clocks share the same outcomes. The first two rows below count each physical hour once. The clock-specific schedules use those hours differently.

| Held-out window | Hours | North only | South only | Both | Neither | Any positive |
|---|---:|---:|---:|---:|---:|---:|
| Jan 2024–Dec 2025 | 17,540 | 232 | 1,968 | 6,724 | 8,616 | 8,924 |
| Jan–Aug 2026 | 5,831 | 99 | 599 | 2,393 | 2,740 | 3,091 |

A hit means the archived direction reached the threshold. A switchable miss means the chosen direction missed and the other reached it. The four joint-state columns below describe only the originally selected hours. Hits plus switchable misses plus neither equals the original shift count. The last column counts the wrong directions across **every** intended hour if the forecast's within-hour direction preference were used everywhere, including hours outside its shift budget.

| Window | Release | Forecast | Shifts | North only | South only | Both | Neither | Hits | Switchable misses | All-hours wrong directions |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2024–25 | Delayed | Reference | 1,746 | 11 | 225 | 1,415 | 95 | 1,633 | 18 | 163 |
| 2024–25 | Delayed | Quarter | 1,746 | 9 | 205 | 1,435 | 97 | 1,640 | 9 | 165 |
| 2024–25 | Prompt | Reference | 1,746 | 11 | 225 | 1,414 | 96 | 1,630 | 20 | 169 |
| 2024–25 | Prompt | Quarter | 1,746 | 6 | 201 | 1,446 | 93 | 1,647 | 6 | 158 |
| 2026 | Delayed | Reference | 581 | 2 | 67 | 482 | 30 | 550 | 1 | 63 |
| 2026 | Delayed | Quarter | 581 | 3 | 58 | 493 | 27 | 551 | 3 | 63 |
| 2026 | Prompt | Reference | 581 | 2 | 68 | 480 | 31 | 549 | 1 | 63 |
| 2026 | Prompt | Quarter | 581 | 3 | 55 | 497 | 26 | 552 | 3 | 62 |

On the delayed reference schedule in 2024–25, eight chosen northbound shifts would have hit southbound, and ten chosen southbound shifts would have hit northbound. The sole recoverable 2026 reference miss on each clock was southbound at a north-only hour. The quarter calendar selected southbound for every shift in both windows. Every switchable scheduled miss in the table occurred under a strict probability preference. Changing the rule for equal direction probabilities would recover none of them while holding the selected hours fixed.

## What changing hours adds

For one month let K be its original shift budget, S its selected hours, and c(h) the binary result in the forecast's preferred direction. Write u(h) for the maximum of the two direction outcomes. Holding S fixed, a hindsight choice of direction attains the sum of u(h) over S, since hours have independent decision constraints. Its exact gain is the number of switchable misses. Using the same direction rule at all hours, that number over the full month is the difference between total any-positive hours and total preferred-direction hits.

With unrestricted choice of hours and directions, at most K distinct hours can hit and at most the month's sum of u(h) can hit. Choosing any K positive hours if available, or all positives plus enough other hours to fill the budget, attains the smaller bound. After correcting directions on S, let N be selected neither-positive hours, and U be unselected any-positive hours. Exchanging one of each gains one, so **min(N,U)** is exactly the additional gain from reselecting hours. Those additional gains equal every entry in the “Neither” column for these archives. This calculation respects each separate monthly budget.

There is another way to attain a hindsight ceiling. Hold the original direction decision fixed for every possible hour, and reselect hours alone. The same argument gives min(K, total c(h)). In every month and arm here, this already equals K. Thus the hour-only and direction-only possibilities overlap. Adding their individual gains would count some missed shifts twice.

## Reconstruction and reusable table

The check used only the frozen Round 17 and Round 18 issued panel and schedule files and their receipts. It compared SHA-256 digests of both files to each independent reproduction record. It then chose the larger original binary64 probability in each hour, resolved exact ties using the registered SHA-256 key with its original timestamp and cardinal suffix, ranked hours, and retained floor(hours/10) each month. Every rank, timestamp, direction, probability, tie digest, issue time and label agreed on all 9,308 archived shifts across both clocks and forecasts. Published month-by-direction hit and shift counts also agreed. The fixed warm residual appears as `fixed_fit` in 2024–25 and `reference` in 2026. Prompt and delayed denote the registered one- and two-month release lags. [Round 17 outcomes protocol](../../round_17/evaluation/OUTCOMES_PROTOCOL.md) · [Round 18 outcomes protocol](../evaluation/OUTCOMES_PROTOCOL.md)

The monthly CSV has 384 rows. For each window, clock, month and forecast, `forecast_direction` splits hours by the model's preferred northbound or southbound direction, with a separate combined row. The `all_` and `selected_` columns give joint state counts, actual hits, switchable misses, any-positive hours and tie counts on each set. The combined row gives the monthly ceilings, since the budget is shared across directions. The JSON records hashes and totals. The script also exhaustively checks the ceiling formulas on all 4,096 combinations of three-hour joint outcomes, original direction choices and selected-hour subsets. Run `python3 research/growth_coordination_20261120/round_18/checks/paired_headroom.py` from the repository root. [Monthly table](paired_headroom.csv) · [Totals and hashes](paired_headroom.json) · [Audit code](paired_headroom.py)
