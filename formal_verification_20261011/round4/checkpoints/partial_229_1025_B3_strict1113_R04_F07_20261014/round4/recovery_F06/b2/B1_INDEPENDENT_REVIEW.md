# Independent B1 source-fidelity review (B2 worker)

Scope: read-only review of the new SGD/spectral clause and its checked exports. This does not promote the original B1 record, re-audit previously accepted Adam clauses, or claim a second independent kernel.

Reviewed source: `theory_line_20261011/round4/research/BIRTH_STEP_GEOMETRY.md`, setting lines15–28 and SGD paragraph line73. Reviewed implementation: `lean/Project/BirthSGDSpectral.lean`; strict compile receipt080103 and type/axiom receipt080209 both report exit0, and the latter prints all15 declarations with only propext/Classical.choice/Quot.sound. The current source hash matches both successful receipts.

## Findings

The spectral mathematics is faithful and noncircular. topSquared is an actual bounded Rayleigh supremum of M* M; its attainment and eigenvalue ordering are proved, not assumed. Every unit top Gram eigenvector is shown optimal for every fixed outgoing radius and every competing vector of that norm. Existence covers zero M, the matrix/transpose and coordinate/Euclidean bridges preserve scaling, and the actual-network loss derivative includes alpha(v) correctly. The optimum is asserted only for unclipped SGD, not candidate-dependent clipping or Adam. Augmented incoming coordinates include the bias row by instantiation of A.

One narrowly actionable original-domain caveat remains in the new combined model wrapper. The original source allows arbitrary fixed logits Z0; source_sgd_spectral_maximum and single_newborn_sgd_derivative instead parameterize Z0 through an old tanh network (u,V,c). The generic matrix optimality theorem has no such restriction, and the previously checked FrozenBirthLoss.fixed_logits_path_derivative already supplies the arbitrary-logit derivative. However, no exported theorem in this new module presently substitutes psi=alpha*g and performs the final squared-norm algebra for arbitrary Z0. To make complete-original-domain intake literal, add a fixed-logits SGD derivative theorem and preferably the matching spectral wrapper using those existing dependencies. Do not silently assume every arbitrary Z0 is realized by the chosen old network.

Disposition: accept the new all-matrix spectral-maximizer clause and actual-network SGD clause as written; request the short arbitrary-fixed-logit wrapper before treating this package alone as full original B1 domain closure. Parent may assess the combined prior modules but should preserve this distinction explicitly.

No files belonging to B1 were changed and no B1 compiler process was launched by this reviewer.

## Exact identity

- B1 implementation SHA256: `287276ca6c9a2ede0be3d8bf219f00e206fbd3aaffd3f2be9a8ad50d56d68461`
- Original source SHA256: `f9a6f39c586259681092b7ec18ac80eda61c149e29a01cc2b5b16b9e65ac90d3`
