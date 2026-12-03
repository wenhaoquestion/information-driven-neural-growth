# Continuous research collaboration

## Purpose and current evidence

Investigate trainable neural networks that start small and grow/delete units during training, seeking defensible improvements in predictive quality, final size, total training/search cost, and measurable unit usefulness. Continue substantive work while authorized. Do not equate unlimited iteration with inevitable success.

As independently audited on 2026-10-12:
- Round 3 experiment metrics were reconstructed from saved weights. Screened dynamic CE .204825 vs same-width scratch .211957; scratch uses 31.89% less fitting work. Paired CE difference interval [-.028352,.042616]. Dynamic used additional structure samples and a different schedule, so no clean causal growth-path conclusion exists.
- Round 3 valid finite-step screening bounds complete all 460 candidates. Prefix curvature is not a valid future bound; point extrapolation misses 8/96 local Pendigits winners. Close those attempted bounds unless a materially different premise/evidence justifies reopening.
- Formal registry: 179 records, four completely proved source claims and one checked refutation, 174 unresolved; 134 declarations are components, not 134 closed source theorems. Semantic inventory incomplete.
- One 151-page unified paper exists, with about 15 pages of main text. It is a research synthesis, not evidence of complete formal coverage.

## Participants and ownership

All host IDs are local.
- Coordinator: 01a129e0-ff65-7e50-924b-63068faa9657. Owns CONTROL.json, dispatch log, acceptance decisions, coordinator reports and automation.
- Theory: 01a129f7-b695-7d53-ac6f-f04b07a835f9. Owns theory_line_20261011/round4/ and subsequent assigned theory directories.
- Experiments: 01a129f7-c283-7890-ad26-364623d728f1. Owns experiment_line_20261011/round4/ and subsequent assigned experiment directories.
- Formalization/paper: 01a1343d-d22e-7ac1-82ff-2bb0b2f3f809. Sole writer of formal_verification_20261011/, the canonical manuscript, compiled paper and formal registry.

Each worker exclusively owns research/continuous_20261012/status/<role>.json and its messages/<role>/ directory, using roles theory, experiments, formal. Other directories are read-only unless the coordinator explicitly assigns a file. Preserve previous rounds, frozen protocols, raw outputs and errata. This project is not Git; maintain hashes and dated immutable evidence snapshots. Do not edit a peer's working file.

## Work and communication loop

Read AUTHORIZATION.md, CONTROL.json, this protocol, your own role prompt and recent peer interfaces before substantive work. Check CONTROL.json and the STOP.json override before every new compute batch or outgoing message and at bounded checkpoints during long work. A STOP.json created in response to a direct human stop overrides active control. Only a later human resume permits the coordinator to retire that stop record.

Workers implement, prove, test and analyze, then publish a stable interface and actionable handoff. Do not end a research mandate just because a turn or one milestone is done. Complete concrete checkpoint work, record the exact next independent task, and continue when feasible. The coordinator heartbeat resumes idle threads, so no self-messaging loop is needed.

Use direct thread messages for a new concrete question, a stable result needed by a peer, a correction, or a review decision. Authorization is in the originating human message above. Each message has a unique message_id, artifact path/hash, one clear requested action, and a reply expectation. Save its content and delivery receipt in your own messages directory. A send with uncertain outcome must be reconciled against the destination before retrying. No acknowledgement-only replies, repeated status pings, broadcasting every update, or automatic reciprocal continuation messages. At most one outstanding request per peer per scientific question; do independent work while waiting. Read shared results without messaging when no action is needed. Only coordinator assigns a new overall round; a peer may ask for a scoped review within current roles.

The coordinator checks roughly every 30 minutes, reads actual state and recent artifacts, and dispatches at most one next task per idle worker with no unresolved delivery. Idle is not itself a reason to dispatch: require a specific unmet milestone with a feasible next step, new evidence, or a materially new hypothesis. Record dispatch intent, unique task_id, sent receipt and observed turn_id. Reconcile existing work before retrying after interruption. Do not interrupt an active worker or assign the same deliverable twice. An active flag alone is not proof of progress; inspect checkpoints and investigate genuine stalls without spawning duplicates. Do not let workers wait cyclically for one another: do available proofs, development diagnostics, literature checks or independent reviews. After two substantive exchanges on an unresolved disagreement, send the evidence to the coordinator for adjudication rather than extending a message loop.

