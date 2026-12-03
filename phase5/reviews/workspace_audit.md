# Actual-workspace audit before Phase V research

Inspected 20 September 2026 UTC. This is an internal, independently reconstructed audit, not external peer review or a novelty certificate. Both root files `PHASE_IV_RESEARCH_BRIEF_EN.md` and `PHASE_IV_HANDOFF_AND_PRIOR_ART_EN.md` were read in full. Previous artifacts were not edited.

## Scope and evidence status

Read the complete new retained-evidence manuscript source (`phase4/new_research/evidence/manuscript/main.tex`, `retained_theory.tex`, `neural_experiments.tex`, `references.tex`); the complete new finite source-mass proof (`phase4/publication/finite/manuscript/sharp_source_mass.tex`); the complete Phase III movement/reset/shared-evidence, betting, complementarity, and findings files; the complete actual Phase III runner and Phase IV online runner; and the Phase II observation/singular-split theorem arguments. Inspected inventories, raw result schemas, protocols, source audits and archived PDFs. This audit has not rerun all past experiments or independently checked every theorem in P1/P2.

Two fresh checks were executed in this audit and saved only under Phase V:

1. `phase5/reviews/workspace_raw_recheck.json`: direct aggregation of all 48 Phase IV confirmation JSON files. Recovered 336 trajectories, 8,064 events, 14,976 comparisons, every task/method final-risk mean, and zero current/future-block fitting accesses in the recorded event ledgers.
2. `phase5/reviews/workspace_implementation_recheck.json`: rerun of the existing independent `check_recycling.py` implementation checks. Finite-difference gradient maximum absolute error `7.674616150921132e-12`; function-preserving addition, current/future-label perturbation isolation and seven-arm access checks pass. This run intentionally has zero full-run event reconstructions; it must not be described as rerunning the 8,064-event audit.

The handoff's statement that original source/code/raw data may be absent does not apply to this actual workspace. They exist. The original manuscript PDFs are actually at `output/pdf/irreversible_representation_growth.pdf`, `phase2/output/realizable_neural_growth.pdf`, and `phase3/output/repeated_neural_growth.pdf`, not the handoff's hypothetical `sources/*.pdf` paths.

## The scientific starting point is newer than the handoff

| Already present actual result | Exact location | Proof mechanism and restriction | Consequence for a new claim |
|---|---|---|---|
| Activation-label-residual law fails to identify a useful positive split | `phase2/manuscript/activation_observation.tex:99`, after local-minimum construction at line 26 | Two axis-label worlds have identical permitted observations. An input-residual second moment chooses the descent direction. The operation and local regime are explicit. | Repeating “predictive information omits adaptation information” is inherited; unrestricted input access escapes the interface. |
| Fixed positive split weights fail locally on parity but a vanishing child weight descends | `phase2/manuscript/high_order.tex:41` | Fourth-order convexity cost versus degree-d signal; joint radius/weight scaling; direction is supplied by an oracle. | Higher-order blindness, dormant-child escape, and constrained positive splitting already exist. This is not an ordinary-start discovery guarantee. |
| Brier gain/movement/variance identities; movement-dependent sufficient and necessary audit size | `phase3/manuscript/theory.tex:30`, `:67`, `:157` | Expansion, Bernstein, binary KL/stopped likelihood. The lower bound excludes initial distinguishing information. | A new “geometry of evidence” statement based only on these identities is inherited. |
| Supplied ReLU module sequence costs K² with discarded off-action evidence but K with precommitted shared evidence | `phase3/manuscript/theory.tex:253`, `:344` | Local bump modules plus sequential change of measure; simultaneous coordinate tests for the escape. Module identity, sign, amplitude and order are given. | It is not learned candidate discovery, not an arbitrary adaptive-reuse theorem, and not a lower bound on a full supervised learner. |
| Initial historical KL can pay for a later decision | `phase3/manuscript/theory.tex:398` onward | KL chain rule with an explicit historical-state divergence term. | Any new lower bound that grants a useful retained state but omits its distinguishing information is invalid. |
| Singleton rejection versus useful pairs | `phase3/manuscript/complementarity.tex:15` and `:71` | Two almost collinear Gaussian features, exact readout refit, weak submodularity/covariance conditioning. Pair search is actually run. | Simply recommending simultaneous growth, complementary modules, or relaxing the one-step threshold is inherited. |
| Exact minimax ambiguity of approximate retained population moments | `phase4/new_research/evidence/manuscript/retained_theory.tex:31` | Central symmetry gives a two-world lower bound, linear-program duality gives `min_a ||h-Ba||_1 + sum_j e_j |a_j|`. Exact case is L1 distance to a fixed span. | This is already proved here and explicitly classified as optimal-recovery specialization, not new general memory theory. |
| Residual fresh-testing cost upper/lower | same file `:75`, `:104` | L2 projection residual; Bernstein upper; zero versus residual-aligned posterior and KL lower. Matching order requires symmetric prediction pairs and gamma <= S/(2M). | Replacing total movement by unretained movement is already present. Generalizing notation is insufficient. |
| Valid adaptive use of a fixed retained dictionary | same file `:153`, `:172` | One simultaneous confidence region, adaptive coefficients, independent later residual samples, union bound. | “Old evidence may certify a new adaptive predictor” is not new at this level. New dictionary columns require a real uniform argument. |
| Release completed audit labels into later training | `phase4/new_research/evidence/manuscript/main.tex:69`; experiments throughout `neural_experiments.tex` | Standard conditioning on the full prior history; current candidates freeze before genuinely fresh audit. | This correction was not merely suggested: it has been implemented and tested. It cannot be the new main result. |
| Sharp four-state source-mass rate | `phase4/publication/finite/manuscript/sharp_source_mass.tex:81`, `:177` | Square-root entropy perturbation; move lighter endpoint into optimal pair; compare two hierarchies; lower inherited construction. | The universal rate is now Theta(sqrt(log(1/gamma))). An older review saying the exponent was open is historical and superseded. |

