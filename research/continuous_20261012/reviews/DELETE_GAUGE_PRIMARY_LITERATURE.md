# Primary-source positioning of the deletion-translation result

Task: DELETE-GAUGE-LITERATURE-01  
Read date: 2026-10-15  
Disposition: **Conservative positioning supported; literature priority unresolved.** This is a source and literature review. It grants no formal proof credit, execution permission, experimental success, or new experimental arm.

## Conclusion

Position DG1–DG4 as a concrete limitation of the project's raw outgoing-norm deletion selector under its specified recovery protocol. The central statement is that the selector depends on the parameter representation even when the **entire fixed-ID immediate and finite-horizon paired-recovery CE vector** is unchanged. Softmax translation symmetry and general objections to interpreting unnormalized parameter magnitude as functional importance have clear precedents. The useful project contribution is the explicit connection between this symmetry, the actual optimizer state and deletion operation, and a strict valid-state selector witness.

The inspected passages reveal no direct contradiction with the project statement under its stated assumptions. They also do not establish that this precise combination is previously unpublished. A five-paper targeted reading cannot support a priority or absence claim.

## Local evidence and domain

The review binds these exact source bytes, read without importing or executing their referenced programs:

| Local source | SHA-256 |
| --- | --- |
| `theory_line_20261011/round4/deletion_gauge/PROOF_NOTE.md` | `cdb695cc306bc89e3ddcf26789727ee7538e8ec0211488ef1c607cb36dd14b86` |
| `theory_line_20261011/round4/deletion_gauge/SOURCE_INTERFACE.md` | `42e27b49ec0f20c3911e6f9cac814fb6807dfd3f0ad29a969d4e472aacf8d8e3` |

The proof note's lines 7–21 specify a six-class tanh/softmax-CE model, independent real coordinate arrays, valid moments and ages, a fixed finite common minibatch sequence, and no intervening structure edits, regularization, weight decay, or state-dependent stopping. The transformation is V → V + a1₆ᵀ, with all optimizer fields and metadata unchanged. The natural-counter result covers each finite horizon; literal source counters require `step_initial + K <= 2^63-1`. [Local proof, §§1–2](../../../theory_line_20261011/round4/deletion_gauge/PROOF_NOTE.md)

DG2 preserves stable IDs through physical deletion, slices the corresponding parameter and optimizer state, and compares each deleted branch against a separately continued full branch using common prescribed batches. This defines a vector indexed by fixed IDs. It does not identify immediate effects with recovered effects, nor equate different IDs' effects. The specified development endpoint is 50 updates; the result is not restricted to that horizon. [Local proof, §3, lines 62–89](../../../theory_line_20261011/round4/deletion_gauge/PROOF_NOTE.md)

DG3 supplies eight active units and strict raw-norm minima changing from ID 0 to ID 1 after a class-common translation. It also demonstrates unequal immediate effects for these two IDs. The recovered vector is invariant, but its signs, ordering, numerical values and gate outcomes are not established by this witness. The supplied valid state is not claimed to be reached by the frozen initialization and training history. DG4 establishes centered-norm invariance only; it supplies no usefulness-prediction theorem. [Local proof, §§4–5](../../../theory_line_20261011/round4/deletion_gauge/PROOF_NOTE.md)

## Five primary papers and exact relation

### 1. Kunin et al., *Neural Mechanics: symmetry and broken conservation laws in deep learning dynamics* (2021)

The full text's §3 explicitly gives softmax translation symmetry: adding a common constant to any column of the classifier weight matrix or to its bias leaves softmax output unchanged. Equations (3)–(4) give gradient orthogonality and a Hessian null direction. Their classifier columns correspond to the project's outgoing rows after transposing the matrix convention. This is direct prior coverage of DG1's underlying parameter symmetry. Section 4 derives conservation under gradient flow; subsequent sections discuss modified dynamics. [Primary full text, §3 and §4](https://arxiv.org/html/2012.04728)

The project's ordinary-Adam paired-trajectory argument must be stated separately. Constancy of the difference between two translated trajectories is different from conservation of the class-common component along one trajectory. DG1 correctly avoids assuming that coordinatewise Adam updates sum to zero across classes. This distinction prevents a misleading claim that every optimizer inherits the gradient-flow conservation law.

### 2. Ye, Lu, Lin and Wang, *Rethinking the Smaller-Norm-Less-Informative Assumption in Channel Pruning of Convolution Layers* (ICLR 2018)

Section 3's deep-linear example rescales alternating layers by reciprocal factors, preserving the computed function while arbitrarily reducing selected norm penalties. The section also examines normalization-related scale ambiguity. Thus, the broad criticism that parameter magnitude can reflect representation rather than informativeness is already explicit in pruning research. The exact deep-linear example is sufficient here; no universal finite-epsilon batch-normalization invariance is needed. [Primary full text, §3, pp. 3–4](https://arxiv.org/pdf/1802.00124)

DG3 complements that criticism with a strict selector change in this particular tanh classifier, while DG1–DG2 retain fixed-ID recovery endpoints. Ye et al.'s proposed pruning procedure does not, by itself, validate the project's centered norm as a contribution estimator. The present report draws no such recommendation.

### 3. Dinh, Pascanu, Bengio and Bengio, *Sharp Minima Can Generalize For Deep Nets* (2017)

