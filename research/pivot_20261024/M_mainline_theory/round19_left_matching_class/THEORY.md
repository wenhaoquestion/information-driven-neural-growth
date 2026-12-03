# M19: the entire left matching class has cubic normalized order

P09-M19-LEFT-MATCHING-CLASS. All logarithms are natural. This proof
removes the prescribed shape of the independent middle witness. Its
new ingredients are the two crossing arguments in Sections 4--5 and
the short right-path estimate in Section 3. The complete class cover
is proved in Section 6, with an explicit interface for every actual
middle witness.

## 1. Model and conclusion

There are six original masses \(m_i\ge\gamma>0\), summing to one, and
ordered binary posteriors \(0\le x_1\le\cdots\le x_6\le1\). Set
\[
 R(D)=M_Dh(x_D),\quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,\quad
 R(P)=\sum_{D\in P}R(D),\quad U_k=\min_{|P|\le k}R(P).
\]
Every flat minimum permits arbitrary noncontiguous deterministic
cells. Write \(Q\preceq P\) when \(Q\) refines \(P\), and define
\[
\begin{split}
 \tau_{k,k+1}
 &=\min_{\substack{Q\preceq P\\ |P|\le k,\ |Q|\le k+1}}
       \max\{R(P)/U_k,R(Q)/U_{k+1}\},\\
 T&=\max(\tau_{23},\tau_{34},\tau_{45}),\qquad t=2T,\\
 \tau&=\min_{\substack{P_5\preceq P_4\preceq P_3\preceq P_2\\
                      |P_k|\le k}}
           \max_{k=2,3,4,5}R(P_k)/U_k.
\end{split}                                                    \tag{1}
\]
These are the actual optima of the same source. In particular the
three adjacent problems in \(T\) choose their witnesses separately.

For disjoint cells let \(J(A,B)=R(A\cup B)-R(A)-R(B)\ge0\), and put
\[
 d_{ij}=J(i,j),\qquad
 \rho_D=H_0+R(D)-\sum_{i\in D}H_i.
\]
Thus \(\rho_{ij}\) is the total risk of the exact-five partition
\(S_{ij}\) retaining only pair \(ij\). Let \(L=\log(1/\gamma)\),
\(\ell=1+L\).

The entire left matching class in this round consists precisely of
sources with the actual certificates
\[
\begin{split}
 &P_2=12\mid3456,\qquad P_3=12\mid34\mid56,
       \qquad R(P_k)\le tU_k\quad(k=2,3),\\
 &\rho_{23}\le tU_5,\qquad x_2\le1/2\le x_3.
\end{split}                                                    \tag{2}
\]
The witnesses in (2) need not be flat optima. No shape is imposed
on the separate middle \(3/4\) witness, and no affordable refinement
of the matching \(P_3\) is assumed.

**Theorem.** Every source in (2) satisfies
\[
 \boxed{\frac{\tau}{T}\le64[1+\log(1/\gamma)]^{1/3}.}             \tag{3}
\]
The constant is sufficient, not optimized. Together with the
accepted M15 family, which satisfies (2) for every sufficiently
small \(\gamma\), this gives
\[
 \boxed{\sup_{\text{class (2)}}\frac{\tau}{T}
               =\Theta(L^{1/3})\quad(\gamma\downarrow0).}        \tag{4}
\]
The output may change every layer; the minimizations in (1) remain
over all noncontiguous at-most chains.

A finite cheap cross-half certificate ensures positive denominators.
Indeed \(A=m_2(1-x_2)>0\), \(B=m_3x_3>0\), and, with
\[
 F(a,b)=(a+b)\log(a+b)-a\log a-b\log b,
\]
coordinate monotonicity gives
\(\rho_{23}\ge R(23)\ge F(A,B)>0\). Thus \(v:=U_5>0\),
all \(U_k>0\), and \(t\ge2\). The case \(U_5=0\) is outside the
finite-certificate class: pure labels have zero-risk at-most chains
but require a separate \(0/0\) convention. No such division is made.

## 2. Accepted inputs and elementary interfaces

Only the following accepted results are used.

* [M9](../round9_adjacent_composition/THEORY.md) gives an actual nested
  exact interval pair \(S_4\preceq S_3\), with
  \(R(S_k)\le2\tau_{34}U_k\le tU_k\). This is adjacent joint
  intervalization, not intervalization of a complete hierarchy.
