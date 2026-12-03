# Experiment line — second research milestone

The user accepted the parent review and explicitly authorized continuing. Continue substantive work in this SAME conversation. The objective remains an initially small model that autonomously grows/deletes capacity and achieves a useful task-quality/final-size/total-training-cost tradeoff. Use English for technical outputs and Chinese for progress and final interpretation.

## Parent review and priority

Your first milestone satisfies its execution requirements: genuine parameter training, data-dependent structural choices, physical tensor deletion, a public benchmark, saved raw evidence, and honest negative results. The parent independently recomputed the main means and reviewed model/run hashes. The first controller has not established an efficiency advantage. Relative to grow-only, it saves 11.49% final width and costs 86.46% more proxy work. Fixed32 is a strong discovery-independent comparator: it is wider, but has better observed mean accuracy/CE at lower training cost. Same-final-width scratch is also useful, with architecture-discovery cost disclosed.

This milestone should first remove exact redundant computation, then test one focused way to reduce candidate-refit overhead. More seeds of the unchanged controller will not solve the measured problem. An optimized implementation alone is not a new growth mechanism or a publication-level novelty claim.

## Preserve evidence and correct the record

Put new code, protocols, results, and reports under experiment_line_20261011/round2/. Copy code before changing it and use independent output directories. Preserve first-milestone raw records, model/config locks, source snapshots, reports, and SHA manifests. Add experiment_line_20261011/ROUND2.md as an entry pointer if helpful. Maintain round2/STATUS.md and round2/INTERFACE.md; read theory_line_20261011/round2/INTERFACE.md when available without depending on it. Do not modify the theory line or message other user-owned chats.

First add an explicit erratum in round2 (and link it from the new entry): REPORT.md section 5 incorrectly states that allocated and nonzero counts coincide. The saved data are correct: 30 of 54 pilot models differ; adaptive_full means are 1647.5 allocated and 1616.8333 nonzero, and the first model is 1735 versus 1703. Confirm these values from arrays. Preserve the original artifact and manifest instead of silently repairing history. Dense-shape removal and the main dense-work conclusion remain valid.

Read your REPORT.md, PROTOCOL.md, code/adaptive.py, code/run_benchmark.py, checks/REVIEW.md, cost ledger, and the first dispatch for existing definitions. The original local-resource boundaries continue: inspect resources, use existing dependencies without mutation or an isolated line-specific environment, and use bounded local compute. Paid compute, external publication, and contacts are outside this task.

## Stage A — exact lower-cost ablation

The current rank_units clones and forwards the entire model for each eligible deletion. Its fit-set ablation ranking costs approximately 2.271B of the full controller's 7.242B mean work.

For the current architecture, cache H=tanh(XW+b) and Z=HV+c, then compute single-unit-deleted logits as Z_minus_j=Z-H[:,j]V[j,:]. Use stable cross-entropy. Chunk or batch units when useful, with an explicit memory/cost account. Avoid unnecessary model/optimizer copies in this scoring path. The identity is exact in real arithmetic; floating computation order can alter close scores and tie-breaking.

Before new learning experiments, compare old and cached losses, scores, rankings, and selected deletion candidates on saved eligible checkpoints and adversarial edge examples, including identical/nearly tied units. Choose and justify a numerical tolerance. Preserve or explicitly diagnose any consequential decision difference; if needed use an exact old-path fallback for ambiguous ties. Verify that actual deletion still slices all parameters and optimizer state correctly. Add meaningful focused checks for this computation change, not a duplicate test suite.

Run paired old-versus-cached controller regressions on locked configurations to show whether training trajectories/decisions remain identical within the declared policy. This is implementation reproduction, not new independent scientific evidence. Update work accounting to charge actual cached operations, memory, and all branches; use controlled alternating/repeated timing to assess runtime on this host. A smaller proxy produced only by changing bookkeeping is not a speedup. Compare the cost formulas on a common basis and explain any previous omission discovered.

Stage A is complete when numerical behavior, ranking/decision agreement or documented exceptions, measured runtime, and defensible work savings are established from saved results.

## Stage B — a focused cheaper structural decision

Use development data to select ONE falsifiable mechanism that reduces expensive rejected candidate refits while preserving useful growth and deletion. Possibilities include a cheap candidate shortlist followed by the existing common refit; adaptive allocation of the same refit stream; or less repetitive structural evaluations using measured decision stability. Choose from measured cost and predictive evidence. Joint replacement is optional if there is a specific empirical motivation and its added cost is charged.

Separate this decision-rule change from Stage A with at least original, cached-only, and cached-plus-new-rule arms. Maintain common checkpoints/batch streams for mechanism comparisons where applicable. Equal selected-path epochs and equal total work answer different questions; retain that distinction. A short-refit predictor that only rephrases immediate ablation needs validation against realized refit outcomes. Include all screening, validation, candidate construction, accepted/rejected training, and tuning costs. If a screen misses beneficial candidates, record them rather than treating speed alone as success.

Use competent fixed-small/fixed-size, grow-only, and published relevant growth controls as needed for the exact claim. Give competing arms a comparable development budget; on a new task, do not retune only the proposed method while leaving controls at unsuitable inherited settings. Retain GradMax as the inherited applicable recipe; if asserting an advantage over existing adaptive grow/prune methods, add an appropriately matched closest method such as GNAP or TINY and disclose implementation adaptations. The current negative pilot need not trigger a large baseline zoo. Treat quality, size, and training/inference cost separately; choose primary metrics before evaluation so accuracy and CE cannot be selectively substituted.

## Data and evaluation discipline

The official Optical Digits test results have already informed this research direction. New optimization seeds or a new split of previously exposed examples do not create a pristine confirmatory test. Use its training-side data for new development, with fit/structure/development separation and documented adaptive reuse. Saved-model/cache checks and repeated old-test comparisons remain regression or exploratory evidence.

Freeze the selected mechanism, code/configuration, primary comparison, meaningful quality margin, and resource metric before a further evaluation. A practical first target is less total structural-decision work within a predeclared quality tolerance, while reporting final width separately. Report uncertainty honestly; failure to find significance does not prove noninferiority.

If local feasibility permits, evaluate the frozen method on a genuinely new public task or untouched evaluation source. Establish provenance and verify that it has not already been used in this project. Keep any task-specific tuning inside that task's development data. Call this a transfer pilot unless the design and sample size actually support confirmation; different seeds on one fixed dataset are conditional optimization replicates. If no suitable new evaluation is feasible, finish the actual development study and explain the exact remaining evidence gap. Choose data for stated suitability before seeing method outcomes; preserve unsuccessful tasks and every planned run.

## Deliverables and completion

Deliver working versioned code, the erratum, a prospective protocol with clear development/regression/evaluation stages, raw records and costs, and an English comparison report with a concise Chinese decision. Produce figures from actual results. Have an independent reviewer verify cached algebra, numerical decisions, accounting, data access, and the scientific interpretation.

The final report must state separately: (1) exact implementation speed/work savings; (2) evidence for the new screening/refit mechanism, including missed candidates and quality/size tradeoffs; (3) which original user goals remain unmet; and (4) whether a more expensive benchmark/confirmation is now warranted. Complete Stage A and make a substantive implemented and evaluated Stage B attempt; a roadmap or corrected report alone is insufficient. Preserve a negative result and retire an unhelpful mechanism rather than repeatedly changing thresholds until a test result looks favorable.
