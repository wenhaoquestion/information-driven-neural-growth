# Finite outer attempt protocol, R1

Status: source-only implementation candidate under the adopted `policy/HB10_E05_OUTCOME_POLICY_v1_EN.md`. No imports of the target modules, tests, child workers, arrays or learner operations have been executed for this revision. Syntax inspection is not behavioral validation. A new source freeze, independent review and explicit fault-first execution admission are required. Earlier E03/E04 runs do not validate R1.

This protocol implements the policy's one-use outer ownership boundary. It does not promise that every exception can leave a durable failure marker on a failing filesystem. Scientific acceptance remains unavailable: the source-bound scientific evidence validator fails closed pending a reviewed complete cohort plan and resource certificate. The engineering validator can certify only the exact planned assertions and detached, complete engineering fixture roots.

## Public interface and identities

`Supervisor.reserve(root, spec, budget, check=None, fault_hook=None)` consumes an irreversible attempt ID under the shared aggregate root, then commits the attempt claim. The root must be new. `spawn(command, env=None)` is one-use and must match the frozen exact command. It durably writes a start claim before creating an inherited pipe and an owned `Popen` child (`stdout=PIPE`, `stderr=STDOUT`, `start_new_session=True`). `.process` exposes that exact object for the runner's termination/reap duty after a start-path exception. Any failed start permanently prevents the same supervisor from certifying.

The spec binds `attempt_id`, `mode`, `sources`, `config`, `plan_path`/`plan_sha256`, `source_freeze_path`/`source_freeze_sha256`, `resource_limits` (seconds, aggregate bytes and one thread), `resource_receipt_path`, `output_root`, `aggregate_root`, exact `command`, and `validator` (path, file hash, qualified entrypoint). The immutable aggregate record `outer_attempt_ids/<sha256(attempt_id)>.json` binds ID, root and spec hash. Relocating a reused ID cannot obtain another reservation. A failed reservation may retain a consumed ID without a complete root; it is not repaired or reused.

`WorkerSession.from_handoff(budget=..., check=...)` consumes the inherited FIFO capability and an O_EXCL `child_started.json` marker. It verifies the actual parent PID, nonce digest, root, claim, start and spec bindings. An environment variable or PID alone grants nothing. Only this live child can use `WorkerSession.current()`. Live checks reject changed PID/parent, finished/poisoned scientific sessions, changed durable identity and the runner's STOP/deadline/control rejection.

`session.trial(name, fixture=False)` creates a unique logical trial and returns its `TrialCapability`. `.root` is the fixture directory; the intended Journal path is `.root / 'cohort'`. `cap.claim_journal(journal, root, sources, config, limits_identity)` consumes its one Journal binding before fallible creation. The root must be new and inside the trial directory. `cap.check_access(journal, mutating=False)` requires the same live object and exact durable source/config/limit identity; a new object cannot reopen execution. `cap.poison(exc)` immediately latches memory poison, preserves the first failure, revokes live-stage privilege, and attempts a failure record without replacing the primary exception. Failure of that record does not restore authority.

Expected failure fixtures require `fixture=True` and engineering mode. Their poison remains local to the fixture, appears in the truthful worker inventory, and forbids its result release. A poisoned scientific trial poisons the session, so `session.finish(report)` cannot claim success. Finish requires `report['success'] is True`, closes the live session before publication, and writes its own trial inventory plus the report. Duplicate fixture names do not poison unrelated engineering assertions.

## Enforced transitions

| State | Permitted next action | Enforcement / rejected transition |
| --- | --- | --- |
| Reserved, unstarted | One exact supervised start | Irreversible ID claim and one-use `spawn`; preparation failure never starts a child |
| Executing | Guarded calls and necessary internal reads in one live Journal per trial | Consumed pipe/start marker, actual owner checks, object-bound capability; no constructor restart |
| Failed or unknown child | Retained evidence audit | Memory poison and truthful finish inventory; no successful scientific finish or result grant |
| Reaped exit zero, uncertified | Independent complete evidence validation | `observe_exit()` records the owned Popen result; zero exit alone grants nothing |
| Certified and acknowledged | Detached read-only results from listed complete roots | Live process-local `CertifiedGrant`; fresh certificate and evidence hashes on access |
| Publication/acknowledgment unknown | Quarantine, or one explicitly authorized fresh reconciliation | No grant from certificate existence; no learner rerun or automatic retry |

No started state returns to executable. `observe_exit()` deliberately permits durable recording after a STOP or source change, while certification still rejects failed control/source/resource validation. It requires a completed owned Popen, records `reaped=True` and `unresolved_process=False`, and preserves the result for independent checking. The runner remains responsible for bounded termination and reap if normal execution fails.

