# Independent fidelity review of the completed entropy closure

Target: `F01-sharp-source-mass-lem-entropy-lipschitz`.

**Decision: PASS for the full original source statement, at the hash-bound snapshot below and with the trust scope stated here.** The exported theorem proves the weighted square-root entropy Lipschitz inequality for all nonnegative vectors, including zero coordinates, zero entropy, and the zero vector. Its coefficient uses the actual finite minimum probability mass. The definition bridge is proved, and no desired continuity, derivative, gradient bound, or Lipschitz conclusion is assumed.

This is an independent mathematical/source-fidelity and existing-receipt review. I did not run Lean or modify formalization files. I read the supplied strict-build log, the actual `#check`/`#print axioms` output, their audit harness, all 327 lines of the new module, the scalar dependency, the original source statement/proof, and the relevant Mathlib boundary-continuity and mean-value statements/proofs. Ordinary Lean kernel/Mathlib trust, the three reported foundational axioms, and the provenance of the supplied build receipts remain in the trust base. This is not an independently reproduced clean build or a proof of the project's global coverage.

Shared control was active in round04 and the `STOP.json` override absent at the review and hash-check checkpoints.

## Statement fidelity

The original `phase4/publication/finite/manuscript/sharp_source_mass.tex`, lemma `lem:entropy-lipschitz`, assumes a positive probability vector and nonnegative u,v. Its conclusion is

\[
 |F_\mu(u)-F_\mu(v)|\le
 \sqrt{2+\log(1/\min_i\mu_i)}
 \sqrt{\sum_i\mu_i(u_i-v_i)^2}.
\]

The actual elaborated type of `Project.EntropyPerturbation.square_root_entropy_perturbation`, at source line 311, has precisely:

- an arbitrary `Fintype I` and `Nonempty I`;
- `∀ i, 0 < μ i` and `∑ i, μ i = 1`;
- `∀ i, 0 ≤ u i` and `∀ i, 0 ≤ v i`;
- the displayed absolute difference and weighted squared-distance conclusion;
- coefficient `Real.sqrt (2 + Real.log (1 / Finset.univ.inf' Finset.univ_nonempty μ))`.

The nonempty finite type faithfully represents the positive probability-vector domain. An empty vector cannot have sum one. There is no extra positive-coordinate, positive-energy, positive-entropy, or externally supplied lower-mass-bound hypothesis in the final theorem. The internal lower-bound parameter gamma is specialized to the actual `Finset.univ.inf'`; it is not left arbitrary or merely assumed to be the minimum. The proof derives gamma>0 from every positive mass, gamma≤each mass from `inf'_le`, and gamma≤1 from one mass≤the total sum. Its final use of the lower-bound theorem exchanges u,v, giving exactly the source's orientation for both differences.

## Definitions and the zero boundary

The actual definitions at lines 13–20 are

\[
 q(u)=\sum_i\mu_i u_i^2,
 \quad H(u)=\sum_i\mu_i u_i^2\log(u_i^2)-q(u)\log q(u),
 \quad F(u)=\sqrt{H(u)}.
\]

These are finite sums of the mathematical quantities in the source, not abstract functions with assumed analytic properties. `entropy_normalized` (line 47) proves the ratio expression for q>0, splitting off u_i=0 before applying the logarithm division identity. `energy_eq_zero_iff` (line 290) proves q=0 iff u=0 under strictly positive weights. `entropy_source_formula` (line 303) then proves the source ratio expression also at zero energy by that reduction. `energy_zero`, `entropy_zero`, and `rootEntropy_zero` (lines 42–44) explicitly establish the source's F(0)=0 convention.

The use of Lean's totalized real logarithm/division at zero does not substitute for continuity. `continuous_entropy` invokes `Real.continuous_mul_log` on the square coordinates and on q. I read that Mathlib proof: at x=0 it uses the one-sided limits of x log x, rather than a Lipschitz assumption about entropy. The full real-domain continuity of this auxiliary function is stronger than the nonnegative-domain continuity needed here. `continuous_rootEntropy` follows by continuity of real square root.

Lean's real square root is totalized on negative inputs. That does not weaken or make the final theorem vacuous: `entropy_nonneg` independently establishes H≥0 whenever the masses are nonnegative and normalized, including q=0. For q>0 it uses the elementary scalar inequality z−1≤z log z and the normalized mean identity; for q=0 it proves all weighted square terms vanish. This direct zero-energy treatment is a valid strengthening of the earlier review's suggested positive-coordinate approximation proof of nonnegativity.

## The six obligations from the earlier review

| Earlier obligation | Inspected implementation and reasoning | Result |
|---|---|---|
| 1. Actual finite-sum definitions, ratio formula, and zero convention | Definitions at 13–20; `entropy_normalized` at 47; zero values at 42–44; `energy_eq_zero_iff` at 290; `entropy_source_formula` at 303 | Closed |
| 2. Noncircular entropy nonnegativity and boundary continuity | `continuous_entropy` at 32 and `continuous_rootEntropy` at 39 use the proved x log x boundary theorem; `entropy_nonneg_of_energy_pos` at 67 and `entropy_nonneg` at 85 derive nonnegativity independently | Closed |
| 3. Actual derivative and scalar-log-moment gradient estimate | `logarithmic_second_moment` at 103 derives z_i≤1/gamma and applies the checked scalar theorem; `logPairing_sq_le` at 136 proves weighted Cauchy–Schwarz; `logPairing_regularized_bound` at 152 proves the regularized bound; `hasDerivAt_entropy_path` at 177 differentiates the defined entropy | Closed |
| 4. Positive-coordinate regularized interval theorem with domain obligations | `regularized_lipschitz_positive` at 215 proves segment positivity, differentiates sqrt(H+delta), establishes its denominator positivity using H≥0 and delta>0, and applies the actual within-interval mean-value inequality | Closed |
| 5. Both limits and final all-nonnegative theorem with exact constant | `lipschitz_positive` at 255 sends delta to zero through the positive right-neighborhood filter; `lipschitz_nonnegative_lower_bound` at 269 shifts both endpoints by the same positive epsilon and sends epsilon to zero; final theorem at 311 substitutes the finite minimum | Closed |
| 6. Exported type, strict-build receipt, and foundational-axiom audit | Actual type output matches the source theorem; existing `lake --wfail build Project.EntropyPerturbation` and audit commands report exit 0; every one of the 22 declarations has an inspected transitive axiom receipt | Closed, under the stated receipt trust scope |