* [M14](../round14_log_depletion/THEORY.md), Section 8, works with any
  common certificate threshold \(s\ge1\): the matching certificates,
  cheap cross-half 23 and \(C_4(P_3)\le2sU_4\) give
  \(\tau\le32s[1+L/\log(e+L)]^{1/3}\).
* The accepted [M16](../round16_two_witness_cubic/THEORY.md),
  [M17](../round17_shifted_witness/THEORY.md), and
  [M18](../round18_crossing_triple/THEORY.md) arguments give
  \(\tau\le16s\ell^{1/3}\) at any common actual threshold \(s\ge2\),
  for their respective middle witnesses:

  | Input | Third layer | Fourth layer |
  |---|---|---|
  | M16 | \(1\mid23\mid456\) | \(1\mid23\mid4\mid56\) |
  | M17 | \(1\mid2345\mid6\) | \(1\mid23\mid45\mid6\) |
  | M18 | \(1\mid234\mid56\) | \(1\mid234\mid5\mid6\) |

  In each case the original matching witnesses and cheap 23 must
  have this same threshold. The proofs use \(t=2T\) only through
  \(t\ge2\) and the final normalization. Their risk comparisons and
  large-threshold use of M8 remain valid with \(s\ge2\).
  This threshold interface is checked here; the old proofs are not
  repeated. In Section 6 the only enlargement is the fixed factor
  \(s=2t\), with each required budget displayed.
* The accepted [M8](../round8_all_levels/THEORY.md) full upper bound
  implies \(\tau\le4\sqrt{\ell}\). It is used only for the large
  threshold branch of the first new crossing.
* The accepted [M15 lower family](../round15_costly_middle/THEORY.md)
  supplies the lower bound in (4). Its auxiliary positive routes
  are not assumed.

Here and below, a general threshold \(s\) does not redefine \(T\).
The original application always uses \(s=t\), unless the explicit
fixed-factor transfer says \(s=2t\).

The new proofs use the following elementary entropy inequalities.
For original right-side atoms let \(z_i=m_i(1-x_i)\), \(i\ge3\),
and \(Z_E=\sum_{i\in E}z_i\). With \(c_0=2\log2>1\),
\[
 c_0Z_E\le\sum_{i\in E}H_i\le H_0\le v.                       \tag{5}
\]
If adding \(D\) to receiver \(E\) increases its zero fraction,
then monotonicity of \(h(u)/u\) on \((0,1)\) gives, for \(Z_E>0\),
\[
 R(D\cup E)\le(1+Z_D/Z_E)R(E).                              \tag{6}
\]
For any \(E\subseteq G\) with zero masses \(Z_G\ge Z_E>0\), put
\(a=Z_G/Z_E\). The entropy upper and lower envelopes give
\[
 R(G)\ge aR(E)-Z_G(1+\log a).
                                                                    \tag{7}
\]
Indeed \(R(G)\ge Z_G\log(M_G/Z_G)\),
\(R(E)\le Z_E[\log(M_E/Z_E)+1]\), and \(M_G\ge M_E\).
For right-side \(G\), (5) and \(1+\log a\le a\) imply
\[
 R(G)/v\ge a(R(E)/v-1/c_0).                                \tag{8}
\]
For an original atom \(i\) and a disjoint group \(D\),
\[
 J(D,i)\le F(M_D,m_i)
 \le m_i[1+\log((M_D+m_i)/m_i)]\le m_i\ell.                \tag{9}
\]
Finally the mass floor gives, for any right-side group,
\[
 R(G)\le \ell Z_G+\sum_{i\in G}z_i\log\frac1{1-x_i}
       \le \ell Z_G+\sum_{i\in G}H_i
       \le v+\ell v/c_0.                                 \tag{10}
\]
To obtain the first inequality use \(Z_G\ge m_i(1-x_i)\),
\(M_G\le1\), and \(m_i\ge\gamma\) in the upper entropy envelope.
Zero terms are interpreted by continuity. Each denominator in the
uses of (6)--(8) below is proved positive before division.

## 3. A new right-path obstruction

For \(r\ge16\) and \(s\ge2\), suppose
\[
 \rho_{34},\rho_{45},\rho_{56}>rsv.
                                                                    \tag{11}
\]
Then
\[
 \boxed{\ell>r^3/32.}                                     \tag{12}
\]
To prove this set \(u=rs\ge32\), \(k=u-2\ge u/2\).
The total-risk correction yields
\(R(34),R(45),R(56)>(u-1)v\).
Positive \(R(56)\) forces \(z_5>0\) by ordering, and then \(z_4>0\).
Applying (6) to the receivers 4 and 5 gives
\[
 z_3>kz_4,\qquad z_4>kz_5.
 \]
