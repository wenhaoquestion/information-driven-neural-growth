# R04-T01 independent prospective review — decision v1

Local2026-10-12. **Decision: changes required before new-task training clearance.** This is a code/protocol review, with no new-task test decoding, predictions, metrics or test arrays read. The target is the prospective Landsat Satellite pilot, not its eventual empirical result.

## Exact reviewed snapshot

| Input | SHA256 |
|---|---|
| experiment_line_20261011/round4/PROTOCOL.md | d3f352d21290ba3c5d8ba78551602493d1f0231c0d58cd593bfe2eb54b0928e7 |
| experiment_line_20261011/round4/code/study.py | 3e0e65260838fab769a8b301f9c72d4e7ca7bb0d4f72c73cfa7858b050ae5fa8 |
| experiment_line_20261011/round4/code/kernel.py | 1a5c5f6292fa3277164a88375d03cc7d2522d3a17601f5e208f4f0486e3535d6 |

## Scientific design assessment

The shared fit/gate/outer-development access, identical six-configuration learning-rate/schedule families, common120-epoch horizon and checkpoint grid, charged full training tail, supplied-width dependency, fixed finite architecture grid and explicit all-in accounting make this a defensible bounded pilot. Gate adaptive query counts remain unequal and are correctly disclosed; the question concerns procedures, not isolated causal capacity. A common ceiling is not equal realized search work, so retain that qualification. The designated CE interval,0.005 margin and cost conjunction, secondary accuracy/calibration metrics, eight fixed seeds, no outcome-selected expansion, and one primary contrast are coherent. Neither the conditional seed interval nor this dataset's spatially dependent official split supports a broad population/new-scene claim.

Omitting extra regularization/temperature fitting symmetrically is an explicit restricted procedure choice, not proof that every compact fixed learner is dominated. No new calibration arm is required merely to keep searching until a favorable result. The class-count cap C−1=5 correctly avoids the forced common-logit direction; any lower empirical rank remains a disclosed feature. Newborn zero W/b, nonzero V and fresh state match the actual controller.

Read-only kernel inspection found the intended absolute-epoch rates inside all candidate refits, full p/m/v/age/id checkpoint restoration, initial/checkpoint gate queries, q1 midpoint score ranking and final exact eligibility/ties. No substantive numerical-kernel mismatch was identified at this snapshot. Clearance still requires the following orchestration corrections.

## Required corrections

1. **Enforce ceilings before spending an unaffordable unit of work.** `trial()` checks total work before launching a whole120-epoch trial and after returning; `execute()` checks its stage cap after the whole trial. The kernel has no remaining-work argument. Thus the advertised hard caps can be exceeded by an entire trial. Use a conservative pretrial work reservation/upper bound with a persisted budget record, or a precharged block/update budget that prevents starting unaffordable operations. An incomplete fixed-seed study must remain incomplete; do not silently shorten a model or replace a seed to fit the cap.

2. **Persist and charge failed work, and enforce the stated failure disposition.** If kernel execution, timeout or numerical computation raises, its local ledger is lost; the top-level record contains only traceback. `all_work()` omits such failures, `finish()` records `failures: []`, and a rerun can replace the failed request with a success without changing primary eligibility. Persist request identity, partial or reserved spent work, elapsed time and the failure class. Include this work in stage/total ledgers. A numerical failure must prevent the complete-case primary claim as the protocol states. Technical resume/retry needs an explicit retained disposition and must not erase previous work. Budget/stop interruptions must remain distinct from scientific numerical failures.

3. **Bind every reused/completed stage to the cleared signature.** `freeze()` checks only completion-file existence before gathering outputs. `tuning_dynamic()` skips a completed stage without checking its stored `freeze.signature`; downstream selectors also consume summaries without a matching-signature requirement. A later reviewed code amendment can therefore mix earlier stages into a lock attributed to the new implementation. Validate each stage's stored signature and request/seed completeness before reuse, selection and final locking. Either fail on a mismatch or preserve a separately reviewed multi-version study with explicit source lineage; do not silently relabel old trials.

## Additional fields to settle before freeze

- Specify whether the primary work ratio is ratio of mean seed costs or mean of paired ratios; these are different estimands. Define whether the once-per-trial outer-development scoring work belongs to primary fitting work. The evaluator currently labels `segment_work` (which includes that scoring) as `fit_work`. Either convention is usable if stated and applied symmetrically before results.
- The screened branch retains `ranking` and its final `row` loop variable after the stated rejection cleanup. Those references can keep previous candidate states live while the next menu is allocated, making `peak_branch_state_bytes` a lower accounting estimate despite its name. Release the references or explicitly bound/count the live arrays; separately report archived checkpoint/stream storage. This does not change network arithmetic.
- The analysis/secondary-metric implementation is not yet present at this snapshot. The final held-out lock must include it and the exact primary/secondary formulas. A training-stage clearance after the above fixes is not automatic clearance to evaluate test outcomes with later unreviewed analysis.

## Minimal evidence for clearance re-review

Publish the revised hashes and a compact no-test synthetic fault/guard audit: an unaffordable trial is rejected before model updates; a forced partial-trial exception preserves its request and nonzero charged work and cannot yield a complete-case result; a stale completed-stage signature is rejected before downstream selection or evaluation locking. Existing normal-path schedule/state checks can be reused if the numerical kernel is unchanged. No broad training rerun or held-out access is needed for these checks.

This decision does not authorize held-out evaluation or an unreviewed replacement task. It requests ordinary implementation corrections within the already authorized experiment; no additional human permission is needed. Preserve this review and the reviewed source snapshot, then return revised protocol/code hashes for a hash-bound decision. New-task model training and test parsing remain gated by actual clearance.
