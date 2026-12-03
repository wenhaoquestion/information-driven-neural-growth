# R2 finite outside launch envelope

This is an unexecuted source candidate for the existing engineering fault batch. R1 is immutable. The only planned entry command is `python -B launch_envelope.py --outside --admission <coordinator-file>`. An exact new lease, source freeze, byte schedule and independent reviews are required. Source AST/hash inspection is not a test pass. The held cache tests, traces, learner, arrays, real data and scientific certification are outside this launch.

The outside wrapper owns one actual parent `Popen`. That parent continues to own the sole actual worker `Popen` and performs its wait/reap. No new process manager, resumed attempt or alternate learner is introduced. The existing mock-supervisor cases do not register with this outside protocol and never consume its worker slot.

## Finite timing and ownership

The first wrapper module clock sample precedes its remaining imports, claim preparation and parent interpreter launch. The fixed outside reservation is 45 seconds: the existing inner 30 seconds plus 15 seconds for bootstrap, shutdown and outside closure. Both sides use `time.perf_counter`; the API's `deadline_monotonic` names refer to that monotonic clock. Timing is not reset by worker creation or failed preparation.

| Outside elapsed time | Source action |
| --- | --- |
| Before 5 seconds | Parent completes its own source/admission checks and receives `parent_go`; late preparation refuses launch/progress |
| No later than 35 seconds | Parent's inner deadline ends; outside sends TERM if the parent remains alive |
| 37 seconds | Worker default-action SIGALRM fallback, armed before target imports |
| 40 seconds | Parent default-action SIGALRM fallback and outside KILL of its directly owned parent if still alive |
| 41 seconds | Outside parent reap observation cutoff |
| 45 seconds | Outside resource checks, receipt publication and live acknowledgment deadline |

The parent's inner deadline is `min(MODULE_STARTED + 30, outside_start + 35)`. Its existing ordinary worker cutoff, cleanup and finalization consume this same inner window. The extra outer allowance authorizes no additional assertions or fitting. An earlier observed failure requests parent termination immediately; bounded cleanup then attempts KILL/reap. The parent's early bootstrap TERM handler raises `TimeoutError`, allowing its existing error path to use the retained worker Popen. Worker bootstrap leaves SIGALRM at its default terminating action; the target's existing SIGTERM handler does not replace it.

The wrapper's own interpreter bootstrap before its first clock sample remains unmeasured by this module. The eventual coordinator must measure the full wrapper invocation and record its actual exit, bootstrap, receipt tail and any excess. No 45-second OS completion bound, successful signal delivery, or persistent-filesystem availability is proved. A blocking syscall may overrun cooperative checks. Record observed excess as failed/unresolved work; do not silently extend authorization.

## Integration API

The parent enters through this module's `--parent` bootstrap, and the worker through `--worker`. `runpy` runs the fixed adjacent `run_checks.py`; `sys.modules['launch_envelope']` retains this same live context for target imports. Both interpreter environments already contain `PYTHONDONTWRITEBYTECODE=1` and all five numerical-library thread variables set to `1` before startup.

- `parent_bind(module_started, checked)` is one-use and compares the checked admission path/hash, source freeze and plan with the inherited outside binding. It waits for the timely outside parent GO and returns `deadline_monotonic`, `outside_deadline_monotonic`, and `launch_sha256`.
- `worker_command()` returns the exact worker-bootstrap command. A direct target import or unbound parent cannot obtain it.
- `worker_launch_options(env)` consumes the sole real worker-intent slot and waits for outside acknowledgment. It returns `(merged_env, extra_pass_fds)`. The real, non-mock Supervisor merges those descriptors with its existing WorkerSession handoff descriptor.
- `register_owned_worker(proc)` requires the actual `subprocess.Popen` object. It stores that identical object before any fallible close/send/wait, then sends the parent-observed PID. Call immediately after assigning `Supervisor._proc` and before its post-Popen fault hook. The worker cannot consume its existing WorkerSession authority until bootstrap has received outside GO and imported the target.
- `report_owned_worker_reaped(proc)` checks that same stored object and calls its actual `poll()`/waitpid path. A nonterminal process is rejected. Repeated calls with the same observed return code are idempotent. The in-memory observation is latched before notification so notification failure does not erase the parent's actual observation; missing notification still prevents outside success.
- `final_parent_ack(certified, reason)` is the last runner action after parent receipt/resource closure. True requires successful worker reap and binds fresh hashes of `parent_outcome.json` and `certificate.json`. Sending that frame is not outside acceptance: actual parent exit zero and outside closure are still required. A send failure is not repaired by retry.

Only the exact real top-level Supervisor uses these hooks. `Supervisor.fixture` must skip them; its fake PIDs cannot become outside-owned processes. The finite byte preflight runs outside before parent creation and in the parent before its Supervisor reservation. The runner also performs the worker-stage preflight before diagnostic execution.

