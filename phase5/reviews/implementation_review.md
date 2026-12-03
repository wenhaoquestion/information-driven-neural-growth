# Implementation and empirical interpretation review

Prepared by the implementation/workspace-audit agent, 20 September 2026 UTC. This is a transparent author-side implementation review, not a substitute for the separately assigned independent reviewer or external peer review.

## Completed artifacts

- Primary frozen study: 48 task/seed configurations, seven arms, 336 trajectories, 2,352 events, and 1,440 additional same-checkpoint trained branches; 21.47 seconds on two CPU workers.
- Separate adaptive extension: 48 new task/seed configurations, five arms, 240 trajectories, 1,680 events; 13.38 seconds.
- Independently motivated full-minibatch follow-up: 48 additional new task/seed configurations, four arms, 192 trajectories, 1,344 events; 9.76 seconds.
- Total complete primary/adaptive/follow-up trajectories: 768; primary events across these studies: 5,376. Additional same-checkpoint diagnostic branches are counted separately. Development outputs are not confirmation data.
- Every generated summary, table and figure reads saved raw JSON outputs. Data archives retain inputs/labels separately from named teacher/evaluator arrays; label-access archives track fitting, proposal, moment and (for adaptation) validation accesses by sample ID.
- `frozen_source_verification.json` checks ten source/config/protocol entries across all three freezes; all match after execution. No frozen runner was edited after its experiment began.

## Strengths supported by actual code and checks

All hidden incoming vectors, output coefficients and intercepts are trained. Teacher directions/ranks are absent from learner arguments. Proposals are discovered from observed-data residuals, retained target moments, learned probes or random initialization. The network family is an explicit centered quadratic network; its effective matrix is recorded through its parameters, not supplied by the teacher.

Initial gradient finite differences have maximum error 3.52e-10. Zero-output additions preserve the current predictor to 3.47e-17. Adaptive preflight perturbs current validation labels while preserving all current fitted branches and earlier histories. Runtime assertions forbid fitting current validation before commitment and accessing future blocks. Every hold exactly preserves its parameters. Optimizer moments are cloned for trial branches, and only selected state is installed. Rejected branches consume recorded resources.

The main same-checkpoint study separates a direction's exact population rank-one opportunity from post-refit risk using identical starting optimizer state, fitting budget and minibatch randomness. Large alignment gains that vanish after refitting are reported as failures of the proposed learning implication, not hidden by showing only oracle direction values.

Strong controls include matched-arrival fixed capacity, random additions, a conventional learned-probe method, replay-size controls, and ungated/gated wide models. Current block access, persistent memory, candidate costs, failed branches and actual optimizer steps remain visible. More work is not silently equated with more labels.

## Defects found and addressed without overwriting evidence

Early development corrected a syntax error, test-harness JSON scalar conversion, and relative-output metadata. The failed initial attempt and complete development retry remain separately archived. Independent review identified uncharged effective-matrix construction and a post-trajectory diagnostic's historical-prefix reconstruction; both charges were added before primary confirmation, then frozen.

More importantly, independent review found an optimizer confound in the original R128/R138 comparison. Pool sizes 1,152 and 1,162 yield different epoch tails: the random arms use the same 124,285 fit-example accesses but 975 versus 1,034 Adam updates. Thus storage size changes update counts and gradient noise. The manuscripts and README now say so explicitly. The original study remains intact. A derived runner changes only batch assembly (carrying epoch tails into the next permutation) and disables the separate diagnostic branch study, then runs fresh frozen seeds. Both random arms now have 975 updates/124,285 accesses. The original indefinite-task replay-size effect does not persist, and all targeted final-risk intervals include zero. This does not prove equality or identify the exact causal effect of batching across different seed sets.

## Remaining confounds and limits

1. **No substantial original theorem is established by these implementations.** Spectral target moments, residual eigendirections, replay, trainable quadratic networks and holdout selection are established ingredients. A favorable combination on synthetic tasks is not a new principle by itself.
2. **The primary study has scheduled width.** It isolates direction discovery, not autonomous stopping. The separate extension learns width but uses a heuristic unbounded-loss gate with no coverage theorem. Two accepted risk-increasing steps in a fixed-two arm are retained. Safe rejection and useful learning are separate endpoints.
3. **Resource matching is partial and explicit.** The arithmetic proxy excludes hardware constants, some optimizer scalar work, BLAS/eigensolver internals and Python overhead. Persistent retention is nearly matched (four eight-byte words differ), not physical peak memory. Width-dependent model/Adam state and branch/workspace storage differ. Whole-data logging is evaluator instrumentation, not learner retention.
4. **Optimization remains a confound after batching is repaired.** Fixed capacity and growing capacity have different ordinary initializations and per-example costs, so they obtain different update counts under the chosen arithmetic budget. Nonconvex factorization, coefficient signs, Adam state and finite training can affect outcomes. The fixed-two results must not be used alone to claim an adaptive advantage.
5. **Retention controls change sample contents.** Even after matching step counts, reservoirs of different sizes preserve different examples. The follow-up tests the discovered update-count defect but does not isolate a pure information-theoretic benefit per stored bit.
6. **Finite statistics versus theory.** The trained model includes an intercept. Its empirical residual moment contains an extra intercept-times-centered-input-covariance term; zero-intercept theory is not an exact variance statement for all observed checkpoints. Data-dependent learned predictors also require conditional/adaptive analysis before importing a fixed-matrix variance calculation.
7. **Synthetic scope and finite precision.** The centered quadratic architecture is tailored to the exactly evaluated tasks; the nonlinear task is a useful misspecification control but remains small and synthetic. Spectral vector existence is not general neural optimization. Float64 arrays and their size are disclosed; no bit-optimal memory claim is made.
8. **Inference strength.** Twelve independent seeds per task yield descriptive Student-t intervals without multiple-testing correction. Adaptive and full-minibatch extensions were designed after earlier outcomes; their pre-execution freezes do not turn them into independent confirmation of a preexisting broad claim. Null intervals are not equivalence proofs. Nonlinear primary evaluation remains Monte Carlo in inputs unless separately identified analytical post-hoc evaluation is used.

## Disposition

The code and raw output support a reproducible, bounded learner investigation, including actual learned-width trajectories and serious negative controls. They do not support a general moment-retention advantage, a valid universal growth gate, worldwide priority or publication readiness. The most defensible empirical conclusion is that initial structural direction quality and future trained performance are different objects, with concrete optimization and accounting confounds exposed and followed up. All unfavorable outcomes remain in the manuscript and archives.
