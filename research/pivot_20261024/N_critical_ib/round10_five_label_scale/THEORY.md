# Five labels at the square-root recourse scale

P09-N10-FIVE-LABEL-SCALE · 2026-10-25 · all information in nats.

N1–N9 are accepted inputs. This note proves the new scale's global moment theorem, exact-rate achievability for arbitrary convergent budget sequences, and matching quadratic bounds on the limiting resource curve. It does not extrapolate N5 to a diverging recourse ratio.

## 1. Model and results

X=(X1,X2) consists of independent uniform signs. Independent BSCs of correlation sqrt(a), for fixed 0<a<1, produce Y. Define
\[
K=a(1-a),\quad
\phi(t)=\frac{1+t}{2}\log(1+t)+\frac{1-t}{2}\log(1-t),
\quad f_a(r)=\phi(\sqrt a\,\phi^{-1}(r)),
\]
\[
\mu=1/\sqrt2,\quad\kappa=(1-\mu)/2,\quad s_0(R)=\phi^{-1}(R/4).
\tag{1}
\]
The prescribed old law is
\[
P_0(Z=z\mid X=x)=(1+zs_0x_1)/2.
\]
New encoders have Y-X-T, I(X;T)<=R, at most m charged labels, and deterministic Z'=g(T). Their recourse is the joint TV distance
\[
D_T=d_{\rm TV}(P_{X,Z'},P_0).
\]
The new recovered marginal is unrestricted. Let H_m(R,epsilon) be the maximum output information under D_T<=epsilon. The free value is
\[
F_\infty(R)=2f_a(R/2)=aR-\frac K6R^2+O(R^3).
\tag{2}
\]

Fix
\[
0<\lambda<\kappa,\qquad
\varepsilon_R\ge0,\qquad
\varepsilon_R/\sqrt R\longrightarrow\lambda.
\tag{3}
\]
No regularity or convergence speed is imposed on this budget function.

Define V_m(lambda) as the laws of (z,U,V) satisfying
\[
z\in\{-1,1\},\quad P(z=\pm1)=1/2,\quad
|\operatorname{supp}\nu|\le m,
\]
\[
E(U,V)=0,\qquad E(U^2+V^2)=2,
\]
\[
b=(E[zU],E[zV]),\qquad
\|b-(\mu,0)\|_\infty\le2\lambda.
\tag{4}
\]
Support is counted in the original group-labelled space: equal (U,V) in opposite z groups counts twice. Put
\[
Q(\nu)=\frac12(EUV)^2+\frac1{12}E(U^4+V^4),\qquad
C_m(\lambda)=\min_{\nu\in V_m(\lambda)}Q(\nu).
\tag{5}
\]

**Theorem A: global value.** The minimum is attained, and for m=5,
\[
\boxed{H_5(R,\varepsilon_R)
=aR-KC_5(\lambda)R^2+o(R^2).}
\tag{6}
\]
The proof also gives (6) with m=4, as a direct comparison. The encoder class in the converse is unrestricted within the model, and the achievable encoder uses no more than the minimizer's original number of labels. Its input rate is exactly R and its actual TV satisfies the budget at every sufficiently small R.

**Theorem B: a quantitative resource curve.** Let h=kappa-lambda. Then
\[
\boxed{
\frac{h^2}{100}
\le C_5(\lambda)-\frac16
\le C_4(\lambda)-\frac16
\le\frac83h^2(1-h)^2
\le\frac83h^2.
}
\tag{7}
\]
Thus the four- and five-label limiting second-order losses both vanish quadratically as lambda approaches kappa from below. For either m=4 or 5, the value theorem implies
\[
\lim_{R\downarrow0}
\frac{F_\infty(R)-H_m(R,\varepsilon_R)}{R^2}
=K(C_m(\lambda)-1/6)>0.
\tag{8}
\]
The result does not identify whether the fifth label strictly improves the coefficient at some lambda.

The limit in (6) is for each fixed lambda in the open interval. The subsequent quadratic comparison in (7) concerns the resulting coefficient curve. No simultaneous moving-boundary remainder, endpoint lambda=0 interpretation, or optimized constant is claimed.

## 2. Existence and feasible geometry

The four-label rectangular law already makes V4(lambda), and hence V5(lambda), nonempty. Set
\[
t_\lambda=\mu+2\lambda<1,
\]
take two independent uniform signs z and tau, and let
\[
U=z t_\lambda,\qquad
V=\tau\sqrt{2-t_\lambda^2}.
\tag{9}
\]
It satisfies all constraints in (4), with b=(t_lambda,0).

For a minimizing sequence with bounded Q, the fourth moments are uniformly bounded. This gives tightness on the discrete-group product space and uniform integrability of moments through order two. Under a weakly convergent subsequence, group masses, means, energy and b remain feasible, and E UV converges. The support-at-most-m condition is weakly closed: m+1 distinct positive limit support points would have disjoint neighborhoods, forcing more than m support points in sufficiently late sequence elements. The fourth-moment term is lower semicontinuous. These facts prove attainment of (5); no uniform integrability of fourth moments is asserted.

Balanced group masses and E(U,V)=0 imply the exact conditional means
\[
E[(U,V)\mid z]=zb.
\tag{10}
\]
The within-group centered variables
\[
\xi=U-zb_1,\qquad \zeta=V-zb_2
\]
therefore satisfy
\[
E\xi=E\zeta=E[z\xi]=E[z\zeta]=0,\qquad
V_0:=E(\xi^2+\zeta^2)=2-|b|^2.
\tag{11}
\]
This variance is uniformly bounded away from zero over the stated feasible boxes. Indeed |b1|<1 and |b2|<1-mu, so
\[
V_0\ge\nu_*:=1-(1-\mu)^2>0.
\tag{12}
\]
This is a consequence of the constraints, not an additional assumption in the achievable construction.

The feasible sets increase with lambda, and with m, so the respective coefficients are nonincreasing. No convexity or differentiability is inferred.

## 3. Global converse with variable group masses and disappearing labels

The accepted exact-retention construction from N3 gives H_m>=aR-O(R^2) for m=4,5, and is feasible for every nonnegative budget. Consider any optimizing sequence, or one whose value error is o(R^2).

Write its posterior coordinates relative to uniform p as
\[
q_i/p=1+\alpha_i x_1+\beta_i x_2+\gamma_i x_1x_2,
\quad w_i=P(T=i),\quad z_i=g(i).
\]
Here beta_i is a posterior coordinate, not the resource parameter lambda. The accepted global N1 bounds are
\[
L(q):=aD(q\Vert p)-D(qW\Vert p)
\ge c_0[(\alpha^2+\beta^2)^2+\gamma^2],
\]
\[
D(q\Vert p)\le\alpha^2+\beta^2+\gamma^2.
\tag{13}
\]
With J=I(X;T)<=R,
\[
aR-I(Y;T)=a(R-J)+\sum_iw_iL(q_i)=O(R^2).
\]
Both summands are nonnegative, and hence
\[
J/R\to1,\qquad
\sum_iw_i[(\alpha_i^2+\beta_i^2)^2+\gamma_i^2]=O(R^2).
\tag{14}
\]

Pad to m labels and extract a subsequence with a fixed group map and w_i->p_i. If p_i=0, Cauchy–Schwarz and (13)–(14) give
\[
\frac{w_iD(q_i\Vert p)}R\to0,\quad
\frac{w_i(\alpha_i,\beta_i)}{\sqrt R}\to0,\quad
\frac{w_i\gamma_i}R\to0.
\tag{15}
\]
For example w_i(alpha_i^2+beta_i^2)/R is bounded by
sqrt(w_i) times the square root of w_i(alpha_i^2+beta_i^2)^2/R^2. These estimates do not assume that a vanishing label has a local posterior.

For retained labels extract
\[
\alpha_i/\sqrt R\to U_i,\qquad
\beta_i/\sqrt R\to V_i,\qquad
\gamma_i/R\to H_i.
\tag{16}
\]
The true source barycenter and (15) imply
\[
EU=EV=EH=0.
\tag{17}
\]
The leading input entropy expansion, J/R->1, and the first bound in (15) give E(U^2+V^2)=2.

The TV budget makes the group masses 1/2+O(sqrt(R)), so their limiting masses are 1/2. It does not keep their first-order marginal imbalance fixed. The bounded TV tests zX1 and zX2 give
\[
|E[z\alpha]-s_0|\le2\varepsilon_R,\qquad
|E[z\beta]|\le2\varepsilon_R.
\tag{18}
\]
Passing to the critical scale in (18) yields precisely the box constraint in (4).

There is no additional relaxation hidden in the marginal imbalance. To see this directly, the conditional recovered residual has the form
\[
e_R(x)=m_R+(E[z\alpha]-s_0)x_1+E[z\beta]x_2
+E[z\gamma]x_1x_2,
\quad m_R=Ez.
\]
Here m_R=O(sqrt(R)), while E[z gamma]=O(R) by (14). On any subsequence for which m_R/sqrt(R)->t, its leading TV divided by sqrt(R) is
\[
\frac12E_X|t+(b_1-\mu)X_1+b_2X_2|.
\]
The linear sign distribution is symmetric, so convexity and symmetry minimize this expression over the intercept t at t=0. Its value there is
\[
\frac12\max\{|b_1-\mu|,|b_2|\}.
\tag{19}
\]
Thus varying group masses cannot enlarge the candidate box. Conversely, the achievable construction will choose exactly balanced groups, showing that this necessary box is sufficient at the limiting level.

The transverse variable has **only the overall constraint EH=0**. At this budget scale, the groupwise TV bound on gamma divided by R is not a finite constraint. Retaining a conditional transverse restriction from N5 would therefore be incorrect.

The accepted local deficit expansion at retained labels is
\[
\frac{L(q_i)}{R^2}\longrightarrow
K\left[\frac12(H_i-U_iV_i)^2+\frac{U_i^4+V_i^4}{12}\right].
\tag{20}
\]
Dropping nonnegative unused-rate and vanishing-label deficit terms, and minimizing the transverse square under EH=0, gives
\[
E(H-UV)^2\ge(EUV)^2,
\]
with equality at H=UV-EUV. Consequently
\[
\liminf\frac{aR-I(Y;T)}{KR^2}
\ge\frac12(EUV)^2+\frac1{12}E(U^4+V^4)
\ge C_m(\lambda).
\tag{21}
\]
This proves the converse for the entire encoder class. The overall covariance penalty is essential; it has neither been discarded nor replaced by conditional group penalties.

## 4. Original-support achievability for every budget sequence

Fix any finite feasible law nu in V_m(lambda), in particular a minimizing law. Keep its original weights and group labels. Let
\[
M=EUV,\quad H_i=U_iV_i-M,\quad
\xi_i=U_i-z_i b_1,\quad \zeta_i=V_i-z_i b_2,
\quad V_0=2-|b|^2.
\]
Let t=sqrt(R), mu_R=s0(R)/t, and
\[
L_b=\|b-(\mu,0)\|_\infty.
\]
For sufficiently small R the quantity 2 epsilon_R-R is positive. If L_b>0, set
\[
r_R=\min\left\{1,\frac{2\varepsilon_R-R}{tL_b}\right\};
\]
if L_b=0, set r_R=1. Define the repaired critical group mean
\[
B_R=(\mu_R,0)+r_R[b-(\mu,0)].
\tag{22}
\]
Since L_b<=2lambda and epsilon_R/t->lambda>0, r_R->1 and B_R->b. This holds at any speed of convergence, including an active limiting TV face. The shrinking factor leaves a reserve R/2 in actual TV whenever needed.

For a scalar k near one, use the same labels with posteriors
\[
\alpha_i=t(z_i B_{R,1}+k\xi_i),\qquad
\beta_i=t(z_i B_{R,2}+k\zeta_i),\qquad
\gamma_i=R H_i.
\tag{23}
\]
All their weighted coordinates sum exactly to zero by (11) and EH=0. For fixed finite nu they are positive at sufficiently small R. Their mixture therefore defines a valid encoder with the same marginal weights and no additional labels. Its group probabilities are exactly 1/2.

### 4.1 Finite-rate TV feasibility

The recovered conditional residual is exactly
\[
e_R(x)=t r_R[(b_1-\mu)x_1+b_2x_2]
+R\,E[zH]\,x_1x_2,
\tag{24}
\]
independently of k. Since Ez=0,
\[
|E[zH]|=|E[zUV]|
\le E|UV|\le E(U^2+V^2)/2=1.
\]
The exact binary-sign identity in (19) and the triangle inequality therefore give
\[
D_T\le\frac{t r_R L_b}{2}+\frac R2
\le\varepsilon_R.
\tag{25}
\]
For L_b=0 the same conclusion follows from epsilon_R/sqrt(R)->lambda>0. The actual s0, the transverse O(R) contribution and the TV absolute values have all been included. Feasibility is not inferred from a leading-order estimate.

### 4.2 Exact input rate

Treat B as an independent vector parameter near b, replacing B_R in (23). Let J(R,B,k) be input information for this fixed law and H_i. Its entropy is even in t: simultaneous sign reversal of x1,x2 changes the two critical terms' signs but preserves the transverse term. Hence J/R has an analytic extension in (R,B,k) near (0,b,1), with
\[
\left.\frac JR\right|_{R=0}
=\frac12(|B|^2+k^2V_0),\qquad
\left.\partial_k\frac JR\right|_{(0,b,1)}=V_0>0.
\tag{26}
\]
The parameterized implicit-function theorem gives an exact-rate root k(R,B). Its zero-rate value and local estimate are
\[
k_0(B)=\sqrt{\frac{2-|B|^2}{V_0}},\qquad
k(R,B)=k_0(B)+O_\nu(R).
\tag{27}
\]
Equation (12) ensures that k0 is defined in a neighborhood of b. Substitute the potentially nonsmooth B_R from (22). Then k(R,B_R)->1 and
\[
\boxed{J(R,B_R,k(R,B_R))=R.}
\tag{28}
\]
No differentiability of the budget is needed. In general k-1 is not O(R), because B_R-b may converge arbitrarily slowly; the correct estimate is (27). Rate repair does not change (24) or (25).

Finally,
\[
\alpha_i/t\to U_i,\qquad \beta_i/t\to V_i,\qquad
\gamma_i/R=U_iV_i-M.
\]
The local deficit expansion and exact J=R yield
\[
I(Y;T)
=aR-K\left[\frac12M^2+\frac1{12}E(U^4+V^4)\right]R^2
+o(R^2).
\tag{29}
\]
Taking an attained minimizer proves the achievable direction of (6), and hence the value theorem.

The positive-rate cutoff in this construction may depend on the chosen finite law and on budget convergence. We do not assert a common cutoff for arbitrary feasible laws with unbounded coordinate sizes. Lawwise construction suffices for the value theorem at fixed lambda. The N4 coupling can implement the resulting target encoder from actual old samples with changed-label probability D_T and no free stored old label.

## 5. Quantitative stability of the five-label coefficient

This section proves a quantitative obstruction, rather than only characterizing zero-cost corners.

For a feasible law write
\[
\delta=Q(\nu)-\frac16
=\frac12(EUV)^2
+\frac1{12}E[(U^2-1)^2+(V^2-1)^2],\qquad e=\sqrt\delta.
\tag{30}
\]
The identity uses total energy two. Let sigma=sgn(U), tau=sgn(V), choosing either sign at zero, and let p_{sigma tau} be their four-corner probabilities. Write
\[
\rho=\sum_{\sigma,\tau}|p_{\sigma\tau}-1/4|.
\]
Since EU=EV=0 and |U-sigma|<=|U^2-1|, we have
\[
(E\sigma)^2+(E\tau)^2\le12\delta.
\]
Also
\[
|E\sigma\tau|
\le|EUV|+E|UV-\sigma\tau|
\le(\sqrt2+\sqrt{24})e.
\]
For the product error, use that |U| |V| lies between U^2 and V^2. Walsh inversion and Cauchy–Schwarz now give
\[
\rho\le
\sqrt{(E\sigma)^2+(E\tau)^2+(E\sigma\tau)^2}
\le8e.
\tag{31}
\]
The squared constant before the last bound is 38+8sqrt(3)<64.

Suppose first e<1/32. Then rho<1/4, so all four rounded corners have positive mass. Because the original law has at most five group-labelled support points, at most one rounded corner can contain both values of z. Let t_j=E[z|rounded corner j]. At least three of the four t_j are signs. If none of the corners is split, choose any one as the possible exceptional corner.

The exact balance Ez=0 gives
\[
\left|\sum_jt_j\right|
=\left|\sum_j(1-4p_j)t_j\right|
\le4\rho<1.
\tag{32}
\]
The other three signs therefore cannot sum to +3 or -3; their sum must be +1 or -1. Replace the remaining t_j by the opposite sign. This produces a deterministic balanced assignment t_j^0 on the uniform four corners, with exactly two plus and two minus values, and with
\[
|t_j-t_j^0|\le4\rho
\]
at the sole possibly changed corner.

The correlations of any such uniform balanced assignment belong to
\[
\mathcal S=\{(1,0),(-1,0),(0,1),(0,-1),(0,0)\}.
\tag{33}
\]
Indeed its assignment is one of plus or minus sigma, tau, or sigma tau. Comparing the actual rounded correlations with this uniform assignment gives
\[
\operatorname{dist}_\infty((E[z\sigma],E[z\tau]),\mathcal S)
\le \rho+\frac14(4\rho)=2\rho.
\tag{34}
\]
Here the first term compares p with uniform while retaining the original t_j; the second changes just that one conditional sign.

The actual vector b differs from these rounded correlations by at most sqrt(12)e in each coordinate. Equations (31) and (34) imply
\[
\operatorname{dist}_\infty(b,\mathcal S)\le20e.
\tag{35}
\]
On the other hand, the distance from (mu,0) to S is exactly 1-mu=2kappa, and b is within 2lambda of (mu,0). Thus
\[
2(\kappa-\lambda)\le20e,\qquad
\delta\ge\frac{(\kappa-\lambda)^2}{100}.
\tag{36}
\]

If e>=1/32, then delta>=1/1024. Since 0<kappa-lambda<kappa<1/4, this also implies (36). Therefore (36) holds for every feasible five-label law, including zero coordinates or repeated rounded slots. It also holds for every four-label law.

This argument quantitatively controls how close a nearly zero-deficit law must be to a balanced deterministic assignment of uniform corners. The support count alone would not supply (36).

## 6. Matching upper bound and the meaning of the curve

The rectangular four-label law (9) has EUV=0 and
\[
Q=\frac{t_\lambda^4+(2-t_\lambda^2)^2}{12}
=\frac16+\frac{(1-t_\lambda^2)^2}{6}.
\]
Since t_lambda=1-2h for h=kappa-lambda,
\[
Q-\frac16=\frac83h^2(1-h)^2\le\frac83h^2.
\tag{37}
\]
Together with C5<=C4 and the global lower bound (36), this proves (7).

The fifth label is not assumed to improve the coefficient. What is proved is a matching vanishing order for both capacities, together with their globally valid value formulas. Determining equality or strict inequality between C4 and C5 is left open.

This curve is not the N5 curve evaluated at an infinite recourse ratio. Here the first group moments move within a box, and only the overall transverse barycenter is constrained. The exact achievable construction and converse both reflect those differences.

## 7. Scope, verification, and one next question

The main theorem covers each fixed 0<lambda<kappa and every nonnegative budget sequence with the specified ratio limit. The coefficient bounds hold throughout this interval. The proof does not include lambda=0, where the smaller recourse scale can matter, or a simultaneous approach to lambda=kappa. It does not add a minimum-mass cap or optimize constants.

Actual group-marginal variation was permitted in the converse. Choosing balanced groups in the feasible construction is sufficient to attain the global coefficient and is not an added constraint on the optimizer. The covariance penalty, disappearing labels, actual old s0, transverse TV reserve, and exact input rate have all been retained.

The converse/existence, arbitrary-budget construction, and quantitative curve bound were independently developed and checked. The new integrated draft received one bounded review. Scientific numerical and training cost is zero; no arithmetic or optimization script, installation, payment, upload, user-chat contact, or old-certificate rerun occurred.

Probability mass and label count are not physical neuron activity or compute cost. No external originality or training advantage is certified; prior full-mathematical-verification and final scale/cost obligations remain outstanding.

One substantive next question is whether C5(lambda)<C4(lambda) for some lambda in this open interval, or whether the two coefficient curves coincide throughout it. The present common quadratic scale does not decide that qualitative fifth-label benefit. No such advantage or equality is asserted here.
