# Frozen prospective implementation review, version 2

Task R04-T01, local2026-10-12. **Decision: changes required for one remaining interrupted-attempt accounting gap.** The previous complete-trial budget issue (B1), completed-stage lineage issue (B3), and the *caught-exception* paths of B2 now pass static review. No numerical-kernel defect is identified. This is not a clearance receipt; root separately reviews the protocol and analysis.

No training, source execution, numerical-kernel replay, held-out-file read or held-out-array decoding was performed. Only immutable snapshot sources, metadata and existing synthetic guard evidence were inspected. CONTROL was active and STOP absent before each review batch.

## Exact evidence

The source root is `experiment_line_20261011/round4/pretest_snapshot_v2/files/`. All15 files in its manifest were independently hashed and matched. No live-file edit is included in this decision.

| Artifact | SHA-256 |
|---|---|
| `pretest_snapshot_v2/MANIFEST.json` | `a3b5321084d8ad34e71712439a679358ccb92af8552dab296eab5ee4ad41425c` |
| Snapshot `round4/code/study.py` | `9b6f5c3d802c6c8b2a3857c92881b449f35c6342f5537204cca157b5d0586c90` |
| Snapshot `round4/code/kernel.py` | `221ae546ba0f37c8de8aaf722ddf56479712d348d7cbd4c86f7a7c983969806b` |
| Snapshot `round4/review/synthetic_guard_audit.json` | `798bffe0ece5158a5a587d8ca9b08e3690ba8054ffec15e763550cd96a4e89be` |
| Snapshot `round4/configs/SHAPE_BUDGET_PREFLIGHT.json` | `6a678f77f327a6b7832cf3cd4df6bd86e0cb8cdd53f7cb2de7b95a7356625e9b` |
| Snapshot protocol | `c2b4b34ce80652084bbbb84af7a9e6da04a1b661e939638a5f6aa5b4686f3162` |
| Snapshot split | `181c14c40cb0da915fbc5328a9b8a7b080530261aeb943b77703e3a4de295160` |

## B1 resolution: the full-trial reservation has a valid declared upper bound

`study.trial_upper_bound` is specific to the frozen shape:3102 fit rows,662 gate rows,671 outer-dev rows,36 inputs,6 classes,120epochs, width at most48. This is not an arbitrary-data API bound. For that shape, every coefficient in the declared training, copy, ranking and evaluation proxies is nonnegative and monotone with width/eligible count. The source-level upper-bound accounting checks as follows:

| Bound term | Actual work it covers |
|---|---|
| `8*P +25*(metric_work(gate)+copy+2)+120*stream_setup+copy+metric_work(dev)` | Initialization;25 checkpoints including epoch0; gate CE/accuracy arithmetic; full checkpoint copies; comparisons;120 stream setups; selected-state restore; one outer-dev score. It is exact under the declared fixed-width model. |
| `24*13*ep(width48)` | Each of24 dynamic blocks has3 ordinary epochs plus at most5 candidates times2 refit epochs. Cached/grow-only never exceed this; q1 uses at most5 first epochs plus2 second epochs. |
| `24*5*copy(width48,width48)` | Continuation and at most4 structural copies per block. Actual retained/deleted/grown widths never exceed48. |
| `24*(cache48 + full_legacy_fallback48)` | Cached rank plus its most expensive full fallback, with every possible48-unit deletion eligible. The actual fallback, dtype path, and smaller counts are covered. |
| `24*proposal(max_growth5)` | One full fit-data proposal per block at width48, with inherited SVD/random-QR proxy for at most5 outgoing directions. |
| `24*12*(loss_work(gate)+ngate+1)` | At most5 initial,5 midpoint and2 final gate queries for q1; cached needs at most10. |
| Final candidate and screening selection bounds | At most5 final comparisons and4 ranked structural candidates, covering reductions and sort proxies. |

`execute` reserves this upper amount against both stage and total caps **before** calling the numerical kernel. It then charges actual completed work and checks it against the reservation. Known selector work is separately reserved before the choices. The largest dynamic reservation is30,412,479,051 units; the exact full fixed grid is119,763,436,356, consistent with the preflight record. Unused reservation is not mislabeled actual work.

The synthetic guard record reports zero kernel calls when either cap cannot afford a trial, and zero choices for unaffordable selector reservations. Its generated10epoch examples being below a120epoch bound would not prove the bound; the preceding source-level enumeration provides the relevant reason. Under normal or caught-failure execution, B1 is resolved in the declared proxy model.

