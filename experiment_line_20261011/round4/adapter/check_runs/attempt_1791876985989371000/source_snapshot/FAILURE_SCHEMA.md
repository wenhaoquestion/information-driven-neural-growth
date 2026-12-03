# R04-E03 durable cohort and failure schema

Status: implementation and runnable synthetic tests prepared; this document does not assert that the tests passed. The root-owned serialized synthetic test lease must execute them and retain its results. No real data, saved model, prediction cache, learner or earlier study module was loaded for this implementation. No previous frozen file is changed.

## Interface and ownership

`durability.py` imports only Python standard-library modules and NumPy serialization support. It borrows the durable intent, fsync/atomic replacement, fresh hash, global blocker and partial-evidence principles of frozen `round4/code/study.py` (lines 46–85, 166–188, 273–283 and 303–320), without importing or executing that file.

```python
j = Journal(root, sources={absolute_source_path: sha256, ...}, config=config,
            control_dir=control_dir, cap=cap,
            storage_limit=256 * 1024**2, deadline_seconds=300,
            fault_hook=None)
j.enroll(high_level_plan)                 # optional; before stages/calls
j.begin_stage("fit/candidate/17", request)
try:
    value = j.call("fit/candidate/17/init", reserved, request,
                   fn, state_provider)   # fn(progress) -> (value, actual_charge)
    # Further unique, causal names under this active prefix are allowed.
    j.call("fit/candidate/17/complete", 0, terminal_metadata,
           lambda progress: (terminal_value, 0), state_provider)
    j.finish_stage("fit/candidate/17", "fit/candidate/17/complete")
except BaseException as exc:
    try:
        j.fail_stage(exc, state_provider)
    except BaseException:
        pass                             # original error remains authoritative
    raise

completed = j.completed_stages             # detached metadata, after guard
# Engine independently requires the exact planned fit-stage set and requests.
# Use an explicit certification stage for cohort/fitting_complete metadata.
# Load a prior completed fit before entering a different utility stage.
snapshot = j.load("fit/candidate/17/complete")  # {"value": ..., "state": ...}
j.complete(required_calls=terminal_calls) # only after engine completeness checks
```

One shared root is the entire cohort: candidates, controls, certification and utility stages. `sources` is a path-to-lowercase-SHA256 mapping; fresh complete source bytes are checked on construction and every guard, at progress and around numerical return. Config, requests and optional plan must be finite JSON metadata. Inputs are detached before binding. Root path, control directory, source/config, cap, storage limit and deadline are immutable enrollment identity. A changed identity, copied root at another path or nested cohort root is rejected. The journal does not grant permission to create a separate root as an escape hatch; the engine owns the single configured root.

`call` returns only the function's value. `actual_charge` is a nonnegative integer no greater than `reserved` and no smaller than the last progress lower bound. Zero-charge metadata calls are permitted but may not execute uncharged numerical work. `progress(n)` is cumulative within this call, monotone, and in `[0,reserved]`. Progress must be supplied after completed paid operations and before beginning the next operation. No operation is retried or silently reused, including an already complete name. A refusal to reserve the entire next call invokes no function and raises `BudgetExceeded`; it is an admission refusal, not a numerical failure.

`guard()` verifies every previous call, both registries, enrollment, optional plan, all source and output byte hashes, stage receipts and optional cohort completion. It freshly reads and hashes each entire JSON/NPZ blob every time. Successful bundle schema validation is cached by the pair of exact content hashes; the cache contains only an immutable root-kind string/output-envelope-valid boolean, never arrays. A changed byte, even with restored size/mtime, fails the expected hash before cache lookup. `load()` always decodes the requested bundle again. `total` invokes this guard and returns committed numerical work only. It raises on failure rather than presenting a lower-bound ledger as exact failure cost. `load()` also invokes the global guard and returns detached decoded arrays; during a live stage it accepts only that stage's prefix. Calls and reads are not reentrant inside `fn`; one callback must not open another journal operation.

