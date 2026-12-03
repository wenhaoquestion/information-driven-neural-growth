# What a one-month delay cost on Seattle’s 2023–2024 panels

Using the latest completed month of history saved **38.31 nats** over the two-year run, or **2.19 nats per 1,000 settled hours**, compared with waiting one extra month. The advantage appeared in both 2023 and 2024 and in 23 of the 24 target months. The two rolling policies each issued 6,333 alerts on settled hours. Delay changed 16 individual decisions and produced three additional false alarms and three additional misses. [Hour-level forecasts and outcomes](calendar_panels.csv.gz)

The 24 panels forecast whether Seattle’s Fremont Bridge sensors would record at least 100 combined passages in each target hour. Of 17,540 intended hours, 17,529 had valid totals and 6,867 met the threshold. The 11 unsettled hours fell on April 18, 2023, from 00:00 through 10:00 PDT. The model issued a probability for each one. Calendar exclusions for the spring gap and autumn fold were fixed before acquisition. The two years contributed 8,747 of 8,758 and 8,782 of 8,782 intended settlements, respectively. These forecast and release times are retrospective assumptions. The City archive does not establish when individual months first became publicly available. [Source and coverage](../source/README.md) · [Registered release and scoring rules](PROTOCOL.md)

## What each release policy achieved

Every month-start panel uses the target hour and its weekday, Saturday or Sunday group. Within that cell, the estimated probability is (positive historical hours + ½) / (valid historical hours + 1). Prompt rolling includes the entire preceding month. Delayed rolling stops a month earlier. The two frozen controls keep the corresponding initial histories. All losses below use natural logarithms. Alert counts use the registered threshold of at least 0.5 and count only settled targets.

| Policy | 2023 loss | 2024 loss | Two-year loss | Nats/1,000 | Alerts | False alarms | Misses | Unit-cost errors |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Prompt rolling | 2,930.708 | 2,980.947 | 5,911.655 | 337.250 | 6,333 | 1,247 | 1,781 | 3,028 |
| Delayed rolling | 2,951.097 | 2,998.864 | 5,949.962 | 339.435 | 6,333 | 1,250 | 1,784 | 3,034 |
| Frozen November 2022 | 2,922.679 | 3,003.065 | 5,925.744 | 338.054 | 6,367 | 1,259 | 1,759 | 3,018 |
| Frozen December 2022 | 2,930.008 | 3,010.713 | 5,940.721 | 338.908 | 6,367 | 1,259 | 1,759 | 3,018 |

Prompt rolling had the lowest two-year probability loss. Both frozen policies made 3,018 unit-cost errors, ten fewer than prompt rolling. They issued the same 6,367 alerts despite assigning different probabilities to all 17,529 settled hours. Frozen November led the probability ranking in 2023, then finished behind both rolling models in 2024. Five prompt rolling forecasts and four delayed rolling forecasts landed exactly on 0.5 and counted as alerts. Neither frozen control had a tie. [Detailed scores and tie counts](calendar_results.json)

## Paired changes in forecasts and decisions

Each row subtracts the second policy’s loss from the first. A positive difference favors the second policy. “On” and “off” describe the move from the second policy to the first. The four switch columns split decisions by the observed outcome. An alert on a negative hour is a false alarm, and turning an alert off on a positive hour adds a miss.

| First minus second | 2023 nats | 2024 nats | Total nats | Δ/1,000 | Changed probabilities | Alert switches | On, negative | On, positive | Off, negative | Off, positive |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delayed rolling − prompt rolling | +20.389 | +17.917 | +38.306 | +2.185 | 17,529 | 16 | 4 | 4 | 1 | 7 |
| Frozen November 2022 − delayed rolling | -28.419 | +4.201 | -24.218 | -1.382 | 16,785 | 34 | 9 | 25 | 0 | 0 |
| Frozen December 2022 − prompt rolling | -0.700 | +29.766 | +29.066 | +1.658 | 16,785 | 34 | 12 | 22 | 0 | 0 |
| Frozen November 2022 − frozen December 2022 | -7.329 | -7.648 | -14.977 | -0.854 | 17,529 | 0 | 0 | 0 | 0 | 0 |
| Frozen November 2022 − prompt rolling | -8.030 | +22.118 | +14.088 | +0.804 | 17,529 | 34 | 12 | 22 | 0 | 0 |
| Frozen December 2022 − delayed rolling | -21.089 | +11.849 | -9.240 | -0.527 | 16,857 | 34 | 9 | 25 | 0 | 0 |

All 16 rolling-policy alert switches occurred in 2023, four each in February, May, June and September. The first was Sunday, February 5 at 10:00 PST. The February 1 panel assigned 0.493730 with prompt history and 0.501592 with delayed history. The counter saw fewer than 100 passages, so using the extra month avoided a false alarm. In 2024 the probabilities still differed for every settled hour and the classifications agreed throughout. The May 2023 panel was the only month in which delaying reduced rolling log loss. [Forecast ledger](calendar_panels.csv.gz)

## Availability and losses by target month

The rolling histories continue across New Year. The January 2023 panels used 52,572 eligible training labels through December 2022 or 51,828 through November 2022. In January 2024 the cutoffs moved to December 2023 and November 2023, with 61,319 and 60,575 eligible training labels, respectively. Frozen histories stayed at their original cutoffs for both years. The last rolling panels in December 2024 incorporated labels through November or October 2024. [Per-issue histories, cell digests and issuance times](calendar_results.json)

