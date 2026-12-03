# M21: a right-matching upper bound without any midpoint condition

P09-M21-RIGHT-SAME-HALF. All logarithms are natural. The requested
cheap23-in-the-left-half case is proved below. The new coarse
comparisons in fact require only posterior ordering, so the same
proof removes the midpoint restriction from the entire right
matching class. This is an upper theorem, not a sharp-order claim.

## 1. Model and theorem

There are six original masses \(m_i\ge\gamma>0\), summing to one,
and ordered binary posteriors \(0\le x_1\le\cdots\le x_6\le1\).
For a cell \(E\), let
\[
 R(E)=M_Eh(x_E),\quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,\quad
 R(P)=\sum_{E\in P}R(E),\quad U_k=\min_{|P|\le k}R(P).
\]
Every flat minimum allows arbitrary noncontiguous deterministic
cells. Explicitly assume \(v:=U_5>0\), so all \(U_k>0\).
Endpoint and repeated posteriors are permitted.
Write \(Q\preceq P\) when \(Q\) refines \(P\), and set
\[
\begin{split}
 \tau_{k,k+1}
 &=\min_{\substack{Q\preceq P\\|P|\le k,\ |Q|\le k+1}}
          \max\{R(P)/U_k,R(Q)/U_{k+1}\},\\
 T&=\max\{\tau_{23},\tau_{34},\tau_{45}\},\qquad t=2T,\\
 \tau&=\min_{\substack{P_5\preceq P_4\preceq P_3\preceq P_2\\|P_k|\le k}}
          \max_{k=2,3,4,5}R(P_k)/U_k.
\end{split}                                                    \tag{1}
\]
These are the actual minima of the same source. The complete
objective allows all noncontiguous deterministic at-most chains.
Define
\[
 J(A,B)=R(A\cup B)-R(A)-R(B),\quad d_{ij}=J(i,j),\quad
 \rho_E=H_0+R(E)-\sum_{i\in E}H_i.
\]
For a pair \(e\), \(S_e\) denotes the exact-five partition retaining
only that pair, of risk \(\rho_e\).

Assume the actual certificates
\[
 P_2=1234\mid56,\quad P_3=12\mid34\mid56,\quad
 R(P_k)\le tU_k\ (k=2,3),\qquad \rho_{23}\le tU_5.        \tag{2}
\]
No particular shape is imposed on the independent middle witness,
and the matching middle need not be affordable. Set
\(L=\log(1/\gamma)\), \(\ell=L+1\).

**Theorem.** Every ordered source satisfying (2) and \(U_5>0\) has
\[
 \boxed{\tau/T\le32[1+\log(1/\gamma)]^{1/3}.}              \tag{3}
\]
Thus (3) proves the requested \(x_2\le x_3\le1/2\) case and,
as a consequence of the same arguments, all midpoint positions
for the right matching class. The already supplied
\(x_3\ge1/2\) extension is not treated as a separate new task.

There is a stronger bound when the matching middle is affordable:
\[
\begin{split}
 C_4(P_3)&:=H_0+\min(d_{12}+d_{34},d_{12}+d_{56},d_{34}+d_{56})
                  \le2tU_4\\
 &\Longrightarrow\quad
 \boxed{\tau/T\le3+2[1+\ell/(2\log2)]^{1/4}
                    \le6\ell^{1/4}.}                   \tag{4}
\end{split}
\]
Neither (3) nor (4) is assigned a matching lower bound here.
The M15 family is not assumed to meet the right-parent budgets.
No \(\Theta\) statement for either right class follows.

## 2. Entropy tools with their actual hypotheses

Let \(Y_A=\sum_{i\in A}m_ix_i\) and
\(Z_A=\sum_{i\in A}m_i(1-x_i)\). These are label masses,
not necessarily minority-label masses. Define
\[
 F(a,b)=(a+b)\log(a+b)-a\log a-b\log b.
\]
Coordinate monotonicity and the binary entropy chord give
\[
 R(E)\ge F(Z_A,Y_B)\ge c_0\min(Z_A,Y_B),\qquad c_0=2\log2>1,
                                                                    \tag{5}
\]
whenever disjoint \(A,B\) are subsets of \(E\).
No midpoint condition is needed in (5).

