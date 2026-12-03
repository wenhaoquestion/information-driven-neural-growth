# Editing up to two calendar interactions at the Spokane Street Bridge

On the registered delayed clock, mutable two tied with protected two on the 8,061 settled hours of 2025. Under prompt release it lost 102.430 nats. Quarter-smoothed calendar had the lowest cumulative loss on delayed release (2,382.092 nats). Quarter-smoothed calendar ranked first on prompt release (2,353.826 nats). [Registration](PROTOCOL.md) · [Frozen source contract](source/PROTOCOL.md) · [Complete scores](results.json)

The two gated policies issued identical probabilities throughout the delayed holdout. Mutable two also lost 174.567 nats to mutable one, 124.789 to the simultaneous mixture, and 160.890 to the fixed warm pair. On prompt release it lost 206.551 nats to the fixed pair. The extra editing freedom produced no gain against either registered fixed warm control on either clock.

Each clock issued 8,758 local hourly forecasts for the City's combined bicycle/scooter counter. Among settled hours, 1,292 had at least 50 passages and 6,769 had fewer. Another 697 forecasts had unsettled outcomes. All ten policies kept those forecasts and used the same training masks. Natural-log loss is summed over settled hours unless a full-panel bound is explicitly identified.

## Forecast losses

Each signed difference is mutable two minus the named policy. Negative nats favor mutable two. All policies except the two calendar alternatives start from the same seasonal calendar probability. The adaptive models receive the same warm-selected A for their respective clock.

| Policy | Delayed loss | Per 1,000 valid | Mutable-two Δ | Prompt loss | Per 1,000 valid | Mutable-two Δ |
| --- | --- | --- | --- | --- | --- | --- |
| Mutable two | 2,725.447 | 338.103 | +0.000 | 2,767.487 | 343.318 | +0.000 |
| Protected two | 2,725.447 | 338.103 | +0.000 | 2,665.057 | 330.611 | +102.430 |
| Mutable one | 2,550.880 | 316.447 | +174.567 | 2,724.549 | 337.991 | +42.938 |
| Immediate mutable two | 3,391.848 | 420.773 | -666.401 | 2,723.755 | 337.893 | +43.732 |
| Two fixed warm terms | 2,564.558 | 318.144 | +160.890 | 2,560.937 | 317.695 | +206.551 |
| Fixed warm anchor | 2,430.276 | 301.486 | +295.172 | 2,427.228 | 301.108 | +340.259 |
| Seasonal calendar | 2,474.715 | 306.998 | +250.733 | 2,471.489 | 306.598 | +295.998 |
| 50:50 protected-two / mutable-one mixture | 2,600.659 | 322.622 | +124.789 | 2,665.529 | 330.670 | +101.958 |
| Quarter-smoothed calendar | 2,382.092 | 295.508 | +343.356 | 2,353.826 | 292.002 | +413.662 |
| 72-cell calendar | 2,537.555 | 314.794 | +187.893 | 2,526.412 | 313.412 | +241.076 |

The fixed two-term control chooses a warm residual after selecting A. The immediate policy follows the best strictly improving one-edit neighbor at once. The three tested policies first compare their nominee against the incumbent on a complete fresh issue block. A comparison requires a gain of at least ln(10) on one or more settled validation hours. Under the two-block delay the January issue knows labels through November 2024, and on the prompt clock through December 2024. These clocks simulate publication timing retrospectively.