## B2 partial resolution: caught exceptions retain evidence and block retries

The new `kernel.run` wrapper retains references to current state, live candidate states, completed checkpoint arrays, history, epoch streams and ledger. A caught `BaseException` is re-raised with those arrays and JSON metadata. It explicitly marks completed work as a lower bound and the in-flight remainder unknown; it does not claim that a failed batch's cost is zero or exactly measured.

`study.trial` saves this partial record and arrays. If failure occurs after the kernel returns, it also preserves returned selected state/checkpoints and completed kernel work. Partial JSON names match the `_s*.json` pattern, so their recorded lower-bound work enters `all_work`. The CLI failure record blocks further stages/test access, and `begin` also blocks replacing an existing same-stage partial attempt. These changes address the original caught numerical/timeout/serialization failure and silent retry issue.

Existing synthetic evidence exercises an injected eleventh-gradient failure after10 completed calls (2,267,491 recorded lower-bound units and4 live states), a post-kernel serialization exception (3,357,052 retained units), same/other-stage retry rejection, and freeze/evaluate rejection before test access after a root failure. Those are useful positive checks of the caught paths. They do **not** exercise the abrupt-termination residue below.

## B3 resolution: completed stages retain their original lineage

`validate_stage` now compares the original stage freeze signature with the current accepted signature, verifies hashes of the completed files, checks the exact frozen request/seed cohort without duplicates, checks trial count and successful disposition, and reconciles completed work. `stage_rows` and `stage_artifact` use this validation; completed dynamic tuning is validated before skipping; final freeze validates every required stage.

Consequently the earlier source-amendment route that relabeled old completed trials under a current signature is closed. Existing guard evidence rejects a stale stage signature, a changed completed file, and an incomplete requested cohort. Exact absolute schedules, restored full state and q1/class-cap behavior remain as previously reviewed; branch references are released. No new objection is introduced on these points.

## Remaining blocker B2-R: unresolved affordable reservation after abrupt termination

Relevant lines in snapshot `study.py`:

- 36–42: `reviewed()` checks `failure_*.json`, clearance and signatures, but no unresolved trial intent.
- 84–85: `all_work()` sums completed/partial trial records and completed selector charges, not pending reservations.
- 88–98: `begin()` checks root failures and same-stage `partial_*.json`; it does not reconcile earlier affordable reservations.
- 145–156: an affordable reservation is written to `budget_reservations.json` before `trial` starts, but no completed/failed resolution is required on restart.
- 241–257: freeze and test evaluation call `reviewed()`, inheriting the same missing reconciliation.

Concrete failure sequence requiring no change to scientific outcomes:

1. A trial receives an affordable durable reservation at line152.
2. It performs some model work.
3. The process is terminated without Python exception unwinding, for example by host/process loss. Neither the kernel exception wrapper nor CLI exception handler runs, so no success JSON, partial JSON or `failure_*.json` exists.
4. On the next invocation, `reviewed`/`begin` accept the files. `execute` appends another reservation for the same missing trial, and `all_work` omits the first attempt. That seed is silently restarted, despite unknown prior work and the mandated interruption/recovery review boundary. Another stage can also start before this residue is reconciled.

This is a residual gap in the specific failed-work/recovery requirement, not a numerical-performance hypothesis or a reason to add model experiments.

### Minimal requested fix and check

Persist a per-attempt running intent before numerical work (the existing durable affordable reservation can supply the intent if uniquely identified). Resolve it only with a matching successful or explicitly failed/partial receipt. Before **any** new stage, final freeze or test access, reject/reconcile any affordable intent lacking such a receipt; also avoid blindly appending a second same-stem intent. Preserve the original reservation, source signature and attempt identity. Until independently reviewed, the uncertain interrupted work must stay unknown or conservatively reserved and must not disappear from the accounting narrative. No automatic seed replacement/retry is authorized by elapsed time.

One synthetic residue check is sufficient: create the exact files left by a started affordable attempt but omit completion/partial/root-failure records, without running a real trial. Confirm rejection of same-stage retry, another stage, final freeze and evaluate before data/kernel/test access. The test can simulate the residue; it need not kill a process or train a model. Add a matching successful-receipt case to show ordinary completed-stage reuse remains possible. Publish the revised immutable hashes and evidence for a narrowly scoped re-review.

**Disposition:** keep version2 frozen. B1, B3 and caught B2 paths pass; B2-R must be fixed before new-task training/test clearance. Root can integrate this exact one-item request with its separate protocol/analysis decision. No peer file was edited.
