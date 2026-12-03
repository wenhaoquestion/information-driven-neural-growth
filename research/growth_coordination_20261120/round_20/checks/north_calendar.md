# A direct northbound calendar on the withheld-meter endpoint

On the 2,351 measured northbound hours withheld from the masked learner, a fixed quarter-by-hour calendar updated from every available north reading saved **424.26 nats on delayed feedback and 546.17 on prompt feedback** against observed-reading tree growth. The original observed-reading stump bank also lost to the direct calendar, by 331.71 and 521.19 nats. **The original pooled joint calendar did better still on this cohort** by 229.36 and 13.69 nats. All 2,351 withheld readings, and all 5,590 observed north readings, recorded fewer than 25 passages. These comparisons therefore measure how much probability the forecasts assigned to a quiet northbound meter. [Registered calendar comparison](north_calendar.protocol.md) · [Archived model comparison](withheld_north.md) · [All scores and paired contrasts](north_calendar.json)

The calendar formula and five named comparators were fixed after source coverage was known and before computing these calendar forecasts. Both feedback clocks, the full source window and the two assessment cohorts were retained. The pooled calendar is an additional descriptive comparison across the 15 originally issued masked arms. The direct north calendar supplies a marginal forecast for one meter. A joint north–south forecast and exclusive-hit coverage require additional information. [Identification result](target_identification.md) · [Target protocol](../evaluation/PROTOCOL.md)

## Using the same quarter calendar with different readings

Cumulative north binary log loss in nats is shown below. Lower values are better. The two Jeffreys calendars have exactly the same 72-cell structure, quarter shrinkage, initial counts and release chronology. Their difference is the evidence each accepts from the beginning of warm training. [Monthly scores, per-reading values and differing-row counts](north_calendar.json)

| Forecast under masked feedback | Withheld, delayed | Withheld, prompt | All measured, delayed | All measured, prompt |
| --- | ---: | ---: | ---: | ---: |
| Direct north, all available north readings | 3,543.47 | 3,325.38 | 8,326.70 | 7,839.63 |
| Same calendar, complete pairs only | 4,172.90 | 4,172.75 | 9,831.03 | 9,830.47 |
| North marginal of original fixed quarter base | 4,170.49 | 4,170.33 | 9,824.81 | 9,824.26 |
| Observed-reading growing tree | 3,967.73 | 3,871.55 | 9,377.41 | 9,146.90 |
| Complete-pair growing tree | 4,191.83 | 4,170.33 | 9,875.71 | 9,824.26 |
| Fixed stump bank, observed-reading weights | 3,875.18 | 3,846.57 | 9,153.79 | 9,078.89 |
| Fixed stump bank, complete-pair weights | 4,163.72 | 4,159.28 | 9,812.94 | 9,798.95 |
| Original fixed pooled joint calendar | 3,314.11 | 3,311.68 | 7,883.31 | 7,874.06 |

On withheld hours, accepting direct north readings in the same calendar saved 629.43 delayed nats (0.26773 per reading) and 847.37 prompt nats (0.36043 per reading). Against the growing observed-reading tree, the corresponding per-reading savings were 0.18046 and 0.23232. All 2,351 issued north probabilities differed in each comparison. Under natural feedback, the direct calendar scored 3,457.72 and 3,167.68 on precisely the same date cohort, and 8,172.82 and 7,487.04 on all 5,590 measured hours. The matching dates remain evaluable under natural feedback, where the learner receives those readings on its normal release clock. [Natural and masked results](north_calendar.json)

## Monthly contributions on the 2,351 withheld readings

Negative values favor the direct calendar. The August and July differences account for most of the delayed calendar’s improvement over growth. The observed-reading bank did better than the direct calendar in April and May on delayed feedback. [Per-month and per-reading results for every arm](north_calendar.json)

| Month | Readings | Direct minus observed growth, delayed / prompt | Direct minus observed bank, delayed / prompt |
| --- | ---: | ---: | ---: |
| January | 144 | −0.49 / +0.61 | −1.12 / −0.10 |
| February | 240 | +0.37 / −13.86 | +0.90 / +6.81 |
| March | 383 | −31.85 / −24.61 | +0.72 / −20.06 |
| April | 312 | −4.51 / +49.61 | +52.17 / +50.31 |
| May | 264 | +34.42 / −27.84 | +34.25 / −27.92 |
| June | 432 | −37.29 / −114.67 | −33.61 / −114.72 |
| July | 312 | −213.92 / −214.64 | −213.98 / −214.70 |
| August | 264 | −170.99 / −200.77 | −171.04 / −200.81 |

## Updates, state and verification

The direct calendar received 65,831 warm north readings, including 38,133 busy hours. The paired variant received 60,171 warm complete pairs, including 34,710 north-busy hours. Across target releases including terminal settlement, direct received 3,239 additional north readings under masked feedback and 5,590 under natural feedback. Paired received zero on either path because south was unavailable. Every eligible reading updated its pooled and quarter cell once. Updates received after the final issue had no effect on scored forecasts. [Work and release counts](north_calendar.json)

Each standalone calendar held 720 int64 counts (5,760 bytes) and a peak of 1,488 delayed or 744 prompt bytes of pending hour-cell identifiers. In five deterministic timing passes, combined scored issue and release arithmetic for direct north under the masked scenario took median 0.0323 µs per intended hour on the delayed clock and 0.0320 on the prompt clock. These timings cover the calendar calls and exclude parsing, evaluation, Python object overhead and serialization. Per-phase times, update counts and memory for all three calendars and both scenarios are in the receipt. [Cost receipt](north_calendar.json)

The checker verified learner tape hashes, staged all calendar forecasts before joining the assessment, and reproduced all 256 requested original arm-issue joint-vector digests. The analytic complete-pair north marginal used pooled pseudocounts +1 busy and +2 total. It reproduced the original quarter joint base’s north marginal within 2.23×10⁻¹⁶ on all 23,324 scenario/clock case forecasts. The fixture checked a north-only release, a complete release and a pending issue. [Issued calendar probabilities](north_calendar.issues.csv.gz) · [Runnable implementation](north_calendar.py) · [Verification and source digests](north_calendar.json)