| Month | Issued | Valid | Missing | ≥50 | Delayed Δ protected | Δ one | Δ fixed | Δ mixture | Prompt Δ protected | Δ one | Δ fixed | Δ mixture |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-01 | 744 | 744 | 0 | 69 | +0.000 | +0.000 | -14.854 | +0.000 | +0.000 | +0.000 | -14.675 | +0.000 |
| 2025-02 | 672 | 672 | 0 | 28 | +0.000 | +0.000 | -25.625 | +0.000 | +0.000 | +0.000 | -25.518 | +0.000 |
| 2025-03 | 743 | 743 | 0 | 97 | +0.000 | +0.000 | -11.373 | +0.000 | +0.000 | -14.174 | -11.929 | -4.760 |
| 2025-04 | 720 | 720 | 0 | 186 | +0.000 | +0.000 | +24.327 | +0.000 | +0.000 | -20.911 | +48.005 | -7.772 |
| 2025-05 | 744 | 638 | 106 | 21 | +0.000 | +0.000 | -66.145 | +0.000 | +0.000 | -45.073 | -111.337 | -19.861 |
| 2025-06 | 720 | 720 | 0 | 18 | +0.000 | +0.000 | -77.997 | +0.000 | +0.000 | -63.202 | -141.332 | -28.415 |
| 2025-07 | 744 | 153 | 591 | 0 | +0.000 | -13.996 | -33.411 | -6.193 | +0.000 | +1.880 | -40.905 | +4.043 |
| 2025-08 | 744 | 744 | 0 | 289 | +0.000 | +35.660 | +80.154 | +21.039 | +68.116 | +120.728 | +243.372 | +98.697 |
| 2025-09 | 720 | 720 | 0 | 264 | +0.000 | +73.737 | +214.028 | +49.271 | +89.132 | +168.033 | +307.893 | +133.736 |
| 2025-10 | 744 | 744 | 0 | 164 | +0.000 | +37.233 | +29.623 | +27.192 | -14.314 | -25.179 | -35.661 | -17.543 |
| 2025-11 | 719 | 719 | 0 | 119 | +0.000 | +14.529 | +22.089 | +16.869 | -3.155 | -15.741 | -27.286 | -7.506 |
| 2025-12 | 744 | 744 | 0 | 37 | +0.000 | +27.403 | +20.077 | +16.611 | -37.349 | -63.423 | +15.924 | -48.660 |

Delayed had 0 favorable, 12 tied and 0 unfavorable months. Prompt had 3 favorable, 7 tied and 2 unfavorable months. The complete paired ledger includes 45 comparisons for each month and the full year under both clocks. [All paired losses](contrasts.csv)

## What missing counts can change

The target is whether the hour had at least 50 recorded passages. The observed endpoint sums loss over accepted labels. The intervals below instead cover all intended hours, holding everyone’s original predictions fixed. Each missing hour supplies two candidate differences, one shared label of 0 or one shared label of 1 for both policies. Summing the smaller or larger choice gives the sharp endpoints when missing labels can vary independently by hour.

| Clock | Assumption | Accepted | Missing | Accepted Δ | Full lower Δ | Full upper Δ | Ordering |
| --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Free missing labels | 8061 | 697 | +0.000 | +0.000 | +0.000 | Exact full-panel tie |
| delayed | Reported-count bracket | 8061 | 697 | +0.000 | +0.000 | +0.000 | Exact full-panel tie |
| prompt | Free missing labels | 8061 | 697 | +102.430 | +102.430 | +102.430 | Protected two lower for every completion |
| prompt | Reported-count bracket | 8061 | 697 | +102.430 | +102.430 | +102.430 | Protected two lower for every completion |

Every excluded target had exactly the same mutable-two and protected-two probability on both clocks. Either possible label therefore adds zero to the paired difference. This is why both full-panel intervals collapse to the settled result, even though many individual policy losses remain unknown.

The bracket assumes that the true count lies between the reported combined count and the sum of its two directions when the records support both measurements. Values entirely on one side of 50 then fix the binary label. Hours straddling 50 and cases without two usable measurements remain free. This sensitivity changes only the evaluation bounds. The forecast histories, warm selection and release updates use the registered mask. [Full and monthly bounds](bounds.csv) · [Per-hour bound inputs](bounds_inputs.csv.gz) · [Every missing-hour endpoint witness](bounds_witness.csv.gz)

## Measurement coverage

The registered source rules classified 1,789 observations as recorded zero counts. They remained valid. Of the excluded hours, 591 had conflicting records and 106 had an invalid total. Missing labels are held out of all training, nomination and validation. Among the 697 excluded hours, the reported-count bracket supplies 0 additional negative labels and 0 additional positive labels for the separate sensitivity, leaving 697 unrestricted.

