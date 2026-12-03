# M12: budgeted entropy products and conditional quartic obstructions

2026-10-25. Pure analytic entropy subtask. This note proves new multi-cell inequalities that apply to arbitrary aggregate masses and can be expressed at the normalized budget T U5. The root's minority-mass product argument was independently checked here; a separate logarithmic-threshold proof verifies the resulting interpolation scale. These statements do not establish the universal normalized hierarchy upper bound: the necessary passage from an actual full-chain obstruction to the configurations below is still missing.

## 1. Setup and an original-mass amplification bound

Consider n>=3 disjoint aggregate cells with positive masses m_i and ordered posterior means

\[
0<x_1\le\cdots\le x_n\le1/2.
\]

Write

\[
z_i=m_i x_i,\quad Z=\sum_i z_i,\quad M=\sum_i m_i,
\quad H_i=m_i h(x_i),\quad H=\sum_i H_i,
\quad R=Mh(Z/M).
\]

The input entropy is H and the total risk after merging all n cells is R. Let A be any budget satisfying A>=H. The chord of h between 0 and 1/2 gives, with c0=2 log 2,

\[
c_0 Z\le H\le R,\qquad Z/A\le1/c_0. \tag{1}
\]

Reflection gives every result below for means in [1/2,1), with z_i the minority-zero masses in reflected order. No assertion that an arbitrary obstruction can be put in one half is made.

**Lemma 1 (minority-mass amplification).** For any collection of interior posterior means, not necessarily in one half, let m*=min_i m_i. Then

\[
\boxed{R\le H+[1+\log(M/m_*)]Z.}\tag{2}
\]

The reflected inequality also holds, so Z may be replaced by the smaller of the collection's two total label masses. If M<=1 and m*>=gamma, then

\[
R\le H+(L+1)Z,\qquad L=\log(1/\gamma).\tag{3}
\]

**Proof.** Since Z>=m_i x_i>=m* x_i,

\[
\log(M/Z)\le\log(M/m_*)+\log(1/x_i)
\]

for every i. Multiply by z_i and sum. Also h(y)<=y[log(1/y)+1], and H>=sum_i z_i log(1/x_i). Hence

\[
R\le Z\log(M/Z)+Z
\le H+[1+\log(M/m_*)]Z.
\]

This proves (2); (3) follows on the original mass scale. □

Unlike a bound using only H, (2) retains the actual minority-label mass Z. That refinement is useful when a separate witness constrains Z/A to be small.

## 2. A heterogeneous product obstruction at any entropy budget

For adjacent cells define

\[
\rho_i=\frac{R(i\cup(i+1))}{A},\qquad 1\le i<n.
\]

These are merged TOTAL risks divided by the common budget A, not Jensen gaps and not pair-local entropy ratios.

**Theorem 2 (budgeted product).** If every rho_i>1, then

\[
\boxed{
\frac RA\ge
\left(\rho_1-\frac1{c_0}\right)
\frac{\rho_1-1}{\rho_1}
\prod_{i=2}^{n-1}(\rho_i-1).
}\tag{4}
\]

In particular, if every rho_i>=r>=2, then

\[
\boxed{\frac RA\ge\frac12(r-1)^{n-1}.}\tag{5}
\]

**Proof.** The accepted two-cell minority-mass inequality, applied to x_i<=x_(i+1), gives

\[
J(i,i+1)\le\frac{z_{i+1}}{z_i}H_i.
\]

Consequently

\[
R(i\cup(i+1))
\le H_i+H_{i+1}+\frac{z_{i+1}}{z_i}H_i
\le A\left(1+\frac{z_{i+1}}{z_i}\right),
\]

and therefore

\[
\frac{z_{i+1}}{z_i}\ge\rho_i-1. \tag{6}
\]

Set z12=z1+z2, M12=m1+m2, and a=Z/z12>=1. The elementary entropy upper and lower bounds imply

\[
R\ge Z\log(M/Z),\qquad
R(12)\le z_{12}[\log(M_{12}/z_{12})+1].
\]

Since M>=M12, it follows that

\[
R\ge aR(12)-Z(1+\log a).
\tag{7}
\]

Divide by A, use (1), and use 1+log a<=a to obtain

