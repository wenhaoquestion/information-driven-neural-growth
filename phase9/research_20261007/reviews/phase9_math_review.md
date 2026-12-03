# Phase 9 independent adversarial mathematical review

Date: 2026-10-07. This is an internal independent proof review, not external peer review, formal verification, or a historical-priority assessment. No numerical computation, dependency installation, or training was used. All Phase 8 files were read only.

**Decision: the written four-state arbitrary-weight upper-bound proof passes this review.** Combined with the established Phase 8 endpoint construction, it closes the deterministic and stochastic four-state two-/three-capacity degree envelope at **Θ(r²/log² r)**. Its argument does not prove the same upper bound for arbitrary source counts. Separately, explicit counterexamples show that the classical-coordinate partition-comparison method itself has an unavoidable **Θ(r² log r)** worst-case distortion, even on a three-state source whose actual hierarchy price is one.

## 1. Exact object reviewed

Reviewed the complete candidate:

`phase9_research_work/research/degree_gap/weighted_four_state_upper.tex`

SHA-256:

`6da98f955a6cbea3c61f9771a6df3005687826bbe56465522a78b8d6aebaf6f8`

This is the final ε = 16/R version, with the implicit estimate starting at R ≥ 128 and the R(log R)² estimate starting at R ≥ 256. Earlier conversational versions used ε = 64/R and different thresholds; this review is of the stated file, not those versions.

The baseline material read includes `manuscript/curvature_hierarchy.tex`, `manuscript/unequal_weights_endpoint.tex`, `manuscript/all_capacity_bound.tex`, `manuscript/uniform_log_upper.tex`, and both Phase 8 extension audit reports. The Phase 8 lower proof was independently checked at the level of its exact kernels, scale, and hierarchy coverage; no defect relevant to combining it with the new upper bound was found.

## 2. Why a naive weighted extension would fail

Before reviewing the candidate, I independently tested the equal-mass proof's three-point reduction. Its two numerical consequences,

\[
q\le T/R^2,\qquad P_{AB}+q\le2T/R,
\]

do not imply a degree-only bound for an arbitrary weighted triple. With constant curvature, locations (0, 1/2, 1), and weights (1, ε², ε), their exact costs are

\[
P_{AB}=\frac{\varepsilon^2}{8(1+\varepsilon^2)},\quad
q=\frac{\varepsilon^2}{8(1+\varepsilon)},\quad
T=\frac{\varepsilon+(\varepsilon^2+\varepsilon^3)/4}
        {2(1+\varepsilon+\varepsilon^2)}.
\]

Both inequalities hold with R = ε^(-1/2), which is unbounded at degree zero. The full derivation is in `research/adversarial/weighted_triple_obstruction.tex`.

This counterexample is a real obstruction to a tempting proof shortcut. The new proof avoids it by choosing the triple through the relative inner masses and retaining the second triple's information in the common coarse denominator Q. The choice u ≤ v is essential to both pointwise kernel ratios. It is not an assumption that may be imposed on an arbitrary isolated triple.

## 3. Flat optimizer geometry and hierarchy quantifiers

Positive OPT₃ on four states forces four distinct posteriors. For scalar Bregman costs, differences between two fixed-center costs are affine in the data location and have the sign ordering needed for interval Voronoi cells. Thus flat optima can be chosen contiguous with arbitrary positive weights. Recomputing weighted arithmetic centers cannot increase cost. Strict convexity fills the allowed budget when all four locations are distinct.

For any ordered weighted triple, its curvature kernel dominates each adjacent-pair kernel. The two pair kernels have disjoint interiors, so

\[
T_{ABC}\ge P_{AB}+P_{BC},\qquad
T_{BCD}\ge P_{BC}+P_{CD}.
\]

This has no equal-mass hypothesis. If AB is a cheapest adjacent pair, the only incompatible contiguous coarse split, A | BCD, is no better than AB | CD; therefore compatible flat optima exist. The reflected argument treats CD. Thus a hierarchy price larger than one permits the conflict reduction OPT₃ = q = P_BC and OPT₂ = Q = P_AB + P_CD.