| Month | Issued | Settled | Missing | Absent | Mixed interval | Total/side mismatch | Invalid total | Conflicting records | Bracket fixes 0 | Bracket fixes 1 | Bracket free |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2025-01 | 744 | 744 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2025-02 | 672 | 672 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2025-03 | 743 | 743 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2025-04 | 720 | 720 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2025-05 | 744 | 638 | 106 | 0 | 0 | 0 | 106 | 0 | 0 | 0 | 106 |
| 2025-06 | 720 | 720 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2025-07 | 744 | 153 | 591 | 0 | 0 | 0 | 0 | 591 | 0 | 0 | 591 |
| 2025-08 | 744 | 744 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2025-09 | 720 | 720 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2025-10 | 744 | 744 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2025-11 | 719 | 719 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2025-12 | 744 | 744 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

The 96-month warm history contained 66,102 valid labels from 70,112 intended 2017–2024 hours. It preserves the pinned mixed-resolution treatment. The 2025 registration specified that rule before requesting the new holdout. The longest scored run of recorded zeros lasted 749 hours, from 2025-05-26T03:00:00-07:00 through 2025-06-26T07:00:00-07:00.

The hourly total and directional counts come from the City’s south-pathway counter. A recorded zero describes the sensor reading. The source record documents the raw edition, direction fields, dated checks, local-clock exclusions and count-quality rules used for this holdout. [Source and coverage](source/README.md) · [Detailed monthly validation](source/coverage.json)

## Which terms changed

A term’s identity combines a signed feature pair and a fixed offset. Reversing or resizing its coefficient is a replacement on the same pair. Inserting a second term, removing a term and replacing a term with a different pair are separate edits. The fresh gate uses only the challenger and incumbent probabilities issued on the validation month.

| Clock | Policy | Warm A | Closed tests | Passed | Served edits | Unchanged months | Terminal tests | Terminal passed | First two terms | First removed A ID | First removed A pair |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Mutable two | 1174 (hour ≥ 21 × Sunday, -0.5) | 6 | 3 | 2 | 10 | 1 | 1 | 2025-07 | Never | Never |
| delayed | Protected two | 1174 (hour ≥ 21 × Sunday, -0.5) | 6 | 3 | 2 | 10 | 1 | 1 | 2025-07 | Never | Never |
| delayed | Mutable one | 1174 (hour ≥ 21 × Sunday, -0.5) | 6 | 2 | 1 | 11 | 1 | 1 | Never | 2025-09 | 2025-09 |
| delayed | Immediate mutable two | 1174 (hour ≥ 21 × Sunday, -0.5) | 0 | 0 | 12 | 0 | 0 | 0 | 2025-01 | 2025-02 | 2025-02 |
| prompt | Mutable two | 1174 (hour ≥ 21 × Sunday, -0.5) | 12 | 4 | 4 | 8 | 1 | 0 | 2025-03 | 2025-08 | 2025-08 |
| prompt | Protected two | 1174 (hour ≥ 21 × Sunday, -0.5) | 9 | 5 | 5 | 7 | 0 | 0 | 2025-03 | Never | Never |
| prompt | Mutable one | 1174 (hour ≥ 21 × Sunday, -0.5) | 10 | 5 | 5 | 7 | 0 | 0 | Never | 2025-03 | 2025-03 |
| prompt | Immediate mutable two | 1174 (hour ≥ 21 × Sunday, -0.5) | 0 | 0 | 10 | 2 | 0 | 0 | 2025-01 | 2025-03 | 2025-03 |

