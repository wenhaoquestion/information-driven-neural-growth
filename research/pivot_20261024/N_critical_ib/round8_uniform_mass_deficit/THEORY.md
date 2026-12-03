# A uniform loss law for an arbitrarily small label-mass deficit

P09-N8-UNIFORM-MASS-DEFICIT · 2026-10-25 · information in nats.

N1–N7 are accepted inputs. The new argument proves a bound with an exact deficit factor, rather than extrapolating a fixed-gap asymptotic. The construction in SEED_PROOF.md is verified below, with a direct convex-Taylor rate repair.

## 1. Model and uniform theorem

Keep the N7 model: X=(X1,X2) is uniform on the four sign pairs; independent BSCs of common correlation sqrt(a), with fixed 0<a<1, produce Y. Define
\[
K=a(1-a),\quad
\phi(t)=\frac{1+t}{2}\log(1+t)+\frac{1-t}{2}\log(1-t),
\quad f_a(r)=\phi(\sqrt a\,\phi^{-1}(r)),
\]
\[
s=\phi^{-1}(R/2),\quad s_0=\phi^{-1}(R/4),\quad
c=s_0/s,\quad d_R=1-c,\quad
\mu=1/\sqrt2,\quad \kappa=(1-\mu)/2.
\tag{1}
\]
The old target is P0(Z=z|X=x)=(1+z s0 x1)/2. Every new encoder has Y-X-T, I(X;T)<=R, at most seven charged labels, and a deterministic recovered label Z'=g(T). The marginal of Z' is unrestricted. Its recourse is
\[
D_T=d_{\rm TV}(P_{X,Z'},P_0).
\]
The label probabilities are padded to length seven, and pi7(T) is their minimum, including zeros.

Fix a compact interval B contained in (kappa,2kappa). For beta in B set
\[
\varepsilon_R(\beta)=\kappa R-\beta R^{3/2},\qquad
F_\infty(R)=2f_a(R/2).
\]
For any cap u>=0 define
\[
H_{\rm cap}(R,\beta,u)
=\max_{\substack{|T|\le7,\ I(X;T)\le R,\ D_T\le\varepsilon_R(\beta)\\
\pi_7(T)\le u}} I(Y;T),\qquad
G_{\rm cap}=F_\infty-H_{\rm cap}.
\tag{2}
\]
This maximum exists on the padded joint-array simplex, as established in N7.

The accepted exact free threshold is
\[
\eta_*(R,\beta)
=\frac{1+s}{2s^2}\bigl(\Delta_6(R)-\varepsilon_R(\beta)\bigr),
\quad
\Delta_6=\frac{d_Rs^2}{2(1+s)},\quad
\Delta_7=\frac{d_Rs^2}{2(1+s)^2}.
\tag{3}
\]

**Theorem.** There are R0>0 and a finite C=C(a,B)>0 such that, simultaneously for every 0<R<R0, beta in B, and every u>=0,
\[
\boxed{
\frac{2K}{27}s^4[\eta_*(R,\beta)-u]_+^2
\ \le\ G_{\rm cap}(R,\beta,u)\
\le C s^4[\eta_*(R,\beta)-u]_+^2.
}
\tag{4}
\]
Above and at the threshold the gap is exactly zero. Below the threshold, a constructed encoder has pi7=u, input information exactly R, TV exactly epsilon_R, and the upper bound in (4).

Since s^4/R^2 tends to one, (4) is also a uniform comparison with R^2 times the squared mass deficit. There is no lower bound on the positive deficit. It may be smaller than every fixed power of R, vary nonsmoothly with R, or be specified independently at each R. All error bounds used for achievability retain the exact deficit factor.

No best constant, expansion of a normalized optimum, or change of source/channel is claimed.

## 2. Accepted ingredients and the parameter range

The accepted N7 exact threshold means that u>=eta_* admits an encoder with output exactly F∞. This settles that part of (4). It remains to treat
\[
0\le u\le\eta_*,\quad
\delta=\eta_*-u,\quad
v=\frac{4s^2\delta}{1+s}.
\tag{5}
\]
The accepted threshold expansions imply, uniformly for beta in B,
\[
\eta_*=\frac{\beta-\kappa}{2}\sqrt R+O_B(R)=O_B(s),
\]
\[
\Delta_7<\varepsilon_R<\Delta_6,\qquad
\varepsilon_R-\Delta_7\ge c_B s^3
\tag{6}
\]
at sufficiently small R, for some c_B>0. Hence
\[
0\le v\le C_B s^3,\qquad v/\operatorname{atanh}s\le C_Bs^2.
\tag{7}
\]
These upper bounds are used only to ensure a common neighborhood. The finer dependence on v is kept throughout.

We use the accepted N6 pointwise potential with
\[
q/p=1+\alpha x_1+b x_2+\gamma x_1x_2,\quad
\lambda=f_a'(R/2),
\]
\[
\mathcal P_s(q)
=\lambda D(q\Vert p)-D(qW\Vert p)-[\lambda R-F_\infty(R)],
\]
\[
S_s(q)=(\alpha^2-s^2)^2+(b^2-s^2)^2+(\gamma-\alpha b)^2.
\]
For all posteriors and small R,
\[
\mathcal P_s(q)\ge\frac K{24}S_s(q),\qquad
G=\lambda(R-J)+\sum_iw_i\mathcal P_s(q_i),
\tag{8}
\]
where J=I(X;T)<=R and G=F∞-I(Y;T). The four product posteriors
\[
q^*_{\sigma\tau}/p=(1+s\sigma x_1)(1+s\tau x_2)
\tag{9}
\]
are exact zero points and stationary points of this potential. Its Hessian in the three Walsh coordinates is uniformly bounded on a fixed neighborhood of the uniform posterior.

N7 supplies its exact conditional witness: when the six large labels have the critical endpoint sign pattern and the remaining sign-error mass is at most pi7,
\[
G\ge\frac{K(1+s)^2}{54}
\left[\Delta_6-D_T-\frac{2\pi_7s^2}{1+s}\right]_+^2.
\tag{10}
\]
The accepted N7 localization ensures that premise eventually for any sequence with G=o(R^2), D_T<=(kappa+o(1))R, and pi7->0. It allows nonlocal small-label posteriors and arbitrary actual group masses, weights, and splitting.

## 3. The lower bound is uniform over the entire cap interval

For every 0<=u<=eta_*, the accepted six-label N6 baseline is cap-feasible because its padded pi7 is zero. It gives every capped optimizer
\[
0\le G_{\rm cap}\le C_B R^3.
\tag{11}
\]
Also pi7<=u<=eta_*=O_B(s) and D_T<=epsilon_R=(kappa+o_B(1))R.

There is therefore a common R0 after which **all** capped optimizers, over beta in B and the entire interval 0<=u<=eta_*, satisfy the premise of (10). To prove this uniform statement, suppose otherwise and choose a sequence of failing optimizers with R_n->0, beta_n in B, and caps u_n in their allowed intervals. Equation (11) gives G_n/R_n^2->0; the cap gives pi7_n->0; and their TV budgets satisfy the localization hypothesis. N7's subsequence argument then forces the six large labels into an endpoint pattern with one remaining small slot. That is precisely the premise whose failure was assumed. This contradiction does not use a positive lower bound on delta.

For each optimizer in this common small-rate range, (10), D_T<=epsilon_R, and pi7<=u give
\[
\begin{aligned}
G_{\rm cap}
&\ge\frac{K(1+s)^2}{54}
\left[\Delta_6-\varepsilon_R-\frac{2us^2}{1+s}\right]^2\\
&=\frac{2K}{27}s^4(\eta_*-u)^2.
\end{aligned}
\tag{12}
\]
The final equality is exact, by (3). There is no asymptotic remainder that could dominate a very small delta. This proves the lower half of (4).

## 4. Keep the masses and use centered posterior directions

For 0<=u<=eta_*, take the accepted N7 seven-slot weight vector at mass u. For explicit reference, put
\[
L=\frac{c+s}{4(1+s)},\quad M=\frac{d_R}{4(1+s)},\quad
h=\frac{1-s}{1+s},\quad u_{\max}=sM.
\tag{13}
\]
The slots and weights are

| (sigma,tau,z) | Weight |
|---|---:|
| (+,+,+) | 1/4 |
| (-,+,-) | 1/4-u |
| (-,+,+) | u |
| (+,-,+) | L |
| (+,-,-) | M |
| (-,-,+) | M-u h |
| (-,-,-) | L+u h |

Their corner totals are 1/4 and their minimum padded weight is u. Since u<=eta_*<u_max, these are valid. At u=0 delete the zero slot. Start with the free posteriors (9). We keep the weights and g(i)=z_i fixed in the entire repair.

Let E denote expectation over these actual label weights. The corner totals give
\[
E\sigma=E\tau=E\sigma\tau=0.
\tag{14}
\]
The group and corner moments, obtained from this table, are
\[
m:=Ez=\frac{4us}{1+s},\qquad
A_1:=E[z\sigma]=\frac{c+s}{1+s}-m,\qquad
A_2:=E[z\tau]=\frac{4u}{1+s},
\]
\[
A_{12}:=E[z\sigma\tau]=\frac{d_R-4u}{1+s}.
\tag{15}
\]
Uniformly in the current range, m=O_B(s^2), A1=mu+O_B(s), and A2=O_B(s). In particular the actual recovered marginal is generally unbalanced, and is not replaced by a balanced marginal.

Define
\[
\ell_i=\frac{z_i-m}{1-m^2},\qquad
\xi_i=\sigma_i-A_1\ell_i,\qquad
\zeta_i=\tau_i-A_2\ell_i.
\tag{16}
\]
Their exact identities are
\[
E\ell=0,\quad E[z\ell]=1,\quad
E\xi=E\zeta=E[z\xi]=E[z\zeta]=0.
\tag{17}
\]
All these variables are uniformly bounded, including when u=0. There is no inverse power of u in their definitions.

For a bounded real parameter k, set
\[
\begin{aligned}
\alpha_i&=s\sigma_i+v(-\ell_i+k\xi_i),\\
b_i&=s\tau_i+vk\zeta_i,\\
\gamma_i&=s^2\sigma_i\tau_i-v\ell_i.
\end{aligned}
\tag{18}
\]
Normalization of each posterior is automatic in the Walsh form. Equations (14) and (17) show E alpha=E b=E gamma=0 exactly, so the posterior barycenter remains uniform.

Equivalently, the actual encoder is Q(i|x)=w_i q_i(x)/p(x). It is normalized, and its marginal probabilities are exactly the unchanged w_i. Thus pi7=u and P(Z'=+)=(1+m)/2 are unchanged by the repair; no mixture flag or extra state is stored.

For k in any fixed bounded interval, each coordinate displacement in (18) is at most a constant times v. The free density in (9) is at least (1-s)^2. By (7), the perturbed densities, and every density on the intervening line segments, are uniformly at least 1/2 for sufficiently small R. This proves positivity simultaneously for all caps, including u=0 and arbitrarily tiny positive v.

## 5. TV is repaired exactly, with a uniform sign margin

Before the posterior repair the N7 encoder has
\[
D_0=\Delta_6-\frac{2us^2}{1+s}.
\tag{19}
\]
Its residual e0(x)=E[Z'|X=x]-s0 x1 is zero at both inputs with x2=-1. Directly from (15),
\[
e_0(+,+)=\frac{2d_Rs^2}{1+s}
+\frac{8us(1-s)}{1+s}>0,
\]
\[
e_0(-,+)=-8s(u_{\max}-u)<0.
\tag{20}
\]
There is a common positive multiple of s^2 bounding both displayed absolute values below over beta in B and 0<=u<=eta_*. For the first value use d_R->1-mu>0. For the second use
\[
u_{\max}-\eta_*
=\frac{1+s}{2s^2}(\varepsilon_R-\Delta_7)
\ge c'_B s
\tag{21}
\]
from (6). This is why keeping beta in the specified interior compact interval suffices to control the absolute values.

Using (17), the posterior perturbation changes the recovered conditional mean by exactly
\[
E[z(\alpha-s\sigma)]x_1+E[z(b-s\tau)]x_2
+E[z(\gamma-s^2\sigma\tau)]x_1x_2
=-v x_1(1+x_2).
\tag{22}
\]
It is independent of k. Hence the two nonzero residuals in (20) change by -2v and +2v, respectively; the other two remain zero. Since v<=C_Bs^3, the common sign margin in (20) ensures that neither sign changes at uniformly small R.

For binary recovered labels with the same source marginal, TV is (1/2)E_X|e(X)|. Thus the total decrease is exactly v/2, and
\[
\boxed{
D_T=D_0-\frac v2
=\Delta_6-\frac{2us^2}{1+s}
-\frac{2s^2(\eta_*-u)}{1+s}
=\varepsilon_R.
}
\tag{23}
\]
This statement is exact for every allowed v, not merely to leading order.

## 6. An exact rate repair that retains the v factor

Fix the current R,beta,u and its weights. In this section only, regard v as an independent nonnegative displacement parameter within the uniform neighborhood, while keeping those weights fixed. Write
\[
r_i(k)=(-\ell_i+k\xi_i,\ k\zeta_i,\ -\ell_i)
\]
for the direction in the three Walsh coordinates, and let J(k,v) be the input information of (18). At v=0 all posteriors are free corners and J(k,0)=R.

Let A(q)=D(q||p). At a product corner, its exact coordinate gradient is
\[
\nabla A(q^*_{\sigma\tau})
=(\sigma\operatorname{atanh}s,\ \tau\operatorname{atanh}s,\ 0).
\tag{24}
\]
Indeed log(q*/p)=log(1+s sigma x1)+log(1+s tau x2); the x1x2 coefficient in this log is zero.

Put
\[
\mathcal A=E[\sigma\ell]=\frac{A_1}{1-m^2},\qquad
\mathcal D=E[\sigma\xi+\tau\zeta]
=2-\frac{A_1^2+A_2^2}{1-m^2}.
\tag{25}
\]
There is an exact nondegeneracy bound
\[
1\le\mathcal D\le2.
\tag{26}
\]
To check it, the corner totals make sigma and tau orthonormal centered variables. Thus
\[
0\le E[(z-m)-A_1\sigma-A_2\tau]^2
=1-m^2-A_1^2-A_2^2,
\]
which gives the lower bound; the upper bound is immediate. The number
\[
k_0=\mathcal A/\mathcal D
\tag{27}
\]
is uniformly bounded because m is uniformly small.

On densities bounded below by 1/2, the coordinate Hessian of A is uniformly bounded and positive semidefinite. Taylor's integral identity therefore gives the **exact** factorization
\[
\boxed{
J(k,v)-R
=v\,\operatorname{atanh}s\,(-\mathcal A+k\mathcal D)
+v^2 E_{R,u}(k,v),
}
\tag{28}
\]
where, on a fixed interval |k-k0|<=1,
\[
E_{R,u}(k,v)
=\sum_iw_i\int_0^1(1-t)\,
r_i(k)^\top\nabla^2A(q_i^*+tv r_i(k))\,r_i(k)\,dt
\]
satisfies
\[
0\le E_{R,u}(k,v)\le C_0
\tag{29}
\]
with a single constant. The bounds use sum w_i=1 and bounded directions, not a lower bound on any weight. In particular the zero or tiny seventh weight creates no singularity.

Here is a direct uniform intermediate-value argument. When v=0, retain the free encoder and set k=k0. For v>0, let
\[
k_-=k_0-(C_0+1)\frac{v}{\operatorname{atanh}s}.
\tag{30}
\]
By (7), this interval lies inside |k-k0|<=1 for a common small-rate range. At k0, equations (28)–(29) give J-R>=0. At k_- they give
\[
J(k_-,v)-R
=v^2[-(C_0+1)\mathcal D+E_{R,u}(k_-,v)]
\le-v^2<0.
\tag{31}
\]
Continuity therefore gives a root k in [k_-,k0] with
\[
\boxed{
J(k,v)=R,\qquad
|k-k_0|\le(C_0+1)\frac{v}{\operatorname{atanh}s}
\le(C_0+1)\frac vs.
}
\tag{32}
\]
This argument never discards the factor v^2 and never requires a minimum positive size of v. It works for every strictly positive deficit, however small, and treats v=0 directly. No singular implicit-function assertion at v=0 is needed; uniqueness is not required.

Choosing this k leaves (23), the weights, their minimum, the recovered marginal, and the source barycenter unchanged. Thus the constructed encoder is exactly feasible.

## 7. Output loss relative to the exact free value

The directions r_i(k) are bounded uniformly for the k selected in (32). For every label its posterior differs from the free corner by v r_i(k), not by an error term independent of the mass deficit.

The potential in (8) has zero value and gradient at each corresponding free corner, with a uniformly bounded Hessian on the already established density neighborhood. Taylor's integral formula consequently gives
\[
0\le\mathcal P_s(q_i)\le C_1v^2.
\tag{33}
\]
Using the exact input-rate equality in (32), the deficit identity in (8) becomes
\[
F_\infty(R)-I(Y;T)
=\sum_iw_i\mathcal P_s(q_i)
\le C_1v^2
\le16C_1 s^4(\eta_*-u)^2.
\tag{34}
\]
This is a bound against the full value 2f_a(R/2), not its low-rate truncation. The allowed cap holds with equality pi7=u, and TV holds with equality by (23). At u=0 the zero slot is removed, giving a genuine at-most-six-positive-label construction.

The optimum cannot have a larger loss than this feasible encoder. Equations (12) and (34) prove (4) below the threshold. At and above it, the accepted N7 free construction completes the theorem. Its coupling implementation from the actual old sample remains available and does not introduce free old-label storage.

## 8. What is and is not uniform

One R0 and two constants work for all beta in B and all u>=0. Below the threshold, the construction and lower bound are pointwise finite-rate inequalities. They therefore apply to arbitrary choices of u depending on R, including discontinuous choices and deficits much smaller than any power of R. At the threshold and above, equality to the free value is exact.

The lower proof uses only a coarse uniform O(R^3) baseline to obtain an eventual discrete sign pattern. Once the pattern is obtained, it uses an exact inequality and exact substitution. No rate of optimizer localization must be compared to the size of the deficit.

The upper proof factors the actual posterior displacement v before rate repair. Every relevant remainder carries v^2, and the correcting k remains bounded. Neither a vanishing label probability nor an exceptionally small v causes division by that probability, loss of positivity, or an uncontrolled additive entropy error.

Uniformity as beta approaches the excluded endpoints or as a approaches 0 or 1 is not claimed. We do not optimize the constants or infer neural activity, compute cost, training advantage, or external originality. The prior outstanding global verification and final scale/cost obligations are not declared complete by this batch.

The new construction/TV identities, the factor-preserving rate repair, and the all-cap lower-bound quantifiers were checked independently. The integrated draft received one bounded review. Scientific numerical and training cost is zero; no numerical or arithmetic script, installation, payment, upload, user-chat contact, or old-certificate rerun occurred.

One substantive next question is the joint loss law when recourse lies **just below the seven-label exact-free threshold Delta7(R)** and a seventh-label mass cap is also imposed. Even without a mass cap, N4 then rules out exact free equality, so the zero-loss branch of the present theorem is unavailable. The question is how the TV shortfall and the mass cap interact in this adjacent regime, with a global lower bound and a matching construction. This is outside the current beta window and is not pursued here. Loss of the absolute sign-margin estimate alone is not asserted to be an obstruction: above Delta7, the same construction also has a useful relative sign bound.
