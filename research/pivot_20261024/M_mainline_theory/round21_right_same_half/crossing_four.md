# M21: a midpoint-free closure of the costly-middle residuals

Pure analysis; numerical execution is zero. This note proves the
six specified residual interfaces under only
\[
 0\le x_1\le x_2\le x_3\le x_4\le x_5\le x_6\le1.
 \tag{1}
\]
The initial derivation used \(x_3\le1/2<x_4\), but the
coarse-cut bridge in the completed proof removes that hypothesis.
It does not apply a right-half baseline estimate to atom 3.
All original masses, true unrestricted flat minima, and full
deterministic at-most chain objectives are preserved.

## 1. Uniform certificates and conclusion

Let \(s\ge2\), \(v=U_5>0\), and assume
\[
 P_2=1234\mid56,\quad P_3=12\mid34\mid56,\quad
 R(P_k)\le sU_k,\quad \rho_{23}\le sv.
 \tag{2}
\]
Write \(H_0=\sum_iH_i\le v\),
\(\rho_E=H_0+d_E\), \(d_E=R(E)-\sum_{i\in E}H_i\),
\[
 \ell=1+\log(1/\gamma),\quad c_0=2\log2,\quad
 \lambda=U_4/v\ge1,\quad p=U_2/v,\quad q=r-1.
\]
The exact-five partition retaining only 23 is \(S_{23}\);
similarly \(S_{12},S_{34},S_{45}\).

For each of the following four actual \(s\)-budget interfaces,
\[
\begin{array}{c|c}
S_3&S_4\\ \hline
12\mid345\mid6&1\mid2\mid345\mid6\\
12\mid345\mid6&12\mid3\mid45\mid6\\
1\mid2345\mid6&1\mid23\mid45\mid6\\
123\mid45\mid6&1\mid23\mid45\mid6
\end{array}
\tag{3}
\]
we prove
\[
 \boxed{\tau\le16s\ell^{1/3}.}
 \tag{4}
\]
The two remaining interfaces in the six-interface list transfer
to the last two rows at threshold \(2s\), as recorded in Section 7.
They therefore satisfy \(\tau\le32s\ell^{1/3}\).
At \(s=t=2T\), the six residual bounds are at most
\(64T\ell^{1/3}\).

This is a residual-interface theorem. Coverage of the other
middle shapes and the affordable-middle branch is a separate
part of the whole-class argument.

## 2. Entropy tools at their exact hypotheses

For any group \(E\), let \(Y_E\) and \(Z_E\) denote its one- and
zero-label masses. The accepted M20 directional increment says,
for ordered disjoint aggregate groups \(A,B\),
\[
 J(A,B)\le\ell\min(Z_A,Y_B).
 \tag{5}
\]
Both groups are unions of original atoms, so their masses are
at least the original \(\gamma\). This statement has no midpoint
hypothesis. We use it only in the stated left-to-right order.

For nonnegative label masses define
\[
 F(a,b)=(a+b)\log(a+b)-a\log a-b\log b.
\]
It is increasing in each coordinate, and
\[
 F(a,b)\ge c_0\min(a,b).
 \tag{6}
\]
In particular, for disjoint subgroups \(A,B\subset E\),
\[
 R(E)\ge F(Z_A,Y_B).
 \tag{7}
\]
No minority interpretation is required for either coordinate
in (7).

The accepted M20 ordered three-aggregate product inequality,
applied to \(1,23,4\), gives
\[
 R(123)R(234)
 \le [H_1+R(23)+H_4]R(1234)
 \le sv\,R(1234)\le s^2vU_2.
 \tag{8}
\]
The aggregate means are ordered, with no midpoint condition
on the middle aggregate 23.

Only same-half groups receive a baseline-to-label-mass bound.
Partition the source at the midpoint into its left-half group
and right-half group, omitting an empty group if necessary.
Let \(M_{\min}\) be the sum of their minority-label masses.
The original-mass same-half entropy bound gives
\[
 U_2\le H_0+\ell M_{\min}\le v+\ell v/c_0,
 \qquad c_0M_{\min}\le H_0.
 \tag{10}
\]
This is an admissible at-most-two partition for any ordered
source. The cut need not be between 3 and 4, and neither
\(Z_{3456}\) nor \(Z_{456}\) is asserted to be a minority
mass in the general proof.

