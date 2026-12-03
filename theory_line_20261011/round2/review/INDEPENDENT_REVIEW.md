# Independent adversarial review — round 2

Date: 2026-10-11. Reviewed the frozen finite-refit diagnostic, copied learner, protocol, saved CSV/summary, supplemental cost model, and Adam-state obstruction. This review writes only this file. The original output-producing diagnostic and obstruction scripts were not rerun. A second reader independently checked the obstruction proof. No official test examples, labels, or test-metric files were opened.

## Verdict

No blocking error was found in the real-arithmetic coordinate-radius argument, CE enclosure, or the obstruction's finite-step proof. The saved numerical results support a **negative screening diagnostic**: the enclosure safely rejects none of the 111 candidates, and the cheap forecasts incorrectly reject competitive candidates. This does not support adopting either screen or claiming a production speedup.

Two substantive scope corrections and one numerical boundary qualification are required for accurate presentation. None changes the reported 111-candidate outcome.

## Findings

### 1. Restrict the obstruction to initialized Adam states, not learner-reachable checkpoints

Location: `research/ADAM_STATE_OBSTRUCTION.md`, “Model and states”; `research/check_adam_state_obstruction.py:audit_history`.

The exhibited 1000-step past stream makes both output-bias gradients equal to the same alternating scalar on its early steps. For any two-class softmax cross-entropy minibatch, however, the output-bias gradients sum to zero; multiplying the gradient by the global clipping scalar preserves that invariant. Thus **this particular historical stream cannot be a gradient history of this network's CE loss on any minibatch sequence**, not merely an unproved history for the selected fixed dataset.

The construction still establishes compatibility with Adam driven by arbitrary norm-bounded input vectors, and the two explicitly initialized optimizer states still define legitimate future executions. Its current caveat already recognizes the crucial distinction. Preserve it prominently in the theorem summary and final report; avoid “reachable learner states/checkpoints” without an additional construction satisfying actual gradient identities, initialization, parameters and history. No exact learner-history reachability theorem is established here.

### 2. Exact-decision impossibility does not make first moments necessary for every safe screen

Location: `research/ADAM_STATE_OBSTRUCTION.md`, statements about “necessary inputs for a cheap screen.”

Identical permitted observations and opposite outcomes prove that no observation-only rule can always make a correct **decisive** sign or eligibility classification over this initialized-state domain. An observation-only safe screen can still abstain, return an interval containing both outcomes, or succeed on other states under sufficient conditions. It can also be useful on a narrower reachable domain not covered by the pair. Replace broad input-necessity language with this precise non-abstaining classification limitation. The document's formal identical-observable argument is sound.

Minor wording: immediate ablation **loss changes** are zero in the construction; the losses themselves equal log 2.

### 3. The threshold is exact in real arithmetic, not a bitwise reproduction of floating-score ties

Locations: `code/finite_refit_diagnostic.py:138`, `:103`; `code/reference_adaptive.py:124`–`:131`.

Writing Delta = CE_delete − CE_continue and q for the number removed, deletion is eligible iff Delta ≤ .002. Its width-penalized score is no worse than continuation iff Delta ≤ .001q. Since deletion has smaller width, an **exact score tie** favors deletion. Consequently the real-arithmetic necessary-and-sufficient condition to defeat continuation is

    Delta <= min(.002, .001*q),

and safe rejection uses a strict `lower > threshold`. The code implements those mathematical inequalities correctly. Equal-width ties between different deletion candidates use `order`; the primary diagnostic only asks whether a candidate defeats continuation, so it does not claim to resolve that competition.

IEEE arithmetic can make equivalent score forms disagree at a boundary. An independent test passed continuation losses `[0,0]`, width 10, and deletion losses `[.001,.001]`, width 9, to the actual `select_candidate`. It computed scores `0.01` and `0.010000000000000002` and selected continuation, although the difference-form threshold test includes equality. The q=4 threshold example selected deletion as expected. Keep the frozen source unchanged, but describe the CSV classification as real-arithmetic competitiveness rather than exact bitwise controller replay. A future controller-level audit should call `select_candidate` on the actual paired losses if exact floating behavior matters.

This boundary issue does **not** affect the current labels. The smallest absolute endpoint distances to the competitiveness threshold are:

| Quantity | Minimum distance |
|---|---:|
| Actual K=42 difference | 8.3130e-5 |
| Immediate forecast | 7.9135e-6 |
| One-update forecast | 2.8518e-5 |
| Five-update forecast | 9.0893e-5 |
| Train-then-delete forecast | 1.7625e-4 |

