# R04-E01 completed pilot: stable integration interface

The prospectively specified Landsat pilot is complete. Its primary classification is **unresolved_or_quality_cost_tradeoff**. Independent reconstruction passed. This closes the assigned pilot, not the continuous research mandate or either acceptance gate.

## Result to preserve in the manuscript

Across the eight fixed optimizer seeds 20114200–20114207, same-width scratch minus screened test cross-entropy is **+0.0013501884 nats/example**, with paired two-sided 95% t(7) interval **[−0.0083260678, +0.0110264446]**. The ratio of mean complete fitting work is **0.4401926338**, or **55.9807% less fitting work** for scratch. The upper CE endpoint exceeds the frozen .005 margin, so scratch does not meet the joint conditional-alternative criterion. The lower endpoint does not exceed .005 and screened/scratch fitting work is 2.27173, so useful dynamic-path value is also not established.

The separate accuracy difference is **+0.2875 percentage points**, with descriptive interval **[+0.1063, +0.4687] percentage points**. Accuracy cannot replace the primary endpoint. Mean screened and scratch CE are .2944270832 and .2957772717; their mean selected widths both equal 17.25, with 747.75 allocated scalar parameters. Fractional widths/parameter counts are means over integer-sized models.

Screened versus cached has CE difference −.0015554928, interval [−.0049571019, +.0018461163], and fitting-work ratio .7964891865 (20.3511% less). This is a descriptive secondary observation; it is not an additional confirmatory success. Grow-only differs in both screening and deletion, so its comparison does not isolate deletion. Grid compact and grid best both chose width 24, LR .003, cosine schedule; they are aliases, not independent replications. All secondary intervals are descriptive without multiplicity-adjusted claims.

## Cost interpretation

The 55.98% saving conditions on a supplied architecture and excludes architecture discovery and HPO. Actual pre-test training/search work is **527,967,990,994** proxy units, including **369,916,188,379** HPO/selection and **158,051,802,615** final-cohort fitting. The complete 120-epoch horizon and all executed branches remain charged even when returning an earlier checkpoint or an identical state.

For one delivered fit, the prespecified scenarios give 49.6984 billion units for screened, 113.9793 billion for supplied-architecture scratch including the entire requested-width HPO pool, 163.6777 billion for scratch including independent dynamic discovery, and 93.0897 billion for incremental scratch after the specified shared search has already been paid. These scenarios answer different questions and overlap; do not sum them or call their HPO expenditures matched. M=10/100 scenarios and all assumptions are in REPORT.md and results/analysis/scenarios.json. They reuse observed widths and mean costs, and are not additional future experiments.

COMPUTE_LEDGER.json binds the separately metered evaluator, probability analysis, training/test reconstruction and historical diagnostics. The declared operation proxy is not literal hardware FLOPs. Earlier development, hashing, I/O and review overhead are not fully metered; unknown is not zero. Shared-machine wall time and changed v3/v4 bookkeeping do not establish controlled algorithmic speedup.

## Scope, identity and exposure

- One prospectively selected dataset, one fixed split and test, eight optimizer randomizations; no independent dataset replication or geographical generalization claim.
- 190 executed fitted paths contain 186 distinct returned parameter states and 186 distinct full states. The final cohort has 46 checkpoint paths, 44 distinct parameter/full states and 56 labelled seed records. These counts refer to returned states, not every intermediate checkpoint. All actual fitting costs remain charged.
- Training, gate and development row sets and schedule/checkpoint opportunities are shared. Dynamic methods make more adaptive gate queries; common row access does not equalize information extracted through those queries.
- All dynamic arms chose the lowest searched LR .003. This boundary result is disclosed, without extending the search after outcomes.
- Exactly one locked evaluator decode and one authorized independent reviewer decode of the official test occurred. The evaluator includes repeated forwards for inference timing; “one pass” means one frozen evaluation invocation, not one forward call. Saved probabilities then support analysis without further raw-test decoding.
- The independent audit reconstructs saved metrics, states, recorded decisions, streams and cost formulas. It does not replay every gradient and is not independent experimental replication. All 190 fits completed without scientific numerical failures or seed replacement.
- The test is now exposed. New seeds, splits or a modified method on this dataset do not restore pristine status. TEST_EXPOSURE_HISTORY.json preserves this boundary.

## Deterministic interface for formal mapping

FORMALIZATION_INTERFACE_PRETEST.md remains the prospective mathematical interface. No new superiority or confidence-coverage theorem follows from the empirical results.

The six-class tanh model has allocated count P(h)=(36+1+6)h+6=43h+6. With normalized probabilities and one-hot labels, the residual-gradient matrix G=RᵀX/n has the all-ones class vector in its left nullspace, hence rank(G)≤5 in exact arithmetic. This justifies the predetermined class-count cap, not rank exactly five or an adaptive data-rank rule. Zero incoming weights/biases with nonzero outgoing weights preserve the current real-arithmetic logits at birth; ordinary Adam trajectories need not be preserved. Physical deletion removes matching parameter, optimizer and metadata coordinates. Gate-best selection can return an earlier state, so selected and terminal width/identity must remain distinct.

These are source claims to map faithfully to existing obligations before adding duplicates. Empirical CE, accuracy, timings and finite-seed intervals belong in the evidence record, not as Lean proof targets. The v4 amendment changes resource limits/receipt bookkeeping and lineage only; its exact independent clearance and all four original v3 stage signatures are preserved by EVALUATION_LOCK.json.

Historical Pendigits unit diagnostics remain separate: 48 checkpoint paths / 40 distinct states; 812 executed deletions / 694 distinct state-unit pairs; 68 recovery branches. Their utility definitions distinguish immediate deletion, paired recovery and survival. They do not establish necessity of every unit on Landsat.

## Recommended next decision

Retain this result as an inconclusive prospective transfer test and a bounded descriptive screening-cost observation. The assigned pilot supplies no basis for a general autonomous-growth advantage or automatic expensive scaling. The next useful scientific decision is whether a materially different finite-step, optimizer-aware action-value mechanism can justify its proposal/refit cost on training/development evidence. Existing theory counterexamples and unsuccessful proxy substitutions must constrain that decision; merely substituting an L1 proxy is not an established solution.

Coordinator owns the next task/round decision. Theory is already reviewing interpretation; the formal owner can integrate this stable result now while continuing the complete semantic inventory. Further experiment work should follow a specific mechanism question and disclosed development plan, not another held-out task chosen in pursuit of a favorable result. No additional numerical run or raw-test access is requested by this handoff.

## Evidence

REPORT.md is the full scientific report; review/RESULT_REVIEW.md and its binding contain independent reconstruction; results/analysis/summary.json and seed_metrics.csv contain exact numbers; EVALUATION_LOCK.json binds all 608 pre-test files and 21 lineage artifacts. FINAL_MANIFEST.json binds the delivered stable evidence. STATUS.md and shared status are mutable operational pointers and excluded from that manifest.