### 2.1 Directional merge increments

For disjoint groups with ordered means \(x_A\le x_B\),
\[
 \boxed{J(A,B)\le
 Z_A\left[1+\log\frac{M_A+M_B}{M_A}\right],\qquad
 J(A,B)\le
 Y_B\left[1+\log\frac{M_A+M_B}{M_B}\right].}              \tag{6}
\]
Here is a local proof, so the main argument does not rely on an
unverified earlier auxiliary assertion. Write zero fractions
\(q_A\ge q_B\) and their combined fraction \(q\).
In the zero-label part of the Jensen gap, the \(B\) contribution
is nonpositive, while the \(A\) contribution is at most
\(Z_A\log((M_A+M_B)/M_A)\).
In the one-label part, the \(A\) contribution is nonpositive.
Using \(\log(1+u)\le u\), the remaining term is at most
\[
 Y_B\frac{q-q_B}{1-q}
 =M_A(q_A-q_B)\frac{Y_B}{Y_A+Y_B}\le Z_A.
\]
This proves the first bound; reflection of labels and exchange of
the groups proves the second. Interior calculations extend to
endpoints by continuity.
Each group used below contains original atoms and has mass at
least \(\gamma\), with total mass at most one. Thus
\[
 \boxed{J(A,B)\le\ell\min(Z_A,Y_B).}                      \tag{7}
\]
This is a directional risk bound, not a claim that either
displayed label mass is controlled by the intrinsic baseline.

### 2.2 A universal flat-two bound on the original mass scale

Partition the source into the groups with posterior at most
\(1/2\) and greater than \(1/2\); omit an empty group.
For one group, let \(M\) be its mass, \(Z\) its minority-label
mass, and \(H\) its original intrinsic entropy.
If \(Z>0\), the entropy envelope and original mass floor give
\[
 R(\text{group})\le Z[\log(M/Z)+1],\qquad
 H\ge\sum_i z_i\log(m_i/z_i)\ge Z\log(\gamma/Z).
\]
Consequently \(R(\text{group})\le H+\ell Z\).
If \(Z=0\), its risk is zero directly.
The entropy chord yields \(c_0Z\le H\) within each half.
Summing the two groups proves the admissible flat-two bound
\[
 \boxed{U_2\le[1+\ell/c_0]H_0\le[1+\ell/c_0]v.}          \tag{8}
\]
Only actual half-groups receive this baseline-to-minority bound.
No estimate such as \(c_0Z_{3456}\le H_0\) is asserted.

### 2.3 The accepted ordered three-aggregate product

The accepted [M20 entropy product theorem](../round20_right_matching_class/product_bridge.md) states
\[
 R(A\cup B)R(B\cup C)
 \le [R(A)+R(B)+R(C)]R(A\cup B\cup C)
                                                                    \tag{9}
\]
for ordered aggregate means, including endpoints and ties.
We use only its established statement, without rerunning its proof.
For \(A=1,B=23,C=4\), ordering is automatic and (2) at any
common threshold \(s\) gives
\[
 \boxed{R(123)R(234)\le sv\,R(1234)\le s^2vU_2.}         \tag{10}
\]
The input entropy is \(H_1+R(23)+H_4\le\rho_{23}\le sv\).
This never treats the whole cell \(234\) as an inexpensive
same-half group.

## 3. Two complete chains and the affordable-middle improvement

