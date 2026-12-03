# M20: right-parent shifted-pair residuals

Independent pure-analysis note. The dispatch reports controls passed.
Only the current round is written. Numerical usage and old-family
reruns are zero.

Use a uniform actual threshold \(s\ge2\), with
\[
\begin{aligned}
&P_2=1234\mid56,\quad P_3=12\mid34\mid56,
&&R(P_k)\le sU_k,\\
&S_3=123\mid45\mid6\quad\hbox{or}\quad1\mid2345\mid6,
&&R(S_3)\le sU_3,\\
&Q_4=1\mid23\mid45\mid6,
&&R(Q_4)\le2sU_4,\qquad \rho_{45}\le sU_4,\\
&\rho_{23}\le sU_5,\qquad x_2\le1/2\le x_3.
\end{aligned}                                                    \tag{1}
\]
The two bounds on \(Q_4\) and pair 45 are separate actual budgets.
The original assigned case has the stronger \(R(Q_4)\le sU_4\);
the formulation above also supports the other residual interfaces.

All benchmarks are the true unrestricted Shannon TOTAL-risk minima.
We prove, for either third-layer shape,
\[
\boxed{\tau_{2345}\le16s(1+L)^{1/3}.}                       \tag{2}
\]
Thus \(s=t=2T\) gives the normalized bound \(32(1+L)^{1/3}\).
No lower bound for the right-parent class is asserted.

## 1. Positive denominators and right-side entropy facts

Put
\[
v=U_5,\quad\lambda=U_4/v,\quad\ell=L+1,\quad
H_i=m_i h(x_i),\quad H_0=\sum_iH_i.
\]
For pairs, \(d_{ij}=R(ij)-H_i-H_j\) and \(\rho_{ij}=H_0+d_{ij}\).
For a triple \(E\), \(\rho_E\) is the partition risk retaining that
triple and leaving every other atom singleton.

The finite cheap-pair hypothesis forces \(v>0\), since
\[
\rho_{23}\ge
F(m_2(1-x_2),m_3x_3)>0.
\]
Hence all denominators are positive and \(\lambda\ge1\).
Endpoint and repeated posteriors are allowed.

For \(i=3,4,5,6\), let \(z_i=m_i(1-x_i)\), and sum them as \(Z_E\)
over a right-side group. Put \(c_0=2\log2>1\). These atoms satisfy
\[
c_0Z_E\le H_E\le H_0\le v.
\]
The accepted original-mass amplification bound gives
\[
R(E)\le H_E+\ell Z_E\le v+\ell v/c_0.                     \tag{3}
\]
We apply this to \(D=R(456)\) and \(G=R(3456)\).

For a subgroup \(F\subseteq E\), put \(a=Z_E/Z_F\ge1\).
The elementary mass-entropy comparison and the preceding baseline give
\[
R(E)\ge aR(F)-Z_E(1+\log a),\qquad
R(E)/v\ge a\bigl(R(F)/v-1/c_0\bigr).                      \tag{4}
\]
The first follows from
\(R(E)\ge Z_E\log(M_E/Z_E)\),
\(R(F)\le Z_F[\log(M_F/Z_F)+1]\), and \(M_E\ge M_F\).
The second uses \(1+\log a\le a\).
Every divided minority mass is checked below.

## 2. Uniform failure forces a large \(456\) risk

Assume \(r\ge16\), \(\tau_{2345}>rs\), and set \(q=r-1\).
If \(D\le qsU_3\), the exact chain
\[
S_{23}\prec Q_4\prec1\mid23\mid456\prec123\mid456            \tag{5}
\]
meets all test budgets:
\[
\begin{aligned}
R(123\mid456)&\le R(1234)+D
                 \le sU_2+qsU_3\le rsU_2,\\
R(1\mid23\mid456)&\le\rho_{23}+D
                 \le sv+qsU_3\le rsU_3.
\end{aligned}
\]
Its fourth and fifth ratios are at most \(2s,s\), respectively.
Therefore full failure forces
\[
\boxed{D>qsU_3.}                                         \tag{6}
\]
This is an actual changed-three-cell chain in the right-parent source.

## 3. Two crossing triples force quadratic parent risk

Move atom 5 to atom 6 in the actual \(S_3\). The resulting third layer
is \(123\mid4\mid56\) or \(1\mid234\mid56\), respectively.
Both refine the original right parent. Their risk increments are at
most \(d_{56}\le R(P_3)\le sU_3\), so their risks are at most \(2sU_3\).
Use \(1\mid23\mid4\mid56\) at level four and \(S_{23}\) at level five.
The fourth risk is \(\rho_{23}+d_{56}\).
The four ratios are at most
\[
s,\quad2s,\quad s+d_{56}/U_4,\quad s.
\]
Failure consequently implies
\[
d_{56}>qsU_4,\qquad U_3>qU_4.                             \tag{7}
\]

