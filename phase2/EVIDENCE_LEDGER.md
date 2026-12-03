# Phase II contribution and evidence ledger

This is an internally checked companion study, not an external peer-review or worldwide novelty certificate. The original Phase I files remain unchanged.

| Claim | Status and scope | Evidence | Unsupported extension |
|---|---|---|---|
| Phase I four-state flat optima and hierarchy prices | Inherited, independently reproduced at four scales | `results/phase1_reproduction.json`, `results/audit_quartet.json`, `research/baseline_audit.md` | Not neural training, no neural parameter-cost bound |
| Full-support tanh task pair at a population parameter local minimum has identical activation/label/residual observations but incompatible useful split directions | Phase II explicit theorem; passive one-event summary restriction, no post-operation input-informed learning | `manuscript/activation_observation.tex`, `results/audit_controller_witness.json`, `research/activation_review.md` | Not impossibility of all local synaptic learning; presynaptic input is excluded only in the restricted controller |
| Full-input context identifies a useful split with sample order eta^-2 log(1/delta), and this order is necessary for the two-task descent criterion | Phase II quantitative theorem using standard testing tools | Complete Hoeffding and affinity/TV proofs in `activation_observation.tex`; `research/theory_checks.json` | No arbitrary neural-controller sample-complexity theorem |
| Fixed positive split proportions locally harm even parity, while a positive normalized two-child path p(t)=kappa t^(d-4) descends at order t^(2d-4) | Phase II constrained quantitative separation; fixed intercept and conserved weighted input mean; oracle path | `manuscript/high_order.tex`, `results/high_order_population.json`, `research/high_order_independent.json`, `research/high_order_review.md` | Not first boundary escape result, not a trained growth algorithm, not a refutation of second-order SSD theorems |
| Raw local score has sample signal-to-noise cost proportional to t^(-2d+4) | Phase II estimator-specific proposition and finite-sample test | `high_order.tex`, `code/score_sampling.py`, `results/score_sampling.json` | Not a minimax lower bound; supplied parity-feature estimator has more relevant prior knowledge |
| Empirical split curvature improves short-budget neural fitting at designed stationary start | Empirical, 64 paired repetitions in each of 20 cells; actual all-parameter training | `results/learning_curvature_bridge64.json`, `manuscript/experiments.tex`, `results/learning_curvature_bridge64_summary.csv` | Benefit vanishes with longer optimization; no robust arbitrary-checkpoint advantage; score is established SSD, not a new method |
| Quantized CMI of the actual split deformation has no resolved advantage over random on the tested Gaussian tasks | Empirical negative/uncertain result, fresh 32-seed evaluation per task after feature alignment | `results/learning_neural_aligned32.json`, `results/learning_neural_aligned32_summary.csv` | Does not reject all CMI estimators, conditioning choices, architectures, or information-guided adaptation |
| Holdout gate often prevents selecting unnecessarily grown/overfit model | Empirical heuristic, additional fitted branch and labels | Gate event records in `learning_curvature_bridge64.json` | No finite-sample safety guarantee, no equal-compute comparison against ungated continuation |

## Nearest prior results and novelty limits

- Splitting steepest descent (2019) already supplies the split matrix and minimum-eigenvector rule. Signed splitting and Firefly already expand the structural operation class.
- Ding, Li, Sun (2026), Theorem 3 and Section 6.3.1, already prove boundary-output-weight escape even when the inner Hessian vanishes, for empirical square loss. Our claimed additional content is the positive-normalized, conserved-mean two-child comparison and explicit rates under logistic loss.
- Local-learning observation restrictions and parity gradient blindness are established ideas. The exact task/operation witnesses and their analysis are the new package here, not a new no-free-lunch principle.
- The source-by-source inspection record is `research/prior_art.md`. No inspected source stated the exact constrained joint-limit theorem. External novelty review remains necessary.

## Material objections and resolutions

1. **A stationary point might be an ordinary parameter saddle.** Proved a genuine local-minimum manifold in all parent parameters under an explicit eta bound; did not freeze outgoing weights to hide instability.
2. **Local neurons may see their inputs.** Renamed and restricted the negative result to passive activation summaries. The input-informed constructive controller is explicitly outside that observation channel.
3. **The information probe did not match the actual operation.** Preserved the antisymmetric-proxy pilots/results. Added CMI of the exact symmetric initial logit deformation, fixed its quantile rule, and evaluated fresh seeds 41000–41031. The resulting intervals still span zero.
4. **More parameters, updates or tuning could explain a gain.** The strongest comparison shares checkpoint, architecture, data, optimizer, radius and post-training steps between spectral and random directions. Fixed-width and longer-training controls expose the limits. Spectral estimation overhead is additional, not hidden.
5. **The gate and candidate oracle use extra resources.** Report both branch fits and validation labels. Candidate-validation selection fits eight alternatives; evaluation oracle uses evaluation inputs and is privileged/optimistic. Neither is an equally resourced information selector.
6. **A zero quadratic score does not imply full local optimality.** The high-order theorem is a constrained joint-limit result, not a contradiction of known quadratic optimality. Boundary escape has prior precedent and is credited.
7. **Tiny descent could be cosmetically inflated.** Report absolute changes, fixed positive task information, high-precision checks and ordinary-sampling score failures. No practical success claim is attached to tiny oracle gains.
8. **The log-loss quadratic penalty is not solely variance.** Changed the wording to convexity penalty: with a fixed intercept its leading second moment includes the squared mean.

## Research boundary

Completed: proofs, matched synthetic neural experiments, estimator failure experiment, independent implementations, primary-source review, companion manuscript, source-based figures and release checks. Unresolved: real-data/general deep-network validation, adaptive repeated growth, unbiased/high-dimensional information estimation, a learned high-order boundary path, and independent external novelty/correctness review. No experiment or external computation is claimed to continue after delivery.