Use a general actual threshold \(s\ge2\) for the right matching
and cheap23 certificates; this does not redefine the source's
\(T\). Write
\[
 \lambda=U_4/v\ge1,\qquad p=U_2/v,\qquad
 D_\ell=1+\ell/c_0,\qquad p\le D_\ell\le2\ell.            \tag{11}
\]
By (10), one of \(E=123,234\) satisfies
\(R(E)\le s\sqrt{vU_2}\), hence
\(\rho_E\le v+s\sqrt{vU_2}\).
Use the corresponding complete chain
\[
\begin{split}
 &P_2,\quad123\mid4\mid56,\quad123\mid4\mid5\mid6,\quad S_{23},
 \quad\text{or}\\
 &P_2,\quad1\mid234\mid56,\quad1\mid234\mid5\mid6,\quad S_{23}.
\end{split}                                                    \tag{12}
\]
Its third risk is \(\rho_E+d_{56}\), its fourth is \(\rho_E\),
and \(d_{56}\le R(P_3)\le sU_3\).
Its four price bounds are therefore
\[
 s,\quad s+\rho_E/U_3,\quad \rho_E/U_4,\quad s.
\]
Since \(U_3\ge U_4\),
\[
 \boxed{\tau/s\le1+\frac1{s\lambda}+\frac{\sqrt p}{\lambda}.}
                                                                    \tag{13}
\]
This actual-chain bound has no affordable-middle or midpoint
assumption.

If \(C_4(P_3)\le2sU_4\), split the largest of the three matching
gaps to obtain the best matching fourth refinement, then retain
the smaller of its two pair gaps at capacity five. These are
compatible refinements of the original \(P_2,P_3\).
Writing the matching gaps as \(d_{\min}\le d_{\rm mid}\le d_{\max}\),
\[
 \rho_{\min}=H_0+d_{\min}
 \le\frac{C_4(P_3)+H_0}{2}\le sU_4+v/2.
\]
This second full chain has prices bounded by
\(s,s,2s,s\lambda+1/2\), so
\[
 \tau/s\le\max\{2,\lambda+1/(2s)\}
          \le\max\{2,\lambda+1/s\}.                     \tag{14}
\]
We choose between the whole chains (12) and (14), not their
individual layers. Let \(u=p^{1/4}\ge1\).
If \(\lambda\le u\), (14) is at most \(u+1\).
If \(\lambda>u\), (13) is at most \(u+3/2\).
Hence
\[
 \boxed{\tau\le s[3/2+p^{1/4}]
                  \le s[3/2+D_\ell^{1/4}].}            \tag{15}
\]
At \(s=t=2T\), this proves (4).
It also yields the finite obstruction
\[
 r\ge4,\quad\tau>rs,\quad C_4(P_3)\le2sU_4
             \quad\Longrightarrow\quad \ell>r^4/32.    \tag{16}
\]
Indeed (14) forces \(\lambda>r-1/s\ge r/2\), while
(13) forces \(\sqrt p>(r/2)\lambda>r^2/4\);
then \(p\le2\ell\) proves (16).
This new affordable result replaces any need to invoke M14
outside its supplied half-domain.

## 4. Six residual interfaces and their common budgets

The direct, midpoint-free coverage in Section 7 leaves six actual
middle interfaces to prove. At a common threshold \(s\ge2\), they are
\[
\begin{array}{c|c}
 S_3&S_4\\ \hline
 12\mid345\mid6&1\mid2\mid345\mid6\\
 1\mid2345\mid6&1\mid2\mid345\mid6\\
 123\mid45\mid6&12\mid3\mid45\mid6\\
 12\mid345\mid6&12\mid3\mid45\mid6\\
 123\mid45\mid6&1\mid23\mid45\mid6\\
 1\mid2345\mid6&1\mid23\mid45\mid6 .
\end{array}                                                    \tag{17}
\]
Every actual \(S_3,S_4\) has risk at most \(sU_3,sU_4\).
For all six there is a constructed common fourth layer
\[
 Q_4=1\mid23\mid45\mid6,\qquad R(Q_4)\le2sU_4,
 \qquad \rho_{45}\le sU_4.                               \tag{18}
\]
For the triple-four shape, first split \(345\) into \(3,45\),
then insert 23, increasing risk by at most \(d_{23}\).
For the shifted-pair shape, the exact difference is
\(d_{23}-d_{12}\). For the third fourth-layer shape no change
is needed. The separate pair45 budget holds because \(S_{45}\)
refines each original fourth layer.