The candidate then uses only explicit feasible hierarchies:

\[
R\le\min(P_{AB},P_{CD})/q,\qquad
R\le T_{ABC}/Q,\qquad R\le T_{BCD}/Q.
\]

It does not assume that every optimal hierarchy is contiguous, or incorrectly omit noncontiguous alternatives. Such alternatives could only decrease R. In particular, for either selected triple,

\[
q/T\le1/(2R^2),\qquad (p+q)/T\le2/R.
\]

These implications were independently rederived.

## 4. The new weighted kernel step

After reflection if necessary, the chosen triple is (0, c, 1), with original weights (u, v, w) satisfying 0 < u ≤ v and w > 0. The four displayed kernels in the candidate are exact. In particular the triple kernel is

\[
K(t)=\min\{ut+v(t-c)_+,\ w(1-t)+v(c-t)_+\}.
\]

This follows by writing the Jensen kernel as the smaller of the weighted left and right hinge sums. The auxiliary outer-pair kernel H = min(ut, w(1-t)) obeys

\[
0\le K-H\le k_q+k_p.
\]

The inequality is an elementary min-function inequality on each side of c. It does not need comparable outer masses, a lower bound on w, or a lower bound on c or 1-c.

For t < c, the candidate uses K ≤ ut and v ≥ u; for t > c, it uses K ≤ ut + v(t-c). These give exactly the stated ratios. The stronger uniform bound outside |t-c| ≤ εc is ε/(1+2ε), not merely an unspecified constant times ε. This is sufficient for the subsequent numerical constants.

The proof never divides by H(c). That value can become arbitrarily small and would invalidate a uniform estimate if used without care. The one-sided bound H(t) ≤ ut avoids this problem.

## 5. Every explicit constant in the localization argument

For R ≥ 128, ε = 16/R ≤ 1/8. With S = p + q ≤ 2T/R,

\[
\int_{I^c}Kg\le\frac{1+2\varepsilon}{\varepsilon}S
\le\frac{5T}{32},\qquad S\le T/64.
\]

Consequently ∫_I Hg ≥ 53T/64. Since H ≤ u(1+ε)c and |I| ≤ 2εc, the weaker stated peak lower bound

\[
g(t_0)\ge T/(4\varepsilon u c^2)
\]

is valid, including when I is truncated by the endpoint 1.

The interval E = [c/4, c(1-2ε)] has length at least c/2, lies strictly to the left of every t₀ ∈ I, and is separated from t₀ by at most 3εc. Throughout E both terms in min(ut, v(c-t)) are at least 2uεc. All of these statements remain uniform as c approaches either endpoint.

Markov's derivative inequality gives ∫_E g ≥ |E| max_E(g)/(8r²). The available one-sided segment used to prove it always fits: its length is at most |E|/4. The Chebyshev extrapolation inequality has the correct argument 1 + 2d/|E|. The alternating-extrema proof included in the candidate is valid for degree at most r, including lower actual degree. Its exponential estimate is

\[
\exp(2r\sqrt{d/|E|})\le
\exp(\sqrt{24}\,r\sqrt\varepsilon)
\le\exp(20r/\sqrt R).
\]

Combining peak, extrapolation, interval kernel lower bound, and Markov mass gives

\[
q/T\ge\frac1{32r^2}\exp(-20r/\sqrt R).
\]

The already justified q/T ≤ 1/(2R²) therefore gives R² ≤ 16r² exp(20r/√R). The tiny-mass factors and the small interval length cancel exactly. No constant depends on a source mass or posterior gap.

## 6. Extraction of the sharp envelope

Put z = r/√R. The implicit estimate is equivalent to

\[
\log(R/16)\le20z+2\log z\le22z.
\]

The last step uses log z ≤ z for all z > 0, so it does not silently assume z ≥ 1. For R ≥ 256, log(R/16) ≥ (1/2) log R, yielding R(log R)² ≤ 1936r². The file's remaining cases justify the displayed explicit upper bound 1936r²/log²r for every integer r ≥ 2. In particular log²r ≤ r is valid throughout the required range.