## Direct worker gate and ambiguous outcomes

Two separately inherited socket channels carry the outside binding: one for the parent and one passed through it to the worker. The binding includes the unique nonce, durable launch digest, source/plan/admission hashes, fixed target and outside start. Environment values and PIDs alone supply no authority. Each control frame is bounded to 4,096 bytes.

Before actual worker Popen, the parent obtains the sole outside worker-intent acknowledgment. After Popen, the parent announces its owned PID. Independently, worker bootstrap arms its alarm, checks actual PPID, sends PID/PPID/PGID and alarm deadline directly, and waits for GO. The outside requires those two announcements to agree and the actual parent still to be alive. Only then does it issue worker GO and release the parent's registration wait. It rechecks CONTROL/deadline before positive acknowledgments. A worker whose parent died before GO cannot enter the target.

This narrows the parent-Popen-to-PID-report gap without pretending the outside can reap a grandchild on macOS. A parent's actual reap report received before worker GO is retained as failure/cleanup evidence; it does not qualify for success. Missing worker HELLO, missing parent-owned reap, parent death, malformed/partial frames or expired gates remain unresolved. A process stuck before bootstrap may not have armed its timer. A process that reached bootstrap has the independent alarm fallback, but that is not evidence that it exited.

The outside never uses a remembered worker PID/PGID for signaling. It signals only its directly owned, unreaped parent Popen. EOF, `ESRCH`, an empty log, a missing child-start file, killing the parent's group, or an alarm deadline passing cannot establish worker termination/reap. A failed wrapper may return an unresolved disposition while a worker's independent deadline is still pending. The full reserved charge remains, and no new attempt or accepted result follows. Unknown cleanup must be retained as unknown by the coordinator.

## Single use, bytes and failure evidence

Any existing contents in the fixed `outside_launch/` directory block reuse. The wrapper creates its immutable O_EXCL `claim.json`, synchronizes its contents and containing directory, and receives the aggregate debit before parent Popen. A failed or partially published claim is never cleared. Even an earlier preflight failure leaves the retained directory/slot as consumed evidence when persistence succeeded.

All normal outputs use the same `AggregateBudget(ROOT)` and its protected path policy. The outside does not add a second budget or bypass the 16 MiB inclusive logical-file-byte ceiling. `finite_preflight(ROOT, sources, stage='outside', budget=budget)` must verify the exact admitted byte schedule before parent creation. The source-only schedule remains distinct from measured completion.

| Protected pathname | Bound |
| --- | ---: |
| `outside_launch/claim.json` | 16 KiB, immutable O_EXCL |
| `outside_launch/events.jsonl` | 16 KiB total append |
| `outside_launch/parent_console.log` | 64 KiB total append |
| `outside_launch/outcome.json` | 16 KiB, one atomic publication; temporary peak charged |
| `outside_launch/failure.slot` | Exactly 16 KiB preallocated before parent launch |

Error strings are limited to 512 characters; the final receipt contains compact scalar resource summaries rather than the full source inventory. The admitted parent outcome read cap is 64 KiB. Source packages, copied sources, inner fixtures, all outside files, unresolved reservations, counters and temporary peaks remain in the same 16 MiB accounting. This is logical file payload, not APFS allocation or directory metadata usage.

If the normal budget/publication path becomes uncertain, the only fallback is an in-place, same-length overwrite of the already admitted `failure.slot`, followed by file and directory fsync. It creates no file, truncates nothing, grows no bytes, refunds no reservation and repairs no counter. It records the first reason plus the publication failure and a conservative charge. Slot failure leaves the outcome unresolved; no successful emergency record is promised. If budget creation or initial slot allocation fails, no parent is launched, and only a bounded live failure output may be available.

## Outside acknowledgment

Success requires all of: matching worker announcements and GO; the parent's actual exit-zero/reap observation for that worker; final successful parent frame and unchanged bound final files; actual outside-owned parent exit zero/reap; fresh aggregate reconciliation including `remaining_protection`; successful outside receipt publication and a final reconciliation/control/deadline check. The immutable inner certificate or outside receipt alone is insufficient.

The outside receipt charges at least the entire 45-second reservation and records the observed interval available before writing it. The bounded live final output reports the later measured interval and `max(45, observed)` charge. An overrun attempts a fixed-slot failure update; the coordinator's enclosing measurement remains necessary for the complete publication/exit tail. A failed receipt, final check, stdout publication or process exit cannot be converted to acceptance merely because a prior successful-looking file survives.

The scope remains one finite engineering assertion batch with no automatic retry and no scientific acceptance. Fresh-byte Journal validation, numerical code and the actual-parent worker ownership contract remain separate, unchanged obligations. All behavior described here is source-derived until a new exact execution admission and retained observations establish otherwise.