### Specific proof checks and limits

The retained-moment lower bound uses **exact population moment access**. It is not a fixed-bit or finite-precision memory result. One real number can encode a finite history, and an empirical sketch's full sampling distribution may distinguish worlds whose population moments agree. The manuscript explicitly acknowledges both facts at `retained_theory.tex:14`.

The ambiguity theorem is sound as a global minimax-over-(g,z) formulation: z=0 gives the symmetric hardest section. It is not asserting that the conditional ambiguity at every observed nonzero z equals the same radius. Boundary feasibility can reduce an instance-specific uncertainty interval.

The residual lower bound fixes p and q and chooses posterior worlds after their geometry. It proves a worst-case additional-sample cost, not that every realized neural update with the same S and gamma is hard, nor that empirical retained states cost no labels to acquire.

The finite source-mass upper proof has a specific genuine analytic step: the square root of entropy is Lipschitz with constant sqrt(2+log(1/min mu)). Applying this one-sidedly to an artificial replacement preserves the old distortion without multiplying it by the log factor. The subsequent two-hierarchy minimum solves u versus 4+4C/u. This has already closed the four-state rate gap; extending it mechanically would be an increment of the previous paper, contrary to the user's stated ambition.

## Actual neural mechanism and adverse evidence

The strongest reusable runner is `phase4/experiments/code/recycling.py`, not `phase3/code/sequential_growth.py`.

- `init`, `predict`, `grad`, `adam` (lines 25–39): explicit NumPy tanh network with sigmoid probability, Brier gradients and persistent Adam state.
- `Access` and `fit` (41–62): per-label access counts and per-operation parameter-example charges; branch fitting cycles through the currently released pool.
- `grow` (64–69): append a discovered/random hidden direction with zero outgoing weight, preserving the function. New Adam moments start at zero; the existing step counter remains.
- `proposal` (71–94): four Gaussian initialized probes, optionally optimized for squared normalized residual correlation, then one chosen using historical fitting labels. This is trained feature search, but it is not a novel residual-addition objective.
- `gate` (96–102): established fixed-mixture betting; each new comparison restarts its products.
- `learner` (118–189): current/future access assertions, cloned branch optimizer state, candidate hashes before audit, exact hold/commit, post-decision release, all branches/rejections charged.
- `evaluate_method` (191–198): receives evaluator probabilities only after the complete learner history has been chosen.

The actual frozen configuration is `phase4/experiments/config.json`: four tasks, 12 independent seeds each, seven arms, 2,048 initial fitting labels, 24 events with 4,096 labels each, six-million warmup and eight-million per-event parameter-example budgets, plus a separately labeled 32-million ungated tail.

