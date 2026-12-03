# Independent review of the Phase 9 coordinate obstruction

Date: 7 October 2026. Reviewer: degree-gap research agent, independently of the coordinate-obstruction author. This is an internal mathematical review, not external peer review, formal verification, or a priority assessment.

**Decision: PASS. No substantive correction is required.** The separate comparison losses are sharp in degree order. More strongly, one strictly positive polynomial generator and one three-state positive-weight source force a global partition-comparison distortion of order at least (r^2\log r\), while their actual deterministic and stochastic all-capacity hierarchy prices are exactly one. The distinction between comparison distortion and hierarchy price is correct and essential.

## Exact frozen source

Reviewed the complete file:

`phase9_research_work/research/adversarial/coordinate_obstructions.tex`

Its SHA-256, checked before this review, is:

`2b7556bea8f30f567c14450f4600664c47421b052a43ca3abaf8eeaeeb6f016e`

The source was not edited. The review also uses the already reviewed Phase 8 uniform oriented comparison to justify the upper sides of the stated sharp orders.

## 1. Harmonic-polynomial inverse comparison

The polynomial

\[
q_m(t)=\sum_{j=0}^{m-1}(1-t)^j
\]

has degree (m-1\), is at least one on the full interval, and has the indicated continuation (q_m(0)=m\). Therefore (g_m=q_m^2\) is strictly positive of degree (2m-2\), and its coordinate length is exactly

\[
A=\int_0^1q_m(t)\,dt=H_m.
\]

The orientation is correct: (B_\varphi(0,1)=\int_0^1tg_m(t)\,dt\). Expanding the square numerator gives exactly (B_-=2H_m-H_{2m}\). Consequently (A^2/B_-\sim\log m\), with a positive denominator. The degree-at-most-(r\) choice (m=\lfloor r/2\rfloor+1\) is valid and provides the lower order for all sufficiently large degree limits. Combining with the Phase 8 upper bound (2\log(64r^2)+1/4\) gives the claimed (\Theta(\log(r+2))\) order.

## 2. Endpoint Fejér polynomial and forward comparison