## Mathematical checks

### Coordinate movement

For a scalar coordinate, weighted Cauchy–Schwarz gives

    m_next²/v_next <= (beta1²/beta2)*(m²/v)
                     + (1-beta1)²/(1-beta2).

The zero-denominator convention is valid when v=0 implies m=0. Starting with the actual inherited ratio, the recurrence in `radii` therefore bounds each future ratio. The code multiplies by the correct local-age bias-correction factor and drops positive epsilon only in this upper-bound route.

Independently, global norm clipping implies every future scalar gradient has absolute value at most 5. Hence `|m_t| <= beta1^t |m_0| + 5(1-beta1^t)` and `v_t >= beta2^t v_0`; retaining epsilon gives the second update bound. Taking the smaller of two valid update bounds and summing over steps is valid. It permits every surviving hidden and readout coordinate to move, including output biases. No independence, stationary-gradient or frozen-feature assumption is required.

The assertions cover nonnegative v/age and m=0 whenever v=0. The supplied calls use positive learning rate, integer ages and the same beta/epsilon/clip values as the actual copied learner. The API is not a general validated interface for arbitrary user-supplied hyperparameters or nonfinite arrays, but those cases are outside this experiment.

### CE enclosure

The input affine interval uses `abs(x) @ radius_w + radius_b`; tanh is monotone. Each hidden-activation/readout-weight product is bounded by its four interval corners, then summed and combined with output-bias bounds. For class k other than the label y, `lo_k-hi_y` and `hi_k-lo_y` enclose the logit gap. Setting the y gap exactly to zero and applying monotone log-sum-exp gives valid per-example CE bounds. Subtracting the *observed* common-continuation loss does not need a second parameter enclosure.

The mathematics is in real arithmetic. NumPy evaluation and the 2e-12 containment tolerance do not create a directed-rounding certificate. This limitation is explicitly recorded in source and results. Because the reported safe-rejection count is zero, no operational rejection relies on an unguarded near-boundary floating lower bound here.

### Obstruction proof

The balanced-label gradients, antisymmetry, stationary deletion branch, first-exit induction, and formula Delta = d − log cosh(d) check out. An independent second reader evaluated the numerical lower bounds as approximately |b_42| > .02562078, |d_42| > .01174418 and Delta_- > .01157036, sufficient for the stated constants. The bound on all active gradients makes clipping inactive. The sign reversal proves both the .002 eligibility reversal and opposite competitiveness outcomes for q=1. It does not prove that the deletion wins against every other structural candidate.

## Implementation, evidence and data audit

The copied learner is byte-identical to the experiment's current `adaptive.py`, and its hash matches the frozen summary. Its `remove` deep-copies then slices the neuron coordinates from p/m/v/age; retained output biases and their optimizer states remain. Future gradients are recomputed on each branch before the same global clip/Adam update. All branches receive the same ordered 42 minibatches from epochs 60 and 61, rather than reusing continuation gradients.

Candidate generation matches the protocol: all single deletions and one four-unit block selected by immediate fit-side ablation, with stable index ties. It intentionally ignores maturity at final development checkpoints and is not a reconstructed controller-opportunity evaluation. The block is evaluated jointly. The train-then-delete proxy removes the same indices from the continuation because training never changes the index ordering.

The loader reads only `optdigits.tra`, the existing split manifest and four development-state NPZ files. It imports the copied model, not the benchmark runner that can access test data. Fit and structure IDs are disjoint (2672 and 571 rows). Reading the split manifest may expose stored file-digest metadata; this is not opening official test examples or labels. The checkpoints and structure split have prior adaptive/development use, so the analysis remains retrospective development evidence.

Independent read-only checks completed:

- 80 synthetic optimizer trajectories, including newly grown age-zero coordinates, zero future gradients and strongly clipped gradients; 10,560 scalar displacement comparisons passed at K=1,5,42.
- 1,000 randomly sampled parameter-box points across 50 small networks; all 13,000 per-example CE containment comparisons passed.
- Recomputed all four endpoint forecast summaries from the frozen CSV; values match the saved JSON. Verified 555 rows, 111 endpoint candidates and zero endpoint safe rejections.
- Verified source, protocol and all recorded input hashes; no original output was changed.
- Independently checked the exact-score boundary example above. The failed expectation of a floating tie is retained as a review finding, not hidden by tolerance.