\[
R/A\ge a(\rho_1-1/c_0).
\]

All factors on the right are positive under rho1>1. Moreover (6) gives

\[
a\ge\frac{z_n}{z_1+z_2}
\ge\frac{\rho_1-1}{\rho_1}
\prod_{i=2}^{n-1}(\rho_i-1).
\]

This proves (4). If rho_i>=r>=2, then

\[
\left(\rho_1-\frac1{c_0}\right)
\frac{\rho_1-1}{\rho_1}
=\left(1-\frac1{c_0\rho_1}\right)(\rho_1-1)
\ge\tfrac12(r-1),
\]

because c0>1. Multiplying the remaining factors proves (5). □

The product records every expensive link, rather than only asserting the existence of one inexpensive pair. It also exposes the forced growth of the minority masses in (6).

## 3. Interpolation and a four-cell depletion criterion

Taking A=H in Theorem 2 gives the following multi-cell consequence:

\[
\boxed{
\min_i R(i\cup(i+1))
\le H+2^{1/(n-1)}H^{(n-2)/(n-1)}R^{1/(n-1)}.
}\tag{8}
\]

If the minimum ratio to H is at least two, solve (5) for that ratio. If it is below two, the right side of (8), divided by H, is at least two because R>=H. Thus both cases are covered. For n=5 this gives a genuine fourth-root local interpolation, rather than the square-root three-cell bound.

More specifically, combine (3) and (5). With eta=Z/A and M<=1, m*>=gamma,

\[
\frac12(r-1)^{n-1}
\le R/A\le H/A+(L+1)\eta
\le1+(L+1)\eta.
\tag{9}
\]

For four cells, suppose an additional interface proves

\[
\eta\le K/(r-1),\qquad r\ge3,
\tag{10}
\]

with a source-independent K. Then

\[
L+1\ge\frac{r-1}{K}
\left[\tfrac12(r-1)^3-1\right]
\ge\frac{(r-1)^4}{4K}.
\tag{11}
\]

Thus four same-half cells also force a quartic logarithmic-mass budget when their total minority mass is depleted by one further factor r. The depletion hypothesis is explicit; it is not deduced from posterior ordering or silently assumed for general hierarchy obstructions.

## 4. Direct interpretation at the actual normalized fine budget

For a subset of original source atoms, H<=H0<=U5. Hence Theorem 2 permits the actual normalized budget

\[
A=T U_5.
\]

Suppose n such atoms lie in one posterior half and every successive pair in their ordered list is absent from the task's cheap-pair set E_(rT). By definition this means

\[
H_0+d_{i,i+1}>rT U_5.
\]

Since R(i union (i+1))=H_i+H_(i+1)+d_(i,i+1),

\[
R(i\cup(i+1))>rA-H_0
\ge(r-1/T)A\ge(r-1)A,
\tag{12}
\]

where T>=1. No excess-risk denominator is introduced in this translation.

For r>=4, (5) now gives

\[
R/A\ge\tfrac12(r-2)^{n-1}. \tag{13}
\]

Two explicit consequences are:

- With five same-half atoms, (1), (3), and (13) force
  \[
  \tfrac12(r-2)^4\le1+(L+1)/c_0.
  \]
- With four same-half atoms and the additional bound Z/(T U5)<=K/(r-2), they force
  \[
  L+1\ge(r-2)^4/(4K).
  \]

These are necessary entropy/mass conditions on the stated expensive-pair configurations, expressed using the same T and U5 as the original problem. They do not prove that tau2345>rT produces either configuration: failures to insert cheap pairs can involve incompatible ancestors even when many cheap pairs exist. Establishing that missing implication remains a separate combinatorial and risk-comparison task.

## 5. A stronger mass-floor bound relative to the pair's own entropy

There is also a useful pair-local version that need not charge the full collection entropy to the selected merge. Set

\[
\kappa_i=\frac{R(i\cup(i+1))}{H_i+H_{i+1}},
\qquad q_i=\log(1/x_i).
\]

Then q1>=...>=qn>=log 2. Assume m_i>=gamma, M<=1 and L=log(1/gamma). The basic entropy envelopes give

\[
\kappa_1\le1+\frac{L+1}{q_2},\qquad
\kappa_i\le\frac{q_i+1}{q_{i+1}}\quad(1\le i<n).
\tag{14}
\]

