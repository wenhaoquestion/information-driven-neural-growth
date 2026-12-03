# A strict leading benefit from the fifth charged label

P09-N11-FIFTH-LABEL-BENEFIT · 2026-10-25 · natural logarithms.

N1–N10 are accepted inputs. This note answers the fifth-label benefit question by an explicit five-label law and a lower bound for **all** four-label feasible laws. The four-label rectangle remains an upper comparator; its optimality is not assumed.

## 1. Model and result

Use the exact N10 moment problem. Put
\[
\mu=1/\sqrt2,\quad \kappa=(1-\mu)/2,\quad 0<\lambda<\kappa.
\]
A feasible m-label law of (z,U,V) has at most m original group-labelled support points and satisfies
\[
P(z=\pm1)=1/2,\quad E(U,V)=0,\quad E(U^2+V^2)=2,
\]
\[
b=(E[zU],E[zV]),\qquad
\|b-(\mu,0)\|_\infty\le2\lambda.
\tag{1}
\]
Equal (U,V) in different groups counts twice. Its objective and attained minimum are
\[
Q=\frac12(EUV)^2+\frac1{12}E(U^4+V^4),\qquad
C_m(\lambda)=\min Q.
\tag{2}
\]
There is no constraint of central symmetry, equal conditional weights, b2=0, or an active upper b1 face in the optimization problem.

Write
\[
t=\mu+2\lambda,\qquad \delta=1-t=2(\kappa-\lambda).
\tag{3}
\]

**Theorem: strict fifth-label benefit.** For
\[
0<\delta\le1/32,\qquad
\text{equivalently }\ \kappa-\frac1{64}\le\lambda<\kappa,
\]
one has
\[
\boxed{C_4(\lambda)-C_5(\lambda)\ge\frac{\delta^2}{8}>0.}
\tag{4}
\]
This is a nonempty interval inside the original open domain.

More precisely, in this interval,
\[
\boxed{
C_4(\lambda)-\frac16
\ge\frac23\delta^2(1-4\delta)^2,
\qquad
C_5(\lambda)-\frac16
\le\frac{\delta^2(3-\delta)}8.
}
\tag{5}
\]
The first inequality is certified over every feasible four-label law, including allocations with a singleton group, unequal weights, and arbitrary feasible b. It is not a family-restricted minimization.

An additional consequence is the coefficient-curve asymptotic
\[
\boxed{\lim_{\lambda\uparrow\kappa}
\frac{C_4(\lambda)-1/6}{[2(\kappa-\lambda)]^2}=\frac23,}
\]
\[
\boxed{\liminf_{\lambda\uparrow\kappa}
\frac{C_4(\lambda)-C_5(\lambda)}
{[2(\kappa-\lambda)]^2}\ge\frac7{24}.}
\tag{6}
\]
No optimal coefficient for C5 or exact difference asymptotic is asserted.

## 2. A global four-label support certificate

For any feasible law set
\[
D=Q-\frac16
=\frac12(EUV)^2
+\frac1{12}E[(U^2-1)^2+(V^2-1)^2].
\tag{7}
\]
The identity follows from total energy two. If a fourth moment is infinite, the lower bound is automatic, so consider finite D.

Choose actual signs sigma=sgn(U), tau=sgn(V), with either sign at zero, and let p_{sigma tau} be the four rounded-corner probabilities. The accepted quantitative rounding estimates in N10 give, with e=sqrt(D),
\[
\rho:=\sum_{\sigma,\tau}|p_{\sigma\tau}-1/4|\le8e,
\qquad
E|U-\sigma|\le\sqrt{12}\,e.
\tag{8}
\]
These estimates do not assume any symmetry or a prescribed support pattern. They follow from (7), mean zero, and Walsh inversion; they apply to all the laws considered here.

We now prove a new sign-forcing statement for four labels:

**Lemma.** If 0<delta<=1/32 and a feasible law has at most four group-labelled support points and D<=(2/3)delta^2, then every positive-weight atom satisfies
\[
z=\operatorname{sgn}U
\tag{9}
\]
for the chosen signs. In particular zU=|U|, including at U=0.

