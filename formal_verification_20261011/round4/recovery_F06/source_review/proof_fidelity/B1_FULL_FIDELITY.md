# B1 full original-source fidelity review

Disposition: **full original-source fidelity passes for the combined declaration group; parent integration, fresh same-kernel replay and immutable checkpoint remain pending.** This is a source-fidelity recommendation, with no canonical mutation or proof credit applied by this reviewer.

The review covers the complete B1 passage, including its already accepted Adam, clipping, limit and block clauses. It does not equate the new spectral package alone with a complete B1 proof. The exact interface is `theory_line_20261011/round4/FORMALIZATION_INTERFACE.md`, lines 139–183, SHA256 `c522029ddf669f9d84c56838db912bd231ef0bafa111688f465ead8ae55ac773`; its shared definitions at lines 8–52 were also read. The complete canonical proof is `theory_line_20261011/round4/research/BIRTH_STEP_GEOMETRY.md`, lines 13–76, SHA256 `f9a6f39c586259681092b7ec18ac80eda61c149e29a01cc2b5b16b9e65ac90d3`. The unchanged registered statement hash is `3f8f1ac0716f10e8c766d335ee8acd22b585e6d82578253e892405e325d20f64`.

## Complete domain and actual loss

The source quantifies over a finite nonempty batch, finite nonempty class set, real augmented inputs, valid labels, arbitrary fixed old logits and fixed newborn outgoing vectors. Incoming coordinates may be any finite set; taking `A = I ⊕ Unit` and the final input coordinate equal to one includes the hidden bias exactly. Allowing arbitrary finite inputs in the proofs broadens this domain without excluding the augmented-input case.

`FrozenBirthLoss.loss` is actual mean log-sum-exp cross-entropy with logits `Z₀ + Σ_j tanh(Xbar u_j) v_j`; its `moment` is exactly the batch mean of augmented input times the softmax residual. `NeuralGradients` derives the actual tanh and cross-entropy chain rule, rather than assuming a gradient oracle. `FrozenBirthLoss.mean_inputGradient` identifies the mean incoming gradient with `M v`, and `fixed_logits_path_derivative` differentiates the actual fixed-logit loss for an arbitrary finite newborn block.

The zero logits/activation and outgoing-gradient identities are valid pointwise for every fixed old logit row. The actual-network birth declarations additionally prove that appending zero incoming coordinates preserves logits, gives zero newborn outgoing gradients, and leaves every initial old raw gradient unchanged. This does not assert that candidate-dependent clipping leaves inherited old updates unchanged.

## Fresh Adam, clipping and the entire accepted block

The accepted `freshRatio_adamCoordinate` unfolds the genuine coordinate recursion at initial parameter zero, first moment zero, second moment zero and local age zero, after exactly one step. Its first-step moment exponents are one. `freshRatio_eq` and `freshRatio_clipped` cancel the first-step bias corrections and produce `g/(|g|+ε/α)`. The lemmas require only beta values below one, so they include the intended `0 < β₁, β₂ < 1` and the concrete source values. The actual positive-epsilon source domain makes the update denominators positive; no zero-denominator extension is being accepted.

For any fixed positive initial `α`, these identities yield the stated incoming step and actual CE derivative. `zero_gradient_fresh_adam`, with the zero outgoing gradient, preserves each outgoing parameter after its first fresh Adam step. The newborn incoming coordinate with zero raw gradient has update zero by `zero_incoming_coordinate`.

The explicit complete-gradient convention formalized in `BirthStep.clipping` is the source's permitted norm-floor convention: `min 1 (κ / max norm δ)`, with `κ > 0` and `δ > 0`. `zero_birth_squaredNorm` proves the exact old full-gradient squared norm plus all newborn incoming squares, retaining incoming hidden-bias, outgoing and output-bias coordinates. `clipping_pos` and `newborn_full_batch_first_step` establish the positive multiplier and complete first-step conjunction for that actual full norm. The generic fixed-logit argument uses any positive initial multiplier, hence also the incoming-only convention when chosen. Alpha stays fixed while eta varies; it is not silently fixed across different candidates. No equivalence between arbitrary norm floors and the piecewise zero-norm convention is required or claimed.