Assume now \(r\ge16\), \(\tau>rs\), and put \(q=r-1\).
From (13),
\[
 \boxed{p>(r-2)^2\lambda^2.}                            \tag{19}
\]
If \(\lambda\ge r\), (8) already gives
\[
 \ell>c_0((r-2)^2r^2-1)>r^3/128.                        \tag{20}
\]
Thus it suffices to handle \(\lambda<r\).
In this range a pair whose actual total cost is at most
\(sU_4=s\lambda v\) fits the test budget \(rsv\);
this is a proved budget comparison, not an identification
of \(U_4\) with \(U_5\).

### 4.1 The expensive56 necessity

For actual \(S_3=123\mid45\mid6\) or \(1\mid2345\mid6\),
move atom5 into singleton6. Removing it reduces risk by at
least \(H_5\), and adding it to 6 costs \(H_5+d_{56}\).
The new third layer is respectively
\(123\mid4\mid56\) or \(1\mid234\mid56\), and costs at most
\(R(S_3)+d_{56}\le2sU_3\).
Both refine the original right parent. Attach fourth layer
\(1\mid23\mid4\mid56\), of exact risk \(\rho_{23}+d_{56}\),
then fine layer \(S_{23}\).
The four price bounds are
\[
 s,\quad2s,\quad(\rho_{23}+d_{56})/U_4,\quad s.
\]
Failure forces \(d_{56}>qsU_4\), without a label-mass division.

For actual \(S_3=12\mid345\mid6\), use the given fourth-layer
budget instead. If it is \(1\mid2\mid345\mid6\),
\(\rho_{34}\le sU_4\), and test
\[
 P_2,\quad P_3,\quad1\mid2\mid34\mid56,\quad S_{34}.
\]
If it is \(12\mid3\mid45\mid6\), \(\rho_{12}\le sU_4\),
and test
\[
 P_2,\quad P_3,\quad12\mid3\mid4\mid56,\quad S_{12}.
\]
In either case the first two prices are at most \(s\), the
fourth risk is at most \(sU_4+d_{56}\), and the fine risk
is at most \(sU_4<rsv\). Failure again forces \(d_{56}>qsU_4\).
Thus for all applicable residuals,
\[
 \boxed{d_{56}>qsU_4,\qquad U_3>qU_4.}                   \tag{21}
\]

### 4.2 The two triple tests

If \(\rho_E\le rsU_4\) for \(E=123\) or \(234\), the
corresponding chain (12) has third risk
\[
 \rho_E+d_{56}\le rsU_4+sU_3
       <(1+r/q)sU_3<3sU_3\le rsU_3.
\]
Its remaining three prices also fit \(rs\).
Consequently failure and (21) imply
\[
 \boxed{R(123),R(234)>rsU_4-v\ge qsU_4.}                \tag{22}
\]
All outside intrinsic entropies are included in the subtraction;
these are raw total cell risks, not uncorrected \(\rho\) risks.

## 5. Two new directional coarse obstructions

These comparisons replace the invalid right-half baseline at
atom3. They never bound \(Z_4,Z_{34}\), or \(Z_{234}\)
by \(H_0/c_0\).

### 5.1 The U3-scale obstruction for actual third layers

For actual central \(S_3=1\mid2345\mid6\), both
\(1\mid23456\) and \(12345\mid6\) are coarse ancestors.
Follow each by \(S_3,Q_4,S_{23}\). The three finer prices
are at most \(s,2s,s\); hence both coarse risks exceed
\(rsU_2\). Relative to the actual old \(P_2\),
\[
\begin{split}
 R(1\mid23456)-R(P_2)
   &=J(234,56)-J(1,234)\le\ell Z_{234},\\
 R(12345\mid6)-R(P_2)
   &=J(1234,5)-d_{56}\le\ell Y_5.
\end{split}                                                    \tag{23}
\]
Thus \(Z_{234},Y_5>qsU_2/\ell\).
By the actual third budget and (5),
\[
 sU_3\ge R(2345)\ge F(Z_{234},Y_5)>c_0qsU_2/\ell.
\]
Therefore
\[
 \boxed{\ell>c_0q\,U_2/U_3.}                            \tag{24}
\]

