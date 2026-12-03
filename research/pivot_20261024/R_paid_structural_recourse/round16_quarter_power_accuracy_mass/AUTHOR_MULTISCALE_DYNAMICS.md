# R16 author development: local birth defects and multiscale transfer gaps

Status: **strict partial, author development, not an independent review**. Neither frozen R16 endpoint is proved here. The exact local transport calculation below is a finite-atom statement; its cubic risk calculation is a surrogate statement. The density calculation is a continuous analytic diagnostic. Neither is substituted for the original TOTAL-risk problem or for a complete physical history.

Only this file was written by this author. Live `research/continuous_20261012/STOP.json` was checked before development and before this first write; it was absent. Scientific numerical runs, scans, evaluations, simulations, training, installs, external research, paid operations, and uploads: **0**. Algebra and inequalities below were derived analytically.

## 1. Exact finite local transport and a cubic defect calculation

Take an equal-mass atom lattice with N divisible by k(q+1), 1≤q≤k. Start from k equal-mass cells. Fix q consecutive cells, of total mass q/k, and leave every exterior token fixed. The target replaces those q cells by q+1 equal-mass cells in the same window. All indicated cuts are actual atom gaps.

The exact minimum moved mass for this local change, allowing arbitrary finite legal E actions and exactly one S, is

\[
 T_{k,q}=\frac{\lfloor q^2/4\rfloor}{k(q+1)}.
 \tag{1}
\]

In particular,

\[
 \frac{q-1}{4k}\le T_{k,q}\le\frac{q}{4k}.
 \tag{2}
\]

To prove this, let the new token occupy target rank p∈{1,…,q}. The q−1 old interior tokens retain their order. In window coordinates, old token r is at r/k; its target is rq/[k(q+1)] for r<p and (r+1)q/[k(q+1)] for r≥p. Their summed mass displacement is

\[
 \frac{1}{k(q+1)}
 \left[\frac{p(p-1)}2+
       \frac{(q-p)(q-p+1)}2\right].
\]

Minimizing the integer quadratic in p gives (1). Every legal history pays at least these net displacements because token identity and order are permanent and repeated crossings are charged. Equality is attained: move left-going old tokens in increasing order and right-going old tokens in decreasing order to their targets, then perform S at the omitted target gap. Each move is an E on adjacent cells with no token crossing. It is charged its actual crossed mass. The true merge buffer uses at most one additional resident object; performing all E actions before S fits the original stage capacity. Thus (1) is a physical transport calculation, not a static-potential proxy.

For the separate cubic surrogate C(P)=Σ(cell mass)^3, the target has k−q cells of mass 1/k and q+1 cells of mass q/[k(q+1)]. Its excess over the globally equal (k+1)-cell surrogate optimum is

\[
 D_{k,q}=\frac{k-q}{k^3}
     +\frac{q^3}{k^3(q+1)^2}-\frac1{(k+1)^2}
 =\frac{(k-q)(3kq+2k+2q+1)}
 {k^3(k+1)^2(q+1)^2}.
 \tag{3}
\]

Consequently,

\[
 0\le D_{k,q}\le\frac{3}{k^3(q+1)},
 \qquad
 D_{k,q}\ge\frac{1}{4k^3(q+1)}
 \quad(q\le k/2).
 \tag{4}
\]

One direct proof is to subtract 1/(k+1) from each target cell mass. The sum of squared deviations is

\[
 V=\frac{k-q}{k^2(k+1)(q+1)}.
\]

The cubic excess is Σδ_i²(l_i+2/(k+1)), lying between 2V/(k+1) and 3V/k. This also proves the stated bounds without asymptotic notation.

Equations (2) and (4) explain the relevant dynamic scale. A birth deficit spread across q cells has surrogate excess O(1/(k³q)) and actual local mass O(q/k). For an absolute surrogate allowance δ, choosing q on the scale min{k,1/(δk³)} gives the cost profile min{1,1/(δk⁴)}, whose sum is O(δ^(−1/4)). At q=1 there is no old-token movement, but the unsmoothed defect is on the larger scale k^(−3).

