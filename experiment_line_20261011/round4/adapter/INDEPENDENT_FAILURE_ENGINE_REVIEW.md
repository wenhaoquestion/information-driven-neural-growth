# Independent engine failure and validation-IO source review

Final disposition: **scoped exception-preservation source fix PASS; full three-arm fitting plus all-unit utility cohort UNVERIFIED and NOT ACCEPTED**. F1 below is a historical pre-fix finding bound to the retained source snapshot. The current engine source contains the repaired helper. This review grants no rollout clearance and edited no runtime source.

## Bound source and scope

Reviewed UTC: 2026-10-13T07:38:15.196184+00:00. Sources are in `experiment_line_20261011/round4/adapter/`:

| File | SHA256 |
|---|---|
| `engine.py` — current fixed source | 39c7ff6d70f911cf240705c95024d52c9fab5475d73d0a8ca5189405f552c3b1 |
| `check_runs/attempt_1791876517136295000/source_snapshot/engine.py` — historical pre-fix source | dec7e732a149ae27d44e32c13d2f857c1427b4786b054c532a11ee0a369ccc6b |
| `durability.py` | 1d786ab8a6f39459ab0cac60d91e09c09fc8d163b299f9481ea40950b7752eee |
| `FAILURE_SCHEMA.md` | 318771f08074bc1ba8cfe5a436306c09a13208c04945f8987c9763b46b2bf532 |
| `run_checks.py` (final signal-handling recheck) | f69dd55c62eb413fcb3c52f1ff1066d7dc2f1dcdf13b069a868e1412e0c69c34 |

Only source text, CONTROL/STOP status and file hashes were read. No numerical function, optimizer, model loader, raw dataset, saved prediction, test-output analysis or benchmark was executed. The root reported a running batch and increasing validation cost; those messages motivate the IO discussion below but are not measurements independently reproduced here. The review does not authorize changing a source bound to that active batch.

## Historical finding F1: original exception masking — repaired in current source

F1 applies to the retained historical source `check_runs/attempt_1791876517136295000/source_snapshot/engine.py`, SHA256 `dec7e732a149ae27d44e32c13d2f857c1427b4786b054c532a11ee0a369ccc6b`. In the initially reviewed pre-fix code, fitting, certification and utility outer handlers called `journal.fail_stage(...)` unconditionally before a bare `raise`. The separate current `engine.py` hash in the table binds the **fixed helper version** and is not evidence of an uncorrected defect. The retained snapshot hash was verified by reading source bytes only; no snapshot module was imported or executed.

The failure mechanism is confirmed from unchanged `durability.py:673–692`: a stage-completion failure clears `_live_stage`, attempts to preserve a stage failure marker, and re-raises the original error. `fail_stage` refuses an absent live stage (`701–703`). An unconditional second call therefore masks a Stop/OSError/injected completion failure with `Blocked('no live stage to fail')`. Blocking evidence remains, but the caller-visible failure identity is wrong.

The final source now defines `_fail_stage_preserving` at `engine.py:356–361`: it attempts the failure save inside `try/except BaseException` and suppresses only that secondary error. All four relevant call sites use it: fitting (`311`), cohort certification (`401`), utility reservation refusal (`425`) and unit utility execution (`500`). Existing outer handlers retain their bare original `raise`; the reservation-refusal path raises its preconstructed original error. This is the required source-level repair. No live-stage ownership is resurrected, no intent is cleared, and no retry is introduced.

Source-review conclusion for F1: **fixed in engine SHA256 `39c7ff6d70f911cf240705c95024d52c9fab5475d73d0a8ca5189405f552c3b1`**. This author did not execute the reported focused regression. A complete acceptance record should bind the root's actual test result separately and assert original exception identity/message as well as continued same-instance/restart blocking; catching merely any Blocked subclass is insufficient.

