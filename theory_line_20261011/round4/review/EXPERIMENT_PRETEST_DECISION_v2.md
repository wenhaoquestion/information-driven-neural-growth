# Prospective pilot review v2: one interruption-accounting fix remains

**Decision: changes required before training or test clearance.** The revised scientific protocol, analyzer, complete-trial budget bound and completed-stage source lineage pass their scoped reviews. One failure-recovery path still permits discarded computation after abrupt interruption.

Reviewed immutable manifest: `experiment_line_20261011/round4/pretest_snapshot_v2/MANIFEST.json`, SHA-256 `a3b5321084d8ad34e71712439a679358ccb92af8552dab296eab5ee4ad41425c`. All 15 included file hashes were checked.

| Component | SHA-256 |
|---|---|
| Protocol | `c2b4b34ce80652084bbbb84af7a9e6da04a1b661e939638a5f6aa5b4686f3162` |
| Kernel | `221ae546ba0f37c8de8aaf722ddf56479712d348d7cbd4c86f7a7c983969806b` |
| Study | `9b6f5c3d802c6c8b2a3857c92881b449f35c6342f5537204cca157b5d0586c90` |
| Analyzer | `14c58b9f660f59446e82dc4b713ea91e151f2b0a7cd9e8d4be90c301b18f6a05` |

## Resolved items

The shape-derived complete-trial reserve covers the recorded 3102/662/671 fit/gate/dev rows, 36 inputs, six classes, width at most 48, at most five branches and thirteen branch-epoch equivalents per event. It reserves stage and overall budget before work, including selection reservations. This is an analytical upper bound on the declared proxy rather than an empirical runtime extrapolation.

Caught kernel/post-kernel failures retain partial/current/live candidate state, a nonzero recorded work lower bound when work has occurred, and an explicitly unknown residual. Top-level failure records prevent ordinary retries or test access. Existing stage reuse checks original signatures, completed artifact hashes, request cohorts and summed work. Screening releases stale branch references. The ratio-of-means complete-fit cost is now explicit, and the analyzer is included in the signature.

`ANALYSIS_PROTOCOL_REVIEW_v2.md` records the root review of the complete protocol, analyzer, lock and evaluator. Its synthetic-only self-check passed. `EXPERIMENT_CODE_REVIEW_v2.md` records the independent source/guard review. No new-task training or test outcomes were opened by this review.

## Remaining blocker: unresolved affordable reservations after process loss

`execute` persists an affordable `budget_reservations.json` entry before launching a trial (study lines 147–155). If the process terminates without unwinding Python—for example host/process loss—after some trial work but before either success JSON or the exception-handler partial JSON, no `failure_*.json` or `partial_*.json` is guaranteed to exist. `begin` and `reviewed` reject only those failure/partial records. They do not reject the existing affordable reservation whose trial has no terminal receipt. On rerun, `execute` appends another reservation for the same absent stem and starts the trial again; `all_work` cannot include the interrupted effort.

This is an interruption/provenance gap, not a numerical optimizer issue. It can silently repeat unaccounted work and undermine the stated all-in cost cap. The original reservation must remain evidence even if the precise in-flight cost is unrecoverable.

**Required narrow correction:** create or use durable per-trial start intent and refuse new work in every stage, final lock and test evaluation whenever an earlier affordable intent lacks a verified completion or retained failure/partial receipt. The existing affordable reservation can serve as that intent if its ambiguity is handled conservatively; no automatic rerun or invented zero cost. Preserve the reserve and classify the unfinished work as unresolved with an unknown in-flight residual pending an explicit independent recovery decision. A successful completed receipt may resolve only its own matching intent. Do not mark a trial completed before its artifacts and record are durable.

Provide one synthetic residue check: an affordable persisted reservation/start exists with no success, partial or top-level failure record, and attempts to start a trial (including another stage), freeze, and evaluate all stop before numerical work/test decoding. Also retain the current caught-failure and completed-stage checks. Return the amended study/signature and exact evidence hashes for a delta review; the unchanged protocol/analyzer/kernel need not be scientifically redesigned.

This decision preserves the initial review and v2 snapshot. It does not authorize any task substitution, extra arm, margin change or outcome-driven amendment. Once the specific interruption guard is verified, the remaining step is explicit hash-bound clearance of the complete revised signature.
