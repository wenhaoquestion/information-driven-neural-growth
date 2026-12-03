# Fixed-subspace birth orientation: prior art and project value

R04-T01 bounded follow-up to `HB01_NEXT_THEORY_QUESTION.md`. Prepared 2026-10-12 local time. Active CONTROL and absent STOP were checked. Only this report was written; no diagnostic, training, pilot output or test data was accessed. The literature search was targeted, not exhaustive.

**Disposition: useful as a small project-specific control, with direct mathematical prior art.** The extension removes a confound that the existing single-unit comparison leaves open: the outgoing subspace and initial global clipping are fixed, so inherited coordinates make exactly the same first Adam update across candidates. It is worth recording as a scoped block-orientation lemma and, if supplied separately, a valid CE witness. The scalar calculation alone does not justify a new experiment, optimizer, proposal-search rule or learning-performance claim. No novelty is claimed.

## Closest inspected primary results

### Direct finite-epsilon first-step overlap

Devender Singh, [*The Loss Does Not See the Basis, but Adam Does*](https://arxiv.org/html/2608.05136v1), arXiv:2608.05136v1, 5 August 2026. Inspected §3/Definition 3.1, Proposition 4.4, and Appendix B.4–B.5. For a factored objective `L(U,V)=f(UVᵀ)`, simultaneous right rotations preserve the represented matrix. Proposition 4.4 gives the exact fresh-state, bias-corrected Adam map `Dε(G)=G/(|G|+ε)` and its defect `E_Q(G)=Dε(GQ)Qᵀ−Dε(G)`. It expands the resulting first-step product difference and supplies a two-coordinate 45-degree example with positive epsilon. Appendix B.5 proves the identity directly from zero moments and bias correction.

This is direct precedent for both the mechanism and finite-epsilon witness strategy. Its bilinear gauge is global; a tanh birth has the corresponding linearized structure at zero incoming weights, but not that global gauge. I did not audit its experiments, code, or broader implicit-bias claims. It is an arXiv preprint; the elementary identity can be checked independently of those claims.

### Earlier rotation-equivariance and first-step sign precedent

Selena Ling, Nicholas Sharp and Alec Jacobson, [*VectorAdam for Rotation Equivariant Geometry Optimization*](https://www.dgp.toronto.edu/~zling/vector-adam/vectoradam.pdf), NeurIPS 2022. Inspected §3, Eqs. (2)–(3), §4/Algorithm 1, and §4.1/Proposition 1 with its proof. The paper explicitly derives Adam's fresh first step and explains its coordinate-direction bias. Its vectorwise second-moment replacement uses squared vector norm; Proposition 1 proves the resulting state/update rotation equivariance.

This establishes the general coordinate-dependence issue and a standard vectorwise alternative. It does not study new tanh neurons, a fixed GradMax birth span, or this controller's inherited global clipping. Replacing the optimizer by VectorAdam would be a different intervention and is not proposed here.

Tianyue H. Zhang et al., [*Understanding Adam Requires Better Rotation Dependent Assumptions*](https://arxiv.org/html/2410.19964v3), NeurIPS 2025/arXiv v3 dated 6 November 2025. Inspected §2.1–2.2, §3.2 and Appendix D/Algorithm 5. It contrasts SGD-momentum rotation equivariance with Adam and implements rotations of gradients followed by inverse rotations of updates, including full-rank SVD coordinates. These are direct precedents for basis choice as an optimizer-control variable. Its trained-transformer findings do not imply that an L1-increasing newborn orientation helps this project or that a particular SVD basis is universally inferior.

### The block L1 objective is classical maximum-projection L1-PCA

Panos P. Markopoulos, George N. Karystinos and Dimitris A. Pados, [*Optimal Algorithms for L1-subspace Signal Processing*](https://arxiv.org/pdf/1405.6785), IEEE TSP 2014, DOI [10.1109/TSP.2014.2338077](https://doi.org/10.1109/TSP.2014.2338077). Inspected §II/Eq. (9), §IV.A/Proposition 4 and its proof, Eqs. (43)–(47), and §IV.B/Eqs. (48)–(50).

Their maximum-projection criterion is `max_{RᵀR=I} ||XᵀR||₁`, where the norm sums absolute entries. Set `X=Gᵀ`, with ambient dimension and component count both equal to the birth-block width: this is precisely `max_{QᵀQ=I} ||GQ||₁`. Proposition 4 relates it to binary nuclear-norm maximization; §IV.B also records an existing sign/orthogonal-Procrustes iteration and explicitly denies global optimality of that iteration. Thus a block sign/SVD rotation method would not be a new L1-PCA algorithm. This exact identification concerns the zero-epsilon objective; the positive-epsilon Adam coefficient is different. The earlier Kwak 2008 rank-one attribution remains appropriate for the existing single-unit heuristic, but is not the complete block prior art.

### GradMax relationship

Evci et al., [*GradMax: Growing Neural Networks using Gradient Information*](https://arxiv.org/html/2201.05125v3), ICLR 2022. Reinspected §3/Eqs. (5), (8)–(12) and the accompanying GD motivation; optimizer details were already inspected in `PRIOR_ART_OPTIMIZER_CONJUGACY.md`. It uses zero incoming/nonzero outgoing birth, zero outgoing gradient at insertion, and a squared Frobenius incoming-gradient objective. Orthogonal right rotation leaves that objective unchanged. A contrast between two bases therefore demonstrates that equal objective value does not determine the fresh Adam response. It does not refute the stated Frobenius objective or turn that paper's GD motivation into an Adam guarantee. The project should call the comparison a basis intervention within its SVD proposal span, not a new proof that GradMax itself optimizes the wrong stated problem.

## What is actually held fixed

The following are elementary deductions for this project's specified birth, not claims taken from a source theorem. Write outgoing columns as `V∈R^{C×k}`, with `VᵀV=s²I` for common scale `s>0`; incoming weights and biases are zero. Let `M=[X,1]ᵀ(P−Y)/N`, `G=MV`, and replace `V` by `VQ` for `QᵀQ=I`.

Width, span, rank, per-column norm, outgoing Gram, projector `VVᵀ`, outgoing Frobenius norm, and initial logits are unchanged. The incoming gradient becomes `GQ`, so its Frobenius norm is unchanged. Old raw gradients are identical; new outgoing gradients vanish. Therefore the full ordinary global clipping norm and multiplier `α` are identical. The column-norm/Gram assertions require the common-scale orthogonality assumption; arbitrary unequal columns do not have these invariances.

With the same inherited old parameters, moments and ages, all old first-step Adam updates are consequently identical, even when their moments are nonzero. New outgoing updates are zero because their states are fresh. Thus any difference of full first-order loss coefficients comes entirely from

`Fδ(GQ)=Σ_{a,j}(GQ)_{aj}²/(|(GQ)_{aj}|+δ)`, with common `δ=ε/α>0`.

The coordinator's two-dimensional example is algebraically correct. For `G=diag(2,1)` (and any extra zero rows), a 45-degree rotation gives

`Fδ(G)=4/(2+δ)+1/(1+δ)`,

`Fδ(GQ)=4/(√2+δ)+1/(1/√2+δ)>Fδ(G)`.

The latter has the same squared Frobenius norm 5 and approaches `3√2` instead of 3 as `δ→0`. At exactly zero epsilon, define zero-coordinate score terms by continuous extension; raw Adam's `0/0` update requires a convention. The actual controller has positive epsilon, so that ambiguity is absent.

The newborn tangent image is unchanged too: first-order logit perturbations are `[X,1] ΔU Vᵀ`, and `ΔU→ΔUQ`, `V→VQ` gives the same perturbation. This orthogonal coordinate change also preserves the Euclidean tangent kernel. Consequently the comparison isolates orientation beyond width, output subspace and initial Euclidean tangent geometry. That is the concrete additional value over changing a single outgoing direction to a different one-dimensional subspace.

## Limits and stopping point

For tanh, generally `tanh(AQ)Qᵀ≠tanh(A)`. Equal birth function and tangent image therefore do not establish equal nonlinear function classes, future functions, later clipping or trajectories. Even ordinary SGD's finite nonlinear steps need not be identical under this substitution. This control concerns the birth-local Adam response, not a null intervention for an entire training path; the duplication conjugacy remains the separate path-preserving control.

The existing three-class construction can realize the two-column gradient by choosing `V=[q1,q2]`; that checks applicability of the displayed calculation. An actual finite-step CE ordering still needs its own block remainder argument. The previous single-unit finite-eta lower bound cannot simply be relabeled as the block bound. Extending by `Q₂⊕I` or adding zero-gradient coordinates merely embeds the two-dimensional example. A claim about genuine 4/5/8-unit behavior requires an admissible class dimension, actual block/scale constraints, shared clipping and an explicit non-padding question; the three-class example supplies only two class-centered orthonormal directions.

The narrow written control is enough to resolve the present conceptual question. No diagnostic is needed to reconfirm generic rotational noninvariance. A later already-exposed-state diagnostic would need a concrete unanswered implementation or magnitude question and a fixed protocol. Nothing here supports a new arm in the frozen pilot, future-refit or gate ranking, universal usefulness, or total-budget advantage.

### Assessment of the proposed bounded source check

**Conditional GO after the pending pretest review/handoff, for source fidelity only.** The specifically proposed check—four already-exposed states, actual 4/8-column SVD blocks, one fixed normalized Hadamard rotation, thresholds 5/.02, and rates `1e-6`/inherited—adds a meaningful check absent from the earlier single-unit run. Its primary assertions should be equal initial logits, outgoing scale/span, full raw gradient norm and clipping, and identical first updates of every inherited coordinate despite its nonzero state. It should also verify the exact newborn block coefficient and the cancellation of old contributions in the difference of full first-order scores. Retain every finite-step CE reversal and all declared work; no direction tuning, random restarts, holdout access or arm adoption follows.

Full inherited Adam suffices for those assertions; an additional birth-only grid is unnecessary. Two widths × two orientations × two thresholds × two rates × four states gives 64 one-step records if this full-only design is used. The actual code stores outgoing vectors as rows, `out=Vᵀ`, so the column-convention rotation `VQ` becomes `Qᵀ out`. Preserve the common scale rather than renormalizing columns using outcomes.

There is one naming boundary: `adaptive.py:proposal` computes the SVD on its supplied `x,y`. If the check passes a fixed diagnostic minibatch rather than the original proposal population, describe it as the **production proposal recipe on that minibatch**, not a reconstruction of historically selected directions. Whichever population is chosen must be fixed before the run and fully charged. This bounded source check is useful because it can falsify the claimed implementation bridge; merely reporting that Hadamard changes the L1 coefficient would be redundant with the written calculation.

## Review delta and provenance

The earlier mechanism summary audit concerned SHA-256 `76fe53618527383850f0802ca05c6d79bb97a102530a4a7e6c27a8798392305f`. That exact version is preserved at `snapshots/MECHANISM_RESULTS_reviewed_v1.md`. I checked the replacement summary, SHA-256 `f4a3b8fbda4dd505a8e28669a2eac2912434e9f79f8f47443fa854fefcc7d943`: it defines the support count, adds direct Kwak attribution, specifies inherited rates for 4/8, and rounds the two upper bounds outward. Those four findings are resolved; the original review remains intact.

The coordinator question SHA-256 is `96465614f47535ed760b8bd811a3a7da53372e7e2469dcdc85e9eec982ae50ae`. Primary sections named above were actually opened and read. The reduced-rank L1-PCA paper surfaced as a lead but was not read and is not relied upon. No cited source code or experimental outcome was independently reproduced. Versioned arXiv URLs identify inspected text; no downloaded-paper byte hashes are asserted. This report's own hash is returned separately.
