# Fremont Bridge nomination and service

The expanded direct search made no change to delayed service. On the prompt clock its May 2015 three-band nominee displaced an admissible hour-by-weekday pair and failed confirmation. Avoiding that installation improved the two-year held-A score by 20.02 nats over original direct. The expanded policy still lost 23.05 nats to the bank. No confirmed three-region pair entered direct service under either clock.

## Which forecasts changed?

A positive gain means less log loss for the expanded policy. The quiet and busy columns partition that gain on valid A observations from the dates hidden throughout learning. A changed hour has a different signed A probability. Each row compares the two complete, originally issued policy paths.

| Clock | Matched search | Months changed / 24 | Hours changed | Known held hours changed | Months serving 3 regions | Gain, nats | Quiet | Busy |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | direct | 0 | 0 | 0 | 0 | +0.00 | +0.00 | +0.00 |
| delayed | staged | 0 | 0 | 0 | 0 | +0.00 | +0.00 | +0.00 |
| delayed | fixed_pair | 14 | 6222 | 1641 | 14 | -78.08 | -125.33 | +47.24 |
| prompt | direct | 16 | 10230 | 2794 | 0 | +20.02 | +17.87 | +2.15 |
| prompt | staged | 0 | 0 | 0 | 0 | +0.00 | +0.00 | +0.00 |
| prompt | fixed_pair | 12 | 4398 | 1151 | 12 | -75.67 | -45.70 | -29.97 |

Both clocks have 4,775 valid held hours out of 4,775 intended, including 2,201 quiet and 2,574 busy. Monthly state IDs and the nonneutral coefficient count distinguish serving a three-region representation from using all three offsets. The separate field readout gives missing-label bounds and staffing-budget comparisons. [Monthly paths](matched_paths.csv) · [Field readout](OUTCOME_READOUT.md) · [Source census](../source/CENSUS.md)

## Which nominees displaced an original choice?

At each opening we compared both catalogues on the actual incumbent and four released history months of each named policy. The counts below distinguish changed nominee identity, a different selected state after fresh evidence, and actual installation. The immediate pair and band arms install at openings without a four-release review. The band row compares its band nominees to its own restricted four-cell subset, which has no structurally eligible band pair.

| Clock | History owner | Openings | Nonempty expanded nominees | Three-region nominees | Nominees changed | Selected states changed on same history | Native T/R/I decisions | Terminal with zero later months |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | domain_direct | 5 | 1 | 0 | 0 | 0 | 1/1/3 | 1 |
| delayed | direct | 5 | 1 | 0 | 0 | 0 | 1/1/3 | 1 |
| delayed | domain_staged | 5 | 5 | 0 | 0 | 0 | 1/1/3 | 1 |
| delayed | staged | 5 | 5 | 0 | 0 | 0 | 1/1/3 | 1 |
| delayed | domain_fixed_pair | 5 | 5 | 3 | 3 | — | immediate | — |
| delayed | fixed_pair | 5 | 5 | 3 | 3 | — | immediate | — |
| delayed | band | 5 | 5 | 5 | 5 | — | immediate | — |
| prompt | domain_direct | 6 | 6 | 3 | 3 | 1 | 0/1/5 | 1 |
| prompt | direct | 6 | 2 | 1 | 1 | 1 | 1/1/4 | 1 |
| prompt | domain_staged | 6 | 6 | 0 | 0 | 0 | 0/1/5 | 1 |
| prompt | staged | 6 | 6 | 0 | 0 | 0 | 0/1/5 | 1 |
| prompt | domain_fixed_pair | 6 | 6 | 3 | 3 | — | immediate | — |
| prompt | fixed_pair | 6 | 6 | 3 | 3 | — | immediate | — |
| prompt | band | 6 | 6 | 6 | 6 | — | immediate | — |

Duplicate counts across history owners describe matched checks of the same dates. A direct pair from a global incumbent must gain at least log(20) over the incumbent and at least log(10) over each of its three remaining comparators, the incumbent refit and the two individual stumps. A fresh incumbent refit can pass by gaining at least log(20) over the incumbent. The per-stage ledger holds every signed role, hurdle and released-label count. [Matched nominee checks](nominee_displacement.csv) · [Fresh evidence](review_stages.csv) · [All closures](review_decisions.csv)

