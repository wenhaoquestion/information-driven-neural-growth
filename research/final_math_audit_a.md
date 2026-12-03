# Final mathematical read: reviewer A

Date: 2026-09-13. Read the drafted `manuscript/main.tex`, including the stochastic pathwise argument and source-mass proof, and `manuscript/general_losses.tex`. Rechecked the secondary `research/onset_theorem.md`. No main-manuscript files were edited by this reviewer.

## Main manuscript: one local hypothesis correction found and resolved

In the initially reviewed proof of the four-state source-mass bound, the preliminary KL/Hellinger comparison assumed `P_j/Q_j<=M on the support of Q`, then said coordinates with Q_j=0 also have P_j=0. That implication is false without absolute continuity. For example, P=(1/2,1/2), Q=(1,0) satisfies the displayed ratio restriction on the support of Q but has infinite KL divergence.

**Resolved:** the lead researcher replaced the hypothesis by `P_j<=M Q_j for every coordinate`, verified at `manuscript/main.tex:567` in the subsequent read. The actual cell-mixture application already satisfies this stronger hypothesis, so the theorem, its constant, and its boundary scope are unaffected. This was a correction to an auxiliary statement, not a counterexample to the source-mass theorem. No mathematical correction from this review remains open.

## Main mathematical conclusions after that correction

1. **The source-mass constant 10 is justified.** The proof correctly obtains `V(P)<=D(P)<=2(2+log(1/gamma))V(P)`. In a weighted m-point cluster, the pair-cost identity yields `(m-1)s_*` as a lower bound, so every two-cell partition on four points has `V_2^*>=2s_*`. Moving the lighter member of the minimum-cost pair gives at most `3V_2^*+4s_*<=5V_2^*`. If its old cell empties, splitting a union of the three finer cells restores two cells while preserving the chosen pair. The final KL factor is therefore 10, not 14. Zero-optimum cases are correctly expressed without division; zero target probabilities are allowed because all cell mixtures dominate their constituents.

2. **The stochastic pathwise representation reproduces the complete joint law.** Independent row tables for K_3 and G ensure `P(F(x)=z_3,G_0(z_3)=z_2)=K_3(z_3|x)G(z_2|z_3)`. Their joint independence from (X,Y) justifies using the original source law inside each conditional table realization. The conditional deterministic encoders are nested. Refining the finer partition to three cells while retaining two existing coarse cells, or creating two groups when there was one coarse cell, gives an exact hierarchy and cannot increase either conditional entropy. The expected coordinate lower bound therefore applies to arbitrary stochastic Markov refinement. No seed is silently provided in the feasible encoder model.

3. **The claimed stochastic constant matches the proof's scope.** The random-hierarchy formula is exact eventually; the feasible three-output stochastic construction proves an asymptotic upper bound. The manuscript correctly refrains from identifying that feasible construction with the finite-L stochastic optimizer. Its fixed routing probability one half yields the matching coefficient `1/(4sqrt(log 2))`.

4. **The total-risk versus excess-risk distinction is maintained.** The Shannon family has baseline `B_0=o(w)`, enough for the total-risk theorem. The general-generator section explicitly claims only excess risk. Its uniform-in-z remainder is justified at each fixed epsilon by differentiability and an adaptively reduced w, rather than by an unjustified curvature bound uniform near the endpoint.

5. **No other claim exceeds the mathematical proof in the reviewed text.** The source and target alphabets are finite; hard output cardinality is distinguished from an information-rate budget; the controller's information and Markov restrictions are specified; the upper source-mass rate is not called sharp; robustness neighborhoods are not claimed uniform; and the absolute risks are explicitly acknowledged to vanish. The result does not claim neural realizability or finite-sample performance.

The independent numerical constant checks from the earlier review remain recorded in `research/main_review_checks.py` and `research/main_review_checks.json`; they are supplementary counterexample searches, not substitutes for these proofs.

## Secondary onset direction: explicit standalone status

`research/onset_theorem.md` is a **separate research direction and is not part of the main hierarchy manuscript**. It contains a complete proposed proof of the small-information expansion

\[
F_k(R)=\eta R-\frac12\min_{d\in K_k}Q(d)\,R^2+o(R^2)
\]

under the strict gap between the KL contraction coefficient and the local chi-square coefficient. Here K_k is formed from at most k normalized maximizing posterior directions. The note includes an unrestricted-encoder converse, cardinality treatment, an exact-linearity criterion, and a symmetric-channel formula for the leading loss from a limited alphabet. The proof was independently developed and checked by reviewer A from the root's conjectured formula; a complete independent review by the lead researcher or another reviewer has not yet been recorded.

The explicit feasible-encoder calculations in `research/onset_experiment.py` were run and saved, and the figure was inspected. They verify the constructed curves approach the proposed coefficients. They do not constitute a numerical global optimization or prove the theorem.

**Novelty search remains incomplete.** The record identifies substantial overlap with Ngampruetikorn--Schwab's 2021 single-posterior onset perturbation and Benger--Asoodeh--Chen's 2023 exact Hamming-channel cardinality theorem. The candidate additional content is the full global value expansion for multiple maximizing directions and its quantitative fixed-cardinality penalty. No equivalent theorem was located in the targeted searches performed, but broader convex-analytic prior equivalence has not been excluded. This note should be delivered as preserved secondary work, not presented as a separately established publication-level contribution or silently folded into the main claims.