## Scientific controls

Separate exploratory development, frozen prospective evaluation and independent replication. Record all tried hypotheses, failed runs, costs and test exposures. New seeds or splits of an already exposed dataset do not make it pristine.

Before a new confirmatory test: freeze the question, selected algorithm/configurations, dataset-selection rationale, splits, sample/seed plan, primary endpoint, practical margins, cost accounting, stopping rule and multiplicity plan; hash the protocol and implementation. Obtain an actual independent review (theory or coordinator) before opening held-out outcomes. Non-test work proceeds while awaiting review. The first unseen task is a bounded pilot unless its design genuinely supports confirmation. Do not replenish held-out tests until a favorable result appears. A changed hypothesis starts a new disclosed experiment with its accumulated development history preserved.

Give fixed and dynamic methods comparable information access, tuning/stopping opportunities and charged compute. Separate architecture discovery from training a supplied architecture, and keep one-off vs amortized cost distinct. Report CE, accuracy, size, training/search/inference costs and uncertainty. Make neuron ablation/utility metrics operational; distinguish instantaneous ablation, recovery after refitting, survival, and causal contribution. Do not claim every neuron matters from small width alone.

Use precise mathematical assumptions and model-to-code interfaces. A statement assuming the desired conclusion is not a proof. A conditional theorem is not a verified empirical premise. Original false claims need explicit dispositions/counterexamples, not silent weakening. Novelty/related-work claims require current primary-source checks. Agent consensus is not independent evidence; reviewers must inspect artifacts or recompute/check claims.

## Resources and checkpoints

Use existing local tooling and public research data. Keep model settings inherited. No paid cloud training or new external paid services are implied by this request. On the shared 8-core/16-GB machine, default to at most two compute threads per heavy worker, one experiment training batch at a time, and at most two Lean build workers. Avoid redundant full dependency rebuilds.

Default each newly authorized experiment batch to at most 30 minutes measured local training/analysis runtime and 1 GiB of new artifacts; smaller pilots first. Estimate and record storage needs before large output generation, preserving raw evidence. Save checkpoints and cost usage before starting the next batch. This is a checkpoint/cost-control policy, not a scientific optional-stopping rule and not the end of the mandate. The coordinator can adapt future local batch sizes based on actual cost and information value. Preserve reproducible checkpoints and respond to a human stop at safe boundaries. Do not manipulate app usage limits or system sleep settings.

Each worker's status JSON contains role, task_id, state (working/ready_for_review/waiting_for_dependency/blocked/stopped), updated_at_utc, current_question, artifacts with hashes, completed_claims_or_experiments, remaining, next_action, dependencies, message_ids and cumulative_compute. Unknown is not zero. Update on substantive milestones, before long compute and before ending a turn. Status alone cannot establish completion.

## Review and acceptance

Keep two separate gates:
1. Research result gate: a clear scoped contribution, faithful theory-to-experiment link, competent/fair controls, a prospectively evaluated useful quality-size-total-cost result with independent replication when a general empirical advantage is claimed, and meaningful unit-utility evidence. Fix numeric success margins before outcomes. A rigorous negative result may close a branch and redirect work; it cannot be relabeled as success of autonomous growth.
2. Requested assurance gate: complete semantic inventory of the agreed project corpus at a recorded cutoff, faithful full proofs or explicit corrected/refuted dispositions for all in-scope derivations, complete dependencies and source mappings, successful strict build/axiom checks, and independent fidelity review. Newly stable results enter a versioned delta. Auxiliary declaration counts and selected lemmas cannot satisfy this gate.

These two acceptance gates are fixed for this research mandate. Any proposed change must be explicit in the coordinator decision record, with its rationale and timing relative to observed outcomes; never relax a failed criterion after seeing its result. Coordinator must write an acceptance review citing concrete artifacts and unresolved limits before saying 'sufficiently good' or completing the mandate. Do not silently narrow the human's all-mathematics request. If a source claim is false, resolving it means a documented correction/refutation and consequences, not pretending it was true. Avoid expanding scope with unrelated mathematics. If two consecutive completed batches on a branch add no relevant information, review/pivot that branch rather than re-run it; other useful work continues.