| Clock | First served | Mutable-two edit | Old IDs | New IDs | Validation month | Validation gain | Valid to next edit | Materially changed | Δ loss to next | Δ loss to end |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 2025-07 | insert | [1174] | [1174,1282] | 2025-05 | 45.124 | 897 | 897 | +21.664 | +78.715 |
| delayed | 2025-09 | replace_pair | [1174,1282] | [1174,1336] | 2025-07 | 7.575 | 2927 | 2927 | +216.456 | +216.456 |
| prompt | 2025-03 | insert | [1174] | [1174,1282] | 2025-02 | 9.930 | 2821 | 2821 | -85.686 | -7.019 |
| prompt | 2025-07 | replace_pair | [1174,1282] | [1174,1336] | 2025-06 | 12.488 | 153 | 153 | -7.550 | +284.482 |
| prompt | 2025-08 | replace_pair | [1174,1336] | [1124,1336] | 2025-07 | 21.192 | 1464 | 1464 | +181.580 | +232.238 |
| prompt | 2025-10 | replace_pair | [1124,1336] | [1124,1257] | 2025-09 | 307.734 | 2207 | 1830 | -169.442 | -169.442 |

Both clocks commissioned A = 1174 (hour ≥ 21 × Sunday, -0.5). On delayed release, mutable two and protected two made the same two effective edits. Both inserted 1282 (hour ≥ 23 × Saturday, -0.5) in July and replaced the inserted term in September. Neither removed A from an issued forecast. Both had one additional passing terminal test with no future service. Prompt mutable two first served two terms in March, exchanged A for entry 1124 in August, and kept entry 1124 through year-end while changing its companion in October. August and September accounted for 157.248 excess nats against protected two. The final three months recovered only part of that loss.

The downstream contrasts remove or retain an entire specific edit on the subsequent issued dates. Negative means the new state had lower loss. A material probability difference exceeds 10⁻¹². Calendar aliases can give distinct IDs identical effects. The counter provides no ground-truth interaction or retirement date. [All effective edits and follow-up](edits.csv) · [Every future review](reviews.csv) · [Every issued state and nomination](service.csv) · [Entry catalog](domain.json)

| Clock | Mutable edits vs fixed A | Protected edits vs fixed A | Difference of edit sums | Observed primary difference |
| --- | --- | --- | --- | --- |
| delayed | +295.172 | +295.172 | +0.000 | +0.000 |
| prompt | +340.259 | +237.829 | +102.430 | +102.430 |

Each full-suffix change compares the new and old canonical states using that future hour’s original base. Summing along each realized sequence of changes telescopes to the loss difference against fixed A. A failed test or an unserved terminal qualification has no operational contribution.

## Alerts and missed high-volume hours

Alerts use p ≥ t. The illustrative loss of an alert decision is t for a false alarm and 1−t for a missed busy hour. Each switch compares mutable two with protected two. An on-switch means mutable two alone alerted, and an off-switch means protected two alone alerted.

| Clock | t | Issued alerts | Settled alerts | Missing alerts | False alarms | Misses | Settled switches | On y=0 / 1 | Off y=0 / 1 | Missing on / off | Δ decision cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | 0.20 | 2403 | 2117 | 286 | 1182 | 357 | 0 | 0 / 0 | 0 / 0 | 0 / 0 | +0.00 |
| delayed | 0.50 | 1315 | 1133 | 182 | 568 | 727 | 0 | 0 / 0 | 0 / 0 | 0 / 0 | +0.00 |
| delayed | 0.80 | 217 | 174 | 43 | 125 | 1243 | 0 | 0 / 0 | 0 / 0 | 0 / 0 | +0.00 |
| prompt | 0.20 | 2430 | 2169 | 261 | 1240 | 363 | 214 | 5 / 4 | 126 / 79 | 0 / 0 | +35.80 |
| prompt | 0.50 | 1057 | 893 | 164 | 465 | 864 | 245 | 2 / 13 | 126 / 104 | 0 / 0 | -16.50 |
| prompt | 0.80 | 185 | 159 | 26 | 73 | 1206 | 20 | 0 / 0 | 4 / 16 | 0 / 0 | +0.00 |

The delayed policies agreed at all three thresholds. On prompt release, mutable two avoided 124 false alarms at 0.50 but missed 91 additional busy hours, lowering the equal-error-weight cost by 16.5. Its cost rose by 35.8 at 0.20. At 0.80, four fewer false alarms and 16 additional misses balanced exactly under the specified weights.