Definition 5 uses positive-homogeneous rescaling Tα(θ₁, θ₂) = (αθ₁, α⁻¹θ₂). Theorem 3 gives the corresponding gradient/Hessian transformation, and Theorem 4 shows that a functionally equivalent representation can have arbitrarily large Hessian spectral norm under its assumptions. This is relevant precedent for questioning parameter-space diagnostics through function-preserving transformations, although the diagnostic studied there is sharpness. [Primary full text, §§3–4](https://arxiv.org/pdf/1703.04933)

The mathematical distinction matters: rescaling changes gradient coordinates through a nontrivial Jacobian; the project's additive translation has identity derivative and preserves all gradient coordinates. Function equivalence alone therefore cannot be used to import DG1's ordinary-Adam trajectory identity from a rescaling argument.

### 4. Kingma and Ba, *Adam: A Method for Stochastic Optimization* (ICLR 2015)

Algorithm 1 specifies first- and second-moment recurrences, bias correction and the coordinatewise parameter update. Reading those equations shows that identical gradient sequences with matched moment states and counters yield identical updates. This is the optimizer-level inference used in DG1; it is not a claim of general reparameterization invariance of Adam. [Primary full text, Algorithm 1, p. 2](https://arxiv.org/pdf/1412.6980)

The original algorithm uses a global iteration counter. The project's coordinate ages, global gradient clipping and physical deletion require the local source bridge and induction. Matched ages and moments are premises, not consequences of matching predictions. Nothing in this citation substitutes for formal verification of those additions.

### 5. Renda, Frankle and Carbin, *Comparing Rewinding and Fine-tuning in Neural Network Pruning* (ICLR 2020)

Section 2.3 defines three distinct retraining operators: fine-tuning from final weights with the final learning rate, weight rewinding, and learning-rate rewinding. Its formulas explicitly vary initialization, schedule and retraining duration. Section 4 compares accuracy at matched retraining-epoch costs. This supports treating a post-pruning result as conditional on its recovery procedure and budget. [Primary full text, §§2.3 and 4](https://arxiv.org/html/2003.02389)

DG2 instead concerns exact equality between translated states for one fixed recovery operator and stable-ID deletion vector, with a continued full-model reference. It does not transfer the paper's empirical rankings to the project's controller. Equal update counts are also insufficient to establish equal FLOPs across full and deleted branches. Empirical effectiveness of magnitude pruning in the paper is compatible with a valid-state counterexample to a universal representation-independent interpretation of magnitude.

## What the comparison supports

- **Overlap:** the softmax gauge itself and the general magnitude/reparameterization concern have direct precedents. They should be acknowledged where introduced.
- **Specific complement:** the local result connects a class-common outgoing translation to the unchanged full gradient, matched optimizer memory and coordinate ages, a fixed-ID physical deletion map, and the complete finite-horizon paired CE vector. Its explicit eight-active-unit witness changes the norm selector strictly.
- **Conflict boundary:** claiming that raw outgoing norm uniquely reflects intrinsic fixed-ID recovery utility over all valid states would conflict with DG3. A heuristic's usefulness on a particular trained-state distribution is a different empirical question; DG3 does not refute it.
- **Unresolved reachability and implementation:** arbitrary valid states are the proved domain. Frozen-seed reachability, finite-precision behavior, practical incidence and acceptance thresholds remain outside this result. Whole-controller equivariance also remains outside the claim because proposal scales, ranking tolerances and selected actions may depend on raw parameters.
- **Centered norm:** invariance is an algebraic diagnostic property. No claim that it predicts utility, improves deletion, or deserves a new arm follows.

These points describe the local theorem's scope. They do not establish a literature priority claim or a successful autonomous-growth method.

## Conservative manuscript wording

> Softmax classifier parameters admit class-common translations, an established loss symmetry [Kunin et al.](https://arxiv.org/html/2012.04728). Parameter-representation concerns also arise in magnitude-based pruning [Ye et al.](https://arxiv.org/pdf/1802.00124). We specialize this issue to the specified tanh classifier and fixed deletion-recovery protocol. Over valid real-arithmetic states with matched optimizer memory and coordinate ages, the translation preserves every fixed-ID immediate and finite-horizon paired-recovery cross-entropy effect under the prescribed clipped-Adam updates. Nevertheless, an explicit state with eight active units changes the minimum-raw-outgoing-norm deletion ID strictly. This establishes representation dependence of that selector on the stated domain. It does not establish the frequency of the phenomenon along trained trajectories or the predictive value of centered norm.

This is suggested research prose only. No manuscript or registry was edited.

## Search and review boundary

The targeted searches combined: “Neural Mechanics softmax translation Adam”; “Rethinking the Smaller-Norm-Less-Informative”; “Comparing Rewinding and Fine-tuning pruning”; and “softmax translation Adam symmetry pruning weights magnitude”. Five primary research full texts were used; no blog, survey summary, search snippet or abstract alone supplies an evidentiary claim above. Relevant definitions, equations, assumptions and method sections were read. This was not an exhaustive survey or a review of every appendix. The accessible arXiv HTML supplied Renda et al.'s full method text after a PDF access failure.

Observed CONTROL snapshot SHA-256 was `d883f566751c4a78169c99795dfcff693f49269363e5d7848751d7065f405a63`, updated 2026-10-15T07:10:40.895130+00:00: prior STOP03 was retired by explicit RESUME03; STOP and STOP.json were absent. Formal integration remains queued behind the active F08 work. The source interface records both global gates as unmet. This review adds positioning evidence only; it neither closes those gates nor requests a new experiment.

