# R04-E04-THEORY-FINAL-01 — final frozen baseline review

**FIX FIRST before clearance for a complete synthetic pilot.** Two source-level failure-semantic defects remain in the final E04 journal. The successful typed-state representation, fresh-entry/conditional-tail integrity design and numerical cost-call map otherwise receive conditional source acceptance. This review authorizes no execution or resource increase. The root resource reviewer separately owns leases, cumulative budgets and IO receipts.

## Exact binding and method

The immutable E04 manifest is `231cd5b45deacd89d4638d28817a5dc566dd2a9106c282c869598731d4b4bd36`; CLOSURE.json is `e89a381f3d24b77162e6946f79010aef4911cb37ab941dab39c0e4d763027da9`. The accepted E03 theory review manifest is `88fb879ce6d0a82165ec8b0e1ab17ba9ba348ba2f29ece2a31a4abd442f0f9a9`. E04's manifest contains3,392 members/8,369,979 bound bytes as owner metadata; this review does not claim independent payload-wide rehashing.

| Source | Final SHA256 |
|---|---|
| durability.py | c6f20c7e5bdc585378db82f17b2f182ed319b0851c6a348073ab3e302273b03a |
| object_pool.py | adb670b88cd7d3fc3b1fe29256717d919a492518ad570b157f8175d88a4fe297 |
| engine.py | 9e512a805309a398e3a3e712c3cdc34c597747b85a12370954e7b367b703ae57 |
| costs.py | 9d9937ad65040445759157437625d884444642223420253ca3df269ecae342b3 |
| numerics.py | 1842400e32cb01fd341d08b8682bd57125fb148bd34c6df101b672f032c12512 |
| tests/test_journal_v2.py | 37b09a17299b0451549028b492eb3e9fa42617b486a9c9e98988fc66b9edaa96 |
| tests/test_object_pool.py | 3f459d54680c5b17ce4d493fa3bbc4d1b5d3f0f8d630b8aba42f404cb3c48b7c |

Root verified52 selected source/report/receipt text members and two supplementary historical prose members, the supplied engine/durability diffs against accepted E03, and13 final runtime/test Python hashes against the last attempt admission. No archive, object pack, model array, raw data or prediction payload was opened. No inspected module, test, old scalar checker, numerical kernel or training process was run. Independent pool/journal reviews used serialized text reads; the numerical reviewer reasoned from the exact supplied delta. All analysis processes were serialized. SOURCE_METADATA_AUDIT.json records the reproducible source/AST/metadata checks.

## Required fixes

### E04-TF-01 — failed stage admission keeps same-instance continuation privilege

**Blocker.** durability.py714 assigns `_live_stage`;715 then invokes exit validation. If a supported STOP arrives after the intent write and before that validation, begin_stage raises while retaining live ownership. Fitter.run invokes begin_stage at engine.py303–305 outside its try at306, so its failure wrapper is not reached. Once that fixture STOP is retired, `_validate_stages` accepts the still-open stage for the same instance because its ownership tuple matches. The same instance can admit further stage calls, although a restarted instance correctly blocks.

This is a source-derived path, not an executed reproduction. It requires no numerical work, disk failure, hostile mutation of journal artifacts or failed secondary dump. It contradicts the failed/incomplete-stage no-continuation rule.

**Smallest correction:** revoke newly granted live-stage ownership on every unsuccessful begin_stage exit after admission. Preserve the open intent. A separately authorized bounded regression should inject this STOP timing, retire only the synthetic fixture STOP, and establish that same-instance guard/admission and restart all reject that root. Do not resume or modify an old failed fixture.

### E04-TF-02 — a late publication error can leave apparently successful durable records

**Blocker for the stated failure contract.** In call, closed intent is published at944 via `_atomic`: replacement373 precedes directory synchronization/close379. A later exception enters the failure handler. If emergency preservation fails before creating a marker—for example at the supported `failure_before_marker` hook830—the handler suppresses it. Disk can contain the exact four success files and a closed intent, with no unresolved witness. There is no failed-instance latch. Guard/load/restart can validate the records and later admit another name despite the earlier CallFailed. The stage-close path740–753 has the same ambiguity after closed-intent publication.

The primary late exception can be synchronization/close failure or STOP during the final validation after publication. This is a manually traced counterexample, not a claim that all filesystem failures are covered or that saved successful results are corrupt. Numerical work might already be complete; the defect is treating an operation that returned an error as safely reusable without distinguishing ambiguous publication. The existing secondary-dump tests fail while the intent is still open, and stage publication hooks stop before closure, so their passes do not exclude this path.