**Scope boundary.** This profile does not prove a complete path upper bound: every local lemma starts from an exactly equal k-cell grid, whereas its output is generally not the exactly equal grid required by the next application. The cubic surrogate is not the original binary TOTAL risk. Concatenation and risk comparison require additional arguments. The calculation does show why charging an unsmoothed one-cell birth defect at every capacity, or treating its k^(−3) threshold as a necessary transport threshold, misses a legitimate smoothing mechanism.

## 2. Independent-block budget accounting does not automatically give a logarithm

The following statement is conditional algebra, not a decomposition theorem for the physical problem. Suppose independent blocks have masses w_j>0, Σw_j=1, local profile coefficients a_j>0, and absolute error allowances δ_j>0. Suppose, in addition, that a simultaneous construction had already supplied local cost certificates of the form

\[
 M_j\le Cw_j\left(\frac{w_ja_j}{\delta_j}\right)^{1/4}.
 \tag{5}
\]

Under Σδ_j=δ, the smallest sum of the right sides is exactly

\[
 C\delta^{-1/4}
       \left(\sum_j w_ja_j^{1/5}\right)^{5/4}.
 \tag{6}
\]

Indeed, writing b_j=w_j^(5/4)a_j^(1/4), Hölder gives

\[
 \sum_jb_j^{4/5}
 \le
 \left(\sum_jb_j\delta_j^{-1/4}\right)^{4/5}
 \left(\sum_j\delta_j\right)^{1/5}.
\]

Equality is attained by δ_j proportional to b_j^(4/5)=w_ja_j^(1/5). If Σw_ja_j≤A, concavity further bounds (6) by C(A/δ)^(1/4). In particular, copying equal-strength blocks across many scales does not, under these assumptions, multiply the cost by their number or by a logarithm: each block carries its own mass factor, and the single global error budget must be allocated only once.

This is not an upper bound for arbitrary sources, nor a disproof of multiscale lower bounds. For the original problem one must first justify a single legal history, the assignment of the global capacities to blocks, the behavior of cross-block tokens, and comparison with original unrestricted U_k. Conversely, a lower-bound argument cannot assume that every block receives the full global error allowance or a prescribed share of it. A genuine super-quarter-power obstruction would have to survive this error-allocation freedom or expose a failure of the independent-block model.

## 3. A continuous Fisher-density inequality: proved, but only diagnostic

Let θ∈[0,π/2], let ρ be a nonnegative probability density, and set

\[
 H=\int_0^{\pi/2} h(\sin^2\theta)\rho(\theta)\,d\theta,
 \qquad I=\int_0^{\pi/2}\rho(\theta)^{3/5}\,d\theta.
\]

Then

\[
 I\le2(\pi/2)^{2/5}H^{1/5},
 \qquad
 \frac{I^{5/4}}{(\varepsilon H)^{1/4}}
 \le 2^{3/4}\sqrt\pi\,\varepsilon^{-1/4}.
 \tag{7}
\]

Proof. Put d(θ)=min{θ,π/2−θ}. Concavity of binary entropy gives h(x)≥min{x,1−x}; the sine chord bound gives min{sin²θ,cos²θ}≥4d(θ)²/π². Thus ∫d²ρ≤π²H/4. With A=(π/2)√H and v=1+d²/A², one has ∫ρv≤2. Hölder with exponents 5/3 and 5/2 gives

\[
 I\le(\int\rho v)^{3/5}
       (\int v^{-3/2})^{2/5}.
\]

The second integral is at most

\[
 2A\int_0^\infty(1+u^2)^{-3/2}\,du=2A.
\]

Hence I≤2A^(2/5), which is (7). The density assumption implies H>0.

For a smooth strictly increasing posterior quantile θ(t) with inverse mass density ρ=dt/dθ, a change of variables yields

\[
 \int_0^1\theta'(t)^{2/5}\,dt
 =\int_0^{\pi/2}\rho^{3/5}\,d\theta.
\]

Thus the coefficient appearing in the conditional budget calculation can have an entropy-controlled quarter-power normalization in this smooth model. This supplies no finite-atom theorem: arbitrary quantile functions have jumps, local Fisher expansions need error control, and atom gaps may prohibit the continuous target cuts. It also supplies no transport construction, no comparison to all original U_k, and no all-history lower bound. It is retained only to record why a bare direct sum of smooth local Fisher bands does not by itself exhibit the requested divergent logarithmic gain.