For actual matching-triple \(S_3=12\mid345\mid6\),
fine45 refines either actual \(S_4\) and costs at most
\(sU_4<rsv\). Follow each coarse ancestor
\(12\mid3456\) and \(12345\mid6\) by the actual
\(S_3,S_4,S_{45}\). Their last three prices are at most
\(s,s,rs\); thus both coarse risks exceed \(rsU_2\).
This time
\[
\begin{split}
 R(12\mid3456)-R(P_2)
    &=J(34,56)-J(12,34)\le\ell Z_{34},\\
 R(12345\mid6)-R(P_2)
    &\le\ell Y_5.
\end{split}                                                    \tag{25}
\]
Since \(R(345)\le sU_3\) and
\(R(345)\ge F(Z_{34},Y_5)\), the same bound (24) follows.

All groups in (23)--(25) are ordered when the directional
increment is applied. Their selected zero and one masses can
straddle the midpoint. It is the actual middle cell's entropy
that pays for them.

### 5.2 The U4-scale obstruction after changing the third layer

Suppose either the actual third layer is \(123\mid45\mid6\),
or we have proved \(R(123)\le qsU_3\). In the latter case form
\[
 Q_3=123\mid45\mid6.
\]
By (18),
\[
 R(Q_3)=R(123)+R(45)+H_6
       \le qsU_3+\rho_{45}\le qsU_3+sU_4\le rsU_3.
                                                                    \tag{26}
\]
In the former case \(Q_3\) has the stronger actual budget
\(sU_3\). In both cases \(Q_4\preceq Q_3\).
Test the two full chains with respective coarse layers
\[
 123\mid456,\quad 12345\mid6,
\]
followed by \(Q_3,Q_4,S_{23}\). All three finer prices are
at most \(rs\), so both coarse risks exceed \(rsU_2\).
The exact differences from the original right parent satisfy
\[
\begin{split}
 R(123\mid456)-R(P_2)
    &=J(4,56)-J(123,4)\le\ell Z_4,\\
 R(12345\mid6)-R(P_2)
    &=J(1234,5)-d_{56}\le\ell Y_5.
\end{split}                                                    \tag{27}
\]
Thus \(Z_4,Y_5>qsU_2/\ell\). The separate pair45 budget
in (18), not a hypothetical fine45 budget, gives
\[
 sU_4\ge R(45)\ge F(Z_4,Y_5)>c_0qsU_2/\ell.
\]
We have proved the new obstruction
\[
 \boxed{\ell>c_0q\,U_2/U_4.}                            \tag{28}
\]
Neither \(x_4\le1/2\) nor \(x_5\ge1/2\) was used. The
directional coordinates in (27) are paid by \(R(45)\)
at its actual \(U_4\) scale.

## 6. Closure of all six residuals

For any residual with actual \(S_3=123\mid45\mid6\),
(28) applies immediately. Combining it with (19),
\[
 \ell>c_0q\,p/\lambda
      >c_0q(r-2)^2\lambda>r^3/128.                      \tag{29}
\]
For the central and matching-triple third layers, first use
the \(\lambda\ge r\) exit (20) if needed.
For \(\lambda<r\), (21), (22), and the U3 obstruction (24)
hold.

If \(R(123)\le qsU_3\), the changed-third construction (26)
and the U4 obstruction again give (29).
If \(R(123)>qsU_3\), combine this with
\(R(234)>qsU_4\) from (22) and the product (10):
\[
 s^2vU_2\ge R(123)R(234)>q^2s^2U_3U_4,
 \qquad U_2/U_3>q^2\lambda.
\]
Then (24) gives
\[
 \ell>c_0q^3\lambda>r^3/128.                            \tag{30}
\]
For the relaxed constants in (29)--(30), it suffices that
\(q\ge r/2\), \(r-2\ge r/2\), \(c_0>1\), and \(\lambda\ge1\).