## Direct reviews and first service

Each row follows one expanded direct opening through its four released months. T denotes the proposed structure, R the refitted incumbent, and I the retained incumbent. Ordered supports include the literal zero in a certified impossible cell. The last column scores the installed state against the preceding state on the first later month of valid held A. Terminal closures have no later service.

| Clock | Opening | Four-cell rule nominee | Certificate nominee | Historical counts by cell | Reachable / nonneutral | Fresh known | T−I / T−R / T−S0 / T−S1 / R−I gain¹ | Decision | Service months | First gain / held n |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 2015-01 | hour>=19,weekday | hour>=19,weekday | [683,1634,180,430] | 4/4 | 2156 | +16.48/+13.32/+7.77/+6.60/+3.16 | T | 5 | -17.51 / 216 |
| delayed | 2015-06 | — | — | — | —/— | 2136 | —/—/—/—/+60.38 | R | 14 | +0.53 / 191 |
| delayed | 2015-11 | — | — | — | —/— | 2016 | —/—/—/—/-141.46 | I | 0 | — |
| delayed | 2016-04 | — | — | — | —/— | 2112 | —/—/—/—/-273.82 | I | 0 | — |
| delayed | 2016-09 | — | — | — | —/— | 2087 | —/—/—/—/-277.73 | I · terminal | 0 | — |
| prompt | 2015-01 | hour>=8,weekday | hour>=8,weekday | [271,704,544,1408] | 4/4 | 2156 | -36.43/-10.80/-14.35/+17.05/-25.63 | I | 0 | — |
| prompt | 2015-05 | hour>=7,weekday | hour>=7,hour>=10 | [629,0,270,1257] | 3/3 | 2184 | -59.38/-59.38/-58.26/-36.09/+0.00 | I | 0 | — |
| prompt | 2015-09 | hour>=20,Saturday | hour>=5,hour>=20 | [455,0,1365,364] | 3/3 | 2136 | -292.58/-23.41/-39.74/+26.45/-269.17 | I | 0 | — |
| prompt | 2016-01 | hour>=12,weekday | hour>=12,weekday | [324,744,324,744] | 4/4 | 2183 | -190.10/-7.53/+22.91/+43.85/-182.57 | I | 0 | — |
| prompt | 2016-05 | hour>=11,weekday | hour>=11,weekday | [329,671,390,793] | 4/3 | 2016 | +17.38/+5.40/+16.44/+1.85/+11.98 | R | 4 | -5.96 / 240 |
| prompt | 2016-09 | hour>=22,Saturday | hour>=5,hour>=22 | [420,0,1428,168] | 3/3 | 2087 | -214.77/-143.00/-149.67/+11.29/-71.77 | I · terminal | 0 | — |

¹ The entries are advantages in log score, e.g. the T−I gain is incumbent loss minus nominee loss. A dash denotes an unavailable comparison. Once a committed two-feature state occupies capacity, its refit can still be reviewed. [Rankings, support and historical objectives](review_openings.csv) · [Service until next edit and through the suffix](state_service.csv)

At the May 2015 prompt opening, the four-cell nominee beat the incumbent by 24.52 nats and its two stumps by 25.64 and 37.84. The two-threshold nominee lost 59.38 nats to that incumbent. The original forecasts first diverged in 2015-09, when 216 valid held hours had different probabilities. On the delayed clock the accepted hour≥19 by weekday split lost 17.51 nats to the prior state in its first held month despite passing every prospective test.

## Gains and work by serving policy

Gains below are held A nats relative to the updating bank. An effective edit changes the stored coefficient state, including a change confined to the incumbent topology. These comparisons price the original served probabilities. Four-release evidence came only from learner-visible A.