**Required E05 evidence:** define and enforce an explicit commit/ambiguous-publication policy. A same-instance failed latch helps but alone cannot block restart. Any durable operation witness or external reconciliation dependency must be specified and source-bound; do not assume a new failure marker can always be written after an IO error. If the proposed design recognizes an already committed outcome, that recognition must be explicit reconciliation under the agreed contract, not silent continued admission. Add bounded call/stage regressions for post-replacement error plus pre-marker preservation failure, covering same-instance admission, load and restart. A change to the failure contract needs coordinator adjudication; it is not automatically accepted here.

These findings concern failure paths within the present review's whole-journal scope. Similar publication/ownership patterns exist in the earlier design; the E03 frozen affected-delta review is preserved and does not become a proof of those broader paths. No prior empirical data or receipt is relabeled by these findings.

## What conditionally passes

The pool freshly reads FORMAT, all admissions and all retained object bytes at each strict entry, hashes each unique typed object, checks every logical reference, and rejects unknown/open/orphan/dangling state. Dtype, shape, byte length and C-order raw bytes enter object identity. Each decoded logical occurrence receives a detached array. Generic dictionary traversal retains the entire supplied state, including p/m/v/age arrays, IDs, birth data and scalar step/next_id; it does not reconstruct optimizer state from parameters alone. Strides/aliases are deliberately not preserved. Python nonfinite scalar category tags are not a NaN-payload guarantee.

The Journal's exclusive lock spans public operations and releases operation-local size maps, pool views and references. Entry validation is full; successful exit checks fresh new tails and affected records while reusing only the same-entry immutable prefix. This requires no callback or external writer to modify journal artifacts during that lock. Cooperative flock is not hostile-writer protection. Fresh size scans are logical-file-length accounting and are never substitutes for hashes. Explicit load is guarded and detached; restart has no live-stage privilege. Failure objects, registry mismatches, unknown bytes and unresolved open stages normally remain global blockers, subject to the two exceptions above.

The pool fsyncs open admission, object bytes and close admission before returning references. A secondary os.close error in object_pool.py460 can mask an earlier write/fsync error and skip its accounting callback. This is a concrete **nonblocking diagnostic weakness**: encoding still fails, its view is invalidated, reservations remain conservative and bytes are retained. Primary/secondary error provenance and low-level write/fsync/close injection deserve targeted hardening; admission-hook tests do not establish every syscall failure case.

Costs, numerics and synthetic fixture code are byte-identical to E03. Engine changes exactly add two source bindings, change the task label and remove one redundant epoch guard. Root found unchanged29 numerical and31 cost call-expression occurrences. Candidate/screened branch preparation has no numerical kernel or model-array mutation before its first journaled decision; ordinary training evaluates its journaled stream first. Full tails, common checks, selection, complete-state return and all-unit diagnostics remain unchanged. Storage hashing, serialization and detachment consume hardware work outside the scientific numerical proxy. This is no hardware FLOP/runtime theorem, complete-program proof or new cost theorem.

## Existing evidence and remaining execution

The final attempt `attempt_1791880376017530000` has50 functional passes:21 journal,18 pool,8 resource and3 source-boundary tests. The suite result is51 tests with one error and success=false because the aggregate trace test did not finish. Five of six traces completed. The128-call all-new trace retained38 closed calls and an open stage; no completed timing or newest-memory dump is inferred. No full three-arm fitting/all-unit pipeline passed.

All13 Python runtime/test files match the final admission and frozen manifest. PEER_E03_REVIEW_INTAKE.md and RESOURCE_BOUNDS.md were subsequently updated with provenance/results qualifications; their exact historical bytes and diffs are retained in evidence/final_attempt_prose/. The matching-source claim therefore applies to executable files, not every prose file. RESULTS/CLOSURE truthfully report a partial result; their pause requirements are historical SLEEP01 metadata, superseded operationally by separately retained RESUME01 authority, not rewritten.

Same-worker SIGTERM validates a handler-driven in-call preservation case; it does not prove hard-kill or universal crash safety. Full scientific cohort completeness remains an engine/caller obligation, not Journal.complete's supplied-name subset. The remaining all-new trace, E05 repair regressions, complete synthetic pilot and practical IO feasibility require separately admitted execution. This review does not grant any of them, certify budgets/quotas, or repeat the resource reviewer's audit.

The stable deliverable is this baseline review plus FINDINGS_v1.json, INTERFACE_v1.json and MANIFEST_v1.json. The smallest next action is one disjoint, explicitly frozen E05 failure-boundary repair with the two targeted regressions; a peer may request one scoped delta review afterward. There is no waiting cycle or automatic replay. Research and full-formal gates remain **not_met**.
