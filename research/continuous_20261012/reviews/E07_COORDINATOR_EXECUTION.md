# E07 coordinator execution review

**Source/package integrity: PASS. FAKE01 execution: HOLD pending the controls below.** The proposed partial fake integration is worth testing, but the frozen supervisor is not sufficient on its own to establish the promised deadline, cleanup and output limits. This report does not issue admission or authorize execution.

## What was verified

The specified MANIFEST and SOURCE_FREEZE hashes match. All 28 manifest members (373,394 bytes), all 23 referenced source files and sizes, all 17 final-review source/document bindings, seven old TRACE pins and the E06 revision-2 validator binding match. Review → source freeze → manifest → delivery closure chronology is consistent. The package has exactly the manifest members plus MANIFEST.json and DELIVERY_CLOSURE.json.

The closure's three external artifact hashes/sizes also match. Including the closure itself, the package and full status/message artifacts total **442,201 logical bytes across 33 files**, below 64 MiB. No FAKE01 admission or check_runs directory exists at this review.

The ledger reconciles as **120 + 60 + 30 + 70 = 280 / 1,800 helper seconds**. All earlier cumulative-compute keys are unchanged; E06's failed first attempt, 376 overall seconds and 118/120 test charge, and the consumed TRACE01 reservation remain preserved. The actual experiment thread is idle with its E07 turn completed; both named child completions appear in that turn. Its 53 terminal command records are complete, with one retained missing-file inspection failure. Their duration fields are all zero; these are not evidence of zero runtime. The 280 seconds remains a conservative envelope, not an exact OS-time certificate. Source-only records, command forms and absent outputs support the claim of no target/test/model execution; no exhaustive machine-wide negative claim is made.

AUTHORIZATION, CONTROL, protocol and experiment status were read. RESUME05 and active control remain in force, with both global gates not_met. STOP was absent at bounded checkpoints and immediately before publication.

## Blocking controls and explicit preconditions

1. **Outside 120-second observation and one-use claim are missing.** The internal clock starts inside main, after interpreter/module/argument startup. Its elapsed field ends before SUPERVISOR.json writing/fsync and final exit. Coordinator must freeze an independently reviewed observer covering invocation through all final writes, exit and reap, with the cleanup interval included in the 120 seconds. A late tool result or timeout parameter is not continuous observation. The one-use claim must be consumed before invocation, including a preflight failure; JOB.mkdir occurs only after preflight and is insufficient for that purpose.

2. **The stated 10-second cleanup is not enforced on every path.** At supervise_batch.py:63–74, a two-second TERM wait can be followed by an eight-second wait, then another eight-second wait in the broad exception handler: up to **18 seconds**, before other overhead. The last TimeoutExpired is discarded. The code does retain failure and reaped=false, so this does not turn a timeout into a pass; however, it does not preserve a distinct cleanup-timeout diagnostic or meet the advertised inner bound. Require a reviewed absolute cleanup deadline and explicit unresolved outcome, or demonstrate an outer mechanism that enforces that exact inner cleanup obligation. A 120-second overall limit alone does not prove ten-second cleanup.

3. **Outer cleanup must cover the child's separate process group.** supervise_batch.py:54 launches the fixture with start_new_session=True. Killing only the supervisor's group can leave that child alive. The supervisor does not publish child PID/PGID or attest group absence, and wait() establishes only immediate-child reaping. The frozen child graph has no process-spawn calls, but supervisor interruption still needs a race-safe ownership/cleanup mechanism for this separate group. Require actual supervisor exit/reap plus child reap/group absence; unknown closure is failure. Never terminate unrelated processes.

4. **The 32 MiB ceiling is a post-write observation, and the final report is omitted.** The 50 ms census cannot prevent a write burst from crossing the ceiling. The final census precedes SUPERVISOR.json, so its bytes and write/fsync time are absent from the reported peak/elapsed values. Freeze a policy that actually bounds aggregate writes, with a finalization margin or justified static maximum/quota, and perform a no-follow post-exit census including logs, failures, mock records and both reports. Bound and charge outside observer/admission/report files separately. The 8–24 MiB estimate is unmeasured. Storage limits do not imply an RSS bound; this plan specifies no RAM ceiling.

These gaps can be resolved by a reviewed external observer only if it demonstrably covers them. Otherwise the owner must version and refreeze the relevant supervisor/plan changes and obtain renewed review. This audit does not implement either approach.

Additional admission requirements: bind the exact frozen argv, plan, source freeze, review and bundled interpreter; recheck all hashes immediately before the one use; preserve one-thread environment settings; prevent Python startup/path substitution; verify the output root is absent and ancestors are nonsymlink reviewed paths; check live STOP/CONTROL before spawn, throughout supervision and before publication. The supervisor accepts the supplied approved JSON as trusted input—it does not establish who issued it.