Thus every residual in (17), at the original common threshold,
satisfies
\[
 r\ge16,\quad\tau>rs\quad\Longrightarrow\quad\ell>r^3/128.
\]
Taking \(r=16\ell^{1/3}\) rules out failure and proves
\[
 \boxed{\tau\le16s\ell^{1/3}}                            \tag{31}
\]
for all six. The two constructed-fourth cases need only
\(R(Q_4)\le2sU_4\), which already fits the test threshold.
The actual third budget stays \(sU_3\), and
\(\rho_{45}\le sU_4\) is separately verified.
No doubling of \(s\) or change to \(T\) is needed.

## 7. Complete coverage and the final bound

Return to \(s=t=2T\).
If the matching fourth refinement is affordable, Section 3
gives (4), hence (3).
Otherwise choose the actual nested exact interval \(S_3,S_4\)
supplied by the accepted [M9 adjacent factor-two theorem](../round9_adjacent_composition/THEORY.md):
\(R(S_k)\le2\tau_{34}U_k\le tU_k\).
This is a property of the selected adjacent witness only.
The globally optimized flat minima and full outputs remain
unrestricted and may be noncontiguous.

An exact interval fourth partition has one triple or two disjoint
pairs. Of the ten possibilities, the three retaining two of
\(12,34,56\) refine \(P_3\) and cannot have risk at most \(tU_4\)
when \(C_4(P_3)>2tU_4\).
The other seven each have three actual interval coarsenings.
Here are the direct full-chain interfaces for the 15 easier cases:

1. If \(S_4=123\mid4\mid5\mid6\) or \(1\mid234\mid5\mid6\),
   use respectively \(Q_3=123\mid4\mid56\) or \(1\mid234\mid56\).
   The full chain \(P_2,Q_3,S_4,S_{23}\) has prices at most
   \(t,2t,t,t\), since \(R(Q_3)=R(S_4)+d_{56}\le tU_4+tU_3\).
   This does not depend on the actual \(S_3\).
2. If \(S_4=1\mid2\mid3\mid456\), use
   \(123\mid456;\ 1\mid23\mid456;\ 1\mid23\mid4\mid56;\ S_{23}\).
   The coarse risk is at most \(R(1234)+R(S_4)\le2tU_2\).
   The third risk is \(R(S_4)+d_{23}\le2tU_4\), and its
   fourth refinement has no larger risk. Prices are at most
   \(2t,2t,2t,t\), for every actual \(S_3\).
3. If \(S_4=1\mid23\mid4\mid56\) and actual
   \(S_3=123\mid4\mid56\) or \(1\mid234\mid56\), the original
   right parent followed by \(S_3,S_4,S_{23}\) has price at most
   \(t\). For actual \(S_3=1\mid23\mid456\), change the parent
   to \(123\mid456\); its risk is at most
   \(R(1234)+R(S_3)\le2tU_2\), while the finer prices stay \(t\).
4. If \(S_4=1\mid2\mid345\mid6\) and
   \(S_3=1\mid2\mid3456\), use
   \(123\mid456;\ 1\mid23\mid456;\ 1\mid23\mid45\mid6;\ S_{23}\).
   Its coarse risk is at most \(R(1234)+R(S_3)\le2tU_2\).
   The new third and fourth risks are at most
   \(R(S_3)+d_{23}\le2tU_3\) and
   \(R(S_4)+d_{23}\le2tU_4\), respectively.
5. If \(S_4=12\mid3\mid45\mid6\) and
   \(S_3=12\mid3\mid456\), use the same output chain.
   The third and fourth changes are \(d_{23}-d_{12}\le d_{23}\).
   Its four prices are again at most \(2t,2t,2t,t\).
6. If \(S_4=1\mid23\mid45\mid6\) and
   \(S_3=1\mid23\mid456\), use parent \(123\mid456\) and
   the actual middle layers and \(S_{23}\). The prices are
   at most \(2t,t,t,t\).