Stage names are known fit/utility requests; numerical call names and utility-unit counts may depend on earlier results. No speculative list of future branches is required. `begin_stage` writes durable enrollment before initialization. The same live instance may execute calls under its one open prefix. Any new Journal instance rejects an open stage even if every numerical call so far is closed. Another stage or prefix cannot bypass it. `finish_stage` requires the most recent numerical receipt in the same stage to be the specified terminal call. After stage mode begins, every numerical or zero-charge metadata call belongs to a live stage. `completed_stages` returns completed stage requests, terminal receipt hashes, call spans and charges as detached metadata. The engine, not this generic journal, verifies the exact cohort fit set, required utility endpoints and scientific validity of terminal metadata. `complete(required_calls)` verifies the requested terminal receipt subset and all journal integrity; it must follow that engine check. It prevents further calls.

An exception entirely outside a journal operation cannot be detected automatically. The engine's outer `except` must call `fail_stage` then re-raise, as shown above. That helper revokes same-instance continuation even if writing the stage failure evidence fails. No mutable/numerical work outside charged `call` callbacks is allowed. Metadata-only stage enrollment is not a license to hide work.

## Durable success order

The root retains `cohort.json`, append-only-by-interface `registry.json` and `stage_registry.json`, `calls/`, `stages/`, `.journal.lock`, and optional `plan.json`/`completion.json`. Registry entries are never removed. They detect deletion of an entire last call or stage directory, in addition to ordinary missing files. The process lock covers each public operation and the whole callback; another process or nested operation cannot concurrently mutate this root.

Each numerical call has a contiguous sequence number and an opaque directory derived from sequence and SHA256(name). Its intent core binds:

- sequence, unique name, active stage, full request and its hash;
- source, config, cohort and optional plan hashes;
- completed numerical total before this call and its full upper reservation;
- the previous closed intent's complete byte hash;
- exact pre-call state JSON and NPZ hashes.

Order is: serialize and hash pre-state; append durable admission; create directory; fsync the open intent; fsync `before.npz` and `before.json`; invoke function; persist each completed-work progress; validate returned charge and persist it; fsync `output.npz` and `output.json`; fsync matching `receipt.json`; finally atomically replace the retained intent with phase `closed` and receipt hash. The intent is never deleted. A crash in any gap blocks restart. The after-return/before-receipt and receipt-before-close gaps are both unresolved. No automatic roll-forward or cleanup is provided.

Each stage similarly has a contiguous registry entry, retained intent, previous closed-stage hash, request identity, starting call sequence and starting committed total. Stage completion binds every contiguous same-stage call name, the last numerical receipt and the total charge. A missing, corrupt, orphan or unclosed stage record blocks the cohort. Cohort completion binds both registry hashes, numerical receipt hashes and last closed numerical intent; it is accepted only with no open stage.

Every write serializes its complete payload before storage preflight, writes a temporary file beside the destination, flushes and fsyncs that file, atomically replaces the destination, then fsyncs the parent directory. Existing targets count while temporary replacements coexist. Interrupted temporary files are deliberately retained and rejected as orphans. Storage limits apply even during emergency failure saves.

The revised IO implementation performs one fresh recursive `os.scandir`/DirEntry size scan at the start of each exclusively locked public operation. Within that operation it tracks exact byte sizes of its own temporary writes and replacements: add the complete temporary bytes while the old target still exists, then subtract the replaced target bytes only after successful replacement. A short write, replace or fsync exception invalidates this size map and forces a fresh scan before any emergency write. The map is discarded when the exclusive operation exits; external growth between operations therefore cannot reuse stale admission sizes. The journal is the sole artifact writer during its locked callback; callbacks and unrelated processes must not modify cohort artifacts behind the lock. Fresh source/output content hashes and full orphan/receipt/stage checks still run at call entry and successful exit, with at most these two full validations per call. No numerical operation, reservation, proxy formula or failure policy changes.