Proof. The deficit assumption gives e<=sqrt(2/3)delta<delta<=1/32. Thus rho<1/4, and every rounded corner has positive mass. Since only four original labels are available, each rounded corner contains exactly one original positive-weight label. There are no disappearing additional slots, repeated rounded slots, or split corners. Therefore its recovered value is a deterministic sign t_j in {-1,1} at each of the four corners.

The exact recovered-group balance gives
\[
\left|\sum_jt_j\right|
=\left|\sum_j(1-4p_j)t_j\right|
\le4\rho<1.
\tag{10}
\]
The sum of four signs is an even integer, so it must be zero. The possible assignments are exactly plus or minus sigma, tau, or sigma tau.

If the assignment were anything except z=sigma, its U-sign correlation on the **uniform** four corners would be at most zero:
\[
\frac14\sum_jt_j\sigma_j\le0.
\]
The actual b1 would then obey
\[
\begin{aligned}
b_1=E[zU]
&\le E[z\sigma]+E|U-\sigma|\\
&\le\rho+\sqrt{12}\,e
<(8+4)\delta
\le3/8.
\end{aligned}
\tag{11}
\]
But the full feasible box (1) gives the contrary bound
\[
b_1\ge\mu-2\lambda=2\mu-1+\delta
>\sqrt2-1>3/8.
\tag{12}
\]
The last elementary comparison follows from sqrt(2)>11/8. This contradiction proves the lemma.

This argument did not discard a 1+3 allocation in advance. Such an allocation either has large enough D for the direct branch below or is ruled out by the same sign certificate. It also did not force b2=0 or require b1 to attain its allowed upper value.

## 3. A lower bound for every four-label feasible law

Fix 0<delta<=1/32 and any feasible four-label law.

If D>(2/3)delta^2, then
\[
D\ge\frac23\delta^2(1-4\delta)^2
\]
immediately, since 0<1-4delta<1.

Otherwise the lemma applies. Write
\[
A=EU^2-1,\qquad T=E(|U|-1)^2.
\]
Because zU=|U| and b1<=mu+2lambda=1-delta,
\[
E|U|\le1-\delta.
\]
Also T<=E(U^2-1)^2<=12D. Hence
\[
A=2(E|U|-1)+T
\le-2\delta+12D
\le-2\delta+8\delta^2
=-2\delta(1-4\delta)<0.
\tag{13}
\]
The energy constraint gives EV^2-1=-A. Applying Jensen to the two squared defects in (7), without omitting any negative term, yields
\[
D\ge\frac{(EU^2-1)^2+(EV^2-1)^2}{12}
=\frac{A^2}{6}
\ge\frac23\delta^2(1-4\delta)^2.
\tag{14}
\]
Together the two branches prove the first bound in (5) for the full four-label class.

For delta<=1/32 the displayed coefficient is at least
\[
\frac23(7/8)^2=\frac{49}{96}>\frac12.
\tag{15}
\]
The numerical cutoffs are convenient conservative choices, not an optimized interval or constant.

The accepted four-label rectangular construction from N10 has U=±t, V=±sqrt(2-t^2), with z=sign(U), and gives
\[
C_4-\frac16
\le\frac{(1-t^2)^2}{6}
=\frac23\delta^2(1-\delta/2)^2.
\tag{16}
\]
It is used here only as an upper bound. Equations (14) and (16) squeeze the normalized coefficient to 2/3 and prove the first part of (6).

## 4. A genuine five-label competitor

Let
\[
s_v^2=(3-t^2)/2,\qquad \mu<t<1.
\]
Use the following five original group-labelled atoms:

| z | (U,V) | Unconditional weight |
|---|---|---:|
| + | (1, s_v) | t/4 |
| + | (1, -s_v) | 1/4 |
| + | (-1, s_v) | delta/4 |
| - | (-t, s_v) | 1/4 |
| - | (-t, -s_v) | 1/4 |