## 3. A general candidate and the large-\(\lambda\) exit

By (8), choose \(E=123\) or \(234\) with
\[
 R(E)\le s\sqrt{vU_2},\qquad
 \rho_E\le v+s\sqrt{vU_2}.
\]
Use the appropriate compatible chain
\[
\begin{split}
P_2&\to123\mid4\mid56\to123\mid4\mid5\mid6\to S_{23},\\
\text{or}\quad
P_2&\to1\mid234\mid56\to1\mid234\mid5\mid6\to S_{23}.
\end{split}
\tag{11}
\]
Its third risk is \(\rho_E+d_{56}\), with
\(d_{56}\le R(P_3)\le sU_3\).
All four ratios are therefore at most
\(s+\rho_E/U_4\), proving
\[
 \frac{\tau}{s}\le
 1+\frac1{s\lambda}+\frac{\sqrt p}{\lambda}.
 \tag{12}
\]
If \(r\ge16\) and \(\tau>rs\), it follows that
\[
 p>(r-2)^2\lambda^2.
 \tag{13}
\]
Thus, by (10), whenever \(\lambda\ge r\),
\[
 \ell>c_0\bigl((r-2)^2r^2-1\bigr)>r^3/128.
 \tag{14}
\]
We will use the complementary case \(\lambda<r\) only for
the two matching-\(S_3\) rows of (3). The nonmatching rows do
not require this split.

## 4. Shared full-chain failures and product consequences

Throughout the remainder assume \(r\ge16\) and \(\tau>rs\).

### 4.1 The common \(Q_4^C\) replacement

Let
\[
 Q_4^C=1\mid23\mid45\mid6.
\]
For either of the first two actual fourth layers in (3),
\[
 R(Q_4^C)\le R(S_4)+d_{23}\le2sU_4.
 \tag{15}
\]
For the last two rows, it is the given fourth layer and has
the better \(sU_4\) budget. Also, for all four rows,
\[
 R(45)+H_6\le R(S_4)\le sU_4.
 \tag{16}
\]

The chain
\[
 123\mid456\to1\mid23\mid456\to Q_4^C\to S_{23}
 \tag{17}
\]
gives the inherited no-midpoint failure consequence
\[
 D=R(456)>q sU_3.
 \tag{18}
\]
Indeed, if \(D\le q sU_3\), the four ratios in (17) are at
most \(rs,rs,2s,s\), using \(R(123)\le R(1234)\le sU_2\).

### 4.2 Obtaining the expensive 56 gap

For the first two rows suppose \(\lambda<r\).
The triple fourth layer gives \(\rho_{34}\le sU_4\); the pair
fourth layer gives \(\rho_{12}\le sU_4\). Thus respectively use
\[
\begin{split}
P_2&\to P_3\to1\mid2\mid34\mid56\to S_{34},\\
P_2&\to P_3\to12\mid3\mid4\mid56\to S_{12}.
\end{split}
\tag{19}
\]
The fine risk is at most \(sU_4=s\lambda v<rsv\).
The fourth risk is at most \(sU_4+d_{56}\).
Failure therefore implies \(d_{56}>q sU_4\).

For \(S_3=123|45|6\) or \(1|2345|6\), move atom 5 from its
current third-layer cell into singleton 6. This produces,
respectively,
\[
 Q_3=123\mid4\mid56,\qquad Q_3=1\mid234\mid56.
\]
The risk increase is at most \(d_{56}\le sU_3\), so
\(R(Q_3)\le2sU_3\). Attach these to the original \(P_2\),
then use \(Q_4=1|23|4|56\), of risk \(\rho_{23}+d_{56}\),
and \(S_{23}\). If \(d_{56}\le q sU_4\), all four ratios
are at most \(s,2s,rs,s\), contradicting failure.
Consequently, for all applicable rows,
\[
 d_{56}>q sU_4,\qquad U_3>qU_4.
 \tag{20}
\]

### 4.3 The two triple tests