These sampled tests supplement the derivation; they do not prove numerical certification or universal correctness.

## Results and cost interpretation

The stored minimum/median interval widths at K=42 are approximately 59.80/84.84 CE units. Their zero safe-rejection rate provides no candidate-refit saving. Forty-eight candidates meet the continuation-competitiveness condition. Immediate, one-update, five-update and train-then-delete forecasts falsely reject respectively 29, 29, 24 and 27 of those candidates at the prescribed threshold. Correlation alone cannot make these screens safe.

The original training timers include intermediate gate evaluations and checkpoint copies, while the bound and proxy timers cover narrower kernels; the proxy timer also omits its shared final forward pass. Therefore their ratios are not end-to-end speedups. The supplemental `results/cost_audit.json` and `code/summarize_diagnostic.py` explicitly correct the category omission by accounting for ranking, state copies, all five checkpoint evaluations, all five bounds and invariant checks under a declared cost model. Its total 14,625,129,825 units is a modeled scientific-work total, not a literal FLOP trace. Python dispatch, hashing, I/O and serialization are not converted into those units. The supplemental timing warning is appropriate.

No production screen should be adopted from these outcomes. The defensible result is a correct but unhelpfully loose enclosure, quantified forecast failures, and a narrowly scoped state-information obstruction. No population guarantee or new-principle novelty claim is supported by this review.

## Final resolution and reproducible checks

The author subsequently revised the obstruction's title, theorem domain and interpretation. Findings 1 and 2 above are **substantively resolved**: the statement is now explicitly about initialized full Adam states, disclaims full-state reachability from neural-network training, and restricts the impossibility to universally exact non-abstaining classification. It explicitly allows sound observation-only procedures to abstain or return a wide interval.

The revised `audit_history` assigns opposite signs to outgoing-weight/output-bias gradient pairs. This repairs the specific output-zero-sum defect in the earlier displayed input stream while preserving the endpoint moments. It does not establish network-gradient reachability: the revised document correctly notes that its nonzero historical incoming-weight gradients cannot arise on the fixed x=0 dataset. The historical findings above are retained as an audit trail, not assertions that the current code still has the old sign assignment.

Read the complete manuscript `manuscript/finite_adam_deletion.tex` (reviewed SHA256 `affc77aa7c9aa4c2d39a81d1e3a86c79894150b90378d3eb6200b597623458b6`). Its abstract, state-pair proposition and final decision preserve the initialized-state, empirical-loss, non-abstaining and numerical-soundness boundaries. No material mathematical or claim misstatement was found. The main threshold includes real-arithmetic and narrower-width qualifications; the manuscript does not promote sampled containment into floating-point certification or claim useful safe rejection.

At this review snapshot two minor consistency edits were sent to the author: the manuscript's proof still displayed the earlier same-sign abstract input history, although that history remains sufficient for its explicitly abstract feasibility claim; the Markdown obstruction still used “ablation loss is zero” for “ablation loss change is zero.” These do not change the theorem or saved numerical outcomes.

Independently reconciled the manuscript's cost numbers with the saved summary: candidate fitting 7,635,588,492 units; continuation fitting 275,913,676; final-bound kernels 1,008,177,210; cached proxies including shared forwards 14,669,561; supplemental total 14,625,129,825. The rounded manuscript values and their declared-model/no-speedup interpretation are accurate. Its one-epoch error counts and .917 correlation match the post-hoc supplement; the maximum-radius range .732174–.732297 supports the stated approximate .732. Native compilation was reported by the author, not independently rerun by this reviewer.

The checks previously performed in a read-only shell are now preserved as `review/check_independent_review.py`, with saved output `review/independent_check_results.json`. Reproduce with:

    .venv/bin/python -B theory_line_20261011/round2/review/check_independent_review.py

This reviewer script executes no original output-writing runner, disables bytecode writes, reads no official test file, and writes only its own review JSON. It reproduces the 80 artificial optimizer trajectories, 10,560 scalar radius checks, 1,000 sampled parameter points and 13,000 CE comparisons, then verifies the floating-tie example, all endpoint forecast summaries, recorded source/input hashes and cost-audit arithmetic. All checks passed with seed 2026101107 and NumPy 2.3.5. The frozen CSV and summary hashes remain respectively `f10ce8c0db38422dba2f42997bd9b50ce4df8b03f50bf4cb3e2093c3bff02b4d` and `0ed2f942ec25b7614e832365a987964deec3cf1cbb40466070976b95a36d2b37`.
