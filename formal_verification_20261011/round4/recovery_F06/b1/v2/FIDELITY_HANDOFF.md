# R04-F06 B1 SGD spectral clause: final V2 handoff

Status: strict compilation and compiler type/axiom export passed; independent wrapper review and parent unified integration/replay remain required. No canonical record or total was changed by this worker.

## Final source identity and scope

`lean/Project/BirthSGDSpectral.lean`, SHA256 `7d183ff0c1fcc797a6bdb7105ab095d6ef2e940781dc334799ed76b73a3a9488`, closes the missing paragraph at line 73 of `BIRTH_STEP_GEOMETRY.md` on its literal arbitrary-fixed-logit domain. The original source SHA256 is `f9a6f39c586259681092b7ec18ac80eda61c149e29a01cc2b5b16b9e65ac90d3`, identical to the prior mechanism freeze.

V1 is preserved at `../v1_checkpoint/MANIFEST.json`, SHA256 `7419a81f838fb17d634a5c641043fa7e35fdb32b67ba352e5a5a014fd1289ff1`. Its generic spectral mathematics was correct, but its last CE wrapper parameterized old logits through a network. The independent reviewer identified that as narrower than the source's arbitrary Z₀. The V1 caveat is explicit in its frozen bundle; V1 alone must not be credited as literal full-domain completion.

V2 retains every V1 proof and adds:

- `fixed_logits_single_sgd_derivative`: for every finite nonempty batch, arbitrary augmented inputs, labels, arbitrary fixed old logits Z₀, and arbitrary outgoing v, the actual fixed-logit CE path using newborn step `-eta * alpha * Mv` has derivative `-alpha * coefficient M v`. Setting alpha = 1 proves the unclipped formula; taking the candidate's clipping multiplier proves the clipped formula. The parameter alpha is fixed along each path, without being silently held constant across candidates.
- `fixed_logits_sgd_spectral_maximum`: for the actual `FrozenBirthLoss.moment X Y Z₀`, there exists a unit top right singular direction q whose scaled outgoing vector r q has genuine CE derivative `-topSquared(M) r²` and dominates the squared-gradient coefficient of every vector of norm |r|. This includes radius zero, zero M, every real scale, and arbitrary Z₀ without a network-representability assumption.

The former actual-network statements remain useful specializations. Only the two new fixed-logit statements should be used as the literal-domain CE endpoint for this original source paragraph.

## Noncircular spectral and model bridges

`coefficient M v` is the exact coordinate sum of squares of Mv. `coefficient_eq_norm` proves identity with the Euclidean linear-map squared norm. `gram_eq_transpose` proves the adjoint Gram operator is exactly the real matrix transpose product MᵀM.

`topSquared` is the bounded Rayleigh supremum, with boundedness proved. `top_is_eigenvalue` proves it is attained as an actual Gram eigenvalue; `eigenvalue_le_top` proves it is the greatest eigenvalue. `exists_top_direction` gives a unit eigenvector. `matrix_top_direction_maximizes` proves optimality for any unit eigenvector at that greatest eigenvalue, every fixed radius and every feasible competitor. Thus “top right singular direction” uses the conventional greatest-Gram-eigenvalue characterization, not a maximizing predicate assumed as a hypothesis.

The full-domain loss is `FrozenBirthLoss.loss`, an actual mean softmax cross-entropy with logits `Z₀ + tanh(Xbar u) v`. Its `moment` is exactly the batch mean of augmented input times the softmax residual. `fixed_logits_path_derivative` is specialized to `psi = alpha * Mv` and the squared-norm identity is proved by finite-sum algebra. No abstract quadratic substitutes for the CE loss.

All input coordinates are retained. The hidden-bias source is obtained with `A = Fin d ⊕ Unit` and `X b = Sum.elim (rawInput b) (fun _ => 1)`. The same-batch and frozen-old-logit scope is unchanged. The fixed-norm maximizer claim is only for unclipped SGD. No Adam, candidate-dependent-clipping, finite-step, generalization or training-performance optimum is inferred.

## Validation and assurance limits

- Strict V2 source compilation: receipt `20261013T081358660121Z.json`, exit 0, 14.797490584 seconds, unchanged production source hash.
- Full V2 type/axiom export: receipt `20261013T081429359257Z.json`, exit 0, 9.816613541 seconds. `Audit.lean` starts with the exact production source bytes, then only type/axiom printing commands.
- All 17 exported declarations (15 lemmas/theorems and 2 definitions) use only `propext`, `Classical.choice`, and `Quot.sound`. They collectively serve one missing original source clause; these are not 17 original theorem completions.
- V1 fresh same-kernel replay passed, exit 0, 444.272351875 seconds, against its 11 unchanged local project source hashes. This assurance belongs to V1 only. The new V2 FrozenBirthLoss import produces a 12-source local dependency closure.
- Per parent coordination, there is no duplicate standalone V2 full replay. The parent will compile the production module with the unified integration and freshly replay that integrated checkpoint. This pending replay must not be represented as already complete.
- Pinned local Lean 4.34.1/mathlib only; no dependency rebuild, no paid compute, no data fitting. Raw failures, successful outputs, timings, command receipts, source snapshots and dependency hashes are retained. Both compiler slots were released at the end of export.

## Independent B2 review delivered

The separate review at `../B2_INDEPENDENT_REVIEW.md` accepts B2's arbitrary-v/arbitrary-Z₀ source-domain closure, subject to parent integration/replay. Its exact reviewed new source is `f96e254ea26c5c23313c37f58c350533af44d36f0405edd78883db0cdda6344a`; no B2 file or compiler process was modified by this worker.

## Parent next action

Review the two V2 fixed-logit wrappers and exported types, integrate the new module, run unified checks/replay, then decide whether prior accepted B1 Adam clauses plus this original missing SGD/spectral clause justify a single B1 promotion. Keep assurance outside the pure manuscript. B3/O3 and full semantic denominator coverage are unaffected.
