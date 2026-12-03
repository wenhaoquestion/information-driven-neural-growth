# A finite-rate separation between six and seven labels

P09-N6-BOUNDARY-WINDOW · 2026-10-25 · all information is in nats.

N1–N5 are accepted inputs. This note establishes the first nonzero order of the six-label loss in one specified boundary window. It does not substitute a moving parameter into N5's nonuniform remainder.

## 1. Model and result

Let X=(X1,X2) be uniform on the four sign pairs. Independent BSCs of correlation sqrt(a), with fixed 0<a<1, produce Y. Write

\[
K=a(1-a),\quad
\phi(t)=\frac{1+t}{2}\log(1+t)+\frac{1-t}{2}\log(1-t),
\quad f_a(r)=\phi(\sqrt a\,\phi^{-1}(r)),
\]
\[
s=\phi^{-1}(R/2),\quad s_0=\phi^{-1}(R/4),\quad
\mu=1/\sqrt2,\quad d=1-\mu,\quad\kappa=d/2.
\tag{1}
\]

The old target is
\[
P_0(Z=z\mid X=x)=(1+zs_0x_1)/2.
\]
The new encoder satisfies Y-X-T, I(X;T)<=R, and has at most m labels. It produces Z'=g(T) deterministically. Its cost is the joint distance
\[
D_T=d_{\rm TV}(P_{X,Z'},P_0).
\]
The new label marginal is unrestricted; every label is charged. Let H_m(R,epsilon) be the supremum of output information over this whole class with D_T<=epsilon. The exact free value is
\[
F_\infty(R)=2f_a(R/2).
\tag{2}
\]

Fix
\[
\varepsilon_R(\beta)=\kappa R-\beta R^{3/2},
\qquad \kappa<\beta<2\kappa,
\]
and put
\[
G_6(R,\beta)=F_\infty(R)-H_6(R,\varepsilon_R(\beta)).
\tag{3}
\]

**Theorem.** For every compact interval B contained in (kappa,2kappa), there are constants C_B,c_B,R_B>0, depending on a and B, such that
\[
\boxed{
c_BR^3\le G_6(R,\beta)\le C_BR^3,\qquad
H_7(R,\varepsilon_R(\beta))=F_\infty(R)
}
\tag{4}
\]
for all beta in B and 0<R<R_B. Thus the seventh-label gain H7-H6 is Theta(R^3), uniformly on such intervals.

More precisely, for every fixed beta in this open window,
\[
\boxed{
\liminf_{R\downarrow0}\frac{G_6(R,\beta)}{R^3}
\ge \frac K{54}(\beta-\kappa)^2.
}
\tag{5}
\]
This is a conservative lower bound, not an optimal leading coefficient or a proof that the normalized loss converges.

The proof has three parts: an exact global deficit certificate, a six-label construction with exact input rate and exact TV, and a finite-support identity forced on every nearly free six-label encoder. Actual group masses and weights remain variable in the lower bound.

## 2. Accepted exact thresholds and their short expansion

N4 gives the minimum recourse for exact free equality:
\[
\Delta_6(R)=\frac{s(s-s_0)}{2(1+s)},\qquad
\Delta_7(R)=\frac{s(s-s_0)}{2(1+s)^2}.
\tag{6}
\]
Since s=sqrt(R)+O(R^(3/2)) and s0=mu sqrt(R)+O(R^(3/2)),
\[
\Delta_6=\kappa R-\kappa R^{3/2}+O(R^2),\qquad
\Delta_7=\kappa R-2\kappa R^{3/2}+O(R^2).
\tag{7}
\]
For beta in B, both margins
\[
\Delta_6-\varepsilon_R=(\beta-\kappa)R^{3/2}+O(R^2),\quad
\varepsilon_R-\Delta_7=(2\kappa-\beta)R^{3/2}+O(R^2)
\tag{8}
\]
are uniformly positive for small R. Consequently seven labels attain exact equality, while six cannot. This alone gives no quantitative lower bound on G6; the new argument below supplies it.

For completeness, at fixed R the feasible problem with at most m labels attains its optimum. Pad to m labels and optimize the joint array P(X,T), with its prescribed X marginal, and one of finitely many deterministic maps g. The constraints are closed on a compact simplex, and information and TV are continuous, including at zero-weight labels. The old two-label encoder is feasible whenever the recourse budget is nonnegative.

## 3. A global, exact deficit certificate

Use b for the second posterior coefficient, to distinguish it from the budget parameter beta. Every posterior q has the Walsh form
\[
\frac{q(x)}{p(x)}=1+\alpha x_1+b x_2+\gamma x_1x_2,
\quad p(x)=1/4.
\tag{9}
\]
Its marginal means are alpha and b, and its covariance parameter is
\[
\theta=\gamma-\alpha b.
\]
Write
\[
A(q)=D(q\Vert p),\quad B(q)=D(qW\Vert p),\quad
\lambda=\lambda_s=f_a'(R/2)
=\frac{\sqrt a\,\operatorname{atanh}(\sqrt a\,s)}
{\operatorname{atanh}s}.
\tag{10}
\]
For small R, lambda tends to a and lambda-a^2>=K/2>0. Define
\[
\mathcal P_s(q)=\lambda A(q)-B(q)-[\lambda R-F_\infty(R)],
\]
\[
S_s(q)=(\alpha^2-s^2)^2+(b^2-s^2)^2+
(\gamma-\alpha b)^2.
\tag{11}
\]

**Global certificate.** For all posteriors q, including nonlocal or boundary posteriors, and all sufficiently small R,
\[
\boxed{\mathcal P_s(q)\ge\frac K{24}S_s(q).}
\tag{12}
\]

Here is an elementary proof with exact, rather than truncated, information quantities.

### 3.1 Binary KL contraction for arbitrary reference bias

For sign distributions with means u and v, Bernoulli KL is the Bregman divergence of phi:
\[
D(P_v\Vert P_u)
=(v-u)^2\int_0^1(1-t)\phi''(u+t(v-u))\,dt.
\]
A BSC of correlation sqrt(a) multiplies both means by sqrt(a). Since
\[
\frac{a}{1-a x^2}\le\frac{a}{1-x^2},\qquad |x|<1,
\]
the output KL is at most a times the input KL. Degenerate cases follow by continuity or are trivial when the input reference is deterministic.

Averaging this inequality over any auxiliary variable U gives I(U;Y)<=a I(U;X) for that binary channel, without a uniformity assumption on X. Apply it first to one coordinate of q and then to the other:
\[
I_{qW}(Y_1;Y_2)\le a^2 I_q(X_1;X_2).
\tag{13}
\]
The use of two independent channels gives the square a^2.

### 3.2 Two scalar wells

Let
\[
g(t)=\phi(\sqrt t)=\sum_{n\ge1}\frac{t^n}{2n(2n-1)},
\qquad h_s(t)=\lambda g(t)-g(at),\quad 0\le t\le1.
\]
For t<1,
\[
h_s''(t)
=\sum_{n\ge2}\frac{n(n-1)(\lambda-a^n)t^{n-2}}
{2n(2n-1)}
\ge\frac{\lambda-a^2}{6}.
\tag{14}
\]
All summands are nonnegative because lambda>a^2, and the displayed lower bound is the n=2 term. The definition of lambda gives h_s'(s^2)=0. Integrating (14), and using continuity at t=1, proves
\[
W_s(x):=\lambda\phi(x)-\phi(\sqrt a\,x)
-[\lambda\phi(s)-\phi(\sqrt a\,s)]
\ge\frac{\lambda-a^2}{12}(x^2-s^2)^2.
\tag{15}
\]

### 3.3 Exact dependence decomposition

The marginal and mutual-information decompositions are
\[
A(q)=\phi(\alpha)+\phi(b)+I_q(X_1;X_2),
\]
\[
B(q)=\phi(\sqrt a\,\alpha)+\phi(\sqrt a\,b)+I_{qW}(Y_1;Y_2).
\]
Moreover, q minus the product of its own marginals has density difference theta x1x2 relative to p. Its total variation is |theta|/2. Pinsker's inequality in nats therefore gives
\[
I_q(X_1;X_2)\ge\theta^2/2.
\]
Combining this with (13) and (15),
\[
\begin{aligned}
\mathcal P_s(q)
&=W_s(\alpha)+W_s(b)+\lambda I_q-I_{qW}\\
&\ge(\lambda-a^2)
\left\{\frac{(\alpha^2-s^2)^2+(b^2-s^2)^2}{12}
+\frac{\theta^2}{2}\right\}
\ge\frac K{24}S_s(q).
\end{aligned}
\tag{16}
\]
This proves (12). No restriction to a symmetric family entered the proof.

For an arbitrary encoder with weights w_i and input rate J<=R, its exact output deficit G=F∞(R)-I(Y;T) obeys
\[
\boxed{
G=\lambda(R-J)+\sum_iw_i\mathcal P_s(q_i),\qquad
\sum_iw_i S_s(q_i)\le\frac{24G}{K}.
}
\tag{17}
\]
Both terms in the first expression are nonnegative. In particular this identity includes, and charges for, unused input rate.

The four product posteriors
\[
q^*_{\sigma\tau}/p=(1+s\sigma x_1)(1+s\tau x_2)
\tag{18}
\]
are exact zero points of this potential. They are interior points of the posterior simplex at small R, so the gradient of the potential in the three Walsh coordinates is zero there. Its Hessian is uniformly bounded whenever these densities and their perturbations remain bounded away from zero. These facts will control an achievable gap relative to the exact F∞.

## 4. Six-label construction: exact rate, exact TV, and O(R^3)

Fix the six positive weights among
\[
w_{z\sigma\tau}=\frac{1+z\mu\sigma+zd\sigma\tau}{8}.
\tag{19}
\]
Delete the two zero weights. Each z group has mass 1/2, with conditional moments
\[
\mathbb E_z\sigma=z\mu,\qquad
\mathbb E_z\tau=0,\qquad
\mathbb E_z\sigma\tau=zd.
\tag{20}
\]
The total weight at each (sigma,tau) corner is 1/4.

Put t=sqrt(R) and r_R=d-2 beta t. Define posterior coordinates on these six labels by
\[
\alpha_i=zs_0+t k(\sigma-z\mu),\quad
b_i=tk\tau,\quad
\gamma_i=R(\sigma\tau-zd+zr_R)
=R\sigma\tau-2z\beta R^{3/2}.
\tag{21}
\]
The scalar k will fix the input rate. The weighted barycenter of all three coordinates is exactly zero for every k, so these posteriors define an encoder with the required uniform source. They are positive for small R and k near one.

The group means are exactly (z s0,0,z R r_R), independently of k. Therefore, with g(i)=z,
\[
\mathbb E[Z'\mid X=x]=s_0x_1+Rr_Rx_1x_2,\qquad
D_T=\frac{R|r_R|}{2}=\varepsilon_R(\beta)
\tag{22}
\]
for sufficiently small R. The construction happens to preserve group masses, but this is only a choice in the upper bound.

To obtain **exact** input rate, first treat r as an independent parameter near d in (21), replacing r_R by r. Let J(R,k,r) be the input information. The ratio s0/sqrt(R) has an analytic extension in R near zero with value mu. Under t -> -t, the critical coordinates alpha,b change signs while gamma is unchanged; simultaneous sign reversal of x1,x2 preserves entropy. Thus J/R has an analytic extension in (R,k,r) near (0,1,d).

Its value at R=0 is
\[
\left.\frac JR\right|_{R=0}=\frac14+\frac34k^2.
\tag{23}
\]
Indeed the centered variable sigma-z mu has mean-square 1-mu^2=1/2 and is orthogonal to z, while tau has mean-square one. The derivative of (23) with respect to k at k=1 is 3/2.

The parameterized implicit-function theorem now gives
\[
k=k(R,r),\qquad J(R,k(R,r),r)=R,\qquad k(R,r)=1+O(R),
\tag{24}
\]
uniformly for r in a fixed neighborhood of d. Substituting r=r_R gives an exact-rate encoder and leaves (22) unchanged. All estimates are uniform for beta in B.

Compare (21) with the same-weight exact free posteriors (18). Since s=t+O(t^3), s0=mu t+O(t^3), and k=1+O(t^2),
\[
\alpha_i-s\sigma=O(t^3),\quad b_i-s\tau=O(t^3),\quad
\gamma_i-s^2\sigma\tau=-2z\beta t^3+O(t^4).
\tag{25}
\]
The exact potential has zero value and gradient at (18), with uniformly bounded Hessian along the connecting segment. Taylor's theorem therefore gives
\[
0\le\mathcal P_s(q_i)\le C_Bt^6.
\tag{26}
\]
By the exact-rate identity (17), this constructed encoder has
\[
F_\infty(R)-I(Y;T)=\sum_iw_i\mathcal P_s(q_i)\le C_BR^3.
\tag{27}
\]
This proves the upper half of (4) relative to the full free curve, with no use of a truncated value formula.

The accepted N4 binary coupling realizes this target encoder starting with the actual old sample (X,Z), with change probability exactly (22), and introduces no free stored label.

## 5. Localization forced on all nearly free six-label encoders

We need only qualitative localization, not a rate of convergence of optimizers. The following consequence uses the accepted N5 converse and equality characterization.

**Localization lemma.** Consider any sequence R -> 0 of encoders with at most six labels, recourse at most epsilon_R, epsilon_R/R -> kappa, and exact free deficit G=o(R^2). After taking a subsequence and permuting labels, there are exactly six positive limiting weights, signs (sigma_i,tau_i), and one eta in {+1,-1}, such that
\[
(\alpha_i/s,b_i/s,\gamma_i/s^2)
\longrightarrow(\sigma_i,\tau_i,\sigma_i\tau_i),
\tag{28}
\]
and their group-labelled corner distribution is
\[
w^*_{z\sigma\tau}
=\frac{1+z\mu\sigma+z\eta d\sigma\tau}{8}
\quad\hbox{on its six positive entries}.
\tag{29}
\]
In particular, for all sufficiently late encoders in this subsequence,
\[
\tau_i=\eta\ \Longrightarrow\ z_i=\sigma_i,
\quad \sigma_i=\operatorname{sgn}\alpha_i,\quad
\tau_i=\operatorname{sgn}b_i.
\tag{30}
\]
There is no extra disappearing label.

To see why the accepted N5 result yields the full statement, its subsequence argument permits vanishing labels, variable group masses, and arbitrary nonlocal posteriors. Here
\[
\frac{aR-I(Y;T)}{R^2}\longrightarrow K/6.
\]
Its limiting grouped functional must therefore attain its lower bound 1/6. The N5 equality identity forces u^2=v^2=1. Since the total limiting deficit is exactly K/6, its transverse Jensen minimization must also take equality; together these give h=uv. The conditional corner probabilities are uniquely
\[
p_z(\sigma,\tau)=
\frac{1+z\mu\sigma+zq\sigma\tau}{4}.
\]
With |q|<=d, an interior q requires eight group-labelled points; six labels force q=eta d. Each group then has three strictly positive weights. Their unconditional values are 1/4, mu/4, and d/4, so all six available labels are used with positive limiting weight. No disappearing, duplicate, or seventh support point can remain. Since s/sqrt(R)->1, the N5 scaling is exactly (28).

This also gives the uniform consequence needed below. For beta in a compact B, the construction (27) ensures that any sequence of global optimizers satisfies G/R^2 <= C_B R -> 0, and its budgets satisfy epsilon_R/R -> kappa. If the sign pattern (30) failed for optimizers at arbitrarily small R, selecting such a sequence and applying the lemma would give a contradiction. Hence all optimizers, uniformly for beta in B and sufficiently small R, have one of these finite sign patterns. The orientation eta and the permutation may vary; the next bound works for every choice.

No convergence rate of the actual weights, group masses, or group means has been claimed or used.

## 6. A finite-support witness retaining every allowed marginal variation

Consider any encoder whose actual coefficient signs and group labels satisfy (30). Its weights are otherwise arbitrary. The six-label pattern gives the exact identity on every label
\[
z_i\sigma_i+\eta z_i\sigma_i\tau_i=1+\eta\tau_i.
\tag{31}
\]
Set
\[
\delta\alpha_i=\alpha_i-s\sigma_i,\quad
\delta b_i=b_i-s\tau_i,\quad
\delta\gamma_i=\gamma_i-s^2\sigma_i\tau_i.
\]
Multiplying (31) by s^2 and averaging with the **actual** weights, then using only the source barycenter E b=0, gives
\[
s\mathbb E[z\alpha]+\eta\mathbb E[z\gamma]=s^2+\operatorname{err},
\]
\[
\operatorname{err}
=\mathbb E[z(s\delta\alpha+\eta\delta\gamma)-\eta s\delta b].
\tag{32}
\]
There is no group-mass constraint in this step.

Because sigma and tau are the actual signs,
\[
s|\delta\alpha|\le|\alpha^2-s^2|,\qquad
s|\delta b|\le|b^2-s^2|.
\]
Also |alpha| |b| lies between alpha^2 and b^2. Consequently
\[
|\delta\gamma|
\le|\gamma-\alpha b|+|\alpha^2-s^2|+|b^2-s^2|.
\]
Weighted Cauchy–Schwarz, with coefficient vector (2,2,1), and (17) yield
\[
\boxed{
|\operatorname{err}|
\le3\sqrt{\mathbb E S_s(q)}
\le\sqrt{\frac{216G}{K}}.
}
\tag{33}
\]
The factors s in (32) are essential: this estimate has no inverse power of s.

Apply the TV dual inequality to the bounded function
\[
F(x,z)=z x_1(s+\eta x_2),\qquad \|F\|_\infty=1+s.
\]
Its old expectation is s s0 and its new expectation is the left side of (32). Thus
\[
2(1+s)D_T
\ge s(s-s_0)-|\operatorname{err}|.
\tag{34}
\]
Using the exact Delta6 in (6), we obtain the finite-rate inequality
\[
\boxed{
G\ge\frac{K(1+s)^2}{54}
\bigl(\Delta_6(R)-D_T\bigr)_+^2.
}
\tag{35}
\]
This is an exact inequality for every encoder in the sign pattern, not a Taylor approximation to its TV or its output value. It permits arbitrary actual group masses and critical means, all actual weights, and input rate below R.

## 7. Completion of the global lower bound and uniform theorem

Take any global optimizer for H6 at beta in B. Section 4 gives G6<=C_B R^3. Section 5 therefore puts **every** such optimizer into a sign pattern covered by (35), uniformly for small R. Since D_T<=epsilon_R,
\[
G_6(R,\beta)
\ge\frac{K(1+s)^2}{54}
\bigl(\Delta_6(R)-\varepsilon_R(\beta)\bigr)^2.
\tag{36}
\]
The expression is positive in the specified window. Equations (8) and (36) prove (5).

For an explicit uniform choice, write beta_-=min B>kappa. After decreasing R_B if needed,
\[
\Delta_6-\varepsilon_R
\ge\frac{\beta_- -\kappa}{2}R^{3/2}.
\]
Hence one may take
\[
c_B=\frac K{216}(\beta_- -\kappa)^2
\tag{37}
\]
in (4), with an unspecified sufficiently small R_B.

This is a lower bound for the global optimum, not merely for the constructed family. It also bounds every feasible encoder's loss from below by c_B R^3, because none has output exceeding the global optimum. The route through optimizers loses no class of encoders: existence was established in Section 2, and localization was obtained by the N5 argument for the unrestricted class. Labels may be relabelled, all permitted marginal changes remain available, and unused rate was explicitly included in (17).

Equivalently, one can argue by contradiction along any proposed violating sequence: a loss o(R^3) implies the N5 six-point pattern, after which (34) would require D_T>=Delta6-o(R^(3/2)), contrary to (8). Inequality (36) additionally supplies the displayed quantitative lower constant.

Together with exact seven-label equality from Section 2 and the exact-rate upper construction, this completes (4).

## 8. Scope, checks, and one next question

The theorem resolves this open window: the sixth-to-seventh-label value gain is exactly of order R^3, and a general encoder cannot evade the lower bound by changing group masses, critical means, label weights, or using nonlocal posteriors. N5 is used only for its already accepted global compactness and equality case, not for a moving-parameter expansion with an uncontrolled remainder.

We do not prove convergence of G6/R^3, its best constant, either beta endpoint, a uniform statement on the whole beta axis, or limits as a approaches 0 or 1. Uniformity here is precisely over compact subsets of (kappa,2kappa) for fixed a.

The construction, global potential, and localization/witness were checked independently in three analytic subtasks. The integrated proof received one bounded read-through. No numerical computation, optimization, training, arithmetic script, installation, payment, upload, or old-certificate rerun was used.

One next question suggested by the result is about **usage of the seventh label**: in this same window, what is the minimum positive label probability among seven-label encoders attaining the exact free value, optimized over the encoder? The accepted N4 seven-label construction has one label of probability O(sqrt(R)) while the other six have positive limits. Determining whether a comparable amount of seventh-label mass is necessary would distinguish a state-count gain from its actual frequency of use. This question is not pursued here; no minimal-mass asymptotic is claimed.

All external-originality and neural-training-advantage questions remain outside this note. See SOURCES_ZH.md for accepted-input boundaries.