## Audit and acceptance boundary

`supervisor.audit()` returns a process-local `AuditGrant`. It binds the attempt and exact claimed Journal identities. The Journal integration permits only `open_audit`, `audit_status`, `audit_snapshot` and `audit_load`; audit reads never authorize normal results, continuation or metrics. Corrupt/incomplete evidence may be inspected through status without fixing it. Read-only opening must not create locks or directories.

`supervisor.certify(validator)` is one-use. The callable's source path/hash/qualified entrypoint must equal the spec; a constant success callback is not an admissible substitute. The callback receives `attempt_root`, detached supervisor context and an audit grant. Context contains `claim`, `spec`, `claim_sha256`, `process_receipt`/hash and `child_report`/hash. The callback returns `R04-E05-R1-evidence-v1`, exact kind/claim/plan bindings, a resource summary, fresh evidence-file hashes and complete `validated_trial_roots`. Required evidence includes outer claim/start/child-start/report/exit, global ID claim, plan, source freeze, resource receipt and every bound source. Failed, unknown and mock roots cannot be released.

Certificate publication reserves its full temporary payload, writes and fsyncs it, replaces the final pathname, and fsyncs required directory ancestry. The live path then rechecks evidence and the environment before returning a `CertifiedGrant`. A write, replace, directory-sync, later validation or acknowledgment-window exception returns no grant even when a complete certificate remains on disk. This is an unresolved acknowledgment, not proof that the original commit failed or succeeded. Cleanup/close errors preserve an already-active primary exception.

The grant authorizes only read-only listed roots in its own process. Each access freshly checks current certificate and bound evidence bytes. Mere certificate presence, copied fields or a restarted process cannot construct it. A different process requires a fresh authorized certification boundary.

`Supervisor.reconcile(root, budget=..., validator=..., approval_path=..., check=..., fault_hook=...)` accepts an explicit coordinator admission under `research/continuous_20261012/admissions`. It must name the exact claim, `decision='fresh_recertification'`, and `max_reconciliations=1`. An immutable reconciliation claim consumes this one opportunity before validation/publication. It never starts a child or changes cohort scientific state; successful fresh validation commits a distinct reconciliation certificate. Missing exit/reap or incomplete evidence remains unresolved. **Delayed real recertification is not promised by this revision:** the engineering validator checks the original resource deadline, so a later attempt can fail closed even with approval. A separately reviewed fresh resource proof/validator would be needed to support that case; no silent deadline extension or retry is implemented.

Engineering-only `Supervisor.fixture(owner, root, spec, budget, process_factory=..., ...)` and `reconcile_fixture(owner, root, budget=..., validator=..., ...)` require the actual current engineering worker and permanently mark mock process provenance. Their certificates must list zero released roots. They test publication semantics, never actual exit/reap or scientific success. Real parent certification may release complete engineering fixture roots, still explicitly as engineering evidence.

## Fault matrix and resource scope

All outcomes below are source-derived obligations for the frozen tests, not executed passes.

| Fault | Required observation |
| --- | --- |
| Failed begin-stage entry/exit, including STOP | Poison existing Journal, revoke stage privilege, preserve primary cause |
| Call/stage close publication then sync/exit failure; emergency save also fails | No further live execution or external results; retained inner bytes may look committed |
| Completion publication failure | Trial quarantine regardless of inner completion bytes |
| Parent claim/start failure or post-Popen start error | No second start; owned child still terminated/reaped if created; same-object certification denied |
| Missing/nonzero/unresolved reap | No acceptance certificate or result grant |
| Certificate temporary write/replace/directory sync failure | No live grant; retain partial/visible evidence and conservative charges |
| Post-replace/post-sync/pre-ack fault | Unknown acknowledgment; one explicit fresh reconciliation only |
| Direct worker, copied handoff, duplicate trial/Journal, restart or normal pre-cert load | Rejected without acquiring execution/result authority |

Administrative writes, fresh source/evidence hashes, certificate work and failure retention consume the shared aggregate and wall-time reservation; they are not numerical proxy operations. File publication uses admitted temporary peak bytes and required directory fsyncs. Failed allocations/reservations are retained conservatively. The runner's final certification headroom must include validation, publication and final resource checks, with no unproven timing allowance. Source-only preparation grants no runtime entitlement.

The cooperative owner/lock and filesystem model is retained. No arbitrary-writer security, filesystem availability, exactly-once response, automatic rollback/repair, distributed transaction or resumed-training guarantee is claimed. Fresh historical byte checks, detached arrays and the numerical algorithm remain the Journal/pool contract. Full-cohort scientific acceptance and successful delayed external recertification remain explicit obligations beyond this bounded source candidate.
