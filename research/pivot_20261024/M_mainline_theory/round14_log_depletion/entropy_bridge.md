# M14: target-budget recoding supplies the missing minority link

This note proves a new risk-valued bridge for
\(\rho(45)\le rtU_5/2\), then gives a unified proof for both
values of \(\rho(45)\). It closes precisely the M14 subclass.
All risks are actual Shannon TOTAL risks. No numerical work or
previous-family calculation is used.

## 1. Hypotheses and a single actual certificate

Let the six original positive masses be at least \(\gamma\), the
distinct interior posteriors be ordered, and \(L=\log(1/\gamma)\).
Write
\[
T=\max(\tau_{23},\tau_{34},\tau_{45}),\quad t=2T,\quad B_0=tU_5.
\]
Assume an actual exact interval witness
\[
P_3=12\mid34\mid56\preceq P_2,\qquad
P_2\in\{12\mid3456,\ 1234\mid56\},
\]
has \(R(P_k)\le tU_k\), \(k=2,3\), and assume
\[
C_4(P_3)\le2tU_4,\qquad \rho(23)\le B_0,\qquad
x_2\le1/2\le x_3.
\]
Choose a minimizing four-cell refinement \(\Pi_4\) of the matching.
Then
\[
\Pi_4\preceq P_3\preceq P_2                                 \tag{1}
\]
is one actual interval chain with respective normalized risks at most
\(2t,t,t\). Let
\[
H_i=m_ih(x_i),\quad H_0=\sum_iH_i,\quad
\rho(ij)=H_0+d_{ij},\quad
z_i=m_i(1-x_i)\ (3\le i\le6),\quad G=\{3,4,5,6\}.
\]
Here \(B_0\ge H_0\); the four \(G\)-means are in \([1/2,1)\).
Suppose
\[
\tau>rt,\qquad r\ge16,\qquad
k=r/2-2,\qquad \ell=r/2-1=k+1.                              \tag{2}
\]
The matching insertion checked in seed_check.md forces
\[
\rho(34),\rho(56)>(r-2)B_0>rB_0/2.
\]
The reflected minority inequality consequently gives
\[
R(34),R(56)>\ell B_0,\qquad
z_3>kz_4,\qquad z_5>kz_6.                                  \tag{3}
\]

## 2. New target-budget receiver lemma

