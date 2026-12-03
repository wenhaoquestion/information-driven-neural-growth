# Independent review: uniform-N far-anchor lower embedding

**Verdict: PASS.** The frozen proof establishes the stated uniform-in-N lower construction, exact preservation of the deterministic quartet price for its constructed sources, and the claimed full-domain bounded strictly proper losses. I found no mathematical issue requiring a change to the proof.

Reviewed on 7 October 2026 by the independent upper-bound research agent. This is internal mathematical review, not external peer review or formal verification.

## Frozen source and dependencies checked

- Reviewed source: `phase10_research_work/research/adversarial/lower_embedding_subtask/uniform_N_far_anchor_embedding.tex`
- SHA-256: `80e0830e85c9f110146d44f941ddec3bd9cb60e3eae6857b221ee5e2d90188fb`
- Inherited quartet construction checked against: `phase9_research_work/manuscript/endpoint_lower.tex`
- Inherited two-level stochastic comparison checked against: `phase9_research_work/manuscript/random_table_rounding.tex`

The frozen source was read without modification. No proof build, experiment, or code execution was needed for this review. A separate read-only normalization reviewer independently checked the coordinate change, degree, bounded loss, and constants and agreed with the conclusions below.

## 1. Global curvature floor and anchor penalty

Phase 9 defines κ_n as a normalized square of a real polynomial, so κ_n is nonnegative on the entire real line, not merely on the quartet hull. Therefore g_n(x) = κ_n(x) + κ_n(1−x) + b satisfies g_n ≥ b > 0 globally. Its degree is exactly 2n because the two squared degree-n polynomials have positive leading coefficients of the same even degree; their leading terms do not cancel.

For N ≥ 5, m = N−4, λ = 1/2, η = 1/(2m), and sufficiently large n with a ≥ b, every source mass is at least μ = min(λb,η). The four core masses sum to λ and the anchor masses sum to 1/2, so the full source is a probability distribution with all masses positive.

Every pair involving an anchor has auxiliary-coordinate separation at least L = 2/√(bμ): anchors are placed at −jL and all core states lie in [0,1]. Strong convexity gives

\[
D(u,v)\ge \frac b2\frac{p_up_v}{p_u+p_v}(u-v)^2
\ge \frac{b\mu}{4}L^2=1.
\]

Both inequalities have the correct factor. The first follows by subtracting bx²/2 from the generator. The second uses p_up_v/(p_u+p_v) ≥ min(p_u,p_v)/2. For any nonsingleton cell containing an anchor, select the anchor and another member of that cell. Jensen decomposition with the original weights gives D(cell) ≥ D(selected pair) ≥ 1. This applies to noncontiguous cells as well.

## 2. Deterministic lower bound and exact-cardinality reduction

Any hierarchy with at most N−1 fine and N−2 coarse cells can be refined to exact cardinalities without increasing either cost: first split fine cells inside their current coarse cells until the fine level has N−1 cells; then split coarse cells into unions of these fine cells until there are N−2 coarse cells. The latter operation is possible because there are N−1 fine cells. Thus an exact hierarchy has one fine pair and its coarse partition merges precisely two fine blocks. A lower bound for every refined hierarchy also lower-bounds the original hierarchy.

The inherited quartet estimates are used with the correct original weights:

\[
bd/2\le P\le4bd,\qquad 0<q\le bd^2,\qquad
T\ge b/4,\qquad J\ge b/2.
\]

Core cell costs scale by λ when their four source masses are multiplied by λ. Every non-BC core pair has cost at least λP; every anchor pair has cost at least 1 > λP for an absolute sufficiently large n. Therefore a fine pair other than BC gives ratio at least P/q ≥ 1/(2d).

When the fine pair is BC, a coarsening among the remaining core blocks has cost at least λb/4, including the noncontiguous coarsening AD|BC. A coarsening involving an anchor has cost at least 1, which is larger. Dividing by the feasible coarse bound 2λP ≤ 8λbd gives at least 1/(32d). Neither this argument nor its cardinality reduction presumes contiguous hierarchy optima.

## 3. Exact deterministic price preservation

This strengthening is valid, including for arbitrary noncontiguous hierarchies and at-most capacity constraints.

Let C be the total Jensen cost of merging the scaled four-state core into one cell. For t in [0,1], its kernel is the minimum of the positive and negative hinge sums. Each side is bounded respectively by λ(1−t) and λt. Hence

\[
K(t)\le\lambda\min(t,1-t)\le\lambda/2,
\qquad C\le\frac\lambda2\int_0^1g_n
=\frac{2+b}{4}<1.
\]

The threshold b < 2 is absolute and is already weaker than the eventual quartet requirements.

Any flat partition with an anchor in a nonsingleton cell costs at least 1. A core-only candidate costs at most C < 1, so every flat optimum at both capacities leaves all m anchors as singleton cells. The remaining core capacities are exactly at most three and at most two. Thus, writing q_4 and Q_4 for the actual original quartet flat optima,

\[
\operatorname{OPT}_{N-1}=\lambda q_4,
\qquad \operatorname{OPT}_{N-2}=\lambda Q_4.
\]

Choose a flat-optimal core fine partition and any compatible two-cell core coarsening. Its fine ratio is 1 and its coarse cost is at most C. Since C ≥ λQ_4, this gives an augmented hierarchy with price at most C/(λQ_4).