Only settled decisions enter the accuracy and illustrative cost comparisons. The switch file preserves every policy pair, direction and outcome, including missing labels, for each threshold and period. The study observes neither monetary costs nor the consequences of intervening. [Policy decisions](decisions.csv) · [All paired switches](action_switches.csv)

## Training, search and serving costs

Warm time includes native model construction, the warm issues and the releases of their original labels. The first scored head call selects the warm anchor, performs any required reread and issues January’s probabilities. Full-year issue time includes that call. Release time includes final settlements, even when a qualification has no subsequent issue. All per-hour figures divide by intended hours. Head-plus-base figures sum independently measured components.

| Clock | Policy | Warm s | First scored head issue s | All issue µs/hour | Later head issue µs/hour | Release µs/hour | Bound on peak numeric B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Mutable two | 0.238 | 0.0130 | 10.529 | 9.861 | 0.138 | 247,018 |
| delayed | Protected two | 0.239 | 0.0075 | 5.666 | 5.239 | 0.142 | 247,018 |
| delayed | Mutable one | 0.240 | 0.0076 | 5.708 | 5.287 | 0.152 | 247,018 |
| delayed | Immediate mutable two | 0.239 | 0.0131 | 21.257 | 21.582 | 0.126 | 235,184 |
| delayed | Two fixed warm terms | 0.240 | 0.2267 | 25.978 | 0.081 | 0.116 | 3,274,920 |
| delayed | Fixed warm anchor | 0.238 | 0.0013 | 0.246 | 0.087 | 0.113 | 100,472 |
| delayed | Seasonal calendar | 0.007 | 0.0000 | 0.014 | 0.053 | 0.087 | 16,464 |
| delayed | 50:50 protected-two / mutable-one mixture | 0.470 | 0.0152 | 11.408 | 10.593 | 0.194 | 477,572 |
| delayed | Quarter-smoothed calendar | 0.007 | — | 0.014 | — | 0.087 | 7,248 |
| delayed | 72-cell calendar | 0.004 | — | 0.009 | — | 0.048 | 2,640 |
| prompt | Mutable two | 0.241 | 0.0131 | 21.918 | 22.307 | 0.163 | 212,840 |
| prompt | Protected two | 0.241 | 0.0076 | 11.761 | 11.894 | 0.153 | 212,840 |
| prompt | Mutable one | 0.241 | 0.0075 | 11.771 | 11.920 | 0.168 | 212,840 |
| prompt | Immediate mutable two | 0.242 | 0.0130 | 21.930 | 22.298 | 0.124 | 200,960 |
| prompt | Two fixed warm terms | 0.241 | 0.2295 | 26.289 | 0.077 | 0.119 | 3,274,920 |
| prompt | Fixed warm anchor | 0.242 | 0.0013 | 0.237 | 0.079 | 0.114 | 66,248 |
| prompt | Seasonal calendar | 0.007 | 0.0000 | 0.013 | 0.049 | 0.088 | 15,720 |
| prompt | 50:50 protected-two / mutable-one mixture | 0.476 | 0.0151 | 23.452 | 23.708 | 0.219 | 409,960 |
| prompt | Quarter-smoothed calendar | 0.007 | — | 0.014 | — | 0.089 | 6,504 |
| prompt | 72-cell calendar | 0.004 | — | 0.009 | — | 0.048 | 1,896 |

The three calendar bases ran separately over identical source cells. Each standalone benchmark performed three native timing passes and one traced pass and matched every original warm and scored forecast. The numeric byte bound adds each independently held calendar and head peak, including outstanding buffers. The timed head sees already materialized signs and base probabilities. Producing or reading the common grid, source parsing, logging, serialization and full-process RSS fall outside those head timings. [All native and standalone counters](costs.csv) · [Head timings](timing.json) · [Standalone base costs](base_costs.json) · [Separate allocation measurements](allocations.json)