On any failure, preserve the root, raw log, timing, cleanup and resource evidence. No automatic retry, output deletion, budget reset or forced success is permitted. Success requires actual exit zero, complete reports, expected outcomes and all owned process closure—not only SUPERVISOR.json's status.

## Fixture scope and target reachability

The positive route is make → parse_journal → check → Bridge.utility. The chosen checkpoint is epoch20 at width12, winning the equal-loss tie over epoch40 at width11. All IDs0–11, including born IDs8–11, enter utility. The shared continuation and all twelve deletion families use absolute epochs120/121. The passed feasibility=False value does not skip any unit.

The miniature growth, deletion, tie, survivor and refusal checks remain hand-authored fragments. They do not execute the complete Bridge.fit grammar, actual candidate/screened decisions, proposal/ranking functions or callbacks. In particular, the d=2 fixture's four-unit physical growth is not a valid actual SVD proposal size under Costs.proposal; it is a transport/state-edit example only.

The JSON companion maps all fourteen fixture outcomes to their static rejection routes. Important precision:

- CE/accuracy contradictions reach raw/scalar metric comparisons; wrong_slice reaches optimizer slice equality. Missing correctness and null checkpoint reach exact-container guards.
- next_id_reset first fails the shared physical-ID state check because surviving ID11 is incompatible with next_id=11. It does not reach the later deletion-specific next_id-preservation guard.
- Interrupted utility is cut at unit3/recovery/epoch120. Removing receipt_sha256 causes the exact intent-key guard to reject before its phase guard or the missing completion-file guard. Quarantine still retains unknown work with a positive reservation. This tests a fabricated incomplete prefix, not an actual process crash.
- The re-sealed orphan is rejected as unused bytes at files.consume; the inventory itself matches. A receipt replaced with {} hits receipt schema validation, not a valid-schema stale-digest comparison. Swapped registry entries reach the sequence/order guard.
- contradict_delta changes the terminal record after bookkeeping was serialized; the full utility path reaches the terminal summary comparison.
- Most durable/fragment negatives catch any Rejected without preserving its text. Only schema negatives and engineering exclusion assert rejection labels. Do not infer an exact dynamic guard solely from the final rejected=true flag.

The schema fixture supplies a valid structural baseline and six targeted mutations. It calls validate_normalized_schema, not complete scientific acceptance. The lifecycle fixture has zero trials and deliberately mock identities/digests. It checks byte consistency and engineering/mock exclusion; it does not test a nonempty trial→Journal relationship, live claim/pipe ownership, historical supervision or certificate acknowledgement. The full normalized_engineering_draft boundary is also not exercised by this batch.

## Independent calls, snapshots and costs

Independent stdlib arithmetic expanded the source formulas without importing or evaluating target code:

| Quantity | Value |
|---|---:|
| Copy8→12 / Copy12→11 | 6,469 / 7,240 |
| Epoch12 / Epoch11 | 17,020 / 15,778 |
| Evaluate12 / Evaluate11 | 2,747 / 2,577 |
| Shared continuation | 42,437 |
| Each deleted-unit family | 43,950 |
| All twelve units' utility | 570,263 |
| Fragment plus utility | 583,972 |

Utility has 2 stream calls + 1 continuation copy + 2 continuation epochs + 1 continuation evaluation + 12×5 unit calls + bookkeeping + terminal = **68 calls**. Including the fragment gives **69 calls**. Writer.call emits one before and one output snapshot per call, hence **138 snapshots for the positive root**.

Those numbers are not aggregate batch counts. Six complete roots plus eight fragment roots generate **422 call records / 844 snapshots** before the intended interruption mutation. Removing the interrupted root's final 44 calls leaves **378 call records**. These are static source counts, not observed output measurements. Independent proxy values do not measure wall time, filesystem work or hardware FLOPs.

## Import and scientific boundaries

FAKE01's reachable imports include NumPy and the fixture, reader, bridge, cost, schema-validator and quarantine modules. It does not import engine, numerics, the synthetic data factory or a real-data loader, and its called source contains no forward/gradient/Adam/SVD fitting path. It uses fake arrays, reductions, physical edits and deterministic permutation; Raw requires NumPy2.3.5.

No target import or test was performed in this audit. No fake pass is claimed. Full Bridge.fit, actual emitter callbacks, nonempty lifecycle integration, numerical operation fidelity and the scientific cohort remain unverified. Both global gates stay not_met. Whole-cohort scaling is assigned to a separate review; this conclusion neither clears that cohort nor changes scientific thresholds.