In contrast, a hierarchy with an anchor in a nonsingleton coarse cell has coarse ratio at least 1/(λQ_4), strictly greater than C/(λQ_4). Every fine anchor merge also persists at the coarse level because of refinement. Consequently no optimal augmented hierarchy can merge an anchor at either level. Removing the singleton anchors leaves a genuine unrestricted quartet hierarchy, and lifting any quartet hierarchy supplies the converse direction. This proves the claimed exact identity

\[
\rho_{N,\mathrm{det}}=\rho_{4,\mathrm{det}}.
\]

This identity concerns the specifically constructed embedding. It does not assert equality for the quartet restriction chosen from an arbitrary source, and it does not assert exact stochastic price preservation.

## 4. Uniform-in-N quantifiers and stochastic comparison

The quantifiers are correct: there are absolute c,r₀ such that for every finite N ≥ 4 and every integer r ≥ r₀, a source and generator exist with the claimed properties. The source and generator are allowed to depend on both N and r.

The restrictions on n come only from the original quartet and absolute inequalities, such as a ≥ b, λP < 1, and C < 1. All are independent of N. Increasing N changes μ, L, the affine span s, and the normalization M. It imposes no additional degree threshold because the anchor penalty follows from the global curvature floor and arbitrarily large auxiliary separations are permitted. After normalization the minimum posterior gap can shrink with N; the proposition does not forbid that.

The inherited random-table argument proves ρ_det ≤ 2ρ_stoch for every finite source with these two levels: conditioning on independently sampled encoder/coarsener tables yields a deterministic hierarchy, revealing the tables decreases both Jensen distortions in expectation, and a realization has sum of normalized distortions at most twice the stochastic maximum. The source distribution and flat denominators remain fixed because the sampled tables are independent of the source. Consequently the deterministic lower bound 1/(32d) implies the stated stochastic lower bound 1/(64d). No assertion of stochastic embedding equality is needed or used.

For n = floor(r/2), sufficiently large r gives n ≥ r/3 and log n ≤ log r. Therefore

\[
\frac1{64d_n}=\frac{n^2}{1024(\log n)^2}
\ge\frac{r^2}{9216(\log r)^2}.
\]

The numerical constant c = 1/9216 is correct. The N = 4 case is the original Phase 9 theorem and has the same degree threshold after enlarging one absolute r₀ if necessary.

## 5. Interior support and proper-loss normalization

With s = 2(1+mL), t = −mL−s/4, and x = sy+t, the auxiliary endpoints x = −mL and x = 1 map exactly to y = 1/4 and y = 3/4. All N distinct states therefore remain distinct and lie in the required interior interval. The full report interval y ∈ [0,1] corresponds to the compact auxiliary interval [t,t+s], which contains both the source hull and [0,1].

The number M = max_[t,t+s] g_n is finite and positive. For the transformed generator φ̃(y) = φ_n(sy+t)/(s²M), differentiation gives

\[
\widetilde\varphi''(y)=g_n(sy+t)/M\in(0,1]
\]

throughout the full report interval. Its degree is exactly 2n. Weighted means transform affinely, so every source-cell cost, flat optimum, and hierarchy-level distortion is multiplied by the same factor 1/(s²M). All prices, including the exact deterministic identity, survive the change of coordinates and normalization.

The displayed losses

\[
\ell(q,1)=\int_q^1(1-v)\widetilde g(v)\,dv,
\qquad
\ell(q,0)=\int_0^qv\widetilde g(v)\,dv
\]

are smooth and lie in [0,1/2] for all q ∈ [0,1]. At posterior p their conditional-risk derivative is (q−p)g̃(q), with g̃ > 0. Thus the unique minimizer is q = p, including the endpoint cases. Differentiating B_φ̃(p,q) in q yields the same derivative, and both regret expressions vanish at q = p, verifying the claimed Bregman regret orientation exactly. Symmetry is not required.

## 6. Absolute-risk bookkeeping and limits

The normalized flat bounds have the correct powers and constants: b = d² gives q ≤ d⁴ and 2P ≤ 8d³, so

\[
0<\widetilde{\operatorname{OPT}}_{N-1}
\le\frac{\lambda d^4}{s^2M},
\qquad
0<\widetilde{\operatorname{OPT}}_{N-2}
\le\frac{8\lambda d^3}{s^2M}.
\]

Because [t,t+s] contains [0,1], M ≥ ∫₀¹g_n = 2+b. Together with s ≥ 2 and λ = 1/2, this proves the displayed d⁴/16 and d³/2 bounds for N ≥ 5, uniformly in N. For completeness, the inherited N = 4 normalization gives bounds d⁴/8 and d³, so vanishing also holds uniformly over all N ≥ 4 after this harmless change of constants.

The raw anchor penalty of 1 is multiplied by 1/(s²M) after bounded-loss normalization. The proof correctly avoids claiming a nonvanishing absolute penalty, absolute excess-risk separation, or uniform positive posterior gap. Its lower bound concerns multiplicative hierarchy price.

## Remaining issues

None requiring correction. In the exact-preservation paragraph, “touching an anchor” is naturally read as placing an anchor in a nonsingleton cell; singleton anchors themselves have zero cost. The surrounding proof makes that interpretation clear. Expanding that phrase when integrating the result into a final manuscript would improve wording but is not a mathematical repair.