The newly read runner source installs a SIGTERM handler (`run_checks.py:36–40`) that raises `TimeoutError` so ordinary Python unwinding can reach the engine failure path. This is an improvement over default immediate termination. It is not an unconditional guarantee: interruption before stage enrollment, a second hard kill, blocked native code, or failure of preservation IO can still leave only durable unresolved intents. That evidence remains a blocker and must not be charged as exact zero work. The prior interrupted attempt is not retroactively relabeled as gracefully stopped.

## Examined safeguards that remain in place

- Each fit begins its durable stage before `_run` initialization (`engine.py:303–307`). Numerical calls share the stage prefix and full engine-state provider (`118–136`). A failure in numerical work is first captured by the call journal; the engine's outer handler is intended to latch the broader stage failure.
- Fit terminal metadata is a separate durable zero-charge call after restoring/evaluating the selected output, and local committed accounting is reconciled to journal receipts (`337–351`). `finish_stage` binds that final call; an unfinished fit between successful numerical calls is still an open stage, which another Journal instance rejects (`durability.py:582–588`).
- Scratch loading happens before its new stage begins (`engine.py:93–96`), so it does not violate the active-stage load-prefix restriction. The selected candidate width is checked before fitting.
- Cohort certification compares the complete enrolled fit-stage set with the exact candidate/screened/scratch set for every enrolled seed, checks allocated-width matching, complete status, terminal epoch and fixture identity (`368–398`). It does not certify a favorable subset.
- Utility work loads the certified cohort and every candidate/scratch terminal state, checks the total utility reservation, then runs every selected unit (`405–431`, `435–497`). Reservation refusal creates a durable failed utility stage. Cohort completion requires all fit, certification and utility terminal calls. An unfavorable feasibility flag does not remove units or fitting arms.
- Terminal success is not inferred merely from `Journal.total`: numerical intents, stage intents, output hashes and receipts all remain required. The F1 repair preserves original failure attribution without weakening the success predicate or the need to preserve incomplete evidence.

These observations cover the reviewed interfaces. They are not an independent proof of every numerical kernel, proxy formula or unit-utility endpoint.

## Remaining IO cost: feasible source-only optimizations

The storage-size revision already uses one fresh `os.scandir` scan per locked operation and exact own-write accounting (`durability.py:298–319`, `339–369`, `379–415`). It also caches successful JSON/NPZ schema decoding by exact content hashes, while rereading and hashing complete blobs (`424–445`). Those changes do not remove the remaining full-history cost.

At each validation, `_bytes` still calls `Path.is_symlink`, `Path.is_file` and `read_bytes` for every file (`321–326`). `_read` reparses each complete JSON payload (`332–337`). `_validate` enumerates each call directory twice (`480`, `500`), hashes some raw metadata more than once, and reconstructs request/core JSON to verify hashes again (`493–516`). `_validate_stages` repeatedly filters/sums the accumulated call records for each stage (`568–611`). These are identifiable constant-factor costs; fresh full-history reads and hashes themselves remain required by the current contract.

A narrowly scoped next version could:

1. Collect each directory's exact names and entry types with one `os.scandir` pass per validation. Preserve rejection of symlinks, nonregular entries, failures, partials, missing files and orphan temporary files. Do not substitute a stale inventory from a prior public operation.
2. Read each file through a fresh no-follow open plus one `fstat` regular-file check, then read/hash the whole file. This removes redundant separate path-stat calls; it does not authorize following a symlink or trusting modification time/size. The existing exclusive-writer assumption remains necessary for directory-component races.
3. Compute each fresh metadata-file SHA256 once. Cache only previously successful parsed/validated intent and receipt metadata keyed by the exact fresh full-byte hash. Return detached values or immutable field summaries; never cache model arrays or expose mutable cached objects. Recheck sequence, preceding closed-intent hash, registry membership, source/config/plan bindings, totals and output byte hashes on every validation. A cache entry can skip JSON parsing and repeated internal canonical-hash reconstruction only for exactly identical bytes that already passed those checks.
4. Build cumulative committed-charge prefixes and stage-to-call spans once during validation rather than filtering/summing the full record list for each stage. All span/order and charge comparisons must remain explicit.
5. Consider the separate epoch-loop `journal.guard()` at `engine.py:326`: every path immediately proceeds to a guarded numerical call (`candidate_event` decision at `197`, screened decision at `248`, or ordinary stream at `143`). Removing that redundant full validation can preserve the next-call STOP/source/stage admission boundary. It must be reviewed as a new orchestration source version, with no removal of per-call entry/exit checks and no movement of paid work before admission.