Fresh aggregation recovered these mean final Brier risks:

| Task | Released residual growth | Released random growth | Fixed width 26 online | Fixed width 26 gated |
|---|---:|---:|---:|---:|
| Null | .2507155 | .2506938 | .2508573 | .2516765 |
| Additive | .1319083 | .1318451 | .1314906 | .1326357 |
| Interaction | .1443042 | .1444142 | .1375528 | .1405030 |
| Radial | .1214266 | .1208722 | .1171449 | .1186650 |

All seven arms consume approximately 198 million training parameter-example updates. This is not equal FLOPs, equal wall time, equal optimizer steps, equal memory, or equal inference capacity. Residual growth uses mean widths 2, 4, 6 and 3, while the wide controls use 26. The raw evidence therefore establishes resource tradeoffs, not fixed-network dominance on every resource. It does establish that the original information proposal has not earned a general performance advantage and that a weak fixed-width-two baseline is insufficient.

The existing report's paired confidence intervals for residual versus random include zero on all tasks. Reading means alone must not turn this into equality or a success claim. Release improves means but has little interaction with the proposal type. The release mechanism helps even at unchanged width.

A remaining worthwhile empirical diagnostic, not yet performed in the inherited study, is a **same-checkpoint** comparison of the learned/random candidate before and after identical retraining, with branch continuations fixed and candidate-search costs measured. The lifetime trajectories diverge, so their aggregate final differences do not explain whether candidate quality is erased by optimization, whether the score predicts the wrong quantity, or whether branch/gate bottlenecks dominate.

## Actual source, raw-data and code inventory

- Original finite representation sources: `manuscript/main.tex`, `manuscript/general_losses.tex`, `manuscript/references.bib`; numerical enumerator `code/quartet_experiment.py`; results `results/quartet_all_partitions.json`, scaling/sensitivity CSVs.
- Phase II source: `phase2/manuscript/`; learned probes and curvature controls `phase2/code/learning_neural_probe.py`, `learning_curvature_bridge.py`, `learning_check.py`; complete run-level JSON under `phase2/results/`.
- Phase III source: `phase3/manuscript/`; main runner `phase3/code/sequential_growth.py`; betting variant `betting_growth.py`; supplied-module simulator `evidence_diagnostic.py`; complementary frozen-feature runner `complementarity_diagnostic.py`; result JSONs, events CSV and summaries under `phase3/results/`.
- Strong Phase IV learner: `phase4/experiments/code/recycling.py`; checker `check_recycling.py`; summaries/figures `summarize.py`; frozen protocol/hash `protocol_frozen.json`; all seven-arm raw trajectories in 48 files `phase4/experiments/results/confirmation/{task}_{seed}.json`.
- Phase IV actual labels/evaluator inputs: 48 `{task}_{seed}.npz` files and 48 matching `_fit_access_counts.npz` files under `phase4/experiments/results/data/`. Each raw JSON retains all branch parameters and decisions; the NPZ files permit real recomputation, not just summary reproduction.
- Finite-state retention raw data: `phase4/results/retention_counts.npz`, `retention_raw.jsonl`, `retention_summary.json`, plus post-hoc control supplement. Runner `phase4/code/retention_experiment.py`; plotter `plot_retention.py`; auditors `audit_retention.py`, `reproduce_retention.py`.
- New finite rate source: `phase4/publication/finite/manuscript/sharp_source_mass.tex`; scripts `research/sharp_rate_check.py`, `plot_sharp_rate.py`; high-precision JSON and figures in that subtree.
- Verified-copy literature repositories exist in `sources/`, `phase3/sources/`, `phase4/sources/`, with manifest files. Their presence and inherited source audits do not establish that versions are still current today.
- Current compiled products: `phase4/output/pdf/finite_representation_growth.pdf`, `evidence_interfaces.pdf`, `retained_evidence_research.pdf` and self-contained source-package copies.

Useful verification commands executed here:

```sh
.venv/bin/python phase4/experiments/code/check_recycling.py --output phase5/reviews/workspace_implementation_recheck.json
```

For a full later raw reconstruction use the checker's `--results phase4/experiments/results/confirmation` argument with a new Phase V output path. Do not rerun prior scripts with their default paths if that overwrites historical evidence.

## A genuinely different candidate question, with an explicit novelty risk

A route independent of retained memory is **structural change as a change in finite-time trainability at an unchanged predictor**:

