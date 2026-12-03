# Independent review of the M2 upper bound and four-heavy lower family

Reviewer: `m2_lower`, 2026-10-25. Analytical review only; no numerical computation, old-result rerun or edits to the reviewed drafts. Files reviewed: `upper_draft.md`, `independent_draft.md`, and the complete Phase4 `sharp_source_mass.tex`.

## Upper-bound check

I found no gap in the maximum-mass regrouping argument.

1. **Hellinger representative error.** For a fine cell with mass m and maximum-mass representative j, the stated identity V=E−||sum_i p_i(h_i−h_j)||²/m is exact. Since the j summand vanishes, weighted Cauchy–Schwarz gives V≥(p_j/m)E. KL dominates the squared square-root distance, and allowing the unrestricted Euclidean mean only lowers the sum of squares, so D(F)≥V. Therefore E≤(m/p_j)D(F)≤|F|D(F). No triangle-inequality factor is missing.

2. **Artificial regrouped cost.** Every fine cell is sent wholly to the original coarse cell containing its chosen representative. Distinct fine cells have distinct representatives. Evaluating at the original coarse centroid gives D_rep≤sum_F m_F KL(P_j||P_C)≤s A. The weights m_F are only used in this algebraic evaluation; they do not replace the original p_i in the entropy perturbation lemma.

3. **Entropy stacking.** In any nonempty regrouped cell U, the normalized original source weights satisfy p_i/p_U≥p_i≥gamma. Applying the square-root entropy lemma separately for each label and cell, then the Euclidean reverse triangle inequality, gives the stated global bound. All entropy summands are nonnegative and their sum is precisely cluster KL excess. Empty cells are simply omitted.

4. **Capacity and ratio.** A six-state fine optimum at capacity four has block size at most three. The regrouped partition has at most three cells and is coarsened by the original fine partition. The other feasible hierarchy preserves the coarse optimum and splits once. Thus rho≤min{u,3(1+sqrt(C_gamma/u))²}. Solving the monotone intersection gives the displayed K_gamma and leading upper coefficient sqrt(3). Distinct posteriors ensure positive denominators; no division by zero occurs.

The argument is independent of flat contiguity and covers noncontiguous hierarchy cells. It is a new use of an existing project perturbation lemma, not a new KL/Hellinger inequality.

## Four-heavy, two-rare lower-family check

The six-state family in `independent_draft.md` has four heavy masses c=(1−2w)/4 at epsilon, eta, eta+epsilon, 1−epsilon and two rare masses w at delta,1−delta. Here epsilon=w², eta=wL², delta=sqrt(log2/L). It is a valid interior six-state binary joint law for every sufficiently large L, with minimum mass exactly w.

The two competing scales are compatible: eta/(wL)→infinity but log(1/eta)/L→1. Consequently the heavy pair EF is cheap (O(w³/L²)), while merging it with A has cost asymptotic to 2c eta log(3/2), much larger than wL. E or F therefore does not act as a free ordinary middle posterior.

The pair table has exactly 15 entries when EF and CD are included: four near rare-heavy pairs, four far rare-heavy pairs, two near-zero foreign-heavy pairs, three opposite-heavy pairs, and the two cheap pairs. The asymptotic table is consistent. The KL-centroid identity is applied only at eta-scale anchors, where its correction O(w/L²) is valid; the epsilon=w² anchor is handled separately by the entropy expansion. This avoids an invalid Taylor approximation at the extreme endpoint.

For the fine benchmark, every four-cell partition is either a triple or two pairs. Any partition different from A|EF|CD|B contains a pair outside {EF,CD}; its cost is at least m_L~w delta L. This proves eventual unique fine optimality and its cost 2w log2.

The coarse classification is exhaustive: a four-point cell, triple plus pair, or three pairs. A foreign heavy pair gives cost much larger than wL. The sole four-point exception EFCD costs order wL. Among triples, only EFC costs order w delta L; its complementary states A,D,B require the near pair DB to achieve that scale. For three pairs, EF must be present to avoid a foreign heavy pair; then AC|DB is the only low-scale choice. These facts give A_L~2w delta L without needing a unique coarse optimizer.

If the fine partition is not its optimum, its fine ratio is at least m_L/B_L. If it is optimal, there are exactly six coarse coarsenings; the listed costs show that their minimum is asymptotic to wL. These cases cover every hierarchy, not just contiguous ones. The hierarchy AC|DB|EF refined to A|C|DB|EF attains the matching upper asymptotic. Hence the family coefficient 1/(2 sqrt(log2)) is established.

The at-most-to-exact saturation step preserves nesting and weakly reduces both costs. The lower conclusion therefore applies to the requested at-most formulation. No total-risk conclusion follows: the stated Bayes baseline ~wL³/2 dominates the excess scales, and the displayed feasible hierarchy indeed has total-risk price tending to one.

## Verdict and limits

Both reviewed arguments support the six-state deterministic excess envelope Theta(sqrt(log(1/gamma))). I found no material mathematical gap. This review is internal and does not certify external originality, the optimal envelope coefficient, or a stochastic extension. My independently derived three-heavy/three-rare family in `lower_draft.md` supplies a second mechanism with a weaker lower coefficient; it is not needed for the sharper four-heavy family result.
