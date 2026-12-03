# Independent review of the activation-observation theorem and neural code

Date: 2026-09-13. Reviewer: baseline/adversarial subagent. Reviewed `phase2/manuscript/activation_observation.tex` in full after it was written, independently of its proof author. Reviewed the implementations `learning_neural_probe.py`, `learning_curvature_bridge.py`, `learning_check.py`, and `learning_summarize.py` as present at review time. This review also caused an additional operation-aligned information-score experiment; its final findings remain owned by the learner and lead author.

## Proof outcome

No mathematical correction is required in the reviewed version.

### Parameter local minimum

The change of coordinates `r=c+a tanh(b)` is invertible in `c`. For every nearby `a,b`, the derivatives in `r,w` vanish at `r=w=0` by marginal label balance and sign symmetry. The stated Hessian has `rr=1/4`, vanishing mixed terms, and `ww=a² tanh'(b)² I/8 + a tanh''(b) diag(−s eta/2,s eta/2)`. The strict bound on `eta` makes it uniformly positive in a sufficiently small product neighborhood. Taylor integration at fixed `a,b` then proves local minimality in all original parameters despite the neutral `a,b` directions. This avoids an insufficient proof that only froze all but incoming weights.

The information expressions are correct and finite. The proposition uses nonzero bias; the source-label law has full support. Identical observation laws include the residual, so the obstruction is stronger than an unsupervised label-free observation restriction, but still excludes presynaptic geometry.

### Exact nonlinear split obstruction

The tanh addition formula gives the stated `d(t)`. For finite `t>0`, its denominator is positive and `0<d(t)<tanh(b0)`. Substituting the logit `−d_j` into logistic risk gives the sign in the displayed task term correctly. Averaging the two task risks cancels that term, leaving a nonnegative sum of `log cosh`. Since the complete allowed observations have identical law, the selected split distribution is common across tasks; this handles randomized, sample-based choices of both direction and radius. No interchange of a maximum and expectation is used incorrectly.

The paired second-moment matrix has entries `−s eta/2,s eta/2`. The selected axis sign is correct for `tanh''(b0)<0`. The gain inequality follows from `log cosh(u)<=u²/2`, yielding strict gain under `0<d(epsilon)<8 eta`. The finite-radius condition is sufficient; it is not falsely called necessary.

### Finite-sample upper and lower bounds

Each `U_i` is `±1/2` with mean `s eta`; its interval length is one. The exponent `−2n eta²` is correct. Including the tie event in the error upper bound handles any fixed tie convention.

Strict descent requires `s(d2−d1)>0`, so the selected operation defines a test with error at most the descent failure probability. The Hellinger affinity of one full pair is `sqrt(1−4 eta²)`; product affinity and the total-variation bound yield average testing error at least `(1−4 eta²)^n/4`. The displayed necessary sample size and its `3/(16 eta²)` lower simplification for `eta<=1/4` are correct. The proof remains applicable to independent controller randomization and never assumes oracle task knowledge.

### Scope conditions to preserve during integration

- The immediate-operation theorem does not cover later task-specific retraining or probing with full inputs.
- Population loss after sampled training is different from fitting on the population law.
- Presynaptic input is excluded only for the activation-summary controller. The result is not a universal impossibility of local neuronal learning.
- Split curvature and the covariance specialization are inherited from splitting-steepest-descent theory; the new claim is the explicit observation separation, not that algorithm.
- The theorem shows necessary/sufficient sample *order* for identifying a helpful operation on this two-task family; it does not characterize the sample complexity of arbitrary neural growth.

## Code and raw-result checks actually run

Command: `.venv/bin/python phase2/code/audit_learning.py`.

Output: `phase2/results/audit_learning.json`.

The reviewer implemented direct logistic risk independently of the learner's forward/loss functions, finite-differenced it, and reconstructed a first Adam update. Parameter discrepancies are at floating-point rounding scale. A nonstationary one-unit split has direct risk change `−7.225946174749254e−9` versus quadratic prediction `−7.225946682839861e−9` at radius `.0003`. Zero-radius duplication preserves the function. Five saved runs, one from every regime at seed 27100, training size 256 and 30 post updates, were rerun and agree exactly on the checked risks, immediate effects, validation gains, and gate outcomes. The learner also has its own raw gradient finite-difference checker. These checks establish implementation consistency, not general optimization correctness.

Separate independent witness checks and Phase I reproduction are documented in `baseline_audit.md`.

## Information access and comparison audit

No direct population-label leak was found in the learned spectral or random controllers. Exact population arrays enter evaluation, the explicitly separate oracle, and reported geometry/alignment diagnostics. The actual spectral score uses sampled training labels. Validation labels are independent of training labels. The oracle does not alter the trained controller's direction or random-number sequence.

Spectral and random growth share the same trained parent, training examples, perturbation radius, final width, Adam settings, and post-growth updates. This is the strongest matched comparison for the value of direction selection. Allowing all parameters to train afterward is correctly implemented. Unchanged-width continuation and a randomly initialized fixed-width model provide distinct comparisons; none should be collapsed into a claim of identical initialization, capacity, and compute simultaneously.

Fixed-width compute matching is a parameter-update proxy. It excludes spectral matrix formation and eigendecomposition, and is not measured FLOP matching. The validation gate trains both a continuation branch and a growth branch and consumes a held-out sample. Gate comparisons with ungated continuation or a fixed network therefore spend more computation. The largest-single-model parameter count is not the total memory of retained models, candidate branches, and Adam states; the field named `final_and_peak_parameters` should be described as model-size accounting rather than complete execution peak memory.

The exploratory probe fits all candidate continuations to obtain diagnostics and the trained-validation comparator. A hypothetical information or random selector only needs its selected continuation, but the actual research job paid for all candidate fits. Both quantities should be disclosed. The candidate validation selector enjoys extra candidate training, and its improvement cannot be attributed to information scoring.

The probe's purported `population_oracle` chooses the best candidate on the same held-out Monte Carlo input sample used for reporting its risk. Conditional label risk is integrated exactly, but the input expectation is sampled. It is an optimistic sampled-input evaluation oracle, not an exact global population optimizer. This is acceptable as a labeled diagnostic.

## Material objection and resulting additional experiment

The original CMI and entropy scores use bins of the antisymmetric child-feature contrast

`tanh(a+delta x·v)−tanh(a−delta x·v)`.

The actually installed positive symmetric split instead changes the logit through a weighted symmetric average, whose leading displacement is second order. Therefore the original result tests a particular feature-information proxy, not every entropy or CMI structural rule. Its `activation_entropy` name must mean the entropy of that candidate feature contrast, not entropy of the original neuron's activation.

The reviewer raised this before final integration. The learner accepted the objection and initiated an independent fresh-seed run using quantile bins of the exact initial logit deformation, conditioned on the same quantized current prediction. The old failed proxy and its data remain preserved. The aligned follow-up is the appropriate experiment to distinguish proxy/operation mismatch from a broad rejection of information-based structural decisions. Its own limitations remain: binned plug-in CMI, chosen conditional variable, finite candidate set, specified synthetic teachers, and sampled controller information.

## Assessment

The proof package is internally coherent. The implemented bridge genuinely trains actual neural weights and tests a controller with finite observations. It is evidence about a tightly specified operation and diagnostics, not a successful general autonomous architecture learner. The main scientific risk is overinterpretation in the abstract or Chinese explanation, especially confusing activation-summary blindness with all local learning, or confusing a proxy score's failure with failure of information as a structural resource.