If \(z_6>0\), it also gives \(z_5>kz_6\); if \(z_6=0\),
no division is needed. In either case \(0<Z_{56}\le2z_5\), hence
\[
 a=Z_{3456}/Z_{56}>k^2/2.
\]
Equation (8) now gives
\[
 R(3456)/v>a(R(56)/v-1/c_0)>k^3/2\ge u^3/16.
\]
Combining with (10) proves
\(\ell>c_0(u^3/16-1)\ge u^3/32\ge r^3/32\).
This is the only expensive-right-path consequence needed for the
class cover. It replaces dependence on the longer, unaccepted M15
auxiliary routes.

## 4. New crossing I: exact coarse optimality follows from failure

Suppose, at one common threshold \(s\ge2\), (2) holds with \(s\)
instead of \(t\), and the actual middle witness is
\[
 S_3=1\mid23\mid456,\qquad S_4=1\mid23\mid45\mid6,
 \qquad R(S_k)\le sU_k.                                  \tag{13}
\]
We prove \(\tau\le16s\ell^{1/3}\). Full details of the same proof
are recorded in [cross_one.md](cross_one.md).

Assume \(\tau>rs\), \(r\ge16\), and put \(q=r-1\),
\(\lambda=U_4/v\ge1\).
Both \(123\mid456\) and \(1\mid23456\) genuinely coarsen this \(S_3\)
and may be followed by \(S_3,S_4,S_{23}\). Their coarse risks must
exceed \(rsU_2\). Relative to \(P_2\), their increases are at most
\(J(12,3)\le m_3\ell\) and \(J(3456,2)\le m_2\ell\), respectively.
The cheap cross-half inequality
\[
 sv\ge F(A,B)\ge c_0\min(A,B)
       \ge(\log2)\min(m_2,m_3)
\]
therefore gives
\[
 \boxed{\ell>(\log2)q\,U_2/v.}                            \tag{14}
\]

**Conditional flat-two rigidity.** In configuration (13),
\(\tau>2s\) implies
\[
 \boxed{U_2=R(12\mid3456).}                               \tag{15}
\]
Choose an interval flat-two optimizer. Such an optimizer exists for
scalar Bernoulli log loss: freeze two fitted reports, assign each
posterior to the smaller affine log loss, then refit. Ordered reports
give a single threshold; equal reports or an unused report give an
at-most partition. Endpoints follow by continuity of the finite
partition minima.
An optimal one-cell partition, or a cut after 1 or 3, is already an
ancestor of \(S_3\), so gives a full price at most \(s\).
For a flat cut after 4 or 5, use the ancestor \(123\mid456\):
its left risk is at most the left flat-cell risk, hence at most
\(U_2\), and its right risk is at most \(R(S_3)\le sU_3\le sU_2\).
The four prices are at most \(s+1,s,s,s\), hence at most \(2s\).
All these alternatives contradict failure. Only cut 2 remains,
which proves (15). This does not assert uniqueness of arbitrary
flat optimizers, or assume that the given witness was optimal.

The actual repair
\[
 P_2,\quad12\mid3\mid456,\quad12\mid3\mid45\mid6,\quad
 S_{12}\ \text{or}\ S_{45}
\]
has four price bounds
\[
 s,\quad2s,\quad s+d_{12}/U_4,\quad
            \min(\rho_{12},\rho_{45})/v.
\]
The middle changes from (13) are exactly \(d_{12}-d_{23}\).
Thus failure implies
\[
 \mathrm{M}:\ d_{12}>qsU_4
 \quad\text{or}\quad
 \mathrm{F}:\ \rho_{12}>rsv,\ \rho_{45}>rsv.              \tag{16}
\]
If M holds with \(\lambda\ge r\), then
\(U_2/v\ge U_3/v>q\lambda\ge qr\); (14) yields
\(\ell>r^3/128\).