| Target month | Intended | Settled | Positives | Prompt loss | Delayed loss | Frozen Nov loss | Frozen Dec loss | Delay − prompt | Alert switches |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023-01 | 744 | 744 | 176 | 240.55 | 243.32 | 243.32 | 240.55 | +2.76 | 0 |
| 2023-02 | 672 | 672 | 138 | 232.02 | 234.03 | 237.31 | 234.03 | +2.00 | 4 |
| 2023-03 | 743 | 743 | 228 | 209.29 | 210.30 | 212.23 | 211.44 | +1.01 | 0 |
| 2023-04 | 720 | 709 | 220 | 208.50 | 209.06 | 211.22 | 210.58 | +0.56 | 0 |
| 2023-05 | 744 | 744 | 398 | 272.27 | 271.45 | 262.39 | 266.10 | -0.82 | 4 |
| 2023-06 | 720 | 720 | 390 | 285.69 | 288.69 | 279.18 | 282.70 | +3.00 | 4 |
| 2023-07 | 744 | 744 | 433 | 305.63 | 309.78 | 301.04 | 305.74 | +4.15 | 0 |
| 2023-08 | 744 | 744 | 417 | 251.39 | 255.25 | 250.24 | 254.57 | +3.86 | 0 |
| 2023-09 | 720 | 720 | 339 | 214.59 | 216.21 | 215.24 | 217.90 | +1.62 | 4 |
| 2023-10 | 744 | 744 | 297 | 197.08 | 197.62 | 197.41 | 198.83 | +0.54 | 0 |
| 2023-11 | 719 | 719 | 220 | 215.69 | 216.17 | 215.80 | 214.70 | +0.48 | 0 |
| 2023-12 | 744 | 744 | 145 | 298.01 | 299.24 | 297.30 | 292.87 | +1.23 | 0 |
| 2024-01 | 744 | 744 | 143 | 283.51 | 286.10 | 285.43 | 281.06 | +2.59 | 0 |
| 2024-02 | 696 | 696 | 200 | 193.86 | 195.18 | 196.79 | 195.68 | +1.31 | 0 |
| 2024-03 | 743 | 743 | 240 | 220.69 | 221.22 | 223.35 | 222.80 | +0.54 | 0 |
| 2024-04 | 720 | 720 | 295 | 191.07 | 191.47 | 191.96 | 193.46 | +0.40 | 0 |
| 2024-05 | 744 | 744 | 341 | 252.13 | 252.59 | 251.55 | 253.63 | +0.46 | 0 |
| 2024-06 | 720 | 720 | 371 | 251.47 | 252.58 | 250.98 | 254.37 | +1.11 | 0 |
| 2024-07 | 744 | 744 | 454 | 335.78 | 339.05 | 338.23 | 343.15 | +3.27 | 0 |
| 2024-08 | 744 | 744 | 419 | 262.50 | 266.36 | 267.13 | 271.44 | +3.86 | 0 |
| 2024-09 | 720 | 720 | 368 | 220.05 | 222.14 | 225.26 | 228.63 | +2.09 | 0 |
| 2024-10 | 744 | 744 | 300 | 211.71 | 212.33 | 216.93 | 218.06 | +0.62 | 0 |
| 2024-11 | 719 | 719 | 189 | 257.35 | 257.43 | 256.67 | 254.24 | +0.08 | 0 |
| 2024-12 | 744 | 744 | 146 | 300.82 | 302.42 | 298.78 | 294.20 | +1.59 | 0 |

## Standalone policy costs and reproduction

Each policy used 72 cells with two signed 64-bit counts per cell, for 1,152 bytes of retained count state. At each of 24 issues it computed 72 cell probabilities, selected the corresponding value for every intended calendar hour, and held the issued probabilities fixed for the month. The table counts the initial history and every subsequent eligible label used by that policy. Each label contributes two additions, including addition of zero to the positive-count register when the label is negative.

| Policy | Historical labels processed | Count additions | Cell probability evaluations | Hourly probabilities issued | Settled scores |
|---|---:|---:|---:|---:|---:|
| Prompt rolling | 69,357 | 138,714 | 1,728 | 17,540 | 17,529 |
| Delayed rolling | 68,638 | 137,276 | 1,728 | 17,540 | 17,529 |
| Frozen November 2022 | 51,828 | 103,656 | 1,728 | 17,540 | 17,529 |
| Frozen December 2022 | 52,572 | 105,144 | 1,728 | 17,540 | 17,529 |

The 1,152 bytes cover persistent counts only. The replay also allocates a 72-entry probability table per policy, monthly calendars and panels, indexed source labels, and the combined reporting ledger. The study measured logical work and count-array size. It did not instrument total process memory or wall time. None of the monthly models uses an hourly count lag.

The independent verifier reads the three pinned City editions, enumerates targets in physical UTC, reconstructs the historical cell counts by cutoff, then checks every probability, all 24 ordered panel digests, and all 162 monthly, annual and two-year paired summaries. It matched all 70,160 issued probabilities. The largest discrepancy in cumulative log loss was 7.28 × 10⁻¹² nats. A second scorer run reproduced the compressed ledger byte for byte. [Verification receipt](calendar_verification.json) · [Monthly protocol lock](protocol_lock.json) · [Scorer and verifier lock](implementation_lock.json) · [Hourly source custody](../source/implementation_lock.json)

From the project root, reproduce the score and independent validation with the following commands.

```sh
d=research/growth_coordination_20261120/round_11/evaluation/monthly
.venv/bin/python -I -B "$d/calendar.py"
.venv/bin/python -I -B "$d/verify_calendar.py"
```