The first three measures can reduce constants but cannot promise a specific runtime without a new bounded measurement. With N durable numerical calls and two full-history validations per call, fresh historical file visits remain quadratic in N. A content-hash cache does not change that asymptotic IO requirement; claiming otherwise would be incorrect. The observed batch's remaining global time budget may therefore still be insufficient even after a sound constant-factor revision. A concrete resource blocker with retained attempts is preferable to an unbounded sequence of optimizations or silently skipping verification.

No source change is recommended during the running batch. If another version is authorized, retain this version, freeze the changed source hash, and test same-size/restored-mtime mutations, mutable-cache poisoning, corrupt/missing receipts, orphan files, stage restart gaps and STOP/deadline again. Use one small bounded timing witness; do not imply real-data rollout clearance from a faster synthetic run.

## Resource record

Three read-only source/control batches were subsecond tool calls. The initial source/control inspection measured 0.001952 seconds. This final stdlib source-hash/document preparation took 0.000488 seconds before the small write; reserve one second for the write itself. Assistant reasoning and communication time is separate. Numerical tests, learner calls and numerical benchmarks executed by this review: zero. The only new artifact is this Markdown, below 20 KiB. No runtime or frozen source was edited.

Final source recheck: the root reported retaining interrupted attempts and limiting the final effort to focused checks and an explicitly untrained tiny utility fixture. Those do not establish completion of the full candidate/screened/scratch fitting cohort. No full-cohort pass, empirical model result, future-development approval or exact interrupted total is asserted here. This final source-only update took 0.000538 seconds before its small write; numerical execution by this reviewer remained zero.

## Final focused-batch recheck and acceptance limit

Final source recheck reconfirms engine SHA256 `39c7ff6d70f911cf240705c95024d52c9fab5475d73d0a8ca5189405f552c3b1`, `_fail_stage_preserving` at lines356–361 and all four callers at311,401,425,500. The scoped source fix passes this review: a secondary `fail_stage` error cannot replace the original engine exception.

The root reported that retained focused attempt `1791877080748174000` passed71tests in3.401474seconds, including secondary-failure preservation and an actual SIGTERM dispatched mid-call with both call and stage partial snapshots retained. The reported global cumulative synthetic runtime is577.006391seconds. These are root-supplied execution results, not numerical work or test-output analysis performed by this reviewer.

The regression coverage has a precise limit: there is a Journal stage-close fault test and a separate engine secondary-failure-preservation regression; there is no additional complete engine fixture devoted solely to an actual stage-close failure. The two tests plus the source path support the narrow fix, but must not be described as that unexecuted end-to-end fixture.

The full three-arm fitting plus all-unit utility pipeline remains **unverified and not accepted**. The root reports that the second integration attempt stopped at its390-second limit after candidate completion and screened checkpoint115. A71-test focused pass, including a tiny explicitly untrained utility fixture, is a partial software milestone; it does not turn the interrupted full cohort into a completed experiment or approve future development/real-data rollout. Retain both interrupted attempts and their conservative incomplete-work interpretation.

This append used only current source bytes, source-line inspection, CONTROL/STOP checks and standard-library hashing; no runtime source changed and no numerical test ran. Append preparation time before the small write: 0.000628 seconds.
