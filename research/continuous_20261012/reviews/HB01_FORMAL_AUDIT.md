# HB01 independent audit of the two staged full-source closures

Reviewer: `/root/hb01_formal_audit`. Read-only inspection of the formal worker's files; no build, training, peer-thread message, or worker-file edit. Evidence checked at **2026-10-13T04:07:55Z** while the formal worker remained active. This review covers two claims, not all Round 4 work or the entire corpus.

## Decision

The two staged closures are supported by faithful full statements, the inspected mathematical definitions/proofs, and recorded successful module builds plus actual-type/transitive-axiom audits. I found no circular assumption of either target and no material source-domain omission. They are eligible to move the full-source proof count from **4 to 6** at a stable canonical checkpoint. That change has **not yet been integrated** in the registry/aggregate entry point inspected here; it must not be described as an already completed aggregate verification run.

The formal worker's status correctly says “pending canonical checkpoint merge.” The accepted registry still labels the entropy lemma `unformalized_source_statement` and Adam theorem `partially_formalized_source_claim`; `lean/VerifyAll.lean` imports neither new module. These are active integration items, not evidence corruption. Full-project semantic inventory and all-mathematics assurance remain incomplete.

## F01-sharp-source-mass-lem-entropy-lipschitz

Read the frozen source definition, statement and proof (lines 29–75), all of `Project/EntropyPerturbation.lean`, the scalar-dependency linkage, elaborated final type, module build log, axiom log, and closure manifest. The current source hashes match the audited versions; all seven closure-manifest entries match their actual bytes.

- Finite index type, strictly positive probability masses summing to one, and both vectors coordinatewise nonnegative match the source. Explicit nonemptiness excludes no probability vector.
- `entropy_source_formula` connects the continuous sum-of-xlogx definition to the ratio expression, including the all-zero case; nonnegativity and the zero convention are proved.
- The actual logarithmic second-moment bound follows from the scalar inequality and normalized coordinates. The derivative and finite Cauchy–Schwarz estimates are derived rather than supplied as premises.
- Positive outer regularization handles the square-root singularity at zero entropy. The proof then takes the regularization limit and the coordinate-positive approximation limit. Zero coordinates, zero vectors, equal/constant vectors, and singleton probability spaces remain covered.
- The final theorem uses the actual finite minimum mass and exactly the source constant `sqrt(2 + log(1/min μ))`. There is no weakened domain or inflated substitute constant.

This closes the original entropy perturbation lemma. It does not close the source-mass hierarchy bound, KL/Hellinger regrouping, sharp asymptotic rate, or every intermediate sentence in the source proof. An alternative complete proof of the lemma does not by itself discharge all independently registered source obligations.

## F09-finite-adam-deletion-thm-bound

Read the frozen source setup/theorem/proof/loss enclosure (lines 23–103), the full new module, coordinate-radius dependency and relevant loss-box definitions/proofs. Checked the frozen Python clipping expression against the represented real formula. Inspected final actual type and build/axiom receipts.

- The state uses disjoint addresses for all `W,b,V,c` coordinates. Deletion slices parameters, both moments and local ages together, preserving output bias. The kept-unit embedding is connected to arbitrary finite deletion sets and removed cardinality.
- The endpoint is the recursive bias-corrected local-age Adam update. The radius is the exact source sum of `min(A,B)`, including canonical initial ratio and zero second moments. Reachability is concluded from initial-state validity and clipping, not assumed as a final parameter box.
- The boxes propagate through actual affine expressions, `Real.tanh`, bilinear products and logits to cross-entropy. Exact equivalence to the source relative-logit CE expression and finite empirical averaging are included.
- Candidate and continuation gradients are universally quantified. Thus the source's actual common-minibatch realization is included without an assumption that branch gradients coincide or features are frozen. The source theorem itself is for arbitrary clipped gradients, so lack of symbolic backpropagation does not omit a premise of this real-arithmetic theorem.
- The conclusion uses the actual realized continuation endpoint. Not requiring validity/clipping of the continuation branch strengthens the stated sufficient comparison; it does not weaken the candidate guarantee.
- The final theorem includes **all natural K and q**, including `K=0` and `q=0`. It proves the necessary threshold direction for all q, sufficient for strict rejection. The separate exact competitiveness iff correctly requires `q>0` because equal-width ties differ.

