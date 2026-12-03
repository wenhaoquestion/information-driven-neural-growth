# The probability mass needed to use a seventh label

P09-N7-LABEL-OCCUPANCY · 2026-10-25 · natural logarithms.

N1–N6 are accepted inputs, not re-audited here. The seed is treated as a conjectural interface. This note proves its occupancy formula and its two strict phases, including arbitrary posteriors on the small label.

## 1. Definitions and results

Keep the N6 model: X consists of two independent uniform signs; two independent BSCs of correlation sqrt(a), with fixed 0<a<1, produce Y. Set
\[
K=a(1-a),\quad
\phi(t)=\frac{1+t}{2}\log(1+t)+\frac{1-t}{2}\log(1-t),
\quad f_a(r)=\phi(\sqrt a\,\phi^{-1}(r)),
\]
\[
s=\phi^{-1}(R/2),\quad s_0=\phi^{-1}(R/4),\quad
c=s_0/s,\quad d_R=1-c,\quad
\mu=1/\sqrt2,\quad\kappa=(1-\mu)/2.
\tag{1}
\]
The old law has P0(Z=z|X=x)=(1+z s0 x1)/2. A new encoder satisfies Y-X-T, I(X;T)<=R, has at most seven labels, and deterministically produces Z'=g(T). Every label is charged. The new label marginal may vary. Write
\[
D_T=d_{\rm TV}(P_{X,Z'},P_0),\qquad
F_\infty(R)=2f_a(R/2),\qquad
\varepsilon_R(\beta)=\kappa R-\beta R^{3/2}.
\tag{2}
\]
Throughout the result, kappa<beta<2kappa.

Pad the probabilities of T to seven coordinates and define
\[
\pi_7(T)=\min_{1\le i\le7}P(T=i).
\tag{3}
\]
In particular, pi7=0 for at most six positive labels. Repeated labels still count. This is a probability-mass constraint, not a claim about computational cost or physical neuron activity.

Let eta_*(R,beta) be the minimum of pi7 among encoders with D_T<=epsilon_R and output information exactly F∞(R).

**Theorem A: exact free occupancy.** For every compact beta interval B contained in (kappa,2kappa), uniformly for beta in B and sufficiently small R,
\[
\boxed{
\eta_*(R,\beta)
=\frac{1+s}{2s^2}\bigl(\Delta_6(R)-\varepsilon_R(\beta)\bigr),
\qquad
\Delta_6(R)=\frac{d_Rs^2}{2(1+s)}.
}
\tag{4}
\]
The minimum is attained by one seven-label encoder with exact input rate R. Moreover,
\[
\eta_*(R,\beta)=\frac{\beta-\kappa}{2}\sqrt R+O_B(R).
\tag{5}
\]

For a fixed nonnegative rho, define the capped value
\[
\widehat H_7(R,\beta,\rho)=
\max_{\substack{|T|\le7,\ I(X;T)\le R,\ D_T\le\varepsilon_R(\beta)\\
\pi_7(T)\le\rho\sqrt R}}I(Y;T),
\qquad
G_{\rm cap}=F_\infty-\widehat H_7.
\tag{6}
\]

**Theorem B: two strict phases.**
\[
\begin{cases}
G_{\rm cap}(R,\beta,\rho)=\Theta(R^3),
&0\le\rho<(\beta-\kappa)/2,\\
G_{\rm cap}(R,\beta,\rho)=0\ \text{for all sufficiently small }R,
&\rho>(\beta-\kappa)/2.
\end{cases}
\tag{7}
\]
In the first case,
\[
\boxed{
\liminf_{R\downarrow0}\frac{G_{\rm cap}(R,\beta,\rho)}{R^3}
\ge\frac K{54}(\beta-\kappa-2\rho)^2.
}
\tag{8}
\]
The first phase is uniform on any compact parameter set with beta inside the open window, rho>=0, and beta-kappa-2rho bounded below by a positive constant. The second phase is uniform on compact parameter sets with 2rho-beta+kappa bounded below by a positive constant.

The equality case rho=(beta-kappa)/2, an optimal loss constant, and a normalized-loss limit are not asserted.

Both minimization and maximization in these statements attain their values. Work on a fixed seven-label alphabet, include zero weights, and take the finite union over maps g. The joint arrays with prescribed X marginal form a compact simplex; information, TV, and the minimum of seven weights are continuous. All constraints are closed. Free feasibility follows from N4's seven-label construction in the specified window; cap feasibility follows from the six-label N6 construction, whose padded minimum is zero.

## 2. Accepted inputs and the window

N4 supplies exact free equality: every positive posterior is one of
\[
q_{\sigma\tau}/p=(1+s\sigma x_1)(1+s\tau x_2),
\qquad (\sigma,\tau)\in\{-1,1\}^2,
\tag{9}
\]
with total probability 1/4 at each corner. Every such posterior has input information R and output information F∞(R). Its exact recourse thresholds are
\[
\Delta_6=\frac{d_Rs^2}{2(1+s)},\qquad
\Delta_7=\frac{d_Rs^2}{2(1+s)^2}.
\tag{10}
\]
N6 already established
\[
\Delta_6-\varepsilon_R=(\beta-\kappa)R^{3/2}+O(R^2),\qquad
\varepsilon_R-\Delta_7=(2\kappa-\beta)R^{3/2}+O(R^2).
\tag{11}
\]
These positive margins are uniform on B, so Delta7<epsilon_R<Delta6 for small R.

N6 also supplies a six-label exact-rate construction with D_T<=epsilon_R and output gap at most C_B R^3. Its padded pi7 is zero, so it is a feasible baseline for every cap in (6).

For arbitrary posteriors
\[
q_i/p=1+\alpha_i x_1+b_i x_2+\gamma_i x_1x_2,
\tag{12}
\]
N6 proved the global potential certificate. With lambda=f_a'(R/2),
\[
\mathcal P_s(q)=\lambda D(q\Vert p)-D(qW\Vert p)
-[\lambda R-F_\infty(R)],
\]
\[
S_s(q)=(\alpha^2-s^2)^2+(b^2-s^2)^2+(\gamma-\alpha b)^2,
\]
\[
\mathcal P_s(q)\ge\frac K{24}S_s(q),\qquad
G=\lambda(R-J)+\sum_iw_i\mathcal P_s(q_i),\qquad
\sum_iw_iS_s(q_i)\le\frac{24G}{K},
\tag{13}
\]
where J=I(X;T)<=R and G=F∞-I(Y;T). These are exact inequalities for sufficiently small R on the whole posterior simplex, not just at local posteriors. The present proof uses them without recomputation.

## 3. An explicit free encoder with controlled smallest mass

For this section write
\[
A=\frac{c+s}{4(1+s)},\quad B=\frac{d_R}{4(1+s)},\quad
h=\frac{1-s}{1+s},\quad
u_{\max}=\frac{d_Rs}{4(1+s)}=sB.
\tag{14}
\]
Use the fixed corner posteriors (9), recover z from the stored label, and give the following seven corner/group slots their weights:

| (sigma,tau,z) | Weight |
|---|---:|
| (+,+,+) | 1/4 |
| (-,+,-) | 1/4-u |
| (-,+,+) | u |
| (+,-,+) | A |
| (+,-,-) | B |
| (-,-,+) | B-u h |
| (-,-,-) | A+u h |

Take 0<=u<=u_max. At each corner the total weight is 1/4, since A+B=1/4. The posterior mixture therefore has the required uniform X marginal, exact input information R, and exact output information F∞(R). This is one encoder on the displayed alphabet. There is no additional stored mixing variable.

Its smallest padded probability is exactly u. Indeed,
\[
A-u_{\max}=c/4>0,\qquad B\ge u_{\max},\qquad
B-u h\ge u,
\]
where the last inequality follows from
\[
u(1+h)\le sB\,\frac2{1+s}\le B.
\]
Also u_max<=1/8, so 1/4-u>=u. All remaining weights are at least u. For 0<u<u_max there are exactly seven positive slots; at u=0 the new slot is deleted and the padded minimum is zero.

The table is the interpolation of the accepted N4 six-label and seven-label corner encoders, with interpolation fraction theta=u/u_max. To verify its TV exactly, their residual conditional means e(x)=E[Z'|X=x]-s0 x1 are
\[
e_6(x)=\frac{d_Rs^2}{1+s}x_1(1+x_2),
\]
\[
e_7(+,+)=\frac{4d_Rs^2}{(1+s)^2},\qquad
e_7(x)=0\quad\text{at the other three inputs}.
\tag{15}
\]
Only (++),(-+) can be nonzero in the interpolation, and the two endpoint residuals have compatible signs at each input. Thus absolute values are affine along this segment:
\[
D_T=(1-\theta)\Delta_6+\theta\Delta_7
=\Delta_6-\frac{2s^2}{1+s}\,u.
\tag{16}
\]
Here Delta6-Delta7=d_R s^3/[2(1+s)^2].

Since epsilon_R lies strictly between the two thresholds, setting
\[
u=\frac{1+s}{2s^2}(\Delta_6-\varepsilon_R)
\tag{17}
\]
lies strictly between zero and u_max and gives D_T=epsilon_R exactly. This proves the upper bound in Theorem A, including the exact smallest mass, support count, and rate. The allowed label marginal change is part of this encoder.

N4's accepted conditional binary coupling implements the same target joint encoder from an actual old sample (X,Z), with changed-label probability D_T and no free old-label memory.

## 4. A direct global lower bound for exact-free encoders

This part needs no assumption that an optimizing encoder is close to the construction. We prove the following inequality for every exact-free encoder with at most seven labels:
\[
\boxed{
D_T\ge\Delta_6-\frac{2\pi_7(T)s^2}{1+s}.
}
\tag{18}
\]

First merge labels with both the same corner posterior and the same recovered z. This preserves information and P(X,Z'). If there were at most six original positive labels, pi7=0 and N4 gives D_T>=Delta6. If merging a seven-positive-label encoder leaves at most six slots, N4 again gives D_T>=Delta6, which is stronger than (18). Thus the only new case consists of seven distinct positive corner/group slots: exactly one corner is unsplit and the other three corners are split.

For the corner conditional recovered mean write b_{sigma tau}=E[Z'|corner]. The unique unsplit corner has b=+1 or -1. The weights at any split corner are (1+b)/8 and (1-b)/8, summing to 1/4. The minimum u=pi7 therefore lies at a split corner and is at most 1/8. At that corner,
\[
b=\pm(1-8u).
\tag{19}
\]
At u=1/8 the sign can be chosen arbitrarily.

Let A0,A1,A2,A12 be the uniform Walsh coefficients of the four b values. Then
\[
e(x)=A_0+s(A_1-c)x_1+sA_2x_2+s^2A_{12}x_1x_2,
\qquad D_T=\frac12 E|e(X)|.
\tag{20}
\]
In particular, all coefficients, including A0, are allowed to vary.

If u>=d_R/4, the right side of (18) is nonpositive and the result is immediate. Assume u<d_R/4 and pair the unsplit corner with the distinct corner carrying the minimum weight. Their boundary magnitudes are 1 and 1-8u. Taking the appropriate half-sum or half-difference replaces the value 1 by 1-4u. The six possibilities give the following necessary bounds, obtained directly from (20) and |E[e f]|<=2D_T ||f||∞:

| Pair locations | Signs of their b values | Necessary TV lower bound |
|---|---|---:|
| Same tau, opposite sigma | Opposite | (d_R-4u)s^2/[2(1+s)] |
| Same tau, opposite sigma | Equal | (1-4u)s/[2(1+s)] |
| Same sigma, opposite tau | Equal | (d_R-4u)s/[2(1+s)] |
| Same sigma, opposite tau | Opposite | (1-4u)s^2/[2(1+s)] |
| Opposite in both coordinates | Opposite | (d_R-4u)s/4 |
| Opposite in both coordinates | Equal | (1-4u)s^2/[2(1+s^2)] |

For example, in the first row,
\[
|A_1+\tau A_{12}|=1-4u,\qquad
|A_1-c+\tau A_{12}|\ge d_R-4u.
\]
Use the test function X1/s+tau X1X2/s^2, whose norm is (1+s)/s^2, to get the displayed bound. In the next three rows the relevant coefficients are A0+tau A2, A0+sigma A1, and A2+sigma A12. For diagonal pairs they are A1 plus or minus A2, and A0 plus or minus A12. Subtract c where A1 occurs, exactly as in the first row. Their norms give the remaining entries.

Because 0<s<=1 and 1-4u>=d_R-4u>=0, every row is at least the first row. For the fifth row the comparison uses (1+s)/(2s)>=1; for the sixth it uses (1+s)/(1+s^2)>=1. Hence
\[
D_T\ge\frac{(d_R-4u)s^2}{2(1+s)}
=\Delta_6-\frac{2us^2}{1+s},
\]
proving (18).

This covers arbitrary original duplicate labels, all recovered marginals, every corner placement, and every choice of signs. With D_T<=epsilon_R, it gives pi7>=the expression in (17). Section 3 attains that bound, proving (4). Using s=sqrt(R)+O(R^(3/2)) and (11) gives (5), uniformly on B.

## 5. Localization with a possibly nonlocal small label

The direct corner proof above is valid only for exact free equality. For the capped near-free problem we must allow arbitrary posteriors, including a nonlocal disappearing label.

**Localization lemma.** Suppose a sequence of at-most-seven-label encoders satisfies
\[
R\downarrow0,\quad G=o(R^2),\quad
D_T\le(\kappa+o(1))R,\quad \pi_7(T)\to0.
\tag{21}
\]
After taking a subsequence and permuting the seven padded slots, exactly six labels have positive limiting weight and the seventh has vanishing weight. The six positive labels have one endpoint corner/group pattern
\[
w^*_{z\sigma\tau}
=\frac{1+z\mu\sigma+z\eta(1-\mu)\sigma\tau}{8},
\qquad \eta\in\{-1,+1\},
\tag{22}
\]
on its six positive entries, and
\[
(\alpha_i/s,b_i/s,\gamma_i/s^2)\longrightarrow
(\sigma_i,\tau_i,\sigma_i\tau_i)
\tag{23}
\]
on those six labels. Eventually they satisfy
\[
\tau_i=\eta\ \Longrightarrow\ z_i=\sigma_i,\qquad
\sigma_i=\operatorname{sgn}\alpha_i,\quad
\tau_i=\operatorname{sgn}b_i.
\tag{24}
\]
The remaining label has the actual minimum weight pi7. No convergence assertion about its posterior is needed.

Proof: move a minimum-weight slot into position seven and extract a subsequence of weights and the finite group map. Since pi7 tends to zero, at most six slots have positive limiting weight. The accepted N5 converse allows arbitrary vanishing-label posteriors and variable group masses. Under (21), the total normalized deficit tends to K/6. All its lower-bound steps must therefore take equality. The limiting critical coordinates satisfy u^2=v^2=1; equality in the transverse Jensen step gives h=uv. The conditional corner probabilities are
\[
p_z(\sigma,\tau)=
\frac{1+z\mu\sigma+zq\sigma\tau}{4},\qquad |q|\le1-\mu.
\]
An interior q requires eight group-labelled support points. An endpoint q=eta(1-mu) requires exactly six, each with strictly positive mass. Hence there are exactly six retained labels, all at distinct group-labelled corners, with (22). Each group's three unconditional weights are 1/4, mu/4, and (1-mu)/4. This exhausts the six retained slots; any duplicate among them or a second vanishing slot would leave too few support points. The actual minimum is consequently the single remaining small slot for all sufficiently late terms. Formula (23) makes the actual signs on the large labels agree with their corner signs, proving (24).

The lemma does not merge arbitrary non-free labels, does not presume that the seventh posterior is a corner, and does not freeze any actual weights or marginals.

## 6. Robust TV witness including the small label

Assign actual signs sigma=sgn(alpha), tau=sgn(b) to every label, choosing either sign when a coordinate is zero. For any z,sigma,tau and orientation eta,
\[
z\sigma+\eta z\sigma\tau
=1+\eta\tau-4\,\mathbf1_{\{\tau=\eta,\ z\sigma=-1\}}.
\tag{25}
\]
Define the actual probability of the indicated sign pattern by
\[
m_{\rm bad}
=\sum_iw_i\mathbf1_{\{\tau_i=\eta,\ z_i\sigma_i=-1\}}.
\tag{26}
\]
Whenever the six large labels satisfy (24), only the small label can contribute, so
\[
m_{\rm bad}\le\pi_7(T).
\tag{27}
\]
If the small slot has weight zero, this statement is still valid.

Write delta alpha=alpha-s sigma, delta b=b-s tau, and delta gamma=gamma-s^2 sigma tau. Multiply (25) by s^2, average using the actual weights, and use only the source barycenter E b=0. This gives
\[
sE[z\alpha]+\eta E[z\gamma]
=s^2-4m_{\rm bad}s^2+\operatorname{err},
\]
\[
\operatorname{err}
=E[z(s\delta\alpha+\eta\delta\gamma)-\eta s\delta b].
\tag{28}
\]

The following pointwise bounds hold for every posterior, however nonlocal:
\[
s|\delta\alpha|\le|\alpha^2-s^2|,\qquad
s|\delta b|\le|b^2-s^2|,
\]
\[
|\delta\gamma|
\le|\gamma-\alpha b|+|\alpha^2-s^2|+|b^2-s^2|.
\tag{29}
\]
For the last inequality, |alpha| |b| lies between alpha^2 and b^2; the arbitrary choices at zero also preserve the identity alpha b=sigma tau |alpha| |b|. Weighted Cauchy–Schwarz and the global certificate (13) thus give
\[
|\operatorname{err}|
\le E[2|\alpha^2-s^2|+2|b^2-s^2|+|\gamma-\alpha b|]
\le\sqrt{216G/K}.
\tag{30}
\]
In particular a very small weight with a nonlocal posterior is controlled directly; no local Taylor approximation on that label is used.

For the bounded test function F(x,z)=z x1(s+eta x2), the old expectation is s s0 and ||F||∞=1+s. Equations (28)–(30) yield
\[
2(1+s)D_T
\ge s(s-s_0)-4m_{\rm bad}s^2-\sqrt{216G/K}.
\]
Whenever (27) holds,
\[
\boxed{
G\ge\frac{K(1+s)^2}{54}
\left[\Delta_6-D_T-\frac{2\pi_7(T)s^2}{1+s}\right]_+^2.
}
\tag{31}
\]

Equation (31) is an exact finite-rate inequality under the sign-pattern premise (27). We do not assert it unconditionally for arbitrary seven-label encoders. The localization lemma supplies that premise for the near-free sequences used next. It also shows that along any sequence satisfying (21), the premise holds eventually, with eta and the label permutation allowed to vary: an infinite violating subsequence would contradict the lemma.

The inequality retains actual group masses, critical means, all label probabilities and possible splitting, and the input-rate slack charged in (13).

## 7. Uniform optimization under the mass cap

Fix a compact beta interval B inside the window and an upper bound 0<=rho<=P<infinity. The six-label N6 baseline gives
\[
0\le G_{\rm cap}(R,\beta,\rho)\le C_B R^3
\tag{32}
\]
uniformly, since its padded pi7 is zero. Every optimizer of (6) therefore has G=o(R^2), D_T<=(kappa+o(1))R, and pi7<=P sqrt(R)->0, uniformly in these parameters.

All such optimizers satisfy the premise of (31) at uniformly small R. Otherwise, a sequence of failing optimizers with R->0 would obey (21), and the localization lemma would force its six large labels into the required pattern eventually, a contradiction. This is a compactness argument for discrete signs, not a claim of uniform rates of convergence of the weights or the small posterior.

Consequently,
\[
G_{\rm cap}\ge\frac{K(1+s)^2}{54}
\left[\Delta_6-\varepsilon_R
-\frac{2\rho\sqrt R\,s^2}{1+s}\right]_+^2.
\tag{33}
\]
The bracket expands, uniformly on such compact parameter sets, as
\[
(\beta-\kappa-2\rho)R^{3/2}+O(R^2).
\tag{34}
\]
When beta-kappa-2rho>0, (33) gives (8). If this difference is at least delta>0 throughout the parameter set, for sufficiently small R the lower bound is at least
\[
\frac{K\delta^2}{216}R^3.
\tag{35}
\]
Together with (32), this proves the uniform lower phase.

For the upper phase, Theorem A gives the exact feasible smallest mass. If rho>(beta-kappa)/2, then (5) implies eta_*<=rho sqrt(R) for small R. The explicit encoder in Section 3 is cap-feasible and attains F∞ exactly. With a fixed positive separation from this threshold, the implication is uniform on compact parameter sets. This proves the second phase in (7).

Theorem A also means, within the stated small-R window, that exact free equality under an arbitrary nonnegative mass cap u is possible if and only if u>=eta_*(R,beta). We make no additional asymptotic analysis of a cap that tracks the threshold to higher order.

## 8. Scope and one next question

The first result is an exact minimum over the full free encoder class, with a direct finite-corner lower bound. The second is a global optimization result for arbitrary encoders: no symmetric posterior family is imposed, and the small label is permitted to be nonlocal. Arbitrary splitting does not invalidate either proof. In the exact-free case a repeated corner/group slot either merges to six labels or falls under the direct pairing bound. In the near-free case seven padded slots and pi7->0 leave exactly six retained distinct group-labelled corners and at most one disappearing slot.

We have not treated the critical equality rho=(beta-kappa)/2, optimized the loss constant, proved existence of a normalized-loss limit, changed the source/channel, or claimed uniformity as a approaches 0 or 1. Probability mass is not identified with compute cost, neuron activation, or training benefit. External originality and previously outstanding global verification obligations are not certified by this batch.

The construction and exact-free pairing, the nonlocal-small-label witness, and the compactness/phase interfaces were checked independently. The final draft received one bounded integrated review. Scientific numerical cost is zero; there was no optimization script, training, installation, payment, upload, or old-certificate rerun.

One substantive next question is a **uniform law in the mass deficit**: for a general cap u_R<eta_*(R,beta), is the optimal output loss comparable to R^2(eta_*-u_R)^2 when eta_*-u_R=o(sqrt(R))? Equation (31) points toward a lower bound, but the present six-label upper baseline does not match such smaller deficits. Resolving the achievable side and the uniform domain would describe the transition left open by the strict-phase theorem. This question is not pursued here.