For \(\lambda<r\), \(\rho_{45}\le R(S_4)\le sU_4<rsv\).
Consequently M holds and \(U_3>qU_4\). Use the new full chain
\[
 P_2,\quad12\mid345\mid6,\quad1\mid2\mid345\mid6,\quad S_{45}.
                                                                    \tag{17}
\]
If \(\rho_{345}\le rsU_4\), its third risk is
\(\rho_{345}+d_{12}\le rsU_4+sU_3<(1+r/q)sU_3<3sU_3\).
The other prices are at most \(s,rs,\lambda s\), so failure forces
\(\rho_{345}>rsU_4\).

First take \(s\le r/4\). With \(D=R(456)\), the true flat candidate
(13) gives \(U_3\le R(S_3)\le sv+D\). Therefore
\[
 D>(q\lambda-s)v\ge(q\lambda/2)v>2v.                     \tag{18}
\]
Here \(Z_{45}>0\), since otherwise ordering would force \(D=0\).
For \(\alpha=1+z_3/Z_{45}\), (6) must be used with the TOTAL baseline:
\[
 \rho_{345}
 \le\alpha[H_1+H_2+R(45)+H_6]
 \le\alpha R(S_4)\le\alpha sU_4.
\]
Thus \(z_3>qZ_{45}\). If \(z_6\ge Z_{45}>0\), (6) would give
\(D\le(1+Z_{45}/z_6)H_6\le2v\), contradicting (18).
Hence \(Z_{456}<2Z_{45}\) and \(a=Z_{3456}/Z_{456}>q/2\).
Using (8), (18), and then the derived exact equality (15),
\[
 U_2/v\ge R(3456)/v
     >\frac q2\left(\frac{q\lambda}2-\frac1{c_0}\right)
     >q^2\lambda/8.
\]
There is no division by \(s\) in this last passage.
Equation (14) proves \(\ell>(\log2)q^3\lambda/8>r^3/128\).
If instead \(s>r/4\), M8 and \(\tau>rs\) give
\(\ell>r^4/256\ge r^3/16\), covering the omitted threshold range.

It remains to treat F from (16); it implies \(\lambda>r\).
If \(U_3>rU_4\), then \(U_2/v>r^2\), so (14) suffices.
Otherwise the actual chain
\[
 P_2,\quad P_3,\quad12\mid34\mid5\mid6,\quad S_{34}
\]
has its first three prices at most \(s,s,rs\). Failure forces
\(\rho_{34}>rsv\), while F already gives \(\rho_{45}>rsv\).
Thus \(R(34),R(45)>(rs-1)v\). Positivity of \(R(45)\) forces
\(z_4>0\). Equation (6) gives \(z_3>(rs-2)z_4\).
If \(z_5>0\), it also gives \(z_4>(rs-2)z_5\);
if \(z_5=0\), the conclusion \(Z_{45}\le2z_4\) is direct.
Consequently \(a=Z_{345}/Z_{45}>rs/4\), and (8) gives
\[
 R(345)/v>a(R(45)/v-1/c_0)>r^2s^2/8.
\]
The actual parent budget yields
\(U_2/v\ge R(3456)/(sv)\ge R(345)/(sv)>r^2s/8\ge r^2/4\).
Equation (14) again implies \(\ell>r^3/128\).

All branches have proved
\(\tau>rs\Rightarrow\ell>r^3/128\) for \(r\ge16\).
Choosing \(r=16\ell^{1/3}\) contradicts failure. Therefore
\[
 \boxed{\tau\le16s\ell^{1/3}\quad\text{in crossing I}.}    \tag{19}
\]

## 5. New crossing II: a changed third layer gives the correct scale

Now suppose the same common matching and cheap-pair threshold
\(s\ge2\) holds, with
\[
 S_3=1\mid234\mid56,\qquad S_4=1\mid23\mid4\mid56,
 \qquad R(S_k)\le sU_k.                                  \tag{20}
\]
Again assume \(\tau>rs\), \(r\ge16\), and write \(q=r-1\),
\(B_0=sv\), \(\lambda=U_4/v\). A complete version is also in
[cross_two.md](cross_two.md).