## Failure charges and state

For a numerically admitted call with reservation `R`, completed total before call `T`, and monotone completed lower bound `L`, the failure marker records:

| Field | Meaning |
|---|---|
| `completed_before` | `T`: prior verified committed charge |
| `completed_lower_bound` | `L`: completed paid work reported by this call |
| `reserved` | `R`: pre-call upper reservation |
| `unknown_inflight_residual_upper` | `R - L`: conservative unresolved allowance |
| `conservative_call_charge` | `R`, not an exact measured failure charge |
| `conservative_cohort_charge` | `T + R`, avoiding the claim that failed residual work was free |
| `returned_charge_if_known` | actual callback charge if validated before later failure; it does not waive unresolved persistence |
| `work_status` | explicit lower-bound/residual qualification |

The existing numerical admission remains unresolved after failure. The conservative reservation is held even when the failure is injected before invocation or after a known return; it is not presented as exact hardware FLOPs or exactly paid work. Failure of a callback to honor its reserved upper bound is a contract violation; a ledger cannot retroactively guarantee an upper bound on arbitrary unwrapped computation. The numerical engine must supply source-derived complete-operation reservations.

On exception, first attempt a small `failure.json`, then a `partial.json`/`partial.npz` envelope with:

```text
state: state_provider()  # full engine-owned state, if available
numerical_partial_states: exc.numerical_partial_states  # default []
state_provider_error_class: ...                        # if provider failed
numerical_partial_states_error_class: ...               # if attribute failed
```

The supported local-state convention is `[{"operation": name, "state": partial_mapping, ...}, ...]`. Numeric functions may attach live array references without copying them; the durable serializer takes the eventual snapshot. This preserves partially allocated growth/deletion/deepcopy or cached-ranking fallback states that the engine's main state no longer reaches. Local arrays are still attempted if `state_provider()` fails. Any secondary failure during hook, serialization, disk write or fsync leaves the original intent/admission untouched. Failure evidence is never used to resume automatically.

The serializer preserves nested dict/list/tuple, Python scalars and NumPy scalars/arrays, including empty arrays and dtypes. Dictionary keys must be strings. Arbitrary objects and object/structured arrays are rejected. `np.savez` stores uncompressed data; object dtype is rejected before writing, and every reader uses `np.load(..., allow_pickle=False)`. Nonfinite numerical payloads are preserved in snapshots so a failed state is not sanitized. Finite-value checks on forward/intermediate/gradient/Adam/selector state are the numerical caller's explicitly charged responsibility; the journal does not add an unaccounted scientific scan. JSON request/config/receipt metadata rejects NaN/Infinity.

The registry catches a missing intent even if the original intent write itself fails. Failure dumps can be incomplete when storage is exhausted or the serializer cannot represent the state. This is reported as unresolved evidence, never erased or reclassified as a successful zero-cost retry. The 8 KiB initial small-marker allowance is not a guarantee that every full partial state can fit; the source-derived resource bound must reserve all retained state copies.

## STOP, deadline and fault hooks

The journal checks `CONTROL.json` for active round04 and the absence of `STOP.json` before mutable work and every save, plus guards and progress. Its deadline is a persisted cohort lifetime, checked against wall time and a local monotonic remaining interval. Restart does not reset it. Checks are cooperative: an arbitrary callback that never returns or reports progress is not asynchronously preempted by this journal. The engine must report progress at bounded operation boundaries; the outer test runner enforces the batch limit.

STOP/deadline before a new numerical callback writes an `admission_failure.json` when possible: no callback was started, completed work and unknown in-flight numerical residual are zero, and the context remains a global blocker after STOP is removed. During an active call, failure evidence uses emergency saves which still inspect STOP/control/deadline but may write preservation records under a stop condition. These saves run no learner and obey the same hard storage ceiling. Failed/missing control is treated as Stop. Existing unresolved evidence is never bypassed to start another name, utility stage or Journal instance.