| Clock | Policy | Searches | Unique neighbors across searches | Neighbor × valid hour | Valid window rows read | Window bytes read | Historical sign products | Served term-hours | Mixture sums | Valid warm rows rescored at cut |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| delayed | Mutable two | 6 | 17,010 | 39,419,121 | 13,905 | 805,736 | 4,936,275 | 13,173 | 0 | 0 |
| delayed | Protected two | 6 | 8,502 | 19,703,385 | 13,905 | 805,736 | 4,936,275 | 13,173 | 0 | 0 |
| delayed | Mutable one | 6 | 8,526 | 19,759,005 | 13,905 | 805,736 | 4,936,275 | 8,758 | 0 | 0 |
| delayed | Immediate mutable two | 12 | 34,000 | 80,444,621 | 28,393 | 1,611,472 | 10,079,515 | 17,516 | 0 | 0 |
| delayed | 50:50 protected-two / mutable-one mixture | 12 | 17,028 | 39,462,390 | 27,810 | 1,611,472 | 9,872,550 | 21,931 | 8,758 | 0 |
| delayed | Two fixed warm terms | 0 | 0 | 0 | 0 | 0 | 0 | 17,516 | 0 | 65,358 |
| prompt | Mutable two | 12 | 34,004 | 83,607,975 | 29,507 | 1,611,472 | 10,474,985 | 16,100 | 0 | 0 |
| prompt | Protected two | 12 | 17,004 | 41,811,419 | 29,507 | 1,611,472 | 10,474,985 | 16,100 | 0 | 0 |
| prompt | Mutable one | 12 | 17,052 | 41,929,447 | 29,507 | 1,611,472 | 10,474,985 | 8,758 | 0 | 0 |
| prompt | Immediate mutable two | 12 | 34,000 | 83,600,583 | 29,507 | 1,611,472 | 10,474,985 | 17,516 | 0 | 0 |
| prompt | 50:50 protected-two / mutable-one mixture | 24 | 34,056 | 83,740,866 | 59,014 | 3,222,944 | 20,949,970 | 24,858 | 8,758 | 0 |
| prompt | Two fixed warm terms | 0 | 0 | 0 | 0 | 0 | 0 | 17,516 | 0 | 66,102 |

On delayed release, mutable two evaluated 17,010 neighboring states over six searches, against 8,502 for protected two. They read the same 13,905 valid historical rows and produced identical year-long forecasts. Independent head-plus-base issue time was 10.53 µs per intended hour for mutable two, 5.67 for protected two and 11.41 for the two-path mixture. The quarter calendar, which had the lowest loss, used 0.014 µs per issued hour with a 7,248-byte peak numeric bound.

Each neighborhood contains the unchanged state plus deduplicated canonical one-edit alternatives. The mixture owns two independent learners. Its search, validation, retained numeric buffers and native times cover both paths. It also performs one probability addition and one multiplication per issued hour. Within an independently deployed mixture, both paths can consume the same issued seasonal base. [Per-issue state and both mixture components](service.csv) · [All ranked neighborhood losses](neighbor_losses.csv.gz)

The issued-panel, state, source-bound and native-work receipts are stored for both clocks together. Their on-disk footprint is independent of one policy’s peak live state.

| Original numerical audit file | Published bytes | Bytes uncompressed |
| --- | --- | --- |
| panels.csv.gz | 2,141,073 | 45,662,105 |
| issues.jsonl.gz | 63,619 | 708,122 |
| neighbor_losses.csv.gz | 1,408,808 | 9,647,347 |
| bounds_inputs.csv.gz | 25,742 | 342,118 |
| domain.json | 62,329 | 62,329 |
| work.json | 7,695,906 | 7,695,906 |
| commission.json | 927,474 | 927,474 |
| timing.json | 55,148 | 55,148 |
| Total | 12,380,099 | 65,100,549 |

Run `python3 make_report.py` in the evaluation directory to regenerate this report and its CSV tables. The standalone calendar comparison uses `python base_costs.py --directory .`. Wall-clock times vary. [Report generator](make_report.py) · [Execution receipt](execution_receipt.json) · [Independent numerical check](verification.json)