The first inequality uses the maximum mean x2 and the actual lower mass bound. For the second, the merged pair mean is at least x_i, while its input entropy is at least (z_i+z_(i+1))q_(i+1).

If all kappa_i>t>1, (14) implies

\[
q_2<\frac{L+1}{t-1},\qquad
q_{n-1}>t\log2-1,\qquad
q_i>tq_{i+1}-1\quad(2\le i\le n-2).
\]

Iterating the middle inequalities, with an empty sum when n=3, gives

\[
L+1>
(t-1)\left[t^{n-3}(t\log2-1)
-\frac{t^{n-3}-1}{t-1}\right].
\]

After cancellation this is

\[
\boxed{L>t^{n-2}(t\log2-1-\log2).}\tag{15}
\]

In particular, with the absolute constant

\[
t_0=\frac{2(1+\log2)}{\log2},
\]

one obtains

\[
\boxed{
\min_i\kappa_i
\le\max\left\{t_0,
\left(\frac{2L}{\log2}\right)^{1/(n-1)}\right\}.
}\tag{16}
\]

Otherwise choose t strictly between the displayed bound and min_i kappa_i; (15) would give L>(log2/2)t^(n-1), a contradiction.

For n=5, (16) gives a fourth-root factor relative to the selected pair's own entropy. If K is the right side of (16), merging just that pair in the original collection has total risk

\[
H-(H_i+H_{i+1})+R(i\cup(i+1))\le K H.
\]

Thus untouched cells are not charged an extra copy of the selected pair's entropy budget. This is still a local merge theorem; it does not automatically create the required shared intermediate hierarchy layers.

## 6. Independent logarithmic-threshold check of the interpolation exponent

The interpolation scale in (8) has a second proof that does not use the minority-mass cascade. It is recorded as an independent analytic check of the new n-cell exponent.

Put u=H/R, S=R/Z, theta=1/(n-1), and K=u^(-theta). Then uS=H/Z>=c0, and 0<u<=1. The target scale is R u^(1-theta)=H^((n-2)/(n-1))R^(1/(n-1)).

1. If q2>=S u^theta, then z1+z2<=H/q2<=Z u^(1-theta). Using the increasing function f(z)=z log(eM/z) on 0<z<=M gives
   \[
   R(12)\le R u^{1-\theta}
   \left[1+\frac{1+(1-\theta)\log(1/u)}S\right]
   \le(1+1/c_0)R u^{1-\theta}.
   \]
   The last inequality follows from 1/S<=u/c0 and u[1+(1-theta)log(1/u)]<=1.
2. Otherwise, if q_i/q_(i+1)<=K for some 2<=i<=n-2, the second bound in (14), without its mass-floor part, gives
   \[
   R(i\cup(i+1))
   \le(1+1/\log2)K H.
   \]
3. If neither condition holds, multiply the n-3 strict inequalities q_i/q_(i+1)>K to obtain q_(n-1)<S u^(1-theta). The last pair then has risk at most Z(q_(n-1)+1), bounded by (1+1/c0)R u^(1-theta).

These three cases are exhaustive, including n=3 when there are no middle ratios. They prove the same interpolation powers with the uniform coefficient 1+1/log 2. The product proof supplies the stronger heterogeneous statement and is the main result of this note.

## 7. Exact status and cost

The new proved interfaces are the budgeted heterogeneous product (4), the minority-mass-sensitive amplification bound (2), the conditional quartic obstruction (11), and the pair-local mass-floor bound (16). They are valid for arbitrary aggregate memberships and do not assume a universal alternating-path description of six-state sources.

The normalized full-hierarchy target remains unproved here. Specifically, no argument in this note extracts five same-half expensive-pair atoms, or four such atoms with the stated minority depletion, from every failure to build a chain of price rT. Counting half-interval occupants alone supplies no such conclusion. The local fourth-root factors must not be substituted for a complete four-level bound without that missing risk-preserving interface.

Numerical/training runs and runtime: zero. No parameter tuning, installation, upload, old-proof rerun, or writes outside this new directory. Only this note was written in this subtask. No external originality or neural-network benefit is asserted.
