# Which Seattle high-volume alerts changed?

An alert predicts at least 100 crossings in the coming Fremont Bridge hour. The same 17,516 issued hours in 2021–2022 included **6,092 events** and **11,424 non-events**. The alert fires when the issued probability equals or exceeds the stated threshold. [Registered decisions](PROTOCOL.md) · [Source coverage](source/coverage.json)

## Compressed nomination against the 64-visit lexicographic rule

Compressed nomination saved 2.961 cumulative nats against lex64. The two policies disagreed on 19 hours at 0.20, 6 hours at 0.50 and 4 hours at 0.80. The four direction columns count all changed hours, separating the crossings actually observed from the hours below 100. An added true alert recovers a miss. A removed false alert avoids a false alarm.

| Threshold | Changed / all hours | Added true alerts | Added false alerts | Removed true alerts | Removed false alerts | Corrected / introduced errors | Cost Δ |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.20 | 19 / 17,516 | 3 | 7 | 1 | 8 | 11 / 8 | -1.80 |
| 0.50 | 6 / 17,516 | 2 | 3 | 0 | 1 | 3 / 3 | +0.00 |
| 0.80 | 4 / 17,516 | 2 | 1 | 1 | 0 | 2 / 2 | +0.60 |

At 0.20, compressed issued one fewer false alarm and missed two fewer events. At 0.50, two fewer misses offset two more false alarms. At 0.80, it added one false alarm and avoided one miss. The 0.80 cost penalizes a false alarm four times as heavily as a miss.

Cost Δ is compressed minus the comparator under the registered illustrative cost t × false alarms + (1−t) × misses. Negative values favor compressed nomination. A wrong decision at 0.50 costs 0.50 unit under this convention. The costs are dimensionless. [Recorded operating points](results.json)

### First changed decision at each threshold

| Threshold | Seattle local timestamp | Deployment hour | Warm route / local visit | Lex64 p | Compressed p | Change | Observed total |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.20 | 2021-07-12 21:00:00-07:00 | 4,629 | 8 / 226 | 0.200316755 | 0.192659676 | Removed alert | 89 passages |
| 0.50 | 2022-01-11 17:00:00-08:00 | 9,016 | 18 / 317 | 0.468812281 | 0.505159670 | Added alert | 101 passages |
| 0.80 | 2022-01-04 17:00:00-08:00 | 8,848 | 18 / 301 | 0.788206695 | 0.815565571 | Added alert | 60 passages |

On July 12, 2021, the first changed 0.20 alert was a false alarm that compressed removed. At the first 0.50 disagreement the City counted 101 passages, so the new alert was correct. At the first 0.80 disagreement the City counted 60 passages, so the new alert was false. [Recorded City counts](source/fremont_2021_2022.csv.gz) · [Issued probabilities](ledgers/seattle.csv.gz)

## All registered predictors

Each cell gives **alerts / false alarms / misses / illustrative cost**, in that order. True positives equal total alerts minus false alarms. An hour at or above 100 without an alert is a miss. The CSV gives the full confusion tables, true negatives and all paired switch directions. [Complete 42 operating points](decisions.csv)