If either \(\rho_{123}\) or \(\rho_{234}\) were at most
\(rsU_4\), the corresponding chain (11) would have third risk
\[
 \rho_E+d_{56}\le rsU_4+sU_3
 <(1+r/q)sU_3<3sU_3\le rsU_3.
\]
All its other ratios would also be at most \(rs\).
Thus (20) and full failure imply
\[
 R(123),R(234)>
 rsU_4-v\ge q sU_4.
 \tag{21}
\]
The product (8) consequently gives
\[
 p>q^2\lambda^2.
 \tag{22}
\]

## 5. The new directional coarse-to-middle obstruction

This is the new replacement for the invalid right-half
\(3456\) cascade.

### 5.1 Central actual third layer

Suppose \(S_3=1|2345|6\) with its actual \(Q_4^C\).
Both \(1|23456\) and \(12345|6\) are compatible coarse
ancestors. Their three finer ratios are at most \(s\), so
both coarse risks must exceed \(rsU_2\).

Compare each with the actual old \(P_2=1234|56\):
\[
\begin{split}
 R(1|23456)-R(P_2)&\le J(234,56)\le\ell Z_{234},\\
 R(12345|6)-R(P_2)&\le J(1234,5)\le\ell Y_5.
\end{split}
\tag{23}
\]
The first inequality uses
\(R(1234)\ge H_1+R(234)\); the second uses
\(R(56)\ge H_5+H_6\).
Since \(R(P_2)\le sU_2\), both
\(Z_{234}\) and \(Y_5\) exceed \(q sU_2/\ell\).
Equations (6)--(7) and the actual middle budget give
\[
 sU_3\ge R(2345)
 \ge F(Z_{234},Y_5)>c_0q sU_2/\ell.
\]
Therefore
\[
 \boxed{\ell>c_0q\,U_2/U_3.}
 \tag{24}
\]

### 5.2 Matching-triple actual third layer

Suppose \(S_3=12|345|6\), with either first-row or second-row
actual \(S_4\), and \(\lambda<r\).
The fine partition \(S_{45}\) refines either \(S_4\), with
\(\rho_{45}\le sU_4<rsv\).
Consequently the two actual chains
\[
 (12|3456)\to S_3\to S_4\to S_{45},\qquad
 (12345|6)\to S_3\to S_4\to S_{45}
 \tag{25}
\]
force both coarse risks above \(rsU_2\).
Their differences from \(P_2\) obey
\[
\begin{split}
 R(12|3456)-R(P_2)&\le J(34,56)\le\ell Z_{34},\\
 R(12345|6)-R(P_2)&\le J(1234,5)\le\ell Y_5.
\end{split}
\tag{26}
\]
For the first comparison use
\(R(1234)\ge R(12)+R(34)\).
Now
\[
 sU_3\ge R(345)\ge F(Z_{34},Y_5)
 >c_0q sU_2/\ell.
\]
This proves (24) also for both matching-third-layer rows.

The labels \(Z_{234}\) and \(Z_{34}\) in these arguments can be
large. They are never bounded by \(H_0/c_0\). Instead, their
simultaneous lower bounds with \(Y_5\) are paid by the actual
crossing middle cell \(2345\) or \(345\). In particular, atom 3
has not been relabeled as a right-half minority.

The strict coarse-failure inequalities force both displayed
label coordinates to be positive. Thus no division or
logarithm at zero is hidden in (24); if one coordinate is
zero, the corresponding candidate coarse chain already
precludes the assumed failure.

## 6. Closing the four base interfaces

For the first two rows take \(\lambda<r\); their
\(\lambda\ge r\) cases were settled by (14).
For the central row, (20)--(24) apply without a
\(\lambda\) restriction.

If
\[
 R(123)>q sU_3,
\]
combine this with the second inequality in (21) and (8):
\[
 \frac{U_2}{U_3}>q^2\lambda.
\]
Equation (24) yields
\[
 \ell>c_0q^3\lambda>r^3/128.
 \tag{27}
\]

