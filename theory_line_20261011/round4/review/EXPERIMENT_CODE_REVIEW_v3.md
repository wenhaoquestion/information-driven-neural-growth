# R04 prospective experiment code review, version 3

Decision: **PASS for the requested V3 delta.** The sole remaining V2 blocker, B2-R (affordable durable work intent surviving interruption without a terminal receipt), is closed in the inspected frozen implementation. No regression was found in previously accepted B1 budget reservations, caught-failure B2 retention, or B3 source/cohort validation. This is a scoped code-review decision for the root's combined pretest decision, not an experimental result or a claim of universal crash recovery.

The reviewer checked active `CONTROL.json` and absence of `STOP.json`, read the V2-to-V3 source diff and immutable V3 source/evidence, and independently checked all 16 snapshot manifest entries. No training, diagnostic rerun, test-file read/hash, or held-out array decoding was performed by this review. Existing synthetic audit results are explicitly attributed below.

## Frozen identity

All paths below are relative to the project root. Reviewed code/evidence are the copies under `experiment_line_20261011/round4/pretest_snapshot_v3/files/`, preserving those relative paths.

| Artifact | SHA-256 |
| --- | --- |
| `experiment_line_20261011/round4/pretest_snapshot_v3/MANIFEST.json` | `78e114df381a5fc1961a94b765b5ea7a5073613ccec9e4aeba9f6830a933d355` |
| `experiment_line_20261011/round4/code/study.py` | `f51805a2430be89b4b6af21cb622392af9828e03392f579a8bad141d2cff4a51` |
| `experiment_line_20261011/round4/code/kernel.py` | `221ae546ba0f37c8de8aaf722ddf56479712d348d7cbd4c86f7a7c983969806b` |
| `experiment_line_20261011/round4/PROTOCOL.md` | `c2b4b34ce80652084bbbb84af7a9e6da04a1b661e939638a5f6aa5b4686f3162` |
| `experiment_line_20261011/round4/code/analyze.py` | `14c58b9f660f59446e82dc4b713ea91e151f2b0a7cd9e8d4be90c301b18f6a05` |
| `experiment_line_20261011/round4/review/audit_crash_residue.py` | `42e4ed79b84e3bc6ae50e007c1bffece82565cb05a3d2b4d8be3cbd910b2df91` |
| `experiment_line_20261011/round4/review/crash_residue_audit.json` | `5e37ccb2a1c2bcc2ca419049a0272fa73a9c86b3ec6eb175352cb80413bb57a8` |
| `experiment_line_20261011/round4/review/audit_guards_synthetic_v3.py` | `8739729433922457f2a5fb2007405335ea342f20ed8a63a23168cb0934c390d2` |
| `experiment_line_20261011/round4/review/synthetic_guard_audit_v3.json` | `9a632fbc791c16b53e835ad92a5b821ddde3a507aa8ed685fc8c41e87f6973f0` |
| Prior `theory_line_20261011/round4/review/EXPERIMENT_CODE_REVIEW_v2.md` | `40df7464e11adfd71735fb5e547fd8ca3dcb9df696adbdd95583c1fd7411e683` |

Only `study.py` changed among the six implementation source files between V2 and V3. Kernel, protocol, analyzer, split, and existing learner/ranking sources retain their reviewed identities.

## B2-R resolution from production code

1. **Global reconciliation precedes further work and unlocking.** `study.py:47–69` scans every stage's affordable trial and selector intents. Missing receipts, retained partial JSON, and root failure JSON fail closed. `reviewed()` calls this first at lines 71–77; `begin()` reaches it at line 124, and freeze/evaluate do so at lines 278 and 287, before test decoding at line 293. The additional check at line 181 guards every new trial even after stage entry. Thus a bare affordable intent left by abrupt termination blocks both same-stage retry and unrelated-stage progress. It is neither omitted as zero work nor silently replaced.

2. **A receipt resolves its matching intent only.** Lines 55–61 require matching stem, request and seed, verify saved model and checkpoint NPZ byte hashes, and require `0 < segment_work <= reserved_upper_work`. Malformed/missing fields also fail closed. Lines 65–69 require the selector's own completion receipt, exact reserved selection charge, and all listed completion artifact hashes. Completed-stage signature/cohort checks remain in `validate_stage()` at lines 199–210 and its callers. No automatic recovery authorizes spending on top of unknown interrupted work; review/reconciliation is still required.

3. **The durable ordering supports this check.** `write()` at lines 24–32 serializes to a same-directory temporary file, flushes and fsyncs it, atomically replaces the destination, then fsyncs the directory. The trial's model and checkpoint archives are both fsynced at lines 146–147 before the terminal JSON is written at line 152. An interruption before the receipt therefore leaves a blocking intent; after a complete valid receipt, the persisted work becomes auditable. Partial archives are also synced before their JSON at lines 159–162. Failures during this sequence preserve a blocking condition rather than permit an unrecorded retry.

4. **A current operation does not deadlock itself.** `execute()` reconciles prior work before appending/writing its current affordable intent at lines 181–188. It then executes the already-reserved trial without recursively invoking the reconciliation guard. Selector entry likewise precedes its reservation; its internal completed-stage reads use `validate_stage()` rather than `reviewed()`. The next operation requires the terminal receipt. This preserves normal serial execution while blocking unfinished work.

## Evidence and regression check

The actual `audit_crash_residue.py` harness was read, not only its result summary. The 29 recorded checks cover same/other stage entry and execute, freeze, evaluate, the pre-new-trial guard after a synthetic bypass of `begin()`, valid receipt acceptance, failure to resolve another intent, mismatched identifiers/hashes/work, missing fields, malformed JSON, orphan partials, selector residues, valid selector completion, incorrect selection charges, modified selection artifacts, and observed file-fsync → replace → directory-fsync ordering. The frozen receipt reports **29 checks passed, zero model calls, and zero data-decode calls**. It uses production `require_resolved_work()` and production entry points for rejection checks. This is synthetic residual-state testing with real filesystem writes; it does not claim to inject an actual operating-system crash or power loss.

The V3 regression harness and receipt retain checks for stage/total preflight rejection before kernel work, caught branch failures with retained nonzero work and optimizer states, post-kernel serialization failure retention, completed-stage source/hash/cohort rejection, selection preflight, and failure rejection before freeze/evaluation. The receipt reports ten generated-data gradient calls already performed by that audit and a retained failed-work lower bound of 2,267,491; this reviewer did not repeat them. Its replacement of `reviewed()` by a no-op in selected synthetic fixtures is declared and was inspected. The separate residue harness exercises the unmodified global guard, so these synthetic substitutions do not supply the sole evidence for B2-R.

V3 does not change the previously inspected budget-bound formula, request ordering, model kernel, learning schedules, candidate eligibility, checkpoint restore, or tuning/selection definitions. Budget reservation still precedes trial launch; the new guard does not spend the reservation or exclude actual terminal work from `all_work()`. Existing source and cohort validation remains intact. No additional blocker arose within the requested delta scope.

This acceptance concerns the frozen serial workflow and its declared operation-count accounting. Unknown interrupted work remains unknown and blocks continuation; the change does not reconstruct it, prove arbitrary concurrent-run safety, or establish hardware-level durability beyond the stated filesystem operations. Final experiment clearance remains the root/coordinator's combined hash-bound decision.