| Arm | Delayed gain | Edits | Prompt gain | Edits |
| --- | --- | --- | --- | --- |
| domain_direct | -100.31 | 2 | -23.05 | 1 |
| direct | -100.31 | 2 | -43.07 | 2 |
| domain_staged | -10.61 | 2 | -23.05 | 1 |
| staged | -10.61 | 2 | -23.05 | 1 |
| global | +11.26 | 1 | -23.05 | 1 |
| domain_fixed_pair | -463.29 | 5 | -280.92 | 6 |
| fixed_pair | -385.20 | 5 | -205.25 | 6 |
| band | -502.81 | 5 | -292.38 | 6 |
| fixed_stump | -402.30 | 5 | -273.73 | 6 |

The 26 calendar features define 325 pairs. Of these, 69 reach four cells and 256 reach three. Three different day-type pairs describe the same partition of the 72-hour/day-type combinations. Every admissible raw fit is charged, including repeated partitions. Counts in the table are summed across native scored openings. Raw and distinct eligible counts include the admissible stumps. Nominal cells cover every attempted candidate before the support test. The certified arms also expose cells reachable on the declared calendar. Offset options count actual scoring across the 11-point coefficient grid.

| Clock | Arm | Attempted | Eligible raw | Eligible partitions | Nominal cells | Certificate-reachable cells | Offset options | Objective rows | Peak state bytes¹ | Peak grouped workspace bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | domain_direct | 351 | 351 | 349 | 1352 | 1096 | 12243 | 1038724 | 400704 | 1156165 |
| delayed | direct | 351 | 95 | 95 | 1352 | — | 3795 | 289412 | 244139 | 1156165 |
| delayed | domain_staged | 126 | 126 | 122 | 452 | 444 | 4983 | 297949 | 392930 | 1156165 |
| delayed | staged | 126 | 118 | 118 | 452 | — | 4719 | 281109 | 236365 | 1156165 |
| delayed | global | 0 | 0 | 0 | 0 | — | 55 | 11347 | 224461 | 1156165 |
| delayed | domain_fixed_pair | 1625 | 1625 | 1615 | 6500 | 5220 | 57420 | 3687775 | 369122 | 1156165 |
| delayed | fixed_pair | 1625 | 345 | 345 | 6500 | — | 15180 | 782943 | 212557 | 1156165 |
| delayed | band | 1265 | 1265 | 1265 | 5060 | 3795 | 41745 | 2870791 | 369122 | 1156165 |
| delayed | fixed_stump | 130 | 130 | 130 | 260 | — | 2860 | 295022 | 212557 | 1156165 |
| prompt | domain_direct | 2106 | 2106 | 2094 | 8112 | 6576 | 72402 | 4787904 | 337909 | 1156165 |
| prompt | direct | 702 | 190 | 190 | 2704 | — | 7414 | 496487 | 175357 | 1156165 |
| prompt | domain_staged | 156 | 156 | 156 | 312 | 312 | 3498 | 367254 | 326005 | 1156165 |
| prompt | staged | 156 | 156 | 156 | 312 | — | 3498 | 367254 | 169440 | 1156165 |
| prompt | global | 0 | 0 | 0 | 0 | — | 66 | 13602 | 163488 | 1156165 |
| prompt | domain_fixed_pair | 1950 | 1950 | 1938 | 7800 | 6264 | 68904 | 4420650 | 314101 | 1156165 |
| prompt | fixed_pair | 1950 | 414 | 414 | 7800 | — | 18216 | 938538 | 157536 | 1156165 |
| prompt | band | 1518 | 1518 | 1518 | 6072 | 4554 | 50094 | 3441306 | 314101 | 1156165 |
| prompt | fixed_stump | 156 | 156 | 156 | 312 | — | 3432 | 353652 | 157536 | 1156165 |

¹ The certified peak includes its catalogue, certificate and lookups. The original head exposes array payload. The direct certificate itself uses 1,872 bytes, its lookup 4,928 and its catalogue 149,765. It validates 17,516 warm and 17,540 scored rows (456,040 scored predicate values). These last counts use the original work receipt's validated-field names. The two convenience fields spelled ‘validation’ in the service summary are null. The matched-opening diagnostics took delayed 1.200 s, prompt 1.325 s of wall time across the three original-history arms. They were metered separately. [Full work counters](work.json) · [Original measured time](timing.json) · [Machine service receipt](mechanism.json)