Use the compatible chain
\[
 123\mid456,\quad123\mid4\mid56,\quad S_4,\quad S_{23}.
\]
If \(R(123)\le qsU_3\), its third risk is at most
\(qsU_3+R(S_4)\le rsU_3\), and its coarse risk is at most
\(qsU_3+R(3456)\le rsU_2\). The last two prices are at most \(s\).
Failure therefore forces \(R(123)>qsU_3\). Since
\(R(12)+H_3\le R(P_3)\le sU_3\), (9) gives
\(m_3\ell\ge J(12,3)>(r-2)sU_3\).
The actual chain with ancestor \(1\mid23456\), followed by
(20) and \(S_{23}\), similarly gives \(m_2\ell>qsU_2\).
Eliminating the original masses with the cheap cross-half bound,
\[
 \boxed{\ell>(\log2)(r-2)U_3/v.}                          \tag{21}
\]
The denominator is \(U_3\), not an unjustified coarse \(U_2\)
scale for the changed ancestor.

Consider the matching repair
\[
 P_2,\quad P_3,\quad Q_4=1\mid2\mid34\mid56,\quad
 S_{34}\ \text{or}\ S_{56}.
\]
It satisfies both
\[
 R(Q_4)\le sU_4+d_{34},\qquad R(Q_4)\le sU_3.             \tag{22}
\]
If \(\lambda<r\), then
\(\rho_{56}\le R(S_4)\le sU_4<rsv\). Failure with fine pair 56
forces \(d_{34}>qsU_4\ge qB_0\).
If \(\lambda\ge r\) and \(U_3>rU_4\), already \(U_3/v>r^2\).
Otherwise the second bound in (22) makes the fourth price at most
\(rs\). Failure with pair 34 forces \(\rho_{34}>rsv\), hence
\(R(34)>(rs-1)v>qB_0\).
Thus either \(U_3/v>r^2\), or
\[
 R(34)>qB_0.                                             \tag{23}
\]

In the latter case put \(Z=z_3+z_4>0\), \(Z_G=Z_{3456}\).
If \(z_4>0\), (6) and (23) give \(z_3/z_4>qs-1>1\);
if \(z_4=0\), no division is needed. In either case
\[
 Z\le2z_3\le2B,\qquad Z\le v/c_0,\qquad B=m_3x_3.         \tag{24}
\]
The right-ancestor chain fails, and (6) applied to its receiver
\(3456\) gives
\[
 H_1+R(23456)\le(1+A/Z_G)R(P_2).
\]
Consequently \(A>qZ_G\ge qZ\), so \(a=(A+Z)/Z>r\).
Apply the unrestricted anchor (7) to \(34\subset234\):
\[
 R(234)\ge a\{R(34)-Z(1+\log a)\}.                        \tag{25}
\]
The group 234 may cross the posterior midpoint; no same-half
chord is used on that group. Its logarithmic error is paid by
the cheap 23 budget:
\[
 B_0\ge F(A,B)\ge F(A,Z/2)
       \ge(Z/2)\log(1+2A/Z)\ge(Z/2)\log a.
\]
Using (23)--(24),
\[
 R(34)-Z(1+\log a)
 >\left(q-2-\frac1{sc_0}\right)B_0>\frac r2B_0.
\]
Thus \(R(234)>r^2B_0/2\). The actual third-layer budget in
(20) gives \(U_3/v>r^2/2\). This or the earlier \(r^2\)
alternative, combined with (21), proves
\(\ell>(\log2)(r-2)r^2/2>r^3/128\).
Finite inversion as before proves
\[
 \boxed{\tau\le16s\ell^{1/3}\quad\text{in crossing II}.}   \tag{26}
\]
Every positive divisor has been supplied by (23); the \(z_4=0\)
case was handled directly. No transfer to the M16 third layer,
or purchase of a \(U_4\)-priced pair at a \(U_5\) budget, is used.

## 6. Complete coverage of the left matching class

Return to the actual threshold \(t=2T\), and write \(C=tU_4\).
If
\[
 C_4(P_3)=H_0+\min(d_{12}+d_{34},d_{12}+d_{56},d_{34}+d_{56})
                \le2C,                                  \tag{27}
\]
the M14 interface proves (3), since
\(1+L/\log(e+L)\le\ell\).

Otherwise each displayed matching-refinement risk exceeds \(2C\).
Choose M9's actual nested interval \(S_3,S_4\), both at price
at most \(t\). An exact interval four-cell partition has either one
triple or two disjoint pairs. There are ten shapes. The three
retaining two of \(12,34,56\) refine \(P_3\), so (27)'s failure
excludes them. The seven remaining shapes each have exactly three
interval three-cell coarsenings. We now verify all 21 interfaces.
Additional detail is in [coverage.md](coverage.md).

