# Experiment line — third research milestone

The user has explicitly authorized continuing the parent review's plan. Continue actual work in this conversation. The central question is now: does autonomously reaching a compact architecture offer value over competent compact fixed training, once architecture discovery and tuning are charged?

## Accepted starting point

The parent independent review reconstructed all 64 transfer models' metrics and checked numerical caching, optimizer state, locks, tuning, costs and shadows. Stage A's faithful caching and measured savings are accepted within the tested scope. Screening meets its narrow pilot criterion but 7/8 quality pairs are identical, with nine omitted beneficial candidates including one winner. Keep caching; retain q1 as a bounded engineering option. Neither warrants an expensive scale-up or a universal noninferiority claim.

The main missing comparator is near the discovered width of 14.875 on Pendigits. Fixed8 and fixed32 do not resolve that question. The next milestone is a discriminating compact-baseline study, not another candidate-screen optimization sweep.

## Version and evidence boundaries

Write new work under experiment_line_20261011/round3/, optionally adding ROUND3.md at the line root. Preserve all round1/2 raw data, code snapshots, locks, reports and SHA manifests. Keep round3/STATUS.md and INTERFACE.md. Read theory_line_20261011/round3/INTERFACE.md if available; independent work need not wait.

Read round2/REPORT.md, PROTOCOL.md, RESULTS.json, review/REVIEW.md, code/controller.py and code/run_study.py. Both digit test sets are now exposed. Further comparisons there are useful exploratory development, not fresh confirmation. Do not treat a new seed, data repartition, or additional baseline as restoring a pristine test. Conversely, historical exposure is not a reason to refuse this authorized exploratory diagnosis or unnecessarily acquire a new dataset for every control.

## Two distinct questions and fair controls

1. **Growth-path value given an architecture.** Train competent fixed models from scratch at each dynamic run's final width, with a fair train-side tuning policy and appropriate stopping/schedule. Report standalone fitting quality/cost and, separately, the full cost of discovering that width then retraining. This comparator isolates the benefit of the inherited growth trajectory; it is not an architecture-selection-free end-to-end algorithm.
2. **Architecture-discovery value under a budget.** Prespecify a small independent compact width grid covering the unresolved region, for example 8, 12, 16, 24, 32, with fixed15/16 used as explicitly post-hoc motivated exploratory controls if desired. Select width/rate/stopping using development data only, with a declared tuning/search budget. Charge all successful and rejected fixed-width trials and all dynamic trials. Compare resulting quality, width, inference resources, and total development-plus-training cost. State the assumption about amortizing discovery across repeated training/deployment; do not mix one-off and amortized accounting.

Keep the cached full, cached screened and grow-only versions as reference points, using archived results where scientifically comparable. Re-run only when the new protocol or fair tuning/compute comparison requires it, preserving paired streams/seeds when relevant. Give simple compact controls competent hyperparameters; expose equal-trial versus equal-work limitations rather than claiming exhaustive fairness. Existing fixed32 data remain informative but cannot substitute for compact controls.

## Execute a bounded decisive study

Use the existing local CPU-friendly tasks; start with Pendigits, and use Optical for a limited cross-check if measured cost and the decision question justify it. Before new outcomes, write the exploratory protocol, choose the width/rate grid and budgets, primary quality endpoint, practical comparison margins, seeds, and continue/stop criteria. CE remains primary unless an explicitly motivated new question is declared prospectively; retain accuracy separately. Fix all model selections using training-side validation, and clearly label repeated test observations.

Distinguish equal selected-path epochs from equal total compute. When giving a fixed model a longer budget, use a reasonable train-side-developed schedule/stopping rule rather than automatically overtraining at the old rate. Charge checkpoint evaluation and tuning. Do not pick a test-optimal checkpoint. For same-width scratch, disclose the width dependency and seed coupling.

Save actual trajectories, failures, selected configurations, model states, total cost breakdown, measured wall time, final sizes and inference proxies. Produce a compact quality-size-total-cost comparison with all seed results and descriptive uncertainty appropriate to the small, conditional, exploratory design. No number of repetitions turns an exposed benchmark into confirmatory evidence.

The study should yield a decision: if competent compact fixed models erase the observed benefit at comparable quality/size and charged budget, stop extending this controller on these tasks and identify what scientifically different question would be needed to justify future work. If a useful tradeoff survives, quantify it and specify the minimal independent evaluation needed next. Preserve the result whichever direction it goes. A single weak baseline or a test-selected favorable width is not enough.

## Lean and theory interfaces

A separate conversation now owns formal_verification_20261011/ for project-wide Lean proofs and a consolidated LaTeX/PDF. Read it only if useful, do not modify it. In round3/FORMALIZATION_INTERFACE.md list stable definitions/formulas for the implemented CE objective, structural scoring, shape/count accounting, same-stream updates and any deterministic claim needing proof. Link exact source versions and hashes. Empirical accuracies and runtime are observations, not theorems; state the distinction. Maintain an interface for theory describing actual decision menus, optimizer information, paid-for continuation and relevant shadow data.

## Deliverables

Deliver implemented and executed compact controls, an explicit two-question analysis, cost/quality/size tables and figures from raw data, reproducible commands, an independent review of fairness/data/cost/metric reconstruction, and a Chinese research decision. Keep English protocol/report and concise STATUS/INTERFACE. This is authorized new development; do not stop after proposing the controls, and do not automatically scale to costly benchmarks. Use the existing isolated local resource policy and preserve historical evidence.
