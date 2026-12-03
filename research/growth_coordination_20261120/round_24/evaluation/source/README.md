# Bank inputs retained from the two field sites

The four site-clock archives reproduce the original Round 23 bank marginal and joint distributions on every warm and scored hour. Each archived marginal and joint panel is bitwise identical to its original as-issued commitment. The independent calculation from the native expert catalogue and four released blocks reproduced every target-hour bank marginal to within 7.13 × 10⁻¹⁴ and every expert weight to within 5.31 × 10⁻¹³. The first scored issue has index 24. Its four most recent eligible warm predecessors are 19–22 on delayed feedback and 20–23 on prompt feedback. [Input protocol](PROTOCOL.md) · [Independent posterior check](native_bank_reconstruction.json)

| Site | Warm hours | Scored hours | Valid, released scored A | Valid withheld scored A | Separate scored B releases |
|---|---:|---:|---:|---:|---:|
| Fremont Bridge | 17,516 | 17,540 | 12,762 | 4,775 | 0 |
| Thomas Street | 17,516 | 17,540 | 13,415 | 4,125 | 0 |

At Fremont, A and B are the pathway loop IDs `fremont_bridge_sb` and `fremont_bridge_nb`. At Thomas, they are the two direct pedestrian fields `pedestrian_northbound` and `pedestrian_southbound`. The busy label at both sites means at least 25 recorded passages per hour. Three Fremont scored hours have naturally missing A and B. Thomas has complete target measurements. This is reuse of known field cohorts. [Original pre-score coverage and source definitions](../../../round_23/evaluation/source/CENSUS.md)

## Files for the numerical process

Use `load_inputs(path)` from the standalone reader. The returned dictionary contains read-only arrays. To issue block t, slice from `start[t]` up to `start[t+1]`. The string array uses 25-byte offset-aware ASCII timestamps. Four-state arrays follow 00,10,01,11. The original auxiliary quarter probabilities are `q`; the independently estimated direct A calendar is `m`; the as-issued bank marginal and joint are `b` and `bank_joint`. The 26 binary features are the 23 consecutive hour thresholds and three day types. At zero residual, issue the original `b` and original `bank_joint`. Warm b equals the as-issued calendar m throughout, and all stored warm bank joints equal their direct-calendar joints. [Reader](inputs.py) · [Fremont signed issue inputs](fremont/issue_commitments.json) · [Thomas signed issue inputs](thomas/issue_commitments.json)

The worker can stage one NPZ and the site's original `feedback.csv.gz`. Release that tape chronologically on the first due issue. It contains timestamp, native A and native B only. During scoring the resource-specific date mask suppresses A on the audit dates, and every B is blank. Evaluation can use the original separate assessment and nine control forecast panels through the pinned source manifest. [Historical input hashes](source_lock.json) · [Archive inventory and packaging cost](packaging_costs.json)

## Expert exposure and source work

There are 2,871 unique experts. The original bank gives half its prior mass to the unchanged direct calendar and divides the other half equally. For each scored issue, the four latest released blocks give one posterior over the whole catalogue. Both clocks stored 68,904 posterior weight values per site. An independent calculation summed log losses by 72 calendar cells and explicitly indexed every unique expert's offset per cell, then checked each weight and marginal. Different floating-point summation orders account for the small posterior reconstruction errors. The numerical worker receives the exact original issued values. [Reference calculation](verify_inputs.py)

| Per site and clock during scoring | Fremont | Thomas |
|---|---:|---:|
| Unique expert × issued-hour combinations | 50,357,340 | 50,357,340 |
| Nominal raw catalogue × issued-hour combinations, including repeated constants | 55,198,380 | 55,198,380 |
| Native offset probabilities constructed on issued hours | 192,940 | 192,940 |
| Unique expert × known released-A combinations | 36,639,702 | 38,514,465 |
| Native offset losses computed on released A | 140,382 | 147,565 |

Only 11 distinct offset probabilities are needed per hour. The native implementation combines these with the current posterior’s routed coefficients; the logical expert-hour totals do not measure elapsed work. The source-stage packaging and verification times and memory use are recorded separately from the commissioned bank and residual costs. Both archive packing and the separate posterior check reproduced the same numerical artifacts on repeat. [Packaging receipts](packaging_costs.json) · [Original bank accounting and cost references](source_lock.json)
