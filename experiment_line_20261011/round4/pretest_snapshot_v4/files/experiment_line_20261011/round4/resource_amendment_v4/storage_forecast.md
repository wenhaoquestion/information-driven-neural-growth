# R04 unchanged-cohort storage forecast

Conservative planning estimate: **1874.6 MiB (1.831 GiB)** cumulative, leaving **173.4 MiB** below the proposed 2 GiB ceiling. Every projected individual stage is below 1 GiB; the largest is 462.8 MiB. This supports feasibility under the declared envelopes, not an unconditional upper-bound proof or permission to exceed current controls.

Snapshot time: 2026-10-13T04:41:41.300175+00:00. The forecast reads completed training-side artifact sizes/metadata and ZIP central-directory sizes. It imports no learner, runs no training, and never opens the test payload. The ongoing fixed stage had 33 completed trial records when captured.

| Stage / reserve | Maximum trials | Forecast MiB | Basis |
|---|---:|---:|---|
| tune_cached | 12 | 170.7 | completed actual bytes |
| tune_screened | 12 | 232.7 | completed actual bytes |
| tune_grow_only | 12 | 118.9 | completed actual bytes |
| tune_fixed | 60 | 208.4 | 12 trials at each of 5 frozen grid widths; raw-float state bound and exact seed-stream compression |
| tune_conditional | 96 | 405.8 | at most 8 new selected widths, each 3 rates x 2 schedules x 2 seeds; all costed at h48 even though widths must be distinct |
| pilot_fixed | 32 | 135.9 | 4 aliases x 8 seeds, no deduplication saving assumed, all h48 |
| pilot_dynamic | 24 | 462.8 | 8 cached + 8 screened + 8 grow-only; full candidate vector cardinality already observed in completed tuning |
| selections_and_lock | 0 | 4.0 | selection lists, signatures and final hash lock envelope |
| evaluation | 0 | 16.0 | public metadata 2000 rows x at most 56 models x (6 probabilities + 1 CE) float64; raw arrays 6288000 bytes plus metadata |
| analysis_and_audit | 0 | 32.0 | summary/seed metrics/CSV/plots plus independent checks; no checkpoint duplication |
| additional_archive_and_failure_reserve | 0 | 64.0 | new amendment snapshots, review records and a failed partial artifact allowance; no automatic retries or added cohorts |
| Existing non-result files | — | 23.4 | Historical diagnostics, provenance, reviews and source snapshots; results excluded to avoid double counting |

The unchanged full plan contains at most 248 training trials: 36 dynamic tuning, 60 fixed-grid tuning, 24 dynamic evaluation-seed fits, at most 96 conditional-width tuning, and at most 32 unique fixed evaluation-seed fits. Eight discovered widths are allowed to be new and distinct; every conditional/fixed-pilot state is conservatively costed at width 48. No scientific trial, horizon, seed or comparison was added.

The candidate counts in completed tuning already reach the full schema maximum: cached 118 final candidates per run; screened 118 first-epoch candidates plus 48 survivors; grow-only up to 72 final candidates. Forecast dynamic JSON records receive 20% headroom over the largest observed record, plus a full duplicate summary at 112.5%. Candidate vectors are retained. Width-dependent state storage uses the raw four-group width-48 bound, avoiding any assumed floating-point compression saving.

Fixed records receive 900 KiB each (largest observed 625.4 KiB), plus duplicate summaries. Checkpoints use float shape bounds and known uniform fixed-arm Adam age arrays. All 120 batch permutations are compressed independently for each of the ten frozen tuning/evaluation seeds; their payload calculations exactly match existing archives for both tuning seeds. These are integer index computations, not training.

Evaluation allocates 16 MiB; at most 56 distinct models on the publicly documented 2000-row test require 6.00 MiB raw per-example probability/loss arrays. The 32 MiB analysis allowance includes plots and independent checks. A separate 64 MiB reserve covers added snapshots/review records and limited partial-failure evidence. No new duplicate copy of all training artifacts is assumed.

Dynamic JSON envelope sensitivity (all other conservative assumptions retained):
- 120% of current largest records: 1.831 GiB; 173.4 MiB headroom.
- 125% of current largest records: 1.847 GiB; 157.0 MiB headroom.
- 135% of current largest records: 1.879 GiB; 124.1 MiB headroom.

Limits: JSON allowances are planning envelopes, not mathematical bounds on serialization. Additional large independent archive copies, unbounded failed retries, or a larger test payload than source metadata can exceed them. Keep actual 1 GiB per-stage and 2 GiB cumulative preflight/summary-write guards, preserve all evidence, and stop for review if a guard binds. This resource-only forecast does not change scientific decisions, authorize test access, or require a source change. The accompanying JSON records byte-level inputs, formulas, checks and source hashes.