All these comparisons use only ordering, refinement, total-risk
monotonicity and the stated budgets. No midpoint enters.
The exhaustive table records the proved routes:

| Actual \(S_4\) | All actual interval \(S_3\) coarsenings | Route |
|---|---|---|
| \(123\mid4\mid5\mid6\) | \(1234\mid5\mid6;\ 123\mid45\mid6;\ 123\mid4\mid56\) | Direct 1, all three |
| \(1\mid234\mid5\mid6\) | \(1234\mid5\mid6;\ 1\mid2345\mid6;\ 1\mid234\mid56\) | Direct 1, all three |
| \(1\mid2\mid345\mid6\) | \(12\mid345\mid6;\ 1\mid2345\mid6;\ 1\mid2\mid3456\) | New residual / new residual / direct 4 |
| \(1\mid2\mid3\mid456\) | \(12\mid3\mid456;\ 1\mid23\mid456;\ 1\mid2\mid3456\) | Direct 2, all three |
| \(12\mid3\mid45\mid6\) | \(123\mid45\mid6;\ 12\mid345\mid6;\ 12\mid3\mid456\) | New residual / new residual / direct 5 |
| \(1\mid23\mid45\mid6\) | \(123\mid45\mid6;\ 1\mid2345\mid6;\ 1\mid23\mid456\) | New residual / new residual / direct 6 |
| \(1\mid23\mid4\mid56\) | \(123\mid4\mid56;\ 1\mid234\mid56;\ 1\mid23\mid456\) | Direct 3, all three |

Section 6 gives \(\tau/T\le32\ell^{1/3}\) for every residual.
The direct cases give at most \(4\), and the affordable branch
gives \(6\ell^{1/4}\le32\ell^{1/3}\). This proves (3).
The finite enumeration is supported by the displayed risk
constructions, not used as a substitute for them.

## 8. Boundaries, dependencies, and scope

The explicit \(U_5>0\) assumption is retained throughout;
same-half cheap23 alone does not force it. All label-mass
inequalities admit zero coordinates. Under a coarse failure
used in (23), (25), or (27), the relevant coordinates are
strictly positive; if one is zero, that candidate already
contradicts the asserted failure.
No atom is split, no small fine-cell mass is assigned to a
parent, and no source-dependent denominator ratio is a constant.

The new arguments require only ordered means. For M9's
strict-mean formulation, fix original masses and perturb the
posteriors toward \(y_i=i/7\). Positive \(U_5\) persists locally.
All finite partition risks and normalized minima are continuous.
Choose a subsequence with the same nested interval witnesses;
their limits have the original budgets \(tU_3,tU_4\).
Compatible interval exactification only decreases risks.
This supplies the endpoint and tie version without imposing
midpoint constraints or preserving special certificates on
the approximating sources.

The only accepted proof inputs are the M9 adjacent witness
theorem and the M20 ordered three-aggregate entropy product.
The directional increment is verified locally in Section 2.1,
and the general flat-two mass bound is proved in Section 2.2.
The main proof does not use M14's half-dependent theorem,
the old M20 right-half cascade, M8's general square-root upper,
or any M15 auxiliary or lower-family calculation.

Detailed parallel notes are [affordable.md](affordable.md),
[crossing_four.md](crossing_four.md), and
[left_parent_half.md](left_parent_half.md).
Their initial half-based routes are preserved as development
history; the integrated proof uses the actual midpoint-free
comparisons above. No separate work is credited for the
already supplied \(x_3\ge1/2\) extension.

The completed conclusion concerns the actual right parent
\(1234\mid56\), matching \(12\mid34\mid56\), cheap23 and
positive \(U_5\). It supplies no matching right-class lower
bound. Nonmatching witnesses, the left parent with a same-half
cheap pair, and unrestricted general \(G_6\) remain outside.
The general known range stays \(cL^{1/3}\le G_6(\gamma)\le C\sqrt L\).

Numerical executions, training, parameter searches and old-source
recomputations are zero. Only the current round is written.
No external originality or actual neural-network quality,
scale or total-cost benefit is certified; no later task is started.
