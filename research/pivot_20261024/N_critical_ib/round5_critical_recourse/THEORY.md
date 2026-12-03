# Critical recourse: a global second-order resource–loss theorem

P09-N5-CRITICAL-RECOURSE · 2026-10-25 · natural logarithms.

This note proves the limiting value under a recourse budget of order $R$, including arbitrary nonsmooth budget sequences. It also gives a quantitative threshold law for six and seven labels. N1–N4 are accepted inputs and are not re-audited or recomputed.

## 1. Model, quantifiers, and main theorem

Keep the N4 model. The source $X=(X_1,X_2)$ is uniform on $\{-1,1\}^2$ and passes through independent BSCs of common correlation $\sqrt a$, where $0<a<1$, producing $Y$. Write

\[
K=a(1-a),\quad
\phi(s)=\frac{1+s}{2}\log(1+s)+\frac{1-s}{2}\log(1-s),\quad
f_a(r)=\phi(\sqrt a\,\phi^{-1}(r)).
\]

At each small rate $R>0$, the prescribed old joint law is

\[
P_0(Z=z\mid X=x)=\frac{1+zs_0(R)x_1}{2},\qquad
s_0(R)=\phi^{-1}(R/4).
\tag{1}
\]

The new representation $T$ satisfies $Y-X-T$, $I(X;T)\le R$, and $|\mathcal T|\le m$. A deterministic $g$ produces $Z'=g(T)$. The permitted recourse is the joint distance