In obligation 3 the entropy line derivative is exactly twice `logPairing`. The proof explicitly differentiates both the sum of u_i² log u_i² and q log q, cancels the +1 terms, and rewrites log(u_i²/q). The square-root derivative then cancels the factor two. No entropy-zero division occurs: the only square-root denominator in the interval proof is sqrt(H+delta)>0. The scalar log-moment application includes z=0 in its established domain, and the normalization cancellation uses both sum μ_i z_i=1 and sum μ_i=1.

In obligation 4 the inspected Mathlib theorem `norm_image_sub_le_of_norm_deriv_le_segment_01'` requires derivatives within [0,1] on the closed interval and the derivative bound on [0,1). The supplied `hd` and bound meet those exact requirements. The endpoint positivity argument is proved explicitly; it is not an assumed differentiability or global Lipschitz premise.

In obligation 5 neither limiting step exchanges a derivative and a limit. Both use continuity and preservation of an inequality under a one-sided limit. The epsilon shift cancels identically in the weighted difference. Constant positive vectors have H=0 and are covered by the regularized proof; either endpoint may be the zero vector in the final theorem. The one-element probability space is also admitted.

## Proof and receipt audit

The new source contains 22 theorem declarations, and the supplied `verified_declarations.json` and `types_axioms.log` contain the same 22 names. I independently checked that every saved elaborated type string appears exactly in the actual log. The audit harness `Round4Audit_entropy.lean` imports the module and invokes both `#check @...` and `#print axioms ...` for each declaration, including the final theorem and the source-expression bridge.

Every inspected transitive axiom list contains only `propext`, `Classical.choice`, and `Quot.sound`. No `sorryAx`, custom theorem axiom, or native-decision axiom appears. The module itself has no `sorry`, `admit`, `axiom`, `unsafe`, or `native_decide` token. The scalar dependency `Project.LogMoment.scalar_logarithmic_moment` has an explicit proof with the correct full M≥1, 0≤z≤M domain; its zero case and both positive regimes are present.

The command receipt records an incremental `lake --wfail build Project.EntropyPerturbation` with exit 0 and an audit execution with exit 0. The build log says `Build completed successfully (3203 jobs).` That job count is not a count of new source claims or independently checked theorems. The toolchain file specifies Lean v4.34.1. I did not rerun either command, inspect serialized proof objects independently of the supplied Lean output, or validate the entire transitive Mathlib development from first principles. The build log and audit harness were read but are not members of the seven-file manifest; the pass consequently trusts the supplied receipt provenance rather than asserting an independently reproduced build.

## Hash-bound snapshot

The requested manifest SHA-256 matches the actual file:

`5588a5bc3c307d386033150ce7170be26226441394eb84f921b17710930d7ace`.

All seven entries in that manifest independently match their current bytes:

| Artifact | SHA-256 |
|---|---|
| `lean/Project/EntropyPerturbation.lean` | `0ae13c9c790e69631080f6536ef4376d83e7241fa03cc9ec7e708347738b682d` |
| `lean/Project/LogMoment.lean` | `6decc62d81b8c0f820c22305464d3a7ea9dcd741bb7c84b2b5db4fd12bef71ad` |
| Original `sharp_source_mass.tex` | `612b8796921f0828aba1f5db56847227e9c90b1f17eda6c739c33c1363a13e82` |
| `verified_declarations.json` | `7a33f4a290cd1235140a0eff23ed1a2aba03892a12b00bece39898d67b5b945b` |
| `types_axioms.log` | `606030c8a0e8da73c75535b9d1ce7ee07f35912d2f0c663f0342832cb973e5a2` |
| `commands.json` | `90792126911fa2513285d51757a502b44c114f39bb223a1b5648bd123da544b7` |
| `proof_notes/round4_entropy_mapping.json` | `7716f3b5a12a90250465ccc0bab543638329fc55750224f2b88c1fb08de33ee7` |

The audit files are under `formal_verification_20261011/round4/audits/entropy_20261013T035135551906Z/`. Machine-readable hash/type/axiom consistency results are in the sibling `ENTROPY_CLOSURE_FIDELITY_REVIEW.json`. The review is scoped to these immutable hashes; later changes require the corresponding delta to be rechecked.

## Actionable disposition

The formal worker may change this original source claim from pending fidelity review to `kernel_checked_faithful`, citing this independent pass and the existing strict-build/axiom receipts. There is no remaining mathematical or source-domain gap identified for this lemma. Preserve the earlier review as historical evidence; this completed-closure review supersedes its statement that no entropy module yet existed.

This closes one original analytic source claim through its 22 supporting declarations, not 22 separate original claims. It does not close the downstream four-state source-mass theorem, the neural growth/deletion modeling bridges, the full semantic inventory, or the project's global assurance/research acceptance gates.