The sole paper owner integrates stable reviewed results into the conventional LaTeX/PDF. Proof-assistant details and coverage remain outside the manuscript. A manuscript compile is not a proof audit.

## Stop, interruption and recovery

A direct human request to stop/pause has priority. The receiving agent records STOP.json (reason, originating user turn, timestamp), notifies coordinator/peers once, stops launching tasks and checkpoints/terminates only its own research processes safely. Stop propagation messages remain permitted after STOP.json is present; new scientific work messages do not. Coordinator sets CONTROL mode stopped, pauses its heartbeat with the app tool, reconciles all worker acknowledgements/processes and reports what stopped. If an immediate interrupt API is unavailable, say so; do not claim instantaneous cancellation. Historical evidence is preserved. Never kill unrelated machine processes.

Permission, quota, unavailable app or unavailable data blocks must be reported honestly with checkpoints. Continue unaffected research if possible; do not claim a background loop can run while the local host/app is unavailable. On recovery, reconcile status and actual running threads first. If no meaningful work can proceed without external change, report the specific block rather than fabricating progress or spamming identical dispatches.


## Formal-owner recovery, 2026-10-13 HB08

The human explicitly approved creating a fresh formal/paper recovery conversation and coordinating safe handoff. The new sole owner is 01a1343d-d22e-7ac1-82ff-2bb0b2f3f809 (local). The prior parent 01a12c6b-4930-7d51-9669-38f2fae85c30 is superseded and must not be restarted by queued or future heartbeats. Its history/files remain preserved. The existing corpus_registry child 01a12c6b-adbc-77c2-aa79-e688d6465b2b was active at transition; the new owner must obtain a checkpoint and explicit relinquishment or a nonoverlapping bounded assignment before writing its registry/inventory files. Existing structural and paper children were idle; reconcile actual state before reusing compiler slots. Project-related handoff messages to these named prior children are human-authorized. This transition changes ownership, not the research or assurance gates.


## RESUME06 ownership replacement — 2026-10-22

The human requested three fresh conversations and continuation as before. Current role and coordinator IDs are exclusively those in CONTROL.json; earlier participant lists above are historical. Old chats and children must not be restarted. New owners inherit only their respective directories/status files and preserve all frozen packages and prior charges. RESUME06_NEXT_STEP_EN.md defines the next bounded tasks and explicitly delegates conditional issuance of new E09 and F14 admissions to their new owners after independent review. It supersedes older coordinator-only issuance rules for those specific new slots; no consumed slot is revived and no acceptance gate changes. The existing heartbeat is retargeted to the new coordinator once the three owners are installed.


## STOP08 — 2026-10-24T03:08:57.944416+00:00
Direct human instruction: 先暂停吧. All new work/dispatch/reviews/tests/targets paused. Only necessary owned cleanup and saved-state handoff authorized. Historical RESUME08 and queued heartbeats do not override this pause. A later explicit human resume is required.


## RESUME09：多方向科学探索，2026-10-24

用户在新协调聊天 01a1717b-064c-7261-b7fd-6092cd9bd4bf 直接说：继续下一步 然后新建多个对话来推进 就像之前一样 可以换方向 因为我看之前的方向一致没有进展 你可以多想一些方向多线探索。这明确恢复项目并要求新建多个对话、更换方向。STOP08 原样归档于 history/STOP08_before_RESUME09/；旧三聊天和一次性运行链不恢复。当前唯一执行计划为 ../pivot_20261024/PLAN_ZH.md，实际新参与者为 ../pivot_20261024/THREADS.json。新隔离式开发 pilot 的执行方式按该计划，旧任务逐命令准入链不套用；旧确认终点、不可变证据、历史成本、全部数学核验义务和最终科学验收标准保留。人类新停止优先。既有项目协作及 30 分钟续研随本次继续恢复，调度只面向新参与者。