The existing stochastic lower bound is Ω(r²/log²r), and a deterministic hierarchy is a permitted stochastic chain with identical flat denominators. Therefore the new deterministic upper bound closes both four-state envelopes. It also closes the all-capacity envelope restricted to four source states, since capacities one and four add no obstruction.

This does **not** change the existing arbitrary-source two-capacity O(r²) upper bound or the arbitrary-source all-capacity O(r² log r) upper bound. An unqualified claim that every weighted hierarchy problem has now been solved would be false.

The normalized-loss paragraph is also correct. Phase 8's lift divides every cell cost by 4M_n; with b = d² it gives OPT₃ ≤ d⁴/(4M_n) and OPT₂ ≤ 2d³/M_n. Since M_n ≥ 2 + d², these feasible upper bounds vanish. The sharp ratio theorem supplies no nonvanishing absolute-loss claim.

## 7. Independent negative result for the classical coordinate method

Complete self-contained proofs are in `research/adversarial/coordinate_obstructions.tex`.

First, let

\[
q_m(t)=\sum_{j=0}^{m-1}(1-t)^j,\qquad g=q_m^2.
\]

Then g has degree 2m-2 and is strictly positive. Exactly,

\[
(h(1)-h(0))^2=H_m^2,\qquad B_\varphi(0,1)=2H_m-H_{2m}.
\]

Thus h²/B ∼ log m. A degree-independent inverse comparison is false.

Second, define the endpoint Fejér polynomial

\[
F_m(t)=\frac{1-T_m(1-2t)}{2m^2t},\quad F_m(0)=1.
\]

It satisfies 0 ≤ F_m ≤ min(1, 1/(m²t)) and F_m ≥ 1/4 on [0, 1/(16m²)]. For curvature F_m⁴, of degree 4m-4, ∫√g ≤ 2/m² while B_φ(1,0) ≥ 1/(8192m²). Therefore B/h² ≥ m²/32768. The proposed r²/log r forward coefficient is false; adding m⁻⁸ to the curvature preserves the obstruction under strict positivity.

There is also a stronger common-generator obstruction. Set

\[
G_m(t)=m^4F_m(t)^4+q_m(1-t)^2.
\]

This strictly positive polynomial has degree 4m-4. On [0, 1/2], B/h² ≥ m²/147456. On [1/2, 1], the opposite ratio h²/B is at least

\[
\frac{(H_m-\log2)^2}{H_m+2/m^4}\sim\log m.
\]

Hence even the product of the best two comparison constants selected separately for each generator is Ω(r² log r).

The same obstruction holds for constants selected separately for each finite source. Use the three locations 0, 1/2, 1 with weights proportional to (1, η, η²). As η tends to zero, the partition merging the first two points has D/V_h tending to the first divergence ratio, and the partition merging the last two has V_h/D tending to the second. For each m one can choose positive η small enough to retain half of both limits. Thus any global two-sided comparison of all partition costs for this one source has distortion Ω(r² log r).

Yet **every three-state source has hierarchy price exactly one**, since only capacity two is nontrivial. This explicitly proves why coordinate distortion cannot be cited as a hierarchy lower bound. The result blocks an improvement obtained solely by sharpening either comparison coefficient, even if both constants are made source dependent. It leaves open a better arbitrary-source hierarchy theorem using additional structure or another method.

## 8. Remaining scope and verification limits

No substantive correction is required in the reviewed weighted candidate. There is no remaining mathematical blocker to incorporating it as an internally reviewed four-state theorem. The matching lower family is from Phase 8; the new work is the weight-uniform upper proof.

The general all-capacity logarithm remains unresolved as a hierarchy question. The coordinate-method obstruction proved here identifies a failed route to removing it; it is not evidence of an Ω(r² log r) hierarchy price. Historical novelty also remains outside this review and requires the separate literature audit.
