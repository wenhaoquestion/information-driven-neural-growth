# Retrospective field input verification

All three cohorts retain the original labels, missing cases, issue clocks, native and protected forecasts, and schedule assignments. Each 48-month cohort has 96 original forecast vectors per policy across both clocks. We checked all 18 native and four R26 protected joint and direct-A signatures for every vector. An independent physical UTC enumeration reproduced the source timestamp order. [Input contract and limitations](PROTOCOL.md) · [All project-relative paths and byte hashes](source_lock.json) · [Verification receipt](verification.json)

| Cohort | Warm / scored hours per clock | Held dates | Held quiet / busy / missing | Forecast signatures | Monthly schedule sets | Individual scheduled assignments |
|---|---:|---:|---:|---:|---:|---:|
| broadway_2017 | 17,540 / 17,516 | 173 | 4,063 / 87 / 1 | 2,112 | 2,112 | 153,472 |
| broadway_2019 | 17,516 / 17,540 | 174 | 2,910 / 66 / 1,199 | 2,112 | 2,112 | 153,648 |
| fremont_2015 | 17,516 / 17,540 | 199 | 2,201 / 2,574 / 0 | 2,112 | 2,112 | 153,648 |

The verifier compared source and release labels for every hour, recalculated each held-date digest and checked every first-due release signature. All 1,056 monthly arm/design pairs per clock were re-ranked using the original unrounded probabilities, direction and timestamp hashes, including complete tie-key ordering and the intended-grid budget. The learner’s permissible inputs are separate from these assessor checks. [Independent replay code](verify_source.py)

At Broadway 2019–20, 455 of the 1,199 missing audit labels coincided with differing original bank and growth probabilities on both clocks. They comprise 96 hours in September 2020, 144 in October and 215 in November. December contributed 96 known quiet disagreements. These 455 coordinates are tagged by the digests of their ordered timestamps in the verification receipt. Remaining uncertainty for R27 depends on its own issued allocator and menu probabilities at those coordinates. Neither a raw disagreement nor a known R26 sign-reversal witness determines whether the two new policies differ. [R26 exposure by month](../../../round_26/evaluation/field_paths.csv)