**(a) \(S_4=123\mid4\mid5\mid6\), every \(S_3\).**
Use
\[
 123\mid456,\quad123\mid4\mid56,\quad S_4,\quad S_{23}.
\]
The third risk is \(R(S_4)+d_{56}\le tU_4+tU_3\);
the coarse risk is at most \(R(S_4)+R(3456)\le tU_4+tU_2\).
All four prices are at most \(2t,2t,t,t\).

**(b) \(S_4=1\mid234\mid5\mid6\), every \(S_3\).**
Set \(Q_3=1\mid234\mid56\). Its risk is
\(R(S_4)+d_{56}\le tU_4+tU_3\le2tU_3\).
The original matching witnesses, actual \(S_4\), and cheap 23
all retain their threshold \(t\), hence satisfy the common
threshold \(s=2t\). Apply M18 to obtain
\(\tau\le32t\ell^{1/3}\). This is the supplied fixed-factor
corollary, not one of the new crossing proofs.

**(c) \(S_4=1\mid2\mid345\mid6\), every \(S_3\).**
Use \(P_2,12\mid345\mid6,S_4,S_{34}\) or \(S_{45}\).
The first three prices are at most \(t,2t,t\), because the
third risk is \(R(S_4)+d_{12}\le tU_4+tU_3\).
If \(\tau>rt\), \(r\ge16\), both fine choices must exceed \(rt\):
\(\rho_{34},\rho_{45}>rtv\).
Also \(\rho_{34}\le R(S_4)\le C\), and failure of (27) gives
\[
 d_{56}>2C-\rho_{34}\ge C\ge\rho_{34}>rtv.
\]
Thus all three right pairs exceed \(rtv\). Section 3 yields
\(\ell>r^3/32\), and inversion gives
\(\tau\le16t\ell^{1/3}\).

**(d) \(S_4=1\mid2\mid3\mid456\), every \(S_3\).**
Construct \(Q_3=1\mid23\mid456\) and
\(Q_4=1\mid23\mid4\mid56\). Then
\[
 R(Q_3)=R(S_4)+d_{23}\le tU_4+tU_5\le2tU_4,\qquad
 R(Q_4)\le R(Q_3)\le2tU_4.
\]
In particular the third budget is at most \(2tU_3\).
The original matching and fine budgets remain at most \(t\).
M16 therefore applies with \(s=2t\), giving
\(\tau\le32t\ell^{1/3}\).

**(e) \(S_4=12\mid3\mid45\mid6\).**
For actual \(S_3=123\mid45\mid6\), use the full chain
\[
 123\mid456,\quad S_3,\quad1\mid23\mid45\mid6,\quad S_{23}.
\]
The new fourth risk is \(R(S_4)+d_{23}-d_{12}\le2tU_4\).
The coarse risk is at most \(R(S_3)+R(3456)\le2tU_2\).
Its four prices are at most \(2t,t,2t,t\).
For the other two actual coarsenings,
\(S_3=12\mid345\mid6\) or \(12\mid3\mid456\), the actual
chain \(P_2,S_3,S_4,S_{45}\) has first three prices at most \(t\).
Failure at \(rt\) forces \(\rho_{45}>rtv\).
Since \(\rho_{12},\rho_{45}\le R(S_4)\le C\), the two
inequalities in the failure of (27) containing \(d_{12}\)
give \(d_{34}>C\) and \(d_{56}>C\). Thus all three right
pairs exceed \(rtv\), and Section 3 again gives
\(\tau\le16t\ell^{1/3}\).

**(f) \(S_4=1\mid23\mid45\mid6\).**
If actual \(S_3=123\mid45\mid6\), use
\(123\mid456,S_3,S_4,S_{23}\). Its four prices are at most
\(2t,t,t,t\), by
\(R(123)+R(456)\le R(S_3)+R(3456)\).
If \(S_3=1\mid2345\mid6\), the hypotheses are exactly M17
at threshold \(t\), giving \(\tau\le16t\ell^{1/3}\).
If \(S_3=1\mid23\mid456\), apply the new crossing I,
with the same bound.

**(g) \(S_4=1\mid23\mid4\mid56\).**
If actual \(S_3=123\mid4\mid56\), the same coarse construction
gives four prices \(2t,t,t,t\).
If \(S_3=1\mid234\mid56\), use the new crossing II.
If \(S_3=1\mid23\mid456\), the hypotheses are exactly M16.
Both theorem cases give \(\tau\le16t\ell^{1/3}\).