| Model | Threshold 0.20 | Threshold 0.50 | Threshold 0.80 |
|---|---:|---:|---:|
| Compressed residual | 7,035 / 1,139 / 196 / 384.60 | 6,057 / 508 / 543 / 525.50 | 5,189 / 183 / 1,086 / 363.60 |
| Lexicographic 64 | 7,034 / 1,140 / 198 / 386.40 | 6,053 / 506 / 545 / 525.50 | 5,187 / 182 / 1,087 / 363.00 |
| Lexicographic early | 7,034 / 1,140 / 198 / 386.40 | 6,057 / 508 / 543 / 525.50 | 5,186 / 182 / 1,088 / 363.20 |
| Fixed permutation | 7,036 / 1,142 / 198 / 386.80 | 6,058 / 508 / 542 / 525.00 | 5,186 / 182 / 1,088 / 363.20 |
| Exact residual | 7,035 / 1,139 / 196 / 384.60 | 6,059 / 511 / 544 / 527.50 | 5,190 / 183 / 1,085 / 363.40 |
| Main effects | 7,036 / 1,142 / 198 / 386.80 | 6,058 / 508 / 542 / 525.00 | 5,187 / 182 / 1,087 / 363.00 |
| Warm-selected four pairs | 7,010 / 1,121 / 203 / 386.60 | 6,063 / 516 / 545 / 530.50 | 5,188 / 181 / 1,085 / 361.80 |
| Full 990 pairs | 6,348 / 786 / 530 / 581.20 | 6,094 / 645 / 643 / 644.00 | 5,835 / 506 / 763 / 557.40 |
| Rank-one factorization machine | 7,005 / 1,114 / 201 / 383.60 | 6,064 / 516 / 544 / 530.00 | 5,198 / 191 / 1,085 / 369.80 |
| FTRL | 7,281 / 1,333 / 144 / 381.80 | 5,975 / 462 / 579 / 520.50 | 5,004 / 139 / 1,227 / 356.60 |
| Fixed calendar/lag table | 6,986 / 1,123 / 229 / 407.80 | 5,979 / 510 / 623 / 566.50 | 4,892 / 121 / 1,321 / 361.00 |
| Full one-feature bank with sharing | 7,203 / 1,270 / 159 / 381.20 | 6,006 / 478 / 564 / 521.00 | 5,071 / 156 / 1,177 / 360.20 |
| Fixed four-bit additive | 7,021 / 1,130 / 201 / 386.80 | 6,103 / 532 / 521 / 526.50 | 5,104 / 166 / 1,154 / 363.60 |
| Dense one-feature search | 7,227 / 1,290 / 155 / 382.00 | 6,012 / 484 / 564 / 524.00 | 5,023 / 145 / 1,214 / 358.80 |

For each comparator, the next table gives **errors corrected by compressed / errors introduced by compressed / change in illustrative cost**. A decision can change with either the observed event or its absence. Their sum in the first two positions is the number of differing hours.

| Comparator | 0.20 | 0.50 | 0.80 |
|---|---:|---:|---:|
| Lexicographic 64 | 11 / 8 / -1.80 | 3 / 3 / +0.00 | 2 / 2 / +0.60 |
| Lexicographic early | 11 / 8 / -1.80 | 5 / 5 / +0.00 | 3 / 2 / +0.40 |
| Fixed permutation | 8 / 3 / -2.20 | 4 / 5 / +0.50 | 3 / 2 / +0.40 |
| Exact residual | 1 / 1 / +0.00 | 7 / 3 / -2.00 | 3 / 4 / +0.20 |
| Main effects | 8 / 3 / -2.20 | 3 / 4 / +0.50 | 2 / 2 / +0.60 |
| Warm-selected four pairs | 48 / 59 / -2.00 | 45 / 35 / -5.00 | 35 / 38 / +1.80 |
| Full 990 pairs | 482 / 501 / -196.60 | 501 / 264 / -118.50 | 471 / 471 / -193.80 |
| Rank-one factorization machine | 24 / 44 / +1.00 | 28 / 19 / -4.50 | 32 / 25 / -6.20 |
| FTRL | 353 / 211 / +2.80 | 192 / 202 / +5.00 | 231 / 134 / +7.00 |
| Fixed calendar/lag table | 357 / 340 / -23.20 | 369 / 287 / -41.00 | 371 / 198 / +2.60 |
| Full one-feature bank with sharing | 302 / 208 / +3.40 | 181 / 190 / +4.50 | 209 / 145 / +3.40 |
| Fixed four-bit additive | 204 / 208 / -2.20 | 196 / 194 / -1.00 | 192 / 141 / +0.00 |
| Dense one-feature search | 300 / 190 / +2.60 | 188 / 191 / +1.50 | 234 / 144 / +4.80 |