Test each of the following exact chains:
\[
\begin{aligned}
&S_{23}\prec123\mid4\mid5\mid6
      \prec123\mid4\mid56\prec P_2,\\
&S_{23}\prec1\mid234\mid5\mid6
      \prec1\mid234\mid56\prec P_2.
\end{aligned}                                                    \tag{8}
\]
If its four-cell risk \(\rho_E\), \(E=123\) or \(234\), is at most
\(rsU_4\), its third risk is
\[
\rho_E+d_{56}\le rsU_4+sU_3
             <(1+r/q)sU_3<3sU_3\le rsU_3.
\]
All four layers then fit. Thus failure forces
\[
\rho_{123}>rsU_4,\quad\rho_{234}>rsU_4,\qquad
R(123)>qsU_4,\quad R(234)>qsU_4,                           \tag{9}
\]
where the last inequalities use \(H_0\le v\le sU_4\).

Apply the accepted M12 three-aggregate guard to the ordered aggregates
\(1,23,4\):
\[
\min\{R(123),R(234)\}\le5\sqrt{H\,R(1234)},\qquad
H=H_1+R(23)+H_4\le\rho_{23}\le sv.
\]
This is equation (1) of
round12_normalized_upper/bridge_bounds.md; no stronger product
inequality is assumed. Boundary cases follow by continuity.
Equation (9) yields
\[
R(1234)>\frac{q^2s\lambda^2v}{25},\qquad
\boxed{\frac{U_2}{v}>\frac{q^2\lambda^2}{25}.}             \tag{10}
\]
The second inequality uses the actual original parent budget.
Only the intrinsic risk of aggregates \(1,23,4\), not the risk of
the whole crossed cell 234, was paid by the cheap \(U_5\) budget.

## 4. The residual \(S_3=123\mid45\mid6\)

The ancestor \(123\mid456\) genuinely coarsens this actual \(S_3\).
It may be followed by \(S_3,Q_4,S_{23}\), of prices at most
\(s,2s,s\). Failure therefore gives
\[
R(123)+D>rsU_2.
\]
As \(R(123)\le R(S_3)\le sU_3\le sU_2\),
\[
D>qsU_2,\qquad
D/v>\frac{q^3s\lambda^2}{25}\ge r^3/100.
\]
Using (3), with \(r\ge16\), gives
\[
\ell>r^3/512.                                            \tag{11}
\]
This argument does not assume the original parent is flat.

## 5. A large-\(R(34)\) cascade, valid for either residual

We first prove
\[
R(34)>rv\quad\Longrightarrow\quad\ell>r^3/512.             \tag{12}
\]
By (6) and the original matching budget,
\(D>qR(56)\) and \(D>qR(34)>qrv\).
Necessarily \(z_4>0\), since otherwise all of 456 is pure one.

If \(Z_{56}>0\), entropy monotonicity gives
\[
D\le(1+z_4/Z_{56})R(56),
\]
so \(z_4>(q-1)Z_{56}\). If \(Z_{56}=0\), the following conclusion
is immediate. In either case \(Z_{456}\le2z_4\).
Also
\[
R(34)\le(1+z_3/z_4)H_4\le(1+z_3/z_4)v,
\]
so \(z_3>qz_4\). Hence \(a=Z_{3456}/Z_{456}>q/2\).
Applying (4) with subgroup 456,
\[
G/v>a(D/v-1/c_0)>
\frac q2(qr-1/c_0)\ge r^3/16.
\]
Equation (3) proves (12). No inexpensive 56 pair is assumed.

## 6. The central residual \(S_3=1\mid2345\mid6\)

By (12), it remains to consider \(R(34)\le rv\). Then
\[
\rho_{34}\le H_0+R(34)\le(r+1)v\le rsv,                   \tag{13}
\]
so the actual fine pair 34 is affordable.

### 6.1 Triple 345 fits the four-cell threshold

