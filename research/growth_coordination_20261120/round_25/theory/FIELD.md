# What the calendar certificate changed in the field

**The Broadway primary was an exact measured tie.** The original and domain-aware direct policies issued the same A probability on every intended hour under both clocks. On prompt Fremont, the domain-aware direct policy saved 20.024 nats by rejecting a new three-band nominee where the original policy accepted a four-cell nominee. None of the four domain-aware direct deployments actually served a three-region partition. [Broadway aggregate scores](../evaluation/broadway/results.json) · [Fremont aggregate scores](../evaluation/fremont/results.json)

## Audit losses and missingness

Losses are observed A nats on valid withheld hours. Gain is original direct loss minus domain-aware direct loss. The completion interval allows each missing audit label to be quiet or busy while keeping both original forecast paths fixed. The shift column gives additional busy A hours covered by the aware policy over all scheduled months at their common monthly 10% budget.

| Site and clock | Valid / intended audit hours | Original direct | Aware direct | Gain | Full-audit gain interval | Shift gain |
|---|---:|---:|---:|---:|---:|---:|
| Broadway delayed | 4,150 / 4,151 | 197.048 | 197.048 | 0 | [0, 0] | 0 |
| Broadway prompt | 4,150 / 4,151 | 188.133 | 188.133 | 0 | [0, 0] | 0 |
| Fremont delayed | 4,775 / 4,775 | 1,706.566 | 1,706.566 | 0 | [0, 0] | 0 |
| Fremont prompt | 4,775 / 4,775 | 1,415.248 | 1,395.224 | +20.024 | [20.024, 20.024] | +15 |

The one missing Broadway audit label cannot change its primary comparison because the probabilities matched on that hour too. Both Broadway direct policies matched the bare bank and global residual in service. The existing native guarded and unguarded trees had the lowest Broadway losses, 185.434 delayed and 186.160 prompt. On delayed Fremont the direct quarter calendar led at 1,473.363. On prompt Fremont the aware policy tied the global residual and trailed the bare bank by 23.047 nats. Its 20.024-nat improvement over original direct comprised 17.874 nats on quiet hours and 2.150 on busy hours. Shift coverage measures counter events. The records do not measure an effect of assigning staff. [Broadway policy rankings](../evaluation/broadway/a_scores.csv) · [Fremont policy rankings](../evaluation/fremont/a_scores.csv)

## Search, decisions and service

The 72 declared hour/day-type states give 69 four-cell pairs and 256 three-cell pairs. Of the latter, 253 are ordered hour-threshold bands. The three pairings of two day-type flags encode one physical partition under different leaf labels. The 325 raw pairs thus induce 323 distinct partitions. A global direct opening can therefore score up to 325 eligible raw pairs under the new certificate. The original rule could score up to 69. An already accepted pair can subsequently refit only. The last opening, issue 44, closed terminally at both sites and both clocks, with zero later service.

- **Broadway.** On delayed feedback the wider search changed 3 of 5 direct nominees on the original histories. On prompt feedback it changed all 6. On those same histories the forward decisions always retained the incumbent. Both staged variants also stayed global.
- **Fremont delayed.** Both direct policies accepted the original four-cell hour≥19 × weekday partition from opening 24. It first served at issue 29, was refitted from issue 34, and remained the served partition for 19 of 24 months.
- **Fremont prompt.** At opening 28 the original nominated hour≥7 × weekday and passed validation. The aware search nominated the two thresholds hour≥7 and hour≥10 and retained its incumbent after validation. From issue 32 (September 2015), original direct served the four-cell partition while aware direct stayed global and later refitted. Their forecasts differed on 10,230 intended hours across the final 16 months. All four staged comparisons were exact on the withheld score. [Broadway original-history comparisons](../evaluation/broadway/nominee_displacement.csv) · [Fremont original-history comparisons](../evaluation/fremont/nominee_displacement.csv)

## Immediate service and computational cost

| Site and clock | Original immediate pair loss | Aware immediate pair loss | Immediate bands loss | Aware pair months serving three regions / 24 | Original / aware direct leaf-offset options scored |
|---|---:|---:|---:|---:|---:|
| Broadway delayed | 224.851 | 225.820 | 225.430 | 20 | 18,095 / 60,335 |
| Broadway prompt | 200.076 | 202.949 | 202.949 | 24 | 21,714 / 72,402 |
| Fremont delayed | 1,991.453 | 2,069.537 | 2,109.059 | 14 | 3,795 / 12,243 |
| Fremont prompt | 1,577.426 | 1,653.097 | 1,664.555 | 12 | 7,414 / 72,402 |

The immediate aware pair had higher measured loss than the original immediate pair in all four comparisons. On Broadway this ordering survives either possible value of the missing audit label. The full original-minus-aware intervals were [−2.719, −.969] delayed and [−4.373, −2.873] prompt. Broadening the immediate menu changed the shift hit total by 0 and +1 on Broadway, and by −8 and +1 on Fremont. On prompt Fremont, direct growth’s different prior decisions also changed its subsequent search workload. Its original arm examined 702 structural candidates, 190 eligible, while its aware arm examined 2,106, all eligible. These totals include stumps and pairs. [Broadway work counts](../evaluation/broadway/work.json) · [Fremont work counts](../evaluation/fremont/work.json)

The two direct policies reached the same peak residual numeric-array size in three comparisons. Both peaked at 248,269 bytes on delayed Broadway, 175,392 on prompt Broadway, and 244,139 on delayed Fremont. On prompt Fremont, original direct peaked at 175,357 bytes and aware direct at 181,344 bytes. [Broadway work counts](../evaluation/broadway/work.json) · [Fremont work counts](../evaluation/fremont/work.json)

Median standalone times below are microseconds per intended scored hour over three passes. Each includes the calendar, bank and residual once. The timings cover the policies’ realized decisions, including their different numbers of later searches. [Broadway timing receipt](../evaluation/broadway/standalone_costs.json) · [Fremont timing receipt](../evaluation/fremont/standalone_costs.json)

| Site and clock | Issue, original / aware | Release, original / aware |
|---|---:|---:|
| Broadway delayed | 17.80 / 64.84 | 0.76 / 0.82 |
| Broadway prompt | 17.37 / 52.31 | 0.68 / 0.74 |
| Fremont delayed | 7.62 / 20.97 | 1.02 / 0.67 |
| Fremont prompt | 7.04 / 50.71 | 0.65 / 0.64 |

The checker reconciles absolute and class-specific gains, disjoint monthly loss bounds, and schedule hit differences from the evaluator’s aggregate reports. It verifies openings, nominees and first service against the original policy summaries. Run it from the project root.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_25/theory/check_field.py --prices
~~~
