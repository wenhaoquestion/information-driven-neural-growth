# B2 arbitrary-outgoing-vector Hessian and remainder: checked staged handoff

Status: the new module passes strict compilation and complete type/axiom export. The parent must independently review source fidelity, integrate, replay, and decide source-record status. This worker changes no shared registry, audit, paper, or verification count.

## Original statement and mapping

`F09-round4-B2` is the entire B2 section of the frozen `BIRTH_STEP_GEOMETRY.md` (copied here byte-identically to both the live source and accepted mechanism source). The theorem concerns arbitrary fixed outgoing v, arbitrary old logits Z, every nonempty finite batch, all augmented incoming coordinates, and every eta>=0. It does not assume an orthogonal output frame, centered v, nonzero class range, a positive learning step, or realizability of Z by an old network. Class-constant v and eta=0 remain admitted.

The new module's `euclideanLoss` is **definitionally the actual FrozenBirthLoss.loss with a Unit newborn index**, viewed on EuclideanSpace over every incoming coordinate. `euclideanLoss_eq_mean` proves exact equality to the example mean. For the hidden bias, instantiate the incoming index with the original input indices plus Unit and set that coordinate of X to one. Z and v are fixed along all derivatives.

## Derivation coverage

1. `exampleLoss_hasFDerivAt` derives the true first Fréchet derivative by composing the actual tanh/CE scalar loss with the input inner product. `exampleLoss_fderiv_hasFDerivAt` differentiates that derivative; `exampleLoss_hessian` identifies the actual second Fréchet derivative with the scalar curvature times x xᵀ as a continuous bilinear form.
2. The scalar `FrozenBirthRemainder.curvature` expands exactly to variance(p,v)*(1-tanh(a)^2)^2 + (mean(p,v)-v_y)*(-2*tanh(a)*(1-tanh(a)^2)), where p is the actual softmax of Z+tanh(a)*v. Thus the Hessian coefficient is the original CE variance term plus the residual/tanh second-derivative term; it is not an assumed Hessian bound or a surrogate loss.
3. `rankOneBilinear_operator` relates the bilinear representation to the actual rank-one linear operator. `rankOneBilinear_norm` and `rankOne_operator_norm` prove the exact norm ||x||^2, also for x=0.
4. `exampleLoss_hessian_norm` uses the already checked finite-distribution range bound, residual mean-label bound, and tanh derivative bounds for arbitrary v. `meanLoss_hessian` differentiates the genuine finite mean, and `meanLoss_hessian_norm` bounds its operator norm by the mean input squared norm times D(v)^2/4+4D(v)/(3sqrt(3)). No dimension or frame restriction is introduced.
5. `frozenLoss_hessian_norm` transports that result to the actual source model at **every** Euclidean incoming u. `newborn_adam_full_B2` packages this uniform Hessian bound with the exact B5 finite-step conclusion for positive epsilon/alpha and every nonnegative eta.
6. The finite-step component is the existing checked `FrozenBirthRemainder.newborn_adam_remainder`, whose scalar Taylor argument and actual loss equality are already established and whose quantified eta is actually arbitrary real. The exact supremum/attainment of |tanh''| is the already checked `TanhSharpness.tanh_second_sup` and `tanh_second_bound_attained`, imported without modification. This delta closes the previously identified arbitrary-v Hessian and rank-one bridge; it does not award extra credit for repeating those prior components.

## Verification and evidence

There are21 scoped declarations:4 definitions and17 theorems, serving one original B2 source record. Strict source compilation passed at080615Z, exit0,10.089050708 seconds. The complete copied-source type/axiom export passed at080757Z, exit0,16.639553083 seconds. All21 declarations use only propext, Classical.choice, Quot.sound. No sorry or project axiom is used.

`project_dependency_hashes.json` records19 exact local source hashes, all unchanged after the successful audit. The pinned toolchain is Lean4.34.1; existing pinned dependencies were used without rebuilding. Slot#2 ran one compiler worker/thread at a time. All failures, logs, timings, source versions and successful receipts are retained. The first failed command used an unsupported lean --wfail flag; the driver was corrected to -DwarningAsError=true and all subsequent successful checks are strict. The later norm_sum_le elaboration failure was repaired by giving its finite set and summand explicitly; no mathematical claim was weakened.

This is same-kernel source checking, not a second independent kernel. No training, paid compute, dependency rebuild, old-process termination, source-theory change, shared status change or manuscript export occurred. Compiler slot#2 is released.

## Parent next action

Independently inspect the statement and exported quantifiers; integrate the new module, run the normal unified types/axioms/dependency checks and fresh replay, and decide whether B2 can be promoted. Preserve the complete-source denominator gap and all unrelated open records. The accompanying B1 review gives a small fixed-logits-domain follow-up for the other worker.
