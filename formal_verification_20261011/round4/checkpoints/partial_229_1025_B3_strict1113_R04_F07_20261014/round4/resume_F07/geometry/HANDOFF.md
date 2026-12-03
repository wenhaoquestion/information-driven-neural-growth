# R04-F07 B3 geometry and source-SVD handoff

The geometry slice is locally complete, pending the parent's independent fidelity review, integration and unified replay. It does not by itself close the full B3 ordinary-Adam finite-step theorem. Source constants, source IDs, and accepted B1/B2 modules were preserved.

Final sources:

- `lean/Project/BirthWitnessGeometry.lean`: `cb3766064bfc517f8e820544fa8fc0f363790eb18c3846bb5b98c17aafea3535`.
- `lean/Project/BirthWitnessSpectral.lean`: `65a9f34200ce8c515a63185c2af26bc63d90d58906545b831accf88432ee0552`.

The original Geometry API is retained. Its added `basis_expansion` reconstructs every `Fin 3 → ℝ` vector; `parseval` proves the full three-dimensional norm identity, including the class-constant direction; `candidate_norms` establishes the old outgoing row and both candidate norms equal one. Here `normSq v` is literally `∑ k, v k * v k`, the real Euclidean squared norm. The unit-ball result quantifies over all vectors satisfying this sum-of-squares inequality, not only centered vectors or selected candidates.

The new module connects its Gram action directly to `FrozenBirthLoss.moment inputs labels baseLogits` in `actual_gram`. `gram_basis`, the complete basis identity and `gram_eigenvalues` prove the full Gram eigenvalues 4, 1, 0; `singular_values` proves that their nonnegative roots are exactly 2, 1, 0. `gradient_norm_max` and `unique_top_direction` prove that the squared-gradient maximum on the unit sphere is 4, with equality exactly at ±q₁. `unit_top_gram_direction` gives the equivalent Gram eigenvector statement. No desired spectrum or maximizer is a hypothesis.

`sourceProposal` is formed from the actual residual times the original two input columns. `source_proposal_eq` proves that it is the transpose of the first two augmented moment rows. `source_left_gram_eq` proves P Pᵀ = Mᵀ M on the entire outgoing space, and `source_unique_top_direction` transfers the exact ±q₁ characterization. For the 3×2 proposal, `source_positive_singular_values` states positive singular values 2 and 1; `source_left_gram_singular_squares` separately records its three-dimensional left-Gram null direction.

`l1_unit_ball_optimum` proves that every vector of squared norm at most one has incoming L1 norm at most √5, and the specified vStar has squared norm one and attains √5. Actual incoming gradients, values 4 and 17/5, input moment16, and residual/moment realization remain in Geometry. `SOURCE_CLAUSE_MAPPING.json` links each literal clause to its theorem and states the Model/Bounds ownership boundary.

Validation uses the pinned Lean 4.34.1 toolchain, strict warnings, existing pinned dependencies and one Lean thread per command. No dependency rebuild or fresh replay was started. Every attempted source, command, compiler log and timing receipt is retained under `attempt_*`. Final stable Geometry and Spectral strict checks passed; all 39 public theorem types and axiom dependencies were exported from the checked oleans. All use only `propext`, `Classical.choice`, and `Quot.sound`. The separately exported public definition bindings have no theorem credit.

The initial baseline check overlapped one enriched check after a mistaken running-status interpretation, while the other agent was waiting. Both durations are charged; the first baseline's source changed during execution and is excluded from final assurance. `INCIDENT.json` records the event and the correction to the second attempt's stale cumulative field. A nonblocking compiler lock was added, and all subsequent checks were sequential. The resource total is the sum of individual receipt durations, not any stale cumulative field.

The full B3 review must additionally check the companion Model/Bounds changes: old gradients and complete old updates zero; outgoing scale and source floor clipping; prescribed beta values; epsilon1e−8; eta.003; exact class ranges and curvature bounds; update norms; full ordinary-Adam CE gap0.000384. This package makes no claim about default multi-unit growth, stored training reachability, UCI data, generalization, or later optimizer steps. Parent owns canonical promotion and replay.