`score_bounds` uses the number of nonzero incoming coordinates, not the ambient dimension. `coefficient_limit`, `score_limit` and `score_epsilon_limit` prove convergence to the L1 norm. Their full-neighborhood limit implies the intended positive-epsilon limit. Although Lean gives total meanings to real division, this review only interprets the Adam theorem for positive epsilon and treats epsilon zero as a limit. It does not infer that an actual zero-epsilon, zero-gradient Adam step is defined.

The old group already includes the arbitrary fixed-logit block path and common-alpha coefficient, plus the coordinatewise Adam update and zero outgoing update. Summing over finite newborn index set `K` gives exactly the source `Q = M V_newᵀ` expression. It does not assert any constrained block direction optimum.

## V2 closes the literal SGD domain

Final `BirthSGDSpectral.lean` SHA256 is `7d183ff0c1fcc797a6bdb7105ab095d6ef2e940781dc334799ed76b73a3a9488`. V1's spectral mathematics was correct, but its final actual-loss wrapper restricted old logits to a single parameterized old network. The source permits arbitrary fixed logit arrays. V1 alone therefore was insufficient for literal B1 completion; its preserved result is not retrospectively relabeled.

V2's exported `fixed_logits_single_sgd_derivative` quantifies directly over arbitrary `Z₀`, inputs, labels, outgoing `v` and real `α`. It proves that the actual fixed-logit CE path has derivative `-α * coefficient M v`. Setting alpha to one is the unclipped comparison; choosing each candidate's fixed positive clip factor gives the clipped coefficient.

`coefficient` is the exact coordinate sum of squares of `M v`. `coefficient_eq_norm` identifies it with the Euclidean linear-map norm squared. `gram_eq_transpose` identifies the adjoint Gram operator with the real matrix `Mᵀ M`. The bound is defined as the Rayleigh supremum; `quotient_bddAbove` proves boundedness, `top_is_eigenvalue` proves attainment as an actual eigenvalue, and `eigenvalue_le_top` proves greatestness. Thus the phrase “top right singular direction” does not conceal an assumed maximizing predicate. `exists_top_direction` includes the zero map, while `matrix_top_direction_maximizes` proves the result for every unit eigenvector at that greatest eigenvalue.

V2's exported `fixed_logits_sgd_spectral_maximum` combines those facts with the actual arbitrary-logit loss derivative. It covers every real scale `r`, all competitors with norm `|r|`, radius zero and zero `M`. The finite nonempty class set supplies the nontrivial Euclidean domain required for a unit vector. This is the source's unclipped SGD comparison only; no Adam or candidate-dependent-clipping maximization is inferred.

## Evidence and integration instruction

The 34 prior B1 declarations have unchanged source bytes and accepted exported types in `integrated_224_993_R04_F05_20261013T073131Z`. All 12 entries in V2's project dependency hash file match the current files; all 11 pre-existing dependencies also match that accepted checkpoint.

The V2 strict source receipt `20261013T081358660121Z.json` exited zero on the final source hash. The type/axiom receipt `20261013T081429359257Z.json` exited zero on `Audit.lean` hash `11036557d484efc770cadf368951de4f67a3012616db08627baae50b185c2690`. This reviewer checked that the audit begins with the exact production source bytes, inspected the final actual exported types, and checked all 17 exports against the raw type/axiom log. Only `propext`, `Classical.choice` and `Quot.sound` occur. The worker manifest hash is `32e9a25c66fc7eed36154b7800705362be3c2a6b51fe9a8dc64d15d647321876`.

The proposed complete source group has **49 theorem/lemma bindings: 34 previously accepted plus 15 new**. The two new definitions `topSquared` and `coefficient` are recorded separately and excluded from theorem-only auxiliary counts. Full types, source hashes, proof receipts, exact original wording, metadata and clause mappings are in `FULL_PARENT_COMPLETION_RECOMMENDATIONS.json`.

After the owner's unified strict build, exported type/axiom checks, fresh same-kernel replay and immutable hash binding pass, the combined group supports one B1 original-source completion. Preserve previous partial findings and the V1 domain correction in history. This review itself changes zero counts. It does not close B3, whole-program or floating-point correctness, later-step or different-batch claims, the semantic denominator, or research acceptance. No compiler or training process was launched by this reviewer.