Suppose \(\rho_{345}\le rsU_4\). Move atom 2 from the central
\(S_3\)-cell into atom 1, producing \(Q_3'=12\mid345\mid6\).
Its risk increment is
\[
R(Q_3')-R(S_3)=d_{12}-J(2,345)\le d_{12}\le sU_3,
\]
so \(R(Q_3')\le2sU_3\).
Consider the exact chain
\[
S_{34}\prec1\mid2\mid345\mid6
      \prec Q_3'\prec12\mid3456.                          \tag{14}
\]
The last layer is a newly chosen left coarse partition. If
\(G\le qsU_2\), its risk is
\(R(12)+G\le sU_3+qsU_2\le rsU_2\).
The other three ratios are at most \(2s,rs,rs\), by this case and
(13). All four budgets would fit, so failure forces \(G>qsU_2\).
Equation (10) then gives \(G/v\ge r^3/100\), and (3) implies
\[
\ell>r^3/512.                                            \tag{15}
\]

### 6.2 Triple 345 is expensive at the four-cell threshold

Suppose instead \(\rho_{345}>rsU_4\), and put \(E=R(345)\).
Subtracting at most \(H_0\le v\) gives
\[
E>rs\lambda v-v\ge qs\lambda v.
\]
The actual central witness contains 345, so \(E\le sU_3\).
Equation (6) consequently gives
\[
D>qE>q^2s\lambda v>2v.                                   \tag{16}
\]

Let \(Z_{45}=z_4+z_5\). It is positive, since otherwise all of
456 is pure one. The separate pair budget in (1) gives
\[
E\le(1+z_3/Z_{45})R(45)
 \le(1+z_3/Z_{45})\rho_{45}
 \le(1+z_3/Z_{45})s\lambda v.
\]
Therefore \(z_3>(q-1)Z_{45}\).
Equation (16) forces \(z_6<Z_{45}\): if \(z_6\ge Z_{45}>0\),
then \(D\le(1+Z_{45}/z_6)H_6\le2v\), a contradiction.
Thus \(Z_{456}<2Z_{45}\), also when \(z_6=0\), and
\(a=Z_{3456}/Z_{456}>(q-1)/2\).
Using (4),
\[
G/v>a(D/v-1/c_0)>
\frac{q-1}{2}(q^2s\lambda-1)\ge r^3/16.
\]
Equation (3) again gives \(\ell>r^3/512\).

Every central subcase is covered. In particular, the proof never
uses the other residual's budget to pay for \(R(2345)\).

## 7. Finite conclusion and scope

For either residual and every \(r\ge16\), the proof establishes
\[
\tau_{2345}>rs\quad\Longrightarrow\quad\ell>r^3/512.
\]
Choose \(r=16\ell^{1/3}\). Failure would imply \(\ell>8\ell\),
so (2) follows.

The fourth-layer budget \(2sU_4\) and the pair budget
\(\rho_{45}\le sU_4\) were kept separate throughout. All coarse and
third layers that changed have explicit same-chain risk bounds.
The new left coarse layer in (14) is paid for directly; it is never
confused with the supplied right parent. Endpoint and tie cases use
positive denominators and the explicit zero-minority handling above.

This theorem supplies these residual interfaces, rather than asserting
coverage of the entire right-matching class by itself. No global
six-state theorem or matching right-class lower bound is claimed.

## 8. Additional proved directional entropy increment

A useful independent inequality found along the way is the following.
If aggregate means satisfy \(x_A\le x_B\), with zero mass \(Z_A\)
and one mass \(Y_B\), then
\[
\begin{aligned}
J(A,B)&\le Z_A\left[1+\log\frac{m_A+m_B}{m_A}\right],\\
J(A,B)&\le Y_B\left[1+\log\frac{m_A+m_B}{m_B}\right].
\end{aligned}                                                    \tag{17}
\]
To prove the first, write zero fractions \(q_A\ge q_B\), combined
fraction \(q\). In the zero-label part of the Jensen gap, the \(B\)
summand is nonpositive and the \(A\) summand is at most
\(Z_A\log((m_A+m_B)/m_A)\).
In the one-label part the \(A\) summand is nonpositive. The remaining
term is at most
\[
Y_B\frac{q-q_B}{1-q}
=m_A(q_A-q_B)\frac{Y_B}{Y_A+Y_B}\le Z_A,
\]
using \(\log(1+u)\le u\). Reflect labels and exchange groups for the
second inequality. Endpoints follow by limits. If both groups are
unions of original atoms, each has mass at least \(\gamma\), so
\(J(A,B)\le\ell\min(Z_A,Y_B)\).

This additional lemma is not needed for (2). A heterogeneous
three-aggregate product inequality was initially explored as a
possible stronger route. This branch note does not rely on it:
the accepted minimum-pair guard and the changed-third-layer chain
(14) suffice. The subsequently completed independent derivation in
product_bridge.md is used in the integrated THEORY.md for a stronger,
self-contained intermediate estimate. Numerical usage: zero.