The apparent quotient defining (F_m\) is a polynomial: the numerator vanishes at (t=0\), and its nonzero leading coefficient has degree (m\) before division. The limit is (F_m(0)=1\), as follows either from (T_m'(1)=m^2\) or the trigonometric formula. With (\theta=\arcsin\sqrt t\), the displayed identity

\[
F_m(t)=\left(\frac{\sin(m\theta)}{m\sin\theta}\right)^2
\]

has the correct factor of two. It proves nonnegativity and both upper bounds (F_m\le1\) and (F_m\le1/(m^2t)\). The geometric-sum estimate remains valid for every integer (m\), including points where its continued value is needed.

Thus (g_m=F_m^4\) has degree (4m-4\), and

\[
\int_0^1\sqrt{g_m}\le2/m^2.
\]

For (0\le t\le1/(16m^2)\), the bound (\sqrt t\le\theta\le2\sqrt t\) applies and gives (m\theta\le1/2\). Combining (\sin(m\theta)\ge m\theta/2\) with (\sin\theta\le\theta\) proves (F_m\ge1/4\). The source's lower bound

\[
B_\varphi(1,0)\ge1/(8192m^2)
\]

uses (1-t\ge1/2\) and is conservative. Division by (A^2\le4/m^4\) gives exactly (m^2/32768\). Adding (m^{-8}\) retains the degree and makes the curvature strictly positive; the stated coordinate-length bound (3/m^2\) and resulting (m^2/73728\) bound also check.

The Phase 8 upper coefficient (8r^2\) supplies the other side of (U_r=\Theta((r+1)^2)\). Positive rescaling of curvature multiplies both divergence and squared coordinate length by the same factor, so rescaling to curvature at most one preserves these conclusions.

## 3. Both losses for the same generator

The proposed common curvature is

\[
G_m(t)=m^4F_m(t)^4+q_m(1-t)^2.
\]

It is strictly positive because the second term is at least one. Its degree is exactly (4m-4\) for every (m\ge2\): the first term has that degree and positive leading coefficient, whereas the second term has lower degree (2m-2\). There is no leading-term cancellation.

On the left half, (q_m(1-t)\le1/(1-t)\), so the coordinate length satisfies

\[
A_L\le2+\log2<3.
\]

On the short interval ([0,1/(16m^2)]\), the factor (1/2-t\) is at least (1/4\). Together with (F_m^4\ge1/256\), this yields

\[
B_\varphi(1/2,0)\ge m^2/16384,
\qquad B_\varphi(1/2,0)/A_L^2\ge m^2/147456.
\]

These are the correct divergence orientation and constants.

On the right half, substitution (s=1-t\) gives

\[
A_R\ge H_m-\sum_{j=1}^m2^{-j}/j\ge H_m-\log2.
\]

The Fejér contribution there obeys (m^4F_m^4\le16/m^4\); integrating against (1-t\) on a half interval contributes at most (2/m^4\). The harmonic contribution is bounded by its integral over the full interval. Thus

\[
B_\varphi(1,1/2)
\le2H_m-H_{2m}+2/m^4
\le H_m+2/m^4.
\]

The resulting lower bound

\[
\frac{A_R^2}{B_\varphi(1,1/2)}
\ge\frac{(H_m-\log2)^2}{H_m+2/m^4}
\sim\log m
\]

is therefore valid. The forward and inverse ratios are taken on different intervals of the **same** generator, which is sufficient to force the product of its best global comparison constants to be (\Omega(m^2\log m)\).

## 4. Transfer to one three-state source

For locations (x,y\) with original weights (a,a\eta\), homogeneity factors out (a\) exactly before any limit. Differentiating the remaining Jensen expression at (eta=0\) gives

\[
\frac{D_\varphi(\{x,y\})}{a\eta}\longrightarrow B_\varphi(y,x).
\]

The exact weighted variance is

\[
V_h(\{x,y\})=\frac{a\eta}{1+\eta}|h(y)-h(x)|^2.
\]

Thus both two-point limits in the source are correct. For the single source with weights proportional to (1,\eta,\eta^2\), the second cell has (a=\eta\). This causes no problem: (a\) cancels from the quotient exactly, even though it now varies with (eta\). The probability normalization (1+\eta+\eta^2\) also cancels. The other point is a singleton and contributes zero in each tested partition.

For each fixed (m\), all relevant limiting quantities are finite and strictly positive. One common sufficiently small (eta_m>0\) therefore makes both quotient inequalities hold at half their respective limits. If constants (c,C>0\) satisfy

\[
cV_h(P)\le D_\varphi(P)\le CV_h(P)
\]

for **every** partition of this one source, the two tested partitions force the explicit bound

\[
\frac Cc\ge
\frac{m^2}{589824}
\frac{(H_m-\log2)^2}{H_m+2/m^4}.
\]

This is (\Omega(m^2\log m)=\Omega(r^2\log r)\) for (r=4m-4\). The dependence (eta_m\) on (m\) is correctly disclosed; no fixed-weight or fixed-minimum-mass claim follows. The existing Phase 8 partition comparison provides the matching (O(r^2\log(r+2))\) upper distortion, so the asserted sharp order for this global comparison method is justified.

## 5. Actual hierarchy price is exactly one

The three locations are distinct, all weights are positive, and (G_m>0\), so the two-output flat distortion is positive. Choose any flat-optimal two-cell partition. It is refined by the three-singleton partition and coarsens the one-cell partition. This gives one hierarchy attaining the flat optimum at all three capacities, including zero cost at capacity three. Its deterministic price is one; no smaller price is possible because its capacity-two cost is bounded below by the positive flat optimum.

The same deterministic hierarchy is stochastically admissible. Equality of stochastic and deterministic flat optima supplies the matching stochastic lower bound of one. Thus both actual all-capacity hierarchy prices are exactly one despite the large coordinate-comparison distortion.

## Scope and verification limits

The result blocks improving the degree order solely through a global two-sided comparison of all partition costs in the fixed coordinate (h=\int\sqrt g\), even with comparison constants chosen separately for each generator and source. It does not block a hierarchy-specific argument, a different coordinate, or a method using additional structure. It does not establish an (\Omega(r^2\log r)\) hierarchy lower bound.

This bounded review used exact algebra, inequalities, and limiting arguments. It required no numerical integration, dependency installation, training, or source edits. No mathematical blocker remains for incorporating the reviewed result with its stated scope.