Against exact residual nomination, compressed had the same cost at 0.20 despite two opposing decisions, saved 2.00 units at 0.50 and cost 0.20 more at 0.80. Against the blind permutation, it saved 2.20 units at 0.20, then cost 0.50 and 0.40 more. The rank-one factorization machine had lower cost at 0.20, while compressed had lower cost at 0.50 and 0.80. The calendar/lag table had more cost at 0.20 and 0.50 and less at 0.80. FTRL alone had lower cost than compressed at all three operating points.

## Where the primary decision changes occurred

Each threshold cell gives **corrected / introduced errors** when using compressed nomination in place of lex64. Denominators count all hours assigned to each frozen warm route or Seattle calendar month.

Of the 19 changes at 0.20, 13 were on warm route 18 and six were on route 8. Route 18 accounted for ten corrected and three introduced errors at this operating point. There was one changed decision at any of the three thresholds in all of 2021, on route 8 in July. All six 0.50 and all four 0.80 changes occurred during 2022.

| Warm route | Hours | Events | 0.20 | 0.50 | 0.80 |
|---|---:|---:|---:|---:|---:|
| 8 | 937 | 48 | 1 / 5 | 1 / 1 | 0 / 0 |
| 9 | 5,090 | 78 | 0 / 0 | 0 / 0 | 0 / 0 |
| 10 | 3,430 | 51 | 0 / 0 | 0 / 0 | 0 / 0 |
| 11 | 160 | 102 | 0 / 0 | 0 / 0 | 0 / 0 |
| 12 | 1,356 | 1,144 | 0 / 0 | 0 / 0 | 0 / 0 |
| 14 | 567 | 567 | 0 / 0 | 0 / 0 | 0 / 0 |
| 15 | 929 | 894 | 0 / 0 | 0 / 0 | 0 / 0 |
| 16 | 1,573 | 1,374 | 0 / 0 | 0 / 0 | 1 / 0 |
| 18 | 552 | 138 | 10 / 3 | 2 / 2 | 1 / 1 |
| 19 | 2,266 | 1,190 | 0 / 0 | 0 / 0 | 0 / 0 |
| 20 | 656 | 506 | 0 / 0 | 0 / 0 | 0 / 1 |

| Calendar month | Hours | Events | 0.20 | 0.50 | 0.80 |
|---|---:|---:|---:|---:|---:|
| 2021-01 | 744 | 115 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2021-02 | 672 | 86 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2021-03 | 743 | 193 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2021-04 | 720 | 290 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2021-05 | 744 | 303 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2021-06 | 720 | 343 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2021-07 | 744 | 428 | 1 / 0 | 0 / 0 | 0 / 0 |
| 2021-08 | 744 | 392 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2021-09 | 720 | 308 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2021-10 | 744 | 236 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2021-11 | 719 | 150 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2021-12 | 744 | 87 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2022-01 | 744 | 126 | 2 / 1 | 2 / 0 | 0 / 1 |
| 2022-02 | 672 | 141 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2022-03 | 743 | 215 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2022-04 | 720 | 243 | 0 / 1 | 0 / 0 | 0 / 0 |
| 2022-05 | 744 | 298 | 1 / 1 | 0 / 0 | 0 / 0 |
| 2022-06 | 720 | 362 | 0 / 2 | 0 / 0 | 1 / 0 |
| 2022-07 | 744 | 429 | 1 / 0 | 1 / 1 | 0 / 0 |
| 2022-08 | 744 | 426 | 0 / 2 | 0 / 0 | 1 / 0 |
| 2022-09 | 720 | 371 | 1 / 0 | 0 / 0 | 0 / 0 |
| 2022-10 | 744 | 290 | 2 / 1 | 0 / 0 | 0 / 0 |
| 2022-11 | 719 | 187 | 2 / 0 | 0 / 0 | 0 / 1 |
| 2022-12 | 744 | 73 | 1 / 0 | 0 / 2 | 0 / 0 |

The export checked the ledger hash and independently counted every threshold decision, all directional switches, and monthly and route denominators against the released results. The forecasts are pre-label and the recorded crossings supply the outcome. [Decision export](decisions_export.py) · [Chronological forecast ledger](ledgers/seattle.csv.gz)