`fault_hook(point, context)` receives a detached metadata dictionary. Numerical fault points: `before_call`, `mid_call` (after durable progress), `after_call_before_output`, `before_receipt`, `after_receipt_before_close`. Secondary failure points: `failure_before_marker`, `failure_before_state`, `failure_after_state`. Stage points: `before_stage_receipt`, `after_stage_receipt_before_close`, `stage_failure_before_marker`, `stage_failure_before_state`. Secondary faults are swallowed only while preserving the original failure; they cannot resolve an intent.

## Storage and IO accounting

A successful numerical call retains six files: before-state JSON+NPZ, output JSON+NPZ, retained closed intent, and receipt. The output bundle includes both complete returned value and complete state. Arrays repeated through aliases, or a returned checkpoint that also appears in state, are copied and serialized again; no alias deduplication or compression savings is assumed. Thus dense data bytes alone are `B(pre-state) + B(post-state) + B(returned value)`, plus NPZ member/header and JSON/registry/receipt overhead. A failed call can additionally retain a full partial-state envelope and any success files written before its fault. Stage intent/receipt files, both growing registries and cohort records are additional retained artifacts. Exact projected atomic-write bytes are checked, not an assumed average record size.

`io_call_delta_through_before_receipt` records per-call observed bytes read/hashed/written, array bytes copied for snapshots, serialization/validation seconds, and fsync counts. `io_observed_through_before_receipt` is the process-cumulative counterpart. Their scope explicitly excludes the receipt's own write and the subsequent intent close/validation; later cumulative observations and `Journal.io` include these operations. Cohort completion records the cumulative observation before its own write. These are separately scoped IO measurements, not exact whole-process accounting and not numerical proxy work. Root runner wallclock, peak-memory and whole-directory retained-byte measurements remain necessary. Repeated fresh validation has actual IO/runtime cost; it is not declared free.

The default storage ceiling is per shared cohort root, not a global allowance for each independent test fixture. The root test runner must enforce the shared R04-E03 256 MiB artifact and 600-second numerical-check ceilings across retained fixture roots. Real-data entrypoints and future rollout resource approval remain outside this module.

## Prepared verification and resource record

`tests/test_durability.py` uses `unittest.TestCase`, flat adapter imports and retained temporary directories below `ADAPTER_TEST_OUTPUT`; without that variable it creates a new task-local `adapter/check_runs/attempt_durability_<time_ns>` directory. There is no automatic cleanup. All source/control fixtures are synthetic; test arrays are tiny, apart from one 128 KiB serialization-only vector. Tests cover state round-trip/isolation, source/config and same-stat mutations, numerical/stage hash chains, exact/zero budget boundaries, progress and actual-charge violations, all requested fault points, secondary failure serialization, local partials, corrupt/missing receipts, missing whole call/stage directories, orphan files, restart bypass, STOP/deadline, storage/atomic-write failures, finite-error preservation, stage interruption between calls and cohort completion.

The IO revision adds independent disk-size witnesses for external lock-file growth between operations, replacement whose final size fits but atomic peak does not, and exact-boundary temporary-plus-old-target replacement. It also checks that one fresh scan occurs per successful public operation. The original source and failed integration evidence remain in the root runner's prior attempt snapshot; this revision is prepared for a new bounded test batch, not retroactively relabeled as the old version.

Preparation performed only source/text reads and standard-library syntax/control inspection. One measured AST/control-read batch took 0.008754 seconds; a later final syntax/hash batch is reported in the handoff rather than called a numerical test. Implementation/reasoning time is separate. Synthetic numerical tests executed by this author at preparation time: **zero**. No pass count, numerical-runtime result, fit result or rollout permission is claimed here. The runnable suite writes its own measured runtime/resource-scope receipt when the root schedules it.