Otherwise \(R(123)\le q sU_3\). Use the changed third layer
\[
 Q'_3=123\mid45\mid6.
\]
Equations (15)--(16) show that
\[
 R(Q'_3)\le q sU_3+sU_4\le rsU_3,\qquad
 R(Q_4^C)\le2sU_4.
\]
Test both chains
\[
 (123\mid456)\to Q'_3\to Q_4^C\to S_{23},
 \qquad
 (12345\mid6)\to Q'_3\to Q_4^C\to S_{23}.
 \tag{28}
\]
Both are compatible and have their three finer ratios at
most \(rs\). Thus both coarse risks exceed \(rsU_2\).
Their differences from the original actual right parent obey
\[
 \begin{split}
 R(123|456)-R(P_2)&\le J(4,56)\le\ell Z_4,\\
 R(12345|6)-R(P_2)&\le J(1234,5)\le\ell Y_5.
 \end{split}
 \tag{29}
\]
For the first comparison, use
\(R(1234)\ge R(123)+H_4\); the second was used in (23).
Consequently \(Z_4,Y_5>q sU_2/\ell\). The actual
fourth-layer budget (16), coordinate monotonicity of \(F\),
and (6) give
\[
 sU_4\ge R(45)\ge F(Z_4,Y_5)>
 c_0q sU_2/\ell,
 \qquad
 \boxed{\ell>c_0q\,U_2/U_4.}
 \tag{30}
\]
Using the general candidate consequence (13), this yields
\[
 \ell>c_0q(r-2)^2\lambda>r^3/128.
 \tag{31}
\]
For \(r\ge16\), \(q\ge r/2\), \(r-2\ge r/2\), and
\(\lambda\ge1\), the relaxed lower bound \(r^3/8\) already
suffices. This argument uses directional label masses and
the actual pair-45 risk, with no same-half hypothesis.

For the last row \(S_3=123|45|6\), the actual third layer
itself is \(Q'_3\), at the stronger budget \(sU_3\).
Both coarse candidates in (28) therefore attach to its
actual \(S_3,S_4,S_{23}\). The same (29)--(31) argument
closes that row directly. It does not need (20)--(22).

We have proved for every base row that
\[
 r\ge16,\quad \tau>rs
 \quad\Longrightarrow\quad \ell>r^3/128.
\]
Taking \(r=16\ell^{1/3}\) proves (4).

## 7. The remaining two exact transfers and scope

For
\[
 S_3=1|2345|6,\quad S_4=1|2|345|6,
\]
replace \(S_4\) by \(Q_4^C\). It still refines the actual
\(S_3\), and (15) gives risk at most \(2sU_4\).
This is the central base row at the uniform threshold
\(s'=2s\).

For
\[
 S_3=123|45|6,\quad S_4=12|3|45|6,
\]
the same replacement has exact risk difference
\(d_{23}-d_{12}\le sv\) and refines this actual \(S_3\).
This is the last base row at threshold \(s'=2s\).

All other original certificates hold at the larger uniform
threshold without changing \(U_k\) or the actual \(T\).
Applying (4) therefore gives \(\tau\le32s\ell^{1/3}\)
for each transferred row. No source-dependent ratio has
been absorbed into a constant.

The proof certifies the six costly-middle residuals under
(1)--(2), with no midpoint restriction, including posterior
ties and endpoints. The originally assigned
\(x_3\le1/2<x_4\) case is a special case.
It does not supply a lower family or sharp order,
does not assert whole-class coverage on its own, and does
not revisit any earlier source family or accepted proof.

### 7.1 Original-threshold strengthening in the main proof

The two transfers above are valid conservative interfaces.
THEORY.md keeps the original s for all six: the actual third
risk stays at most sU3, the constructed Q4C costs at most
2sU4, and the separate original pair budget rho45<=sU4
is retained. Every test has r>=16, so the fourth price2s
already fits rs. Central ancestor tests use finer prices
s,2s,s; changed-third tests use at mostrs,2s,s. The5->6
repair does not require the original fourth layer.
Thus these two rows also satisfy tau<=16s ell^(1/3),
with no change to T or any denominator. The integrated
whole-class upper is32T ell^(1/3); the affordable branch
has its separately proved stronger fourth-root estimate.

