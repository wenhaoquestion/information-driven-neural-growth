# R04-F06 B1 SGD spectral clause: bounded handoff

Status: staged proof delta; independent source-fidelity review and parent integration required. This package does **not** promote F09-round4-B1 or change any source record, inventory, paper, or global declaration count.

## Exact source obligation

Source: `theory_line_20261011/round4/research/BIRTH_STEP_GEOMETRY.md`, SHA256 `f9a6f39c586259681092b7ec18ac80eda61c149e29a01cc2b5b16b9e65ac90d3`. This is byte-identical to the mechanism frozen source. The mathematical setting is lines 15–28; the missing SGD/spectral comparison is the entire paragraph at line 73. The paragraph asserts:

1. The frozen-old newborn SGD first-order loss-decrease coefficient is `||M v||_2^2` without clipping, and `alpha(v) ||M v||_2^2` with clipping.
2. For fixed Euclidean outgoing norm, a top right singular vector of the actual residual moment matrix maximizes the **unclipped** coefficient.

The package proves both parts. No claim is made that SVD maximizes a candidate-dependent clipped coefficient or the Adam coefficient. The comparison remains a first-order, same-batch, frozen-old statement.

## Source-to-model mapping

- `B` is the finite nonempty batch, so the inherited `residualMoment` divides by the actual batch cardinality N.
- `A` indexes all incoming coordinates of the newborn. For the source augmented matrix, instantiate `A = Fin d ⊕ Unit` and `X b = Sum.elim (rawInput b) (fun _ => 1)`. The last coordinate is therefore the trainable hidden bias. There is no exclusion of the bias row.
- `C` is the finite nonempty class index; `Y` supplies labels.
- `u`, `V`, `c` specify the actual old tanh network. They remain fixed along the derivative path.
- `residualMoment X Y u V c a k` is exactly mean `X[b,a] * (softmax(logits)[b,k] - onehot(Y[b])[k])`.
- `appendU u` inserts the zero incoming row at eta = 0 and moves only that row along `-eta Mv`; `appendV V` holds the newborn outgoing vector fixed. The loss is the existing genuine mean softmax cross-entropy `batchLoss`.
- `coefficient M v` is the explicit sum of squared coordinates of `Mv`; `coefficient_eq_norm` proves its identity with the Euclidean linear-map norm. No norm equivalence constant, changed mean scaling, or assumed loss surrogate occurs.

## Spectral proof and absence of circularity

`topSquared M` is defined as the supremum of squared gain over nonzero input vectors. `quotient_bddAbove` proves this supremum is bounded. `coefficient_le_top` proves the quadratic upper bound for **every** vector, including zero. `top_is_eigenvalue` applies the finite-dimensional symmetric Rayleigh theorem to the genuine adjoint Gram operator. `eigenvalue_le_top` proves every actual Gram eigenvalue is below that attained value. `exists_top_direction` normalizes an actual eigenvector and includes the zero-map case.

A top right singular direction is characterized conventionally as a unit eigenvector of `M^T M` for its greatest eigenvalue. The proof uses exactly this characterization: `gram_eq_transpose` identifies the adjoint Gram with the real transpose product, while `top_is_eigenvalue` and `eigenvalue_le_top` identify the greatest eigenvalue. Optimality is therefore proved from the eigen-equation; it is not a premise disguised as a singular-vector definition.

`top_direction_maximizes` and `matrix_top_direction_maximizes` hold for **any** such unit eigenvector, every real scale r, and every competing outgoing vector of norm `|r|`. `source_sgd_spectral_maximum` additionally gives an existent such direction, its genuine CE derivative `-topSquared(M) * r^2`, and the all-candidate comparison in one actual-model statement.

## Declaration disposition

- `newborn_sgd_derivative`: exact arbitrary finite-block CE derivative, with a scalar alpha fixed for the candidate path. Applying it with the candidate-specific clipping multiplier gives the clipped source formula.
- `single_newborn_sgd_derivative`: same formula for the one-neuron source path; alpha = 1 gives the unclipped formula.
- `coefficient_eq_norm`, `gram_eq_transpose`: model/matrix bridges.
- `matrix_top_direction_maximizes`: arbitrary top right singular direction solves the fixed-norm objective.
- `source_sgd_spectral_maximum`: actual residual moment, singular direction existence, actual CE derivative, and universal fixed-norm domination.
- Remaining declarations are proof dependencies, not additional original source theorems.

There are 13 theorem/lemma declarations and 2 definitions in this package, serving **one missing original B1 clause**. Existing Adam first-update, block, clipping, support-count and limit obligations remain in the previously accepted `BirthStep.lean`; this delta does not replace their review. Full-parent completion remains the parent's review decision.

## Validation and resource scope

Pinned local Lean 4.34.1 and pinned local mathlib, no dependency rebuild, one compiler process/thread at a time in assigned slot #1. The strict source compile and independent compiler type/axiom export both pass with warnings treated as errors. All 15 declarations report only `propext`, `Classical.choice`, and `Quot.sound`; no `sorryAx` or project axiom is used. All failed incremental checks and receipts remain in this directory. The type export recompiles the identical source text in `Audit.lean` and appends only `#check`/`#print axioms` commands.

The source, audit export, exact local project dependency hashes, raw command logs, exit codes, wall times, and frozen manifest are supplied here. A fresh same-kernel replay receipt is supplied separately when complete; it is not a second independent kernel.

No model training, data fitting, paid compute, registry write, existing-module write, source-file write, or manuscript modification was performed.

## Parent next action

Have an independent reviewer inspect the source paragraph, all candidate quantifiers and type exports. On acceptance, integrate the new module under the parent's sole ownership, replay the integrated checkpoint, and decide whether the combined previously accepted BirthStep results plus this missing clause justify a B1 source-record promotion. Do not count this local package alone as full-project coverage or a completed semantic denominator.