\[
d_{\rm TV}(P_{X,Z'},P_0)\le\varepsilon_R.
\tag{2}
\]

All labels are charged to $T$; $Z'$ need not have a fixed marginal. The encoder may read $X$ again. The accepted N4 coupling construction implements any such new encoder from the actual old sample $(X,Z)$, with change probability equal to this TV. It does not require storing the old $Z$ as a free side channel.

Let $H_m(R,\varepsilon_R)$ be the supremum of $I(Y;T)$ over this entire class. The freely redesigned value is

\[
F_\infty(R)=2f_a(R/2)=aR-\frac K6R^2+O(R^3).
\tag{3}
\]

Set

\[
\mu=\frac1{\sqrt2},\qquad
\kappa=\frac{1-\mu}{2}.
\tag{4}
\]

For the main theorem fix $m\in\{6,7\}$ and any nonnegative function $\varepsilon_R$ such that

\[
\frac{\varepsilon_R}{R}\longrightarrow\rho,\qquad 0\le\rho<\infty.
\tag{5}
\]

No smoothness or specified convergence rate is imposed on this function.

Let $\mathcal V_m$ be the N3 class of pairs of probability laws $\nu_z$ on $(u,v)\in\mathbb R^2$, with

\[
|\operatorname{supp}\nu_+|+|\operatorname{supp}\nu_-|\le m,\qquad
\mathbb E_z u=z\mu,\quad\mathbb E_z v=0,\qquad
\frac12\sum_{z=\pm1}\mathbb E_z(u^2+v^2)=2.
\tag{6}
\]

Points in different groups count separately. Put $M_z=\mathbb E_z uv$ and define

\[
\begin{aligned}
Q(\nu_+,\nu_-,q)
&=\frac{(M_+-q)^2+(M_-+q)^2}{4}\\
&\quad+\frac{\mathbb E_+(u^4+v^4)+\mathbb E_-(u^4+v^4)}{24},\\
c_m(\rho)&=\min_{\substack{(\nu_+,\nu_-)\in\mathcal V_m\\ |q|\le2\rho}}Q(\nu_+,\nu_-,q).
\end{aligned}
\tag{7}
\]

**Theorem A: global value.** The minimum in (7) is attained, and for every budget sequence (5),

\[
\boxed{H_m(R,\varepsilon_R)
=aR-Kc_m(\rho)R^2+o(R^2).}
\tag{8}
\]

The same variational proof applies to $m=4,5$, used only for the direct boundary statement below. At $\rho=0$, (7) equals the exact-retention N3 coefficient.

**Theorem B: threshold and quadratic vanishing.** For $0\le\rho<\kappa$,

\[
\boxed{
\frac{(\kappa-\rho)^2}{400}
\le c_7(\rho)-\frac16
\le c_6(\rho)-\frac16
\le2(\kappa-\rho)^2.
}
\tag{9}
\]

For $\rho\ge\kappa$,

\[
\boxed{c_6(\rho)=c_7(\rho)=1/6.}
\tag{10}
\]

Thus the six-/seven-label second-order loss vanishes exactly at $\rho=\kappa$, and approaches zero quadratically from below. For fixed $\rho<\kappa$, (8)–(9) imply the corresponding explicit bounds on

\[
\lim_{R\downarrow0}
\frac{F_\infty(R)-H_m(R,\varepsilon_R)}{R^2}
=K(c_m(\rho)-1/6).
\tag{11}
\]

The quadratic statement concerns this limiting coefficient as $\rho\uparrow\kappa$. It does not assert a uniform relative error if $\rho$ itself approaches $\kappa$ simultaneously with $R$.

At $\rho=\kappa$, (10) means an $o(R^2)$ output gap, not necessarily exact equality to $F_\infty(R)$ at each finite $R$. Section 8 makes this distinction explicit.

**Direct four-/five-label boundary.** There is a constant $\delta_*>0$ such that

\[
c_4(\rho)\ge c_5(\rho)\ge\frac16+\delta_*
\qquad\text{for every finite }\rho\ge0.
\tag{12}
\]

Hence no fixed finite coefficient of an $R$-scale recourse budget removes their second-order loss. This statement does not cover budgets with $\varepsilon_R/R\to\infty$.

## 2. Existence and basic properties of the moment value

The class in (6) is nonempty for $m\ge4$: take, in each group, equal mass at
$(z\mu,\pm\sqrt{3/2})$. It has finite fourth moments. For a minimizing sequence with bounded $Q$, the nonnegative fourth-moment term bounds the total fourth moment. Regard the pair as a probability law on $\{-1,1\}\times\mathbb R^2$, with group masses $1/2$.

This gives tightness and uniform integrability of moments of order at most two. Consequently group means, total energy, and each covariance $M_z$ pass to a weak limit. The support-at-most-$m$ restriction on the group-labelled space is weakly closed: $m+1$ distinct limit support points would have disjoint open neighborhoods of positive mass, forcing too many support points in late members of the sequence. The variable $q$ lies in a compact interval. The squared terms in (7) are continuous under these convergences and the fourth-moment term is lower semicontinuous. Hence the minimum is attained. No fourth-moment uniform integrability is assumed.

There is also a useful exact elimination of $q$. Set

\[
h=\frac{M_++M_-}{2},\qquad d=\frac{M_+-M_-}{2}.
\]

The group energy constraint gives

\[
|d|\le\frac{|M_+|+|M_-|}{2}
\le\frac{\mathbb E_+(u^2+v^2)+\mathbb E_-(u^2+v^2)}4=1.
\tag{13}
\]

For a fixed pair of laws, the optimal $q$ is the projection of $d$ onto $[-2\rho,2\rho]$. Thus

\[
c_m(\rho)=\min_{\mathcal V_m}
\left\{\frac{\sum_z\mathbb E_z(u^4+v^4)}{24}
+\frac{h^2}{2}+\frac{(|d|-2\rho)_+^2}{2}\right\}.
\tag{14}
\]

In particular $c_m$ is nonincreasing in $\rho$, nonincreasing in the permitted label count, and globally $2$-Lipschitz in $\rho$. The last term in (14) has Lipschitz constant at most two for every feasible law, by $|d|\le1$, and taking minima preserves that common bound. For every $m$ under consideration, the value is constant for $\rho\ge1/2$, since then the projection constraint is inactive. This is a sufficient saturation bound, not a claim about the earliest saturation point. Convexity, differentiability, and continuity of optimizers are not inferred from (14).

## 3. Necessary limiting constraints from all near-optimal encoders

The exact-retention encoders accepted in N3 remain feasible for any nonnegative recourse budget. They provide output $aR-O(R^2)$ for each label count under consideration. Hence an arbitrary sequence of $o(R^2)$-near-optimal encoders for $H_m$ has total deficit $O(R^2)$.

Write its weights $w_i=P(T=i)$, groups $z_i=g(i)$, and posteriors relative to the original uniform $p$ as

\[
q_i/p=1+\alpha_i x_1+\beta_i x_2+\gamma_i x_1x_2.
\]

The accepted N1 global estimates are

\[
L(q):=aD(q\Vert p)-D(qW\Vert p)
\ge\eta_0[(\alpha^2+\beta^2)^2+\gamma^2],
\quad\eta_0>0,
\]

\[
D(q\Vert p)\le\alpha^2+\beta^2+\gamma^2.
\tag{15}
\]

All information expansions here remain relative to uniform $p$, not to a biased conditional group law. With $J=I(X;T)\le R$,

\[
aR-I(Y;T)=a(R-J)+\sum_iw_iL(q_i).
\]

Both terms are nonnegative, so

\[
J/R\to1,\qquad
\sum_iw_i[(\alpha_i^2+\beta_i^2)^2+\gamma_i^2]=O(R^2).
\tag{16}
\]

Now retain all the possible group changes allowed by TV. Since the old and new joint laws share their $X$ marginal, the signed differences in the two label groups are negatives of one another. For any Walsh character $\chi$,

\[
\left|\mathbb E[\chi(X)\mathbf1_{\{Z'=z\}}]
-\mathbb E_0[\chi(X)\mathbf1_{\{Z=z\}}]\right|
\le\varepsilon_R.
\]

Consequently the actual constraints are

\[
\sum_{i:z_i=z}w_i=\frac12+O(\varepsilon_R),\quad
\sum_{i:z_i=z}w_i\alpha_i=\frac{zs_0(R)}2+O(\varepsilon_R),
\tag{17}
\]

\[
\sum_{i:z_i=z}w_i\beta_i=O(\varepsilon_R),\qquad
\sum_{i:z_i=z}w_i\gamma_i=O(\varepsilon_R).
\tag{18}
\]

The group masses and the critical moments are allowed to change at order $R$. They have not been fixed to their old values in the converse.

Pad to $m$ labels and extract a subsequence with fixed $g$ and $w_i\to\pi_i$. If $\pi_i=0$, (15)–(16) imply

\[
\frac{w_iD(q_i\Vert p)}R\to0,\qquad
\frac{w_i(\alpha_i,\beta_i)}{\sqrt R}\to0,\qquad
\frac{w_i\gamma_i}R\to0.
\tag{19}
\]

For example,
$w_i(\alpha_i^2+\beta_i^2)/R
\le\sqrt{w_i}\sqrt{w_i(\alpha_i^2+\beta_i^2)^2/R^2}$,
and $|w_i\gamma_i|/R\le\sqrt{w_i}\sqrt{w_i\gamma_i^2/R^2}$.
Thus disappearing labels, including rare remote posteriors, cannot supply limiting group barycenters.

For $\pi_i>0$, extract bounded normalized coordinates

\[
(\alpha_i,\beta_i)/\sqrt R\to(u_i,v_i),\qquad
\gamma_i/R\to h_i.
\tag{20}
\]

By (5), $\varepsilon_R=O(R)$. The errors in the group masses vanish, and those in the critical moments vanish after division by $\sqrt R$. Equations (17), (19), $s_0/\sqrt R\to\mu$, and the input entropy expansion therefore give group masses $1/2$, critical means $(z\mu,0)$, and total energy $2$. The limiting conditional laws belong to $\mathcal V_m$.

The transverse errors divided by $R$ need not vanish. Nevertheless the overall source barycenter is exact:

\[
\sum_iw_i\gamma_i=0.
\]

Thus the two limiting conditional transverse means are $q$ and $-q$ for some real $q$.

The bounded test function $Z'X_1X_2$ supplies an independent TV lower bound:

\[
|\mathbb E[Z'X_1X_2]|\le2\varepsilon_R,
\tag{21}
\]

because the corresponding old expectation is zero. Meanwhile (19)–(20) imply

\[
\frac{\mathbb E[Z'X_1X_2]}R
\longrightarrow
\frac12\mathbb E_+h-\frac12\mathbb E_-h=q.
\]

Therefore

\[
|q|\le2\rho.
\tag{22}
\]

This deduction allows arbitrary simultaneous changes of group masses and critical moments. They cannot cancel the test-function bound (21). The next section shows that no additional constraint on the limiting value is needed.

## 4. Global converse for the value

On retained labels the accepted true KL expansion is

\[
\frac{L(q_i)}{R^2}\longrightarrow
K\left[\frac12(h_i-u_iv_i)^2+\frac{u_i^4+v_i^4}{12}\right].
\tag{23}
\]

The normalized critical coordinates in (20) may themselves vary nonsmoothly; no higher-order critical expansion is assumed. All their permitted order-$R$ corrections disappear from (23), while $h_i$ remains.

In group $z$, its transverse mean is $\mathbb E_z h=zq$. Hence

\[
\mathbb E_z(h-uv)^2\ge(zq-M_z)^2,
\tag{24}
\]

with equality at $h=uv-M_z+zq$. Drop the nonnegative unused-budget cost and the deficits of disappearing labels. Equations (22)–(24) then give

\[
\liminf\frac{aR-I(Y;T)}{R^2}
\ge KQ(\nu_+,\nu_-,q)\ge Kc_m(\rho).
\tag{25}
\]

This is a converse over all near-optimal encoders satisfying the original four-point absolute-value TV constraint. It does not presume that the entire TV error is transverse, nor that the encoder is an exact free-optimum corner encoder.

## 5. Exact-rate achievability, including a nonsmooth boundary budget

Fix a finite feasible pair of laws in (6) and a feasible target $|q|\le2\rho$. Give each atom its conditional group weight times $1/2$. Define

\[
\xi_i=u_i-z_i\mu,\qquad
q_R=\operatorname{sgn}(q)\min\{|q|,2\varepsilon_R/R\}.
\tag{26}
\]

Use $q_R=0$ when $q=0$. Then $q_R\to q$, even if $q$ is on the budget boundary or the budget sequence is not smooth.

For a scalar $k$ near one, define actual posterior coefficients

\[
\begin{aligned}
\alpha_i&=z_i s_0(R)+\sqrt R\,k\,\xi_i,\\
\beta_i&=\sqrt R\,k\,v_i,\\
\gamma_i&=R(u_iv_i-M_{z_i}+z_iq_R).
\end{aligned}
\tag{27}
\]

Finite support makes the posterior probabilities strictly positive for sufficiently small $R$, uniformly for $k$ close to one and $q_R$ close to $q$. Their overall barycenter is $p$. The conditional group means in the first two coordinates are exactly $(zs_0,0)$, while the transverse group means are exactly $Rzq_R$. Each group has probability $1/2$. Thus the new joint law has

\[
\mathbb E[Z'\mid X=x]=s_0x_1+Rq_Rx_1x_2,
\qquad
d_{\rm TV}(P_{X,Z'},P_0)=\frac{R|q_R|}{2}\le\varepsilon_R.
\tag{28}
\]

These identities hold for every $k$ in the construction. In particular, the other allowed order-$R$ errors have been set to zero for a sufficient construction, not assumed zero in the converse.

It remains to satisfy $J=I(X;T)=R$ exactly. First replace $q_R$ in (27) by an independent parameter $q'$ and write the rate as $J(R,k,q')$. The function $s_0(R)/\sqrt R$ has an analytic extension with value $\mu$ at zero. With $t=\sqrt R$, simultaneous inversion of $t,x_1,x_2$ leaves every posterior entropy unchanged. Hence $J/R$ has a joint analytic extension in $(R,k,q')$ near $(0,1,q)$.

The group centering gives

\[
\mathbb E(\xi^2+v^2)=2-\mu^2=\frac32,
\]

so at $R=0$,

\[
\frac{J(R,k,q')}{R}=\frac14+\frac34k^2,\qquad
\left.\partial_k(J/R)\right|_{k=1}=\frac32.
\tag{29}
\]

The parameterized implicit function theorem gives a function $k(R,q')=1+O(R)$, with the estimate uniform for $q'$ in a neighborhood of $q$, such that $J(R,k(R,q'),q')=R$. Substitute the possibly nonsmooth sequence $q_R$ into this function. The exact rate and the TV identity (28) both remain valid.

The normalized coordinates of (27) converge to
$(u_i,v_i,u_iv_i-M_{z_i}+z_iq)$. Therefore

\[
I(Y;T)=aR-KQ(\nu_+,\nu_-,q)R^2+o(R^2).
\tag{30}
\]

Using an attained minimum in (7), (25) and (30) prove Theorem A. The general remainder in (30) is only $o(R^2)$: arbitrarily slow convergence of $q_R$ must not be replaced by an unjustified $O(R^3)$ bound.

The joint-TV interpretation and actual old-sample implementation are exactly those proved in N4: conditionally couple the old and new binary labels with minimum disagreement, then sample $T$ from its target conditional distribution. The construction adds no stored side channel and no extra label.

## 6. Threshold and an explicit quadratic upper bound

The energy constraint in (6) gives the exact identity

\[
\delta:=Q-\frac16
=\frac14\sum_z(M_z-zq)^2
+\frac1{24}\sum_z
\mathbb E_z[(u^2-1)^2+(v^2-1)^2]\ge0.
\tag{31}
\]

Equality forces $u^2=v^2=1$ almost surely in each group, with $M_z=zq$. The unique corner probabilities consistent with all three group moments are

\[
p_z(\sigma,\tau)
=\frac{1+z\mu\sigma+zq\sigma\tau}{4}.
\tag{32}
\]

Nonnegativity is equivalent to $|q|\le1-\mu=2\kappa$. If the inequality is strict, all four corners have positive weight in each group, requiring eight total labels. At either endpoint each group has exactly three positive corner weights, requiring six total labels. Hence six or seven labels can attain the free coefficient $1/6$ exactly when the budget interval contains $q=\pm2\kappa$, that is, when $\rho\ge\kappa$. The attained-minimum result rules out an unattained zero infimum below the threshold.

For a quantitative upper bound, fix the three-corner law (32) at

\[
q_0=1-\mu=2\kappa.
\]

It uses six group-labelled atoms, has $M_z=zq_0$, and has zero fourth-moment defect. For the permitted transverse mean choose

\[
q=\min(2\rho,q_0).
\]

Then

\[
Q=\frac16+\frac{(q_0-q)^2}{2}
=\frac16+2(\kappa-\rho)_+^2.
\tag{33}
\]

This gives the upper bound in (9) for both label counts and proves (10). In particular, the required six-label feasible law is explicit; no optimization over all six-/seven-label geometries is needed.

## 7. An explicit quadratic lower bound

Suppose $0\le\rho<\kappa$, and set $h=\kappa-\rho>0$. For a feasible point let $\delta=Q-1/6$. From (31), each group obeys

\[
|M_z-zq|\le2\sqrt\delta,\qquad
D_z:=\mathbb E_z[(u^2-1)^2+(v^2-1)^2]\le24\delta.
\tag{34}
\]

Write $e=\sqrt{24\delta}$. When $e\le1$, conditional Cauchy–Schwarz gives

\[
|\mathbb E_z u^2-1|,\ |\mathbb E_z v^2-1|\le e,
\]

\[
|\mathbb E_z u^2v|\le2e,\qquad
|\mathbb E_z uv^2-z\mu|\le2e,\qquad
|\mathbb E_z u^2v^2-1|\le3e.
\tag{35}
\]

For the last inequality, expand $u^2v^2-1$ into the two squared-coordinate errors and their product. The third-moment bounds use the fixed means and second moments at most $1+e$.

Consider the actual Gram matrix of $(1,u,v,uv)$ and the comparison matrix

\[
G_z=\mathbb E_z[(1,u,v,uv)^\top(1,u,v,uv)],\qquad
G_z^0=
\begin{pmatrix}
1&z\mu&0&M_z\\
z\mu&1&M_z&0\\
0&M_z&1&z\mu\\
M_z&0&z\mu&1
\end{pmatrix}.
\tag{36}
\]

The four eigenvalues of the latter are $1\pm\mu\pm M_z$, so

\[
\lambda_{\min}(G_z^0)=1-\mu-|M_z|
\ge2h-2\sqrt\delta,
\tag{37}
\]

using $|q|\le2\rho$ and (34). The row sums of absolute differences in $G_z-G_z^0$ are at most $0,3e,3e,7e$. Therefore

\[
\lambda_{\min}(G_z)
\ge2h-(2+7\sqrt{24})\sqrt\delta
\ge2h-37\sqrt\delta.
\tag{38}
\]

If $\delta\le h^2/400$, then $h<1/2$ ensures $e<1$, and (38) gives

\[
\lambda_{\min}(G_z)\ge\frac{3h}{20}>0.
\tag{39}
\]

Each conditional group would then require at least four support points, since a Gram matrix built from at most three point evaluations has rank at most three. That contradicts total support at most seven. Hence every feasible six-/seven-label law has

\[
Q-\frac16\ge\frac{(\kappa-\rho)^2}{400}.
\tag{40}
\]

Together with (33) and the inclusion of the six-label class in the seven-label class, this proves (9). The numerical constant is a conservative symbolic bound, not the output of a numerical search and not claimed sharp.

## 8. Exact free optimum versus vanishing second-order loss

At $\rho>\kappa$, the accepted N4 thresholds

\[
\Delta_6(R)=\frac{s(s-s_0)}{2(1+s)},\qquad
\Delta_7(R)=\frac{s(s-s_0)}{2(1+s)^2},\qquad
s=\phi^{-1}(R/2),
\]

satisfy $\Delta_m(R)/R\to\kappa$. Thus any budget sequence (5) with $\rho>\kappa$ eventually exceeds the corresponding threshold, and exact $H_m=F_\infty$ is possible.

At $\rho=\kappa$, budget-ratio convergence alone does not decide exact equality. For example, for either fixed $m=6$ or $7$ the eventually positive budget

\[
\varepsilon_R=\Delta_m(R)-R^2
\tag{41}
\]

has ratio tending to $\kappa$ but is strictly below the exact-equality threshold. Fixed-$m$ encoder compactness then gives $H_m<F_\infty$ for each such $R$, whereas (8) and (10) show
$F_\infty-H_m=o(R^2)$. Budgets at or above $\Delta_m(R)$ attain equality instead.

Likewise, (9) bounds the coefficient curve for fixed $\rho<\kappa$. Without a new uniform remainder analysis, one cannot substitute an $R$-dependent $\rho_R\uparrow\kappa$ into (9) and claim a matching finite-$R$ loss of order $R^2(\kappa-\rho_R)^2$.

## 9. Direct four-/five-label boundary

The variational proof in Sections 2–5 also holds for $m=4,5$. The equality analysis in (32) shows that a zero coefficient loss needs at least six group-labelled atoms, even if $q$ is unrestricted.

By (13)–(14), the optimal $q$ can always be chosen in $[-1,1]$, and the coefficient is constant for $\rho\ge1/2$. The same compactness argument attains this unrestricted-$q$ minimum. Thus

\[
\delta_*:=c_5(1/2)-1/6>0.
\]

Budget monotonicity, saturation, and support inclusion give (12). This direct boundary agrees with the larger, $\sqrt R$-order exact-recourse thresholds found in N4. It does not extend the current theorem to diverging budget ratios.

## 10. Source boundary and remaining problem

The classical scalar IB, product equality, successive-refinement, and coupling background remains exactly within the source ranges recorded in N2–N4. No old source or old proof was rerun. The new work is the limiting recourse value theorem, its treatment of all order-$R$ group perturbations and nonsmooth boundary budgets, and the explicit critical upper/lower bounds. See [SOURCES_ZH.md](SOURCES_ZH.md).

No closed form for the whole $c_6$ or $c_7$ curve, optimal bound constant, optimizer uniqueness, or differentiability is asserted. Representation alphabet and label-change probability are not physical neuron count or computational cost; no training benefit or external originality is certified.

One substantive next question is the finite-rate boundary layer
$\varepsilon_R=\kappa R-\beta R^{3/2}$: determine when six and seven labels have different attainable values, and the order of any nonzero loss there. This would require uniform control beyond the pointwise coefficient theorem, rather than merely sharpening the constants in (9). It is proposed for the coordinator's decision and is not pursued here.

All work in this batch was analytic. No numerical computation, training, arithmetic or enumeration script, dependency installation, upload, payment, or old-result rerun was performed.