For clarity, the complete enumeration supporting these constructions is:

| Actual \(S_4\) | All actual interval \(S_3\) coarsenings | Verified route |
|---|---|---|
| \(123\mid4\mid5\mid6\) | \(1234\mid5\mid6;\ 123\mid45\mid6;\ 123\mid4\mid56\) | (a), all three |
| \(1\mid234\mid5\mid6\) | \(1234\mid5\mid6;\ 1\mid2345\mid6;\ 1\mid234\mid56\) | (b), all three |
| \(1\mid2\mid345\mid6\) | \(12\mid345\mid6;\ 1\mid2345\mid6;\ 1\mid2\mid3456\) | (c), all three |
| \(1\mid2\mid3\mid456\) | \(12\mid3\mid456;\ 1\mid23\mid456;\ 1\mid2\mid3456\) | (d), all three |
| \(12\mid3\mid45\mid6\) | \(123\mid45\mid6;\ 12\mid345\mid6;\ 12\mid3\mid456\) | (e), first direct, remaining two right-path |
| \(1\mid23\mid45\mid6\) | \(123\mid45\mid6;\ 1\mid2345\mid6;\ 1\mid23\mid456\) | (f), direct / M17 / new crossing I |
| \(1\mid23\mid4\mid56\) | \(123\mid4\mid56;\ 1\mid234\mid56;\ 1\mid23\mid456\) | (g), direct / new crossing II / M16 |

This table records proved risk interfaces; counting the shapes is
not a substitute for their proofs. All costly-middle branches have
\(\tau\le32t\ell^{1/3}=64T\ell^{1/3}\). Together with (27)'s
affordable branch, this proves (3).

## 7. Boundary cases, lower bound, and exact scope

The new entropy arguments allow endpoint and repeated posteriors.
Right-side label-mass divisions were justified by forced positive
risks, and zero tails were treated explicitly. The only accepted
strict-posterior formulations requiring extension here are M9,
M14 and, when used, M8.

Fix the original masses and perturb
\[
 x_i(\epsilon)=(1-\epsilon)x_i+\epsilon y_i,\qquad
 y=(.1,.2,.6,.7,.8,.9).
\]
These sources are strictly ordered, interior, preserve the mass floor,
and retain \(x_2(\epsilon)<1/2<x_3(\epsilon)\).
All partition risks are continuous. There are finitely many
deterministic partitions and chains, so \(U_k,T,\tau,C_4(P_3)\)
are continuous near a source with \(v>0\).
For M9, choose its interval witness on each perturbed source and
pass to a subsequence with the same nested partitions; the limit
retains the original budgets \(tU_3,tU_4\). Exactification by
interval boundaries preserves nesting and does not increase risk.
For M14, equality-constrained certificates need not survive at
their unexpanded threshold. Fix \(\delta>0\) and use
\(s_\epsilon=(1+\delta)2T_\epsilon\). The matching, cheap-pair,
and affordable-middle inequalities all hold for sufficiently small
\(\epsilon\), with this strict positive slack. Apply the uniform
M14 interface, then send \(\epsilon\to0\) and \(\delta\to0\).
This preserves the constant in (3). M8 extends directly by the
same finite-minimum continuity. No mass is split or reduced.

M15 already proves, on its legal six-original-atom family,
\[
 \gamma=e^{-b^3},\qquad T\to3/2,\qquad \tau=\Theta(b).
\]
That family has the actual \(P_2,P_3\) in (2), their ratios tending
to \(1,3/2\), and \(\rho_{23}/U_5\to1+2\log2<3=\lim t\);
its crossing posteriors satisfy \(x_2<1/2<x_3\).
The accepted continuous parameterization supplies every sufficiently
small \(\gamma\), not only a sparse subsequence. Its lower bound
already covers every noncontiguous at-most chain. Combining it with
(3) proves precisely (4), without rerunning or editing that family.
No separate matching lower bound is claimed for either new crossing.

The right parent \(P_2=1234\mid56\), nonmatching coarse witnesses,
and same-half cheap fine pairs are outside this task's class.
For the unrestricted normalized six-state problem the established
range remains \(cL^{1/3}\le G_6(\gamma)\le C\sqrt L\).
M19 does not close that gap, certify external originality, or imply
neural-network quality or cost gains. No later task is started.

All new arguments are analytic. Numerical experiments, training,
parameter searches, and old-source recomputations: zero.