## 4. General-source transfer gaps retained explicitly

The following issues remain open here and cannot be treated as administrative details:

1. A local defect lemma must be made compatible across all capacities on one token history. Replacing the current output by a fresh equal grid would incur real mass.
2. A useful approximation theorem must compare to original unrestricted at-most U_k with its original H0, rather than to a compressed source, a chosen block model, or a cubic surrogate optimum.
3. Large indivisible atoms and abrupt changes of posterior spacing invalidate smooth small-cell expansions unless handled separately. A continuous Fisher coordinate does not make unavailable atom gaps available.
4. Macroblock changes must preserve actual old tokens or pay their relocation. A reference partition is not a free physical reset.
5. A lower bound must cover all approximate output choices and all qualified free P2, including error-budget transfers across blocks and repeated E visits. Local event estimates alone do not establish the normalized divergent infimum.

No static potential A_k, terminal count, or restricted action count is used as a proxy for actual mass in the claims above. No transient risk cap or restriction on J has been introduced.

## 5. Abandoned alternative family construction and collaboration record

Before learning the upper author's cleaner construction, this author explored the finite Fisher-flat family

\[
 m_i=1/N,\quad
 x_i=\frac{1+\sin((2(i-1/2)/N-1)/4)}2,
\]

with a large dyadic K on the scale ε^(−1/4), N=K^8, exact optimal outputs below K, and approximately equal grids within dyadic macroblocks above K. The tentative ingredients were a fifth-order cell remainder, an exchange argument bounding optimal cell masses, prefix grid rigidity, explicitly charged macroblock refinements, and a free-split tail near capacity K²/4.

This alternate construction was **not completed as a checked theorem** and is not delivered as a certified upper bound; tentative constants communicated during development are withdrawn from the claim set. It was abandoned because the upper author reported a stronger, cleaner factorial-grid construction in which macroblock changes use existing cuts. No scientific experiment was run and no alternate source file was written. The abandonment preserves the attempted mechanism rather than treating it as evidence for either frozen endpoint.

The root communicated the upper author's outline: small fixed Fisher amplitude; L the least power of two at least ε^(−1/4); N divisible by L²(2L)!; epochs with k from L2^j to L2^(j+1), B=4^j equal macroblocks, and balanced local grids. At an epoch endpoint, the equal local cell count is divisible by four whenever another such refinement is required, so selecting every quarter of the existing local cuts makes four child macroblocks without a physical move. The within-epoch local move estimate in (1) is consistent with a geometric cost sum on this outline. This is an **author-level consistency observation**, not an independent review or a verification of the complete upper-author manuscript. This author did not read that manuscript before this file's first write.

## 6. Exact content-read inventory and delivery limits

Frozen R16 files read in full:

- `research/pivot_20261024/R_paid_structural_recourse/round16_quarter_power_accuracy_mass/QUESTION.md`
- `research/pivot_20261024/R_paid_structural_recourse/round16_quarter_power_accuracy_mass/OPERATION_PROTOCOL.md`
- `research/pivot_20261024/R_paid_structural_recourse/round16_quarter_power_accuracy_mass/QUALITY_ADDENDUM.md`
- `research/pivot_20261024/R_paid_structural_recourse/round16_quarter_power_accuracy_mass/DISPATCH.json`
- `research/pivot_20261024/R_paid_structural_recourse/round16_quarter_power_accuracy_mass/DISPATCH_MESSAGE.md`

Additional content read: `research/continuous_20261012/AUTHORIZATION.md`. The live STOP path was absent. A filename-only inventory also exposed prior author filenames, but no prior-round research manuscript or prior author content was opened. No other author manuscript was read. Root messages described the current upper author's outline and the accepted dependencies; those messages did not constitute formal review evidence.

Deliverable: the exact local mass formula (1), the surrogate identities and bounds (3)–(4), the conditional budget optimization (6), the continuous density inequality (7), and explicit unresolved transfer requirements. None alone answers the full-source quarter-power upper question or supplies a stronger all-history negative family. Any later edit to this first-write file must be announced so the root can preserve the actual pre-edit bytes.
