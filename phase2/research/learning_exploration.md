# Independent exploration of a trainable bridge

## Scope and resource inspection

Read both Phase II instruction files in full. The supplied Phase I code is present. The existing project virtual environment uses Python 3.12.14 and provides NumPy, SciPy, and Matplotlib, but neither PyTorch nor scikit-learn. A NumPy implementation of a small feedforward network is feasible on the local 8-core CPU. No remote resource is assumed.

## Independently considered routes

1. **Candidate-operation conditional label information.** Evaluate the additional label information of a candidate structural operation, conditioned on the current prediction/representation. This has a clean Bayes log-loss meaning, but that identity does not imply improvement by a parameterized model or its optimizer. Ordinary decision-tree information gain already realizes a restricted version, so its identity alone cannot be claimed as new.
2. **Actual neuron splitting.** Clone one hidden unit, divide its outgoing coefficient, and perturb the two incoming parameter vectors symmetrically; then retrain. Select the unit by activation entropy, information scores, loss gradients, or random choice. This is a real neural operation, but the information score is not automatically an estimate of the realized post-training gain. Scale/reparameterization sensitivity and optimizer dependence are essential failure tests. Prior neuron splitting and function-preserving expansion literature must be checked before novelty claims.
3. **Applicability test of the Phase I obstruction.** Embed the four source states in input coordinates, train a small neural classifier, and compare width expansion with frozen routing and unrestricted retraining. Adding a neuron can change every old activation and prediction without creating a nested finite partition. This is a useful negative bridge test, but would be scientifically weak as the sole new contribution.
4. **Adaptive experts with trainable routing and finite data.** A small bank of experts with split, merge, and reassignment operations separates stored routing state, number of predictor parameters, and optimization cost. This permits direct controller-information accounting, but an exact table router only demonstrates learned finite representations, not neuron growth.

No scientific hypothesis is fixed by these options. An information controller needs an explicit observation model and a candidate operation class. Marginal activation entropy does not identify target-relevant information; conditional label-information needs additional joint observations and can be expensive to estimate.

## Executed investigations and resulting decision

The independent width-two→three tanh probe was implemented before the parent selected the theory-linked route. It uses real gradient-based fitting and 8 candidate clone/split operations. A 4-seed pilot, expanded 32-seed exploration, and an adversarially requested fresh 32-seed aligned-score ablation are preserved. The initial conditional-information score used an antisymmetric child-activation contrast. Independent review correctly identified that this is not the initial symmetric split logit deformation. A fresh experiment scores the exact deformation, quantile-binned; it does not find a resolved benefit over random growth on any of three tasks. This bounds the failure to the particular scores and settings, not information-guided adaptation generally.

The theory-linked experiment trains a width-one→two tanh network with all parameters untied after cloning, and compares empirical split curvature, random direction, a privileged population-curvature oracle, continuation, and fixed-wide starts. It ran 64 repetitions × 5 regimes × 2 training sample counts × 2 post-growth budgets = 1280 configurations, in 85.53 aggregate wall seconds. The learned spectral direction has a clear short-budget advantage at the designed population-stationary start, which disappears after longer optimization and after standard sample pretraining/random initialization. Rotated nuisance coordinates reduce finite-sample direction identification. No-signal forced growth harms the population predictor; a heuristic holdout gate usually rejects it. These are constructive operation-identification results with sharply delimited optimization and learnability boundaries, not a universal neural splitting algorithm.

## Saved deliverables and exact commands

- `phase2/code/learning_neural_probe.py`: 3-dimensional Gaussian-input teacher/localized/linear-null actual neural training; original and exact-operation-aligned information probes.
- `phase2/code/learning_curvature_bridge.py`: explicit theory-linked tanh growth, finite samples, all-parameter training, individual event/parameter/resource records.
- `phase2/code/learning_check.py`: gradient finite differences, zero-perturbation identity and split Taylor checks.
- `phase2/code/plot_learning.py`, `learning_summarize.py`: saved-output figures, paired Student-t summaries and LaTeX tables.
- `phase2/results/learning_neural_exploratory4.json`, `learning_curvature_pilot4.json`: retained pilots.
- `phase2/results/learning_neural_probe32.json`: original expanded exploratory score results.
- `phase2/results/learning_neural_aligned32.json`: fresh seeds after aligned-probe audit correction.
- `phase2/results/learning_curvature_bridge64.json`: main actual-neural bridge results (16 MB, full learned parameters and event logs).
- `phase2/results/learning_implementation_checks.json`: implementation checks.
- `phase2/manuscript/experiments.tex`, generated learning tables and `phase2/figures/learning_*`: paper-ready protocol and results.

```
.venv/bin/python phase2/code/learning_neural_probe.py --seeds 32 --seed-base 17000 --presteps 300 --poststeps 150 --output learning_neural_probe32_rerun.json
.venv/bin/python phase2/code/learning_neural_probe.py --seeds 32 --seed-base 41000 --presteps 300 --poststeps 150 --output learning_neural_aligned32_rerun.json
.venv/bin/python phase2/code/learning_curvature_bridge.py --seeds 64 --ns 256,1024 --steps 30,300 --output learning_curvature_bridge64_rerun.json
.venv/bin/python phase2/code/learning_check.py
MPLCONFIGDIR=tmp/matplotlib .venv/bin/python phase2/code/plot_learning.py
```

The current probe code includes the additional aligned score, so rerunning the original seed range adds aligned-score fields while preserving the original sampled data and all original method predictions; it does not rewrite the preserved original JSON. All method-level risk outputs of the original algorithm remain reproducible. Student-t intervals concern independent seed-level paired outcomes. Validation gating uses a separate, explicitly heuristic 1.96-standard-error rule and has no claimed distribution-free guarantee.

## Material interpretation constraints

- Ordinary training/validation labels are IID Bernoulli samples. Bridge evaluation exactly enumerates a small finite input distribution after fitting. Probe evaluation only integrates labels exactly and uses 8192 Monte Carlo input draws.
- The probe's legacy raw field `population_oracle` is an optimistic sampled-input evaluation oracle: it selects and evaluates on the same 8192 evaluation inputs. It is neither exact population optimization nor an implementable selector.
- Reported parameter counts are per-model sizes. Gate training retains two branches and Adam state, so peak process memory is larger. Fixed-width compute comparisons are explicit operation-count proxies, not measured equal FLOPs.
- Information selection does not receive the population distribution; separate oracle baselines do. Post-training validation selection pays for all eight candidate fits.
- The observed benefit is specific to a designed initial checkpoint and short budget; it is not preserved through all pretraining/optimization regimes. No general entropy-based autonomous growth algorithm is supported.