This closes the real-arithmetic coordinate reachability/loss-enclosure/rejection theorem. It does not prove floating-point outward rounding, NumPy execution equivalence, practical usefulness of the bound, the empirical audit conclusions, or the separate 42-step initialized-state obstruction.

The original standalone threshold-iff prose has an unresolved empty-deletion interpretation. Keep that source record open or explicitly correct its genuine-deletion domain; do not use the all-q rejection theorem to mark the unrestricted iff true.

## Build evidence and limits

The recorded strict commands `lake --wfail build Project.EntropyPerturbation` and `lake --wfail build Project.OptimizerFullTheorem` each exited 0. Subsequent `lake env lean Round4Audit_*.lean` commands exited 0. Actual elaborated final types match the reviewed statements; the transitive axiom outputs contain only `propext`, `Classical.choice`, `Quot.sound`. Entropy audit lists 22 declarations; Adam lists 19. Those are component counts, not 41 full original claims.

I did not rerun the compiler or fresh kernel replay while the worker was building. This review independently checks source fidelity and stored evidence; it is not an independent implementation of a proof kernel. A stable integrated `VerifyAll` build/axiom receipt remains the appropriate final checkpoint.

## Actionable metadata issue

In `round4/audits/adam_20261013T035523909095Z/verified_declarations.json`, the human-readable `statement` extraction for `Project.Optimizer.endpoint_radius` and `Project.Optimizer.deletionSlice_valid` includes the term proof and following source text because these use `:=` term-style proofs. The actual elaborated types/logs are correct; the final full theorem's type is unaffected. Fix the extractor/regenerate this metadata during checkpoint integration, without overwriting the previous receipt silently. Do not simply split every declaration at its first `:=`: the full theorem legitimately contains nested `let ... := ...` in its result type.

## Reproducibility hashes at inspection

All paths below are relative to `formal_verification_20261011/` unless otherwise stated.

| Evidence | SHA-256 |
|---|---|
| Frozen `phase4/publication/finite/manuscript/sharp_source_mass.tex` | `612b8796921f0828aba1f5db56847227e9c90b1f17eda6c739c33c1363a13e82` |
| Frozen `theory_line_20261011/round2/manuscript/finite_adam_deletion.tex` | `58ef142afad32868aa82c2ac0c5b710d88350af4a31078c27554f42f2b90b8dc` |
| `lean/Project/EntropyPerturbation.lean` | `0ae13c9c790e69631080f6536ef4376d83e7241fa03cc9ec7e708347738b682d` |
| `lean/Project/OptimizerFullTheorem.lean` | `9a3983cf1a13c06ddb547db124371e320c55073f12f5d52c0f369a26bd145c3d` |
| `lean/Project/OptimizerReachability.lean` | `db493158ec63e9066e0696310678d0b52c79622dcb43bbefe63ddeaf3ba9eee9` |
| `lean/Project/OptimizerLossBoxes.lean` | `c22d516164bef96877428ccfe258fa48548dbb8b356a6444292c85c9623a4650` |
| Entropy `commands.json` | `90792126911fa2513285d51757a502b44c114f39bb223a1b5648bd123da544b7` |
| Entropy `types_axioms.log` | `606030c8a0e8da73c75535b9d1ce7ee07f35912d2f0c663f0342832cb973e5a2` |
| Entropy `verified_declarations.json` | `7a33f4a290cd1235140a0eff23ed1a2aba03892a12b00bece39898d67b5b945b` |
| Adam `commands.json` | `2d4e7b0cc25544f488849952a1c48bc43a6d4bdfbe9395ad5dee9d73d2849261` |
| Adam `types_axioms.log` | `d5567f0bec0afbd9e51ce04ed70cc1d4fbe08da042d5d0ed0ab8ce5f11062fc1` |
| Adam `verified_declarations.json` | `491cce617b1f96614bb1dce7f7f8a54478612c1bdd0201abfab5de9d7c61f31f` |
| `audit/claim_registry.json` | `5e81101b62f801940adb157c42338a882ac711820aa87946b2512d1075b578cb` |
| `lean/VerifyAll.lean` | `7e5b5f5dbeb0a9fd4c1602a65c7b47e67eb0074fe723057f462537cfab4be25d` |

Audit folders: `round4/audits/entropy_20261013T035135551906Z/` and `round4/audits/adam_20261013T035523909095Z/`. No reviewed theorem-source byte change was observed during this inspection. Later changes require their own delta audit.