> For an already trained small network, which function-preserving, resource-constrained structural transformations create useful optimization directions that the current parameterization cannot exploit within a given compute budget? Can their value be learned from available data and demonstrated after finite nonlinear training, rather than inferred from width or instantaneous tangent gain?

This asks about the geometry and cost of future learning rather than the validity of present certificates. It changes the operation family from “add one unit and certify its immediate fitted risk” to “reorganize a redundant parameterization, learn new directions and deploy after a charged finite computation.” Current prediction entropy cannot distinguish same-function operations by construction, while their Jacobians/curvature and optimizer states can differ. That observation alone is elementary and not the proposed contribution.

A concrete mathematical challenge is to characterize the set of attainable empirical tangent kernels under exact function preservation, a fixed parameter or path-norm budget, and allowed split/merge operations, then prove a **finite-time nonlinear** improvement that cannot be simulated by an equally charged preconditioned continuation. Even the simplest split exposes a trap: duplicating a unit with output coefficients c_l summing to a changes readout-kernel multiplicity and changes hidden-feature kernel scale by sum(c_l^2). If all c_l have the sign of a, sum(c_l^2) <= a^2; positive splitting can reduce hidden-feature learning strength. This algebra is only a diagnostic starting point. A serious result must survive reparameterization, learning-rate and optimizer-state controls; count candidate optimization and any transient extra width; and distinguish a changed tangent span from merely rescaled existing directions.

A falsifier is an explicit map showing that every proposed improvement equals ordinary continuation with a permissible preconditioner at the same resource cost. Another is disappearance of improvement when post-growth learning rates/optimizer states and inference resources are fairly matched. Such outcomes would reclassify the mechanism as optimizer engineering, rather than rescue a novelty claim with new words.

The primary-source reconnaissance immediately finds substantial overlap risks, so this candidate is **not selected or declared novel**:

- Chen, Goodfellow, Shlens, *Net2Net* (ICLR 2016): [official author page](https://research.google/pubs/net2net-accelerating-learning-via-knowledge-transfer/) and [arXiv record](https://arxiv.org/abs/1511.05641) establish function-preserving growth as prior.
- Jacot, Gabriel, Hongler, *Neural Tangent Kernel* (NeurIPS 2018): [official paper](https://proceedings.neurips.cc/paper/8076-neural-tangent-kernel-convergence-and-generalization-in-neural-networks.pdf) already gives kernel gradient dynamics. No novelty attaches to that identity.
- Liu et al., *Quantifying Depth Sufficiency in Residual Neural Networks: A First-Order Criterion*, [arXiv:2608.14664v1](https://arxiv.org/abs/2608.14664), submitted 1 August 2026; current page inspected 20 September 2026 UTC lists v1. Its abstract states a necessary/sufficient projected activation-gradient criterion for a fixed residual-growth protocol. That first-order proposal is therefore not available as a broad new claim.
- Lok, *Gate-Zero Growth*, [arXiv:2607.14571v1](https://arxiv.org/abs/2607.14571), submitted 16 July 2026; current page lists v1. Its abstract states Jacobian rank separation and controlled departure from the preservation locus. A full theorem/proof audit is needed before any related rank claim.
- Mallik et al., *When is Warmstarting Effective for Scaling Language Models?*, [arXiv:2605.13405v1](https://arxiv.org/abs/2605.13405), submitted 13 May 2026; current page lists v1. Its empirical study already challenges performance-preserving initialization and studies growth/compute scaling. Simple “random can beat informed growth” framing is not a major standalone contribution.

Only source metadata/abstracts were freshly inspected for the three 2026 additions here. These are explicit unresolved novelty risks, not full-theorem overlap verdicts. A full proof and algorithm comparison would be required before pursuing this route. A genuinely difficult finite-time consequence with a nontrivial lower/upper characterization is needed; projection identities, a new heuristic score, or another toy dormant-child example would not suffice.

## Recommended boundary for the parent investigation

Reuse the established runner/accounting where useful, but keep the new central claim separate from inherited safety machinery. A retained-information route must exceed the already proved finite-moment recovery theorem and classical adaptive-query/coreset theory; a tangent-growth route must exceed existing projected-gradient and function-preserving geometry; a coordinated-action route must exceed weak-submodularity complementarity. At present this audit certifies a richer starting evidence record, not a new publication-level result.