Suppose an actual exact interval 2/3/4 hierarchy has normalized risks
\(s_2,s_3,s_4\). Let ordered atoms \(a<b\) lie in different
four-cells, and let
\[
A=m_a(1-x_a),\qquad
Z_R=\sum_{i\in C_R}m_i(1-x_i),
\]
where \(C_R\) is its actual four-cell containing \(b\).
There is a deterministic at-most full chain, and hence an exact full
chain with no larger risks, satisfying
\[
\boxed{
\frac{R(P_j')}{U_j}\le s_j(1+A/Z_R)\ (j=2,3,4),\qquad
\frac{R(P_5')}{U_5}=\frac{\rho(ab)}{U_5}.}                   \tag{4}
\]
Thus the fine pair need only fit the final target price, rather than
the price of the starting certificate.

The construction is the accepted M12 directional recoding, with its
budgets kept explicit. Give atom \(a\) the old labels of \(b\) at
every level 2, 3, 4. At levels where those labels already coincide,
the partition is unchanged. Otherwise the original receiving cell
is entirely to the right of \(a\). Its zero-label fraction is at
most \(1-x_a\), and its zero mass is at least \(Z_R\). Monotonicity
of \(h(q)/q\) bounds its risk increase by the multiplier
\(1+A/Z_R\); removing \(a\) from its old cell cannot raise risk.
The recoded layers are nested and use at most their original
capacities. The exact-five layer retaining only \(ab\) refines the
recoded fourth layer. Compatible exactification then gives (4).
The source itself is unchanged. The directional statement does not
require \(a,b\) to straddle \(1/2\).

Apply (4) to \(a=4,b=5\) in (1). These endpoints are in different
four-cells in every matching refinement. Their right receiver is
\(\{5\}\) or \(\{5,6\}\), with
\[
Z_{R,45}=z_5\ \hbox{or}\ z_5+z_6,\qquad Z_{R,45}\ge z_5.    \tag{5}
\]
If
\[
\rho(45)\le(r/2)B_0,                                       \tag{6}
\]
the fifth ratio is at most \(rt/2\). If additionally
\(z_4/Z_{R,45}\le\ell\), the four ratios of this one chain are
bounded, in capacity order, by
\[
rt/2,\quad rt/2,\quad rt,\quad rt/2.
\]
This contradicts (2). Therefore the new branch has
\[
\boxed{z_4>\ell Z_{R,45}\ge\ell z_5>kz_5.}                  \tag{7}
\]
There is no inference that the merged risk \(R(45)\) itself is large.

Both permitted coarse parents are covered by the same recoding.
For \(12\mid3456\), atoms 4 and 5 already have the same coarse
label, which stays unchanged. For \(1234\mid56\), the same
direction changes the coarse label, and the receiver remains an
original interval to the right. No common optimum of independent
adjacent witnesses is assumed.

## 3. Unified cascade and anchored entropy lower bound

If instead \(\rho(45)>rB_0/2\), then
\[
R(45)>\ell B_0,\qquad z_4>kz_5
\]
by the same reflected minority inequality as in (3). Thus both
branches give the unified strict cascade
\[
z_3>kz_4,\qquad z_4>kz_5,\qquad z_5>kz_6.                   \tag{8}
\]
Since \(k\ge6\), its total obeys
\[
Z_G=z_3+z_4+z_5+z_6\le2z_3.                                \tag{9}
\]

The usual three-high-edge product cannot be applied directly in the
low-\(45\) branch. Instead anchor the entropy envelope at the
genuinely high pair \(56\). Let
\[
z_{56}=z_5+z_6,\qquad a=Z_G/z_{56}.
\]
The two-step consequences of (8) are
\[
z_3>k^2z_5,\qquad z_4>k^2z_6,
\]
so
\[
\boxed{a>1+k^2.}                                          \tag{10}
\]
This unified observation was also independently supplied by the
coordinator. In the low-\(45\) branch, the stronger middle link in
(7) alone would already give \(a>k^2\), which is sufficient.

The accepted entropy envelope is
\[
R(G)\ge aR(56)-Z_G(1+\log a).
\]
It follows by combining
\[
R(G)\ge Z_G\log(M_G/Z_G),\quad
R(56)\le z_{56}\{\log(M_{56}/z_{56})+1\},\quad M_G\ge M_{56}.
\]
The half-interval chord gives \(c_0Z_G\le H_G\le B_0\), with
\(c_0=2\log2>1\). Since \(1+\log a\le a\), (3) and (10) imply
\[
\begin{split}
\frac{R(G)}{B_0}
&\ge a\left(\frac{R(56)}{B_0}-\frac1{c_0}\right)\\
&>a\left(k+1-\frac1{c_0}\right)
>(1+k^2)k>k^3. 
\end{split}                                                 \tag{11}
\]
Only \(56\) must be high in this envelope. The interior cascade
may come from failure of a risk-preserving recoding, as in (7).

## 4. Cheap cross-half entropy gives the logarithmic factor

In the same actual fourth layer, the cell containing 3 is
\(\{3\}\) or \(\{3,4\}\), with zero mass
\[
z_3\le Z_{R,23}\le z_3+z_4\le2z_3.
\]
Apply (4) to \(2\to3\). If
\(m_2(1-x_2)/Z_{R,23}\le\ell\), its four ratios are bounded by
\[
rt/2,\quad rt/2,\quad rt,\quad t,
\]
contrary to (2). Hence, writing \(A=m_2(1-x_2)\) and
\(B=m_3x_3\),
\[
A>\ell Z_{R,23}\ge(r/4)Z_{R,23},\qquad
B\ge z_3\ge Z_{R,23}/2.
\]
The complete two-label entropy budget, independently checked in
seed_check.md, therefore gives
\[
B_0\ge R(23)\ge
F(rZ_{R,23}/4,Z_{R,23}/2)
\ge\frac{Z_{R,23}}2\log(1+r/2).
\]
Using (9) and \(z_3\le Z_{R,23}\) yields
\[
\frac{Z_G}{B_0}\le\frac4{\log(1+r/2)}.                       \tag{12}
\]
The four atoms need not lie in this receiver. Their total minority
mass is controlled by (8), without any ancestor-containment claim.

Every atom of \(G\) has its original mass at least \(\gamma\).
Thus \(M_G\le1\) and the minority amplification bound gives
\[
R(G)\le H_G+(L+1)Z_G.
\]
Combining this with (11)--(12) proves, in either branch,
\[
\boxed{
L+1\ge\frac{[(r/2-2)^3-1]\log(1+r/2)}4
\ge\frac{r^3\log r}{2048},\qquad r\ge16.}                   \tag{13}
\]
The last constant is deliberately the seed's conservative constant.

## 5. Exact scope of the closed subclass

For every source satisfying Section 1 and every real \(r\ge16\),
\[
\boxed{\tau>rt\quad\Longrightarrow\quad
       L+1\ge r^3\log r/2048.}                             \tag{14}
\]
Matching insertion supplies the two high endpoint edges. The
high-\(45\) and low-\(45\) alternatives exhaust all possibilities
and give (8); the remaining entropy argument is unified.

All successful constructions are individual deterministic full
chains. Exactification is applied only to their nested recoded
layers, so it is compatible across all capacities. Conversely,
(14) starts from failure of the optimum over all allowed at-most
noncontiguous full chains. Failure therefore applies to each of the
explicit candidate constructions used in the proof.

Taking \(r\) up to \(\tau/t\) when that ratio exceeds 16, and
inverting the increasing function \(r^3\log r\), gives an absolute
constant \(C\) such that
\[
\boxed{\frac{\tau}{T}\le
C\left(1+\frac{L}{\log(e+L)}\right)^{1/3}.}                 \tag{15}
\]
For large \(L\), the inverse is of order
\((L/\log L)^{1/3}\); the additive one covers the bounded range.
The finite inequality (14) is the explicit formulation behind (15).

The proof uses the stipulated actual matching 2/3 witness, its
affordable fourth layer, and its cheap cross-half pair. Independent
3/4 or 4/5 witnesses are not substituted for any of those layers.
No conclusion is asserted for expensive-middle configurations,
nonmatching witnesses, or sources lacking the stated cross-half
fine pair. Those general six-state questions remain outside this
theorem.
