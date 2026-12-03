# Independent E04 journal integration review before tests

Status: no remaining identified blocker in the bound source snapshot; execution evidence is pending. This is a source review, not a passing test receipt, complete-pipeline result, real-data clearance, or formal proof. Exact source hashes and the measured final read/hash interval are recorded in `SOURCE_REVIEW_PRETEST.json`. Earlier source inspection and reasoning time was not timed and is not reported as zero.

The reviewer owns the independent journal test source and this review, not the runtime Journal, pool, resource manager, or launcher. No tests, learner, optimizer, real arrays, prior model/data/test artifacts, or old `check_runs` were executed or read for this review. Existing frozen work remains unchanged.

## Findings and resolutions

- **Failure preservation under STOP/deadline:** the initial pool environment callback prevented partial-state encoding after STOP or expiry, despite permitting an emergency failure marker. The current Journal uses a preservation-only `_pool_emergency` context, catches only `Stop` for that context, resets it in `finally`, and applies it to both call and stage failure snapshots. Independent test source now checks STOP and controlled persisted-deadline expiry with exact changed partial array values; it has not run.
- **Normal versus fault-injected append count:** passing a bound fault callback unconditionally enabled the pool's split-blob fault path on ordinary calls. The Journal now passes `None` when there is no configured fault hook. A targeted test source expects exactly three pool fsyncs for one new object and none for a later reused object; it has not run.
- **Configured snapshot quotas:** reference extraction originally used the helper's default limits independently of configured pool limits. Both bundle verification and pre-receipt new-reference extraction now pass the bound pool limits, preserving a single quota interpretation.
- **IO count scope:** CONTROL reads now use the instrumented reader, and the size traversal counts each explicit `os.scandir`. Resource documentation distinguishes named Python API instrumentation, Journal/pool counter subtotals, retained-byte accounting, and OS syscall totals. These categories must remain separate in the eventual measured report.

## Reviewed boundaries

Every permitted public operation enters the cooperative lock and runs a fresh full entry validation. Source bytes are read and hashed, cohort/config identity is checked, the pool obtains a fresh generation, every unique admitted object is freshly verified, and every logical typed reference is checked. Explicit load decodes detached logical arrays. Same-length, restored-mtime corruption cannot obtain a cross-entry hash-cache exemption.

Exit validation skips only this operation's entry-validated call prefix. It rereads the new call records and pool tail, checks logical references and registry continuity, and validates stage records and completion bindings. The pool's original entry watermarks do not advance during a pre-receipt tail check, so the final tail check still covers all objects admitted during that operation. This depends on the stated exclusive cooperating-writer assumption; an ordinary callback must not mutate enrolled artifacts.

Snapshot planning checks the full envelope, member/header limits and planned pool records before the first append. A later failure while initially saving the before-state can precede the Journal call intent, but a written open/torn/closed-unreferenced pool admission remains an independent cohort blocker. Four explicit initial-publication fault cases are present in the test source. Pure quota refusal before any pool mutation or numerical admission is distinguished from such retained work.

The final source also tracks the strict-entry logical reference count plus pending snapshots. It passes the remaining whole-cohort reference budget to pool encoding, which rejects excess references before any object append; pending counts reset when the exclusive operation exits. The configured limits are used for both reference extraction sites. The corresponding independent pool-owner fixture remains unexecuted at this review.

Successful call publication follows durable before-state and intent, numerical callback/progress, durable output, fresh new-pool-tail checks, receipt, closed intent, and final validation. Known call/stage failures retain their original intent and attempt failure/partial dumps. Dumps remain best effort under serialization, disk or secondary IO failure; the report must not imply every full partial snapshot is guaranteed at a full ceiling. Stages also provide a durable boundary for between-call engine errors.

Cohort writes reserve the complete atomic temporary or append before mutation. Aggregate failures may retain conservative reservations; they are not silently refunded or labeled exact paid work. The Journal invalidates its cached size map after snapshot/write exceptions before emergency IO. Pool append callbacks settle observed actual deltas where possible. The aggregate manager is cooperating-writer instrumentation, not an adversarial filesystem security boundary.

## Pending evidence

The root alone owns the serialized bounded test lease. The independent journal suite includes exact values and logical alias isolation; fresh corruption at each public entry; typed/dangling/orphan/open admissions; prefix/tail publication faults; stage and secondary failure paths; metadata/member/array/depth/object quotas; complete atomic peak; source/config/resource binding; STOP/deadline preservation; and actual same-worker SIGTERM. Its signal test does not claim child exit or hard-kill behavior. The normal-path fsync assertion and atomic peak observer are scoped to pool operations and the intended target, respectively, excluding aggregate-counter replacements from that single-target assertion.

Passing these small diagnostics would not establish the future twelve-fit/eight-model pipeline, a runtime or storage guarantee for it, quality, selected-width efficiency, Lean coverage, or permission to train on real data.
