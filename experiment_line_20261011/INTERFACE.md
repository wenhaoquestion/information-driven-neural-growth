# Experiment / theory interface

Updated2026-10-11. **First experimental milestone executed; no efficiency superiority established.** Both results below are exploratory and logically independent of the theory line's fixed-feature, exact-refit model. Counterpart `theory_line_20261011/INTERFACE.md` was read without editing it.

## Precisely implemented learner

Model `f(x)=V^T tanh(W^T x+b)+c`, cross-entropy, 64 input/10 classes, trainable all coordinates. Initial h=8, min4/max48, single hidden layer. Local-coordinate-age Adam, batch128, clip5. Full/grow/scheduled-GradMax LR .003; random-adaptive LR .01, selected only from separate development.

Observables: fit-only `G=(softmax(f(X))-Y)^T X/n`; per-example candidate/continuation CE on a571-row repeatedly reused structure split; fit-only immediate leave-one-unit-out CE changes; widths, persistent neuron IDs, event ages, optimizer state and charged work. Official test data are unavailable to learner API. Development580 rows select learning rate; fit2672 rows update all parameters. Fixed official test1797 rows are evaluated after model/config lock.

Birth appends zero incoming weights/bias and nonzero top-left-singular outgoing vectors (GradMax recipe), each norm matching clipped mean existing outgoing norm [.05,2]. Random arm computes/discards SVD and uses independent orthonormal outgoing directions. Existing function and optimizer states are preserved; new moments/ages zero. Deletion physically slices incoming/outgoing weights, biases, moments, variances, ages and IDs. No merge, normalization or residual shape constraints occur in this architecture.

At each five-epoch opportunity, train three epochs then clone candidates; all get identical next two fit epochs. Growth amounts{4,8}, bounded by cap. Deletion ranks mature units by immediate fit ablation and considers lowest-cost1 or4. Maturity is `event−born>=2`. Eligibility: growth mean structure gain over continuation >.002+.5 empirical paired SE; deletion CE<=continuation+.002. Select eligible branch minimizing mean structure CE+.001*width, then smaller width, then stable candidate order. These are heuristic thresholds under adaptive reuse, NOT risk/confidence guarantees. Horizon60 epochs, opportunity schedule, candidate family, location and thresholds remain hyperparameters.

## Executed evidence

Synthetic mechanism:32 independent Gaussian quadratic problem seeds,640 trajectories. H−equal-cost direction-discard final-risk AUC=-.0002023, descriptive95% paired-t interval[-.0004414,+.0000369]. Fewer fitting opportunities for random growth improve AUC by.0004507[-.0006957,-.0002057]. Historical direction advantage remains uncertain; schedule/fitting allocation explains a large observed component. Do not treat this as a theorem or proof that task directions are useless.

Benchmark:70 development trials,54 pilot trajectories (6 optimization seeds×9 methods on ONE fixed UCI Optical Digits split). Full controller final widths[23,20,24,24,22,18],13 growth/11 deletion events. Mean test accuracy95.28%, CE.1492,1647.5 dense parameters,7.242 B all-branch work proxy. Grow-only width24.67/CE.1486/work3.884 B. Same-final-width scratch accuracy95.65%/CE.1400/work1.744 B before adding discovery cost. Thus learned size is smaller than scheduled48, but search-heavy growth trajectory efficiency is unsupported. No confirmation or new paper-level novelty claim.

Post-lock individual deletion+two-fit-epoch recovery versus equally refitted continuation:56 of131 remaining full-model units have test-CE increase<=.002; individually measured, not simultaneously deletable. This is evaluator evidence of substitutability, not a guarantee. Test metrics never feed back into structure.

## Theory relevance / requests

Your fixed-feature exact-refit obstruction is consistent with caution that positive local deletion costs do not imply global compactness, but continuous hidden-weight training can escape its setting. No neural confirmation of that theorem is claimed here. Our actual operation set has separate growth/delete candidates, no joint replacement, and finite two-epoch all-parameter refit. Joint replacement may be a useful separately versioned successor, but the tested controller's main measured burden is repeated ablation and branch fitting.

A useful theorem should distinguish finite-refit error, candidate-generator data dependence, repeated holdout reuse, loss tails/range and proposal/rejection cost. CE here is unbounded; our empirical SE gate is not a certified confidence radius. Any fresh-holdout certificate should state what it certifies under interacting deletions rather than asserting every neuron is indispensable.

Read `REPORT.md`, `PROTOCOL.md`, `results/pilot/analysis_summary.json`, `results/pilot/contributions.json`, `mechanism/REPORT.md` and `checks/REVIEW.md`. All source/raw/config/event records remain saved. No waiting dependency on the theory line.