They are all positive and distinct for the open interval. The three positive-group weights sum to 1/2 and the negative-group weights sum to 1/2. Their conditional means are respectively (t,0) and (-t,0), so
\[
E(U,V)=0,\qquad b=(t,0).
\]
This b is on an allowed face of the box; only the constructed competitor is specialized in this way.

The moments are
\[
EU^2=\frac{1+t^2}{2},\quad EV^2=s_v^2,\quad
EUV=-\frac{s_v\delta}{2},
\]
\[
EU^4=\frac{1+t^4}{2},\qquad EV^4=s_v^4.
\tag{17}
\]
In particular the total energy is exactly two. Including the nonzero global covariance penalty, its objective is
\[
\begin{aligned}
Q_5^{\rm wit}
&=\frac{s_v^2\delta^2}{8}
+\frac{(1+t^4)/2+s_v^4}{12}\\
&=\boxed{\frac16+\frac{\delta^2(3-\delta)}8}.
\end{aligned}
\tag{18}
\]
Thus C5 is at most this value. No averaging, reflection mixture, or additional uncharged support is used.

The fifth state allows one group to use a third point while maintaining its prescribed mean. The global covariance term is not zero and has been fully counted in (18); it cannot be discarded in the comparison.

## 5. Strict comparison and its finite-encoder interpretation

Combining the global four-label lower bound with the feasible five-label value,
\[
C_4-C_5
\ge\delta^2\left[\frac23(1-4\delta)^2-\frac{3-\delta}{8}\right].
\tag{19}
\]
For 0<delta<=1/32, (15) and (3-delta)/8<=3/8 show that the bracket is at least 13/96>1/8. Therefore (4) follows with the simpler conservative constant 1/8.

Taking delta->0 in (19) also gives the second bound in (6). This is a lower bound for the normalized difference, not a proof that its limit is 7/24.

The N10 value theorem gives a direct consequence for the original encoders. For each **fixed**
\[
\kappa-1/64\le\lambda<\kappa
\]
and every nonnegative budget sequence epsilon_R/sqrt(R)->lambda,
\[
H_5(R,\varepsilon_R)-H_4(R,\varepsilon_R)
=a(1-a)[C_4(\lambda)-C_5(\lambda)]R^2+o(R^2).
\]
Hence
\[
\boxed{
\lim_{R\downarrow0}
\frac{H_5-H_4}{R^2}
\ge a(1-a)\frac{\delta^2}{8}>0.
}
\tag{20}
\]
In particular H5>H4 for all sufficiently small R for each such fixed lambda and budget sequence. The explicit witness is eligible for N10's original-support exact-rate construction.

There are two distinct limits: first the low-rate value theorem at fixed lambda, then the coefficient-curve limit lambda->kappa in (6). We do not claim a uniform moving-lambda finite-R expansion or interchange these limits.

## 6. What was resolved and what remains

The equality alternative C5=C4 throughout the open interval is false. A fifth charged label gives a strict leading information benefit on the explicit interval in (4), certified against all four-label laws rather than only the rectangular family.

The proof obtains a finite-deficit sign certificate instead of relying only on a nonconstructive limiting-support argument. It covers arbitrary conditional weights and group allocations, and does not invoke support-increasing symmetrization. The candidate singleton and two-point-skewness reductions in QUESTION.md are not needed for this route.

We do not determine C5 exactly, claim that its displayed witness is globally optimal, locate the largest strict-benefit interval, or resolve the relation farther from kappa. No minimum-mass cap, other source/channel, or moving finite-rate boundary is introduced.

The five-point algebra, global four-point sign certificate, and coefficient comparison were independently checked; the integrated new draft received one bounded review. Scientific numerical, arithmetic-script, and training cost is zero. No installation, payment, upload, user-chat contact, or old-certificate rerun occurred.

This is a finite-label information result, not a claim about physical neurons, training performance, or compute cost. External originality and prior full-verification/final-scale-cost obligations are not certified.

One substantive next question is whether the strict inequality extends to every lambda in (0,kappa), and, if not, where equality occurs. The present explicit near-threshold certificate does not determine that equality set, and this question is not pursued here.
