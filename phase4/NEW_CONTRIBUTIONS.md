# New scientific work versus publication preparation

This ledger prevents editorial restructuring, standard inference, and newly executed science from being conflated. All claims remain subject to author review.

## 1. Strongest new mathematical result

**Four-state source-mass order.** The new theorem proves the universal simultaneous factor

`K_gamma = 2 + 2 sqrt(3 + log(1/gamma))`

for deterministic two/three-state refinement of any four-state source with masses at least `gamma`, and any finite target alphabet, under Bayes logarithmic loss. The lower family preserved from the original manuscript yields the matching worst-case order `Theta(sqrt(log(1/gamma)))` for both deterministic and stochastic Markov hierarchies. This closes the original logarithmic-versus-square-root-logarithmic exponent gap.

**Proof:** `publication/finite/manuscript/sharp_source_mass.tex`. The proof uses square-root entropy perturbation and a one-sided posterior replacement to control regrouping, then balances two candidate hierarchies. It handles boundary target probabilities, zero optimal loss, and an emptied source cell. The intermediate scalar/gradient tools are not claimed as independently novel. Sharp universal leading constants remain open.

**Review and computations:** the root and an independent theoretical workstream checked the complete argument. New actual diagnostics cover 4,000 entropy-vector cases, 1,204 four-state distributions, and 14 recalculations at 90 decimal digits. These checks challenge the proof; they are not formal verification or an external priority determination.

## 2. Retained-moment research: complete but modest novelty status

For known finite input law `mu`, binary labels with signed means `g`, and a precommitted moment dictionary `B`, the exact minimax absolute ambiguity of a prediction-change functional is

`min_a ||h - B a||_{L1(mu)} + sum_j e_j |a_j|`.

With exact population moments, projecting `h` onto the dictionary span leaves residual squared movement `S`. A fresh-test upper bound and a symmetric-pair sequential lower construction give order `S gamma^-2 log(1/delta)` in the stated small-margin regime. Finite simultaneous moment intervals permit later adaptive coefficients with an explicit historical error term.

These are complete proofs within an explicit information interface. Their foundations are standard optimal recovery/linear programming, control variates, confidence regions, and change of measure. A substantial new external theorem claim is **not established**. This is not a physical-memory lower bound, an arbitrary empirical-sketch lower bound, or a result for data-fitted dictionaries without additional inference control.

**Artifacts:** `new_research/evidence/manuscript/retained_theory.tex`, `research/independent_retained_moments.*`, and `research/independent_source_audit.md`. One hundred independently checked primal/dual/Brier/KL instances agree to numerical precision.

## 3. New actual finite-state experiments

The frozen R1/R2 study saved 153,000 decisions and exact count arrays. At residual fraction `1/64` with 8,192 fresh labels, power over 1,000 alternative replicates was 129 direct, 1,000 with an exact oracle moment, and 168 with a finite historical interval. This is evidence for the residual mechanism and against treating oracle moments as free realizable data.

An explicitly **post-hoc** supplement reuses those unchanged raw counts: a precommitted full-pool comparison accepts 726/1,000, and a geometry-only shrunken moment control accepts 184/1,000. The original protocol and outcomes were preserved. The supplementary controls are not retroactively confirmatory.

In the null adaptive-reuse stress test, naive fixed-pair reuse accepts 69/880/1,000 times at 4/16/64 states, versus 3/6/2 using fresh audits and zero observed failures using the elementary simultaneous region. This designed example diagnoses selection bias; it estimates neither typical neural behavior nor general power of the conservative region.

## 4. New actual trained-neural diagnostic

The frozen design ran four tasks × twelve paired seeds × seven arms = **336 complete trajectories**, with 24 decisions each. It compares permanent withholding versus post-decision audit release, residual versus random growth, and fixed-width online controls under common label arrival and an explicit parameter–example update budget.

Release improves mean final risk for both proposal mechanisms on all four tasks. All residual-minus-random released comparisons have descriptive intervals containing zero; neither superiority nor equivalence is established. Fixed-width 26 learners perform better on the interaction and radial tasks, including a gated fixed-width control; their inference capacity is larger. Diagnostic ungated tails retain this adverse comparison.

The mathematical permission to release a completed audit into future fitting is a **standard conditional-validity corollary**. The new contribution here is the implemented, audited attribution experiment, not a novel evidence gate or a demonstration of general structural-learning superiority. Historical betting products are not reused for changed pairs.

## 5. Publication preparation only

Reorganization, source comparison, corrected attribution, the supplied author block, improved scope statements, manuscript layout, clean source archives, and rerunning historical results are publication preparation. They are not new theoretical contributions or new independent samples. The editorial-only finite candidate was preserved before the new theorem was inserted. The prepared evidence candidate reports inherited P3 experiments; its new research report carries the separately executed studies.

## 6. Unresolved scientific questions

- Optimal universal leading coefficient and extremizers for the four-state source-mass bound; extension to more source states.
- More efficient valid finite-history evidence regions or dictionary choices with their true acquisition/selection costs.
- A structural proposal that demonstrates reproducible benefit over random growth and strong fixed-capacity learning under clearly separated training, data, inference, and memory resources.
- External priority of the new hierarchy-order theorem after a broader author-led source assessment.

These are open questions, not promised results or reasons to reinterpret the recorded negative outcomes.
