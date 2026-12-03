# M24: the central configuration has a midpoint-free cubic upper bound

## 1. Result and original model

The frozen actual central configuration satisfies
\[
 \boxed{\tau/T\le32[1+\log(1/\gamma)]^{1/3}.}              \tag{1}
\]
No midpoint condition is needed. This is an upper bound only;
no matching lower family for the central configuration is asserted.
The other two M22 residual interfaces and general \(G_6\) remain
outside this result.

Keep the six original indivisible atoms, \(m_i\ge\gamma>0\),
\(\sum_i m_i=1\), and \(0\le x_1\le\cdots\le x_6\le1\).
For a nonempty original group,
\[
 R(E)=M_Eh(x_E),\quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,
 \quad J(A,B)=R(A\cup B)-R(A)-R(B).
\]
Logs are natural. All risks are TOTAL risks. The \(U_k\) are
the true unrestricted deterministic at-most flat minima,
including noncontiguous partitions. Write
\[
 v=U_5>0,\quad L=\log(1/\gamma),\quad\ell=1+L,\quad
 c_0=2\log2,\quad p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v.
\]
Thus \(p\ge u\ge\lambda\ge1\) and \(H_0\le v\).
For a pair \(e\), \(\rho_e=H_0+d_e\), where \(d_e\) is its
merge gap; \(S_e\) denotes its exact five-cell partition.
Also \(\rho_{345}=H_0+R(345)-H_3-H_4-H_5\).

At any common actual threshold \(s\ge2\), assume
\[
\begin{gathered}
 P_2=12|3456,\quad P_3=12|34|56,\qquad R(P_k)\le sU_k,\\
 S_3=1|2345|6,\quad S_4=1|23|45|6,\qquad R(S_k)\le sU_k,\\
 \rho_{23}\le sv .
\end{gathered}                                           \tag{2}
\]
We prove
\[
                         \tau\le16s\ell^{1/3}.           \tag{3}
\]
At the original actual threshold \(s=t=2T\), this gives (1).
The benchmark \(T=\max(\tau_{23},\tau_{34},\tau_{45})\)
is the original same-source adjacent benchmark; it is not
redefined by the common witness threshold.

## 2. Accepted inputs at their stated scales

We reuse M20's ordered three-aggregate entropy product:
\[
 R(AB)R(BC)\le[R(A)+R(B)+R(C)]R(ABC)                    \tag{4}
\]
for aggregates with ordered means. M21 supplies the original-union
directional bound
\[
 J(A,B)\le\ell\min(Z_A,Y_B)\quad(x_A\le x_B),             \tag{5}
\]
where \(Y,Z\) are one- and zero-label masses, and the true-flat bound
\[
                              p\le1+\ell/c_0.           \tag{6}
\]
For homogeneous binary entropy
\[
 F(a,b)=(a+b)\log(a+b)-a\log a-b\log b,
\]
coordinate monotonicity gives
\(\rho_{23}\ge F(Z_2,Y_3)\ge c_0\min(Z_2,Y_3)\).
All these accepted inequalities permit tied means and endpoints.

Fix \(r\ge16\), put \(q=r-1\), and suppose \(\tau>rs\).
The actual fourth layer supplies \(\rho_{45}\le sU_4\).
Consequently M22's internal-pair theorem gives
\[
                              p>(r-2)^2.                \tag{7}
\]
For this same central interface, the already accepted changed-third
and coarse-ancestor tests give
\[
 \ell>c_0(r-2)u,\qquad
 \ell Z_2>qsU_2.                                       \tag{8}
\]
The finite M22 central result closes the ranges
\(\lambda\ge r\) or \(u/\lambda\le r\): failure in either
range already gives \(\ell>r^3/128\).
These are accepted threshold implications, not additional
source assumptions. No old half-domain proof is rerun.

For clarity, the second statement follows by applying the original
345 product to select a fine pair for the actual chain
\(P_2\to12|345|6\to1|2|345|6\to S_{34}\) or \(S_{45}\).
Its first three prices are bounded by \(s,2s,su/\lambda\).
If \(u/\lambda\le r\) and \(u\le(r-2)^2\), the selected fine
risk is at most \(v+\sqrt{su}\,v\le rsv\), contradicting
failure. If \(\lambda\ge r\) and \(u/\lambda>r\), then
\(u>r^2\). Equation (8) closes both alternatives.
This records only the accepted finite interface.

We therefore need only analyze \(\lambda<r\).
Our new proof in that range does not require the further
restriction \(u/\lambda>r\).

## 3. Compatible coarse and third layers force a large right tail

Write
\[
 B=R(123),\qquad D=R(456),\qquad G=R(3456).
\]
The actual parent gives \(D\le G\le sU_2\).

If \(B>qsU_2\), then
\[
 J(12,3)=B-R(12)-H_3>(r-2)sU_2,
\]
because \(R(12)+H_3\le R(P_3)\le sU_3\le sU_2\).
Equation (5), the coarse \(Z_2\) failure in (8), and cheap23
give
\[
 \ell>c_0(r-2)p>c_0(r-2)^3>r^3/128.                    \tag{9}
\]
This is already a cubic obstruction.

Otherwise \(B\le qsU_2\). Test the actual full chain
\[
 123|456\ \longrightarrow\ 1|23|456\
 \longrightarrow\ 1|23|45|6\ \longrightarrow\ S_{23}.    \tag{10}
\]
The original central \(S_4\) refines the newly chosen third
layer, so all four levels are compatible. The coarse risk
is at most \(qsU_2+D\le rsU_2\).
The third risk is
\[
 H_1+R(23)+D\le\rho_{23}+D\le sv+D.
\]
If \(D\le qsU_3\), its price is at most \(rs\);
the fourth and fifth prices remain at most \(s\).
Thus, unless (9) already closes the argument, failure forces
\[
                               D>qsU_3.                 \tag{11}
\]
This is the finite M23-style dichotomy applied to the
current central fourth witness. No incompatible original
third layer is attached to cut3.

## 4. A second actual chain forces a large 345 cell

Now use \(\lambda<r\). The exact chain
\[
 P_2\ \longrightarrow\ 12|345|6\
 \longrightarrow\ 1|2|345|6\ \longrightarrow\ S_{45}     \tag{12}
\]
has coarse price at most \(s\). Its third risk obeys
\[
 R(12|345|6)
 \le R(S_3)+d_{12}\le2sU_3.
\]
The first inequality follows from
\(R(2345)\ge H_2+R(345)\).
Its fine risk is \(\rho_{45}\le sU_4<rsv\).
Therefore the only layer of (12) that can explain
\(\tau>rs\) is its fourth layer:
\[
                             \rho_{345}>rsU_4.          \tag{13}
\]
The outside intrinsic entropy is at most \(H_0\le v\).
Hence the raw cell risk satisfies
\[
 E:=R(345)\ge\rho_{345}-v>rsU_4-v\ge qsU_4.             \tag{14}
\]
This conversion retains the TOTAL baseline. It does not
identify \(\rho_{345}\) with \(R(345)\).

An elementary full matching chain also gives the useful
failure necessity \(u>r\). For example,
\[
 P_2\to P_3\to12|34|5|6\to S_{12}
\]
has prices at most \(s,s,sU_3/U_4,sU_3/v\), hence at most
\(su\). Thus
\[
                          \tau>rs\ \Longrightarrow\ u>r.
                                                               \tag{15}
\]
This avoids turning the threshold-dependent M22 residual
range into an unqualified source-class hypothesis.

## 5. New central product: the 45 budget pays the correct input entropy

Apply (4) to the three ordered aggregates
\[
                           A=3,\quad B=45,\quad C=6.
\]
Their means are ordered even when original posteriors are
tied. Their merged cell is the actual parent cell 3456.
Their intrinsic TOTAL input entropy is
\[
 H_* = H_3+R(45)+H_6
       \le \rho_{45}\le R(S_4)\le sU_4.                 \tag{16}
\]
In particular, this input is paid at \(U_4\), not \(U_3\).
No estimate on the entropy or minority mass of 456 is needed.

The selected product inequality is exactly
\[
                    R(345)R(456)\le H_*R(3456)
                                      \le sU_4G.        \tag{17}
\]
Both factors on the left now have justified lower bounds
from different tested **complete** chains, (11) and (14).
Combining these bounds with the upper bound (17) gives
\[
 q^2s^2U_4U_3<ED\le sU_4G,
 \qquad G>q^2sU_3.
\]
Finally \(G\le sU_2\) from the actual left parent implies
\[
                        \boxed{p>q^2u>q^2r.}           \tag{18}
\]
This is the new cubic coarse-risk amplification. It is
valid without any midpoint assumptions.

There is no reversal of a product upper bound here:
both \(E\) and \(D\) were first forced large by explicitly
listed legal chains. Since \(U_4>0\), the cancellation in
(18) is legitimate. The \(U_4\) normalization in (16) is
what makes the cancellation give \(p>q^2u\), rather than
a bound with an uncontrolled \(U_3/U_4\) factor.

## 6. Finite conclusion and exact scope

Equation (6) and (18) yield
\[
                 \ell>c_0(q^2r-1)>r^3/128
 \qquad(r\ge16).                                       \tag{19}
\]
For the loose constant, \(q\ge r/2\), \(c_0>1\) suffice.
Every excluded range and the large-\(B\) branch had the
same relaxed cubic obstruction. Thus
\[
                 \tau>rs,\ r\ge16
                 \quad\Longrightarrow\quad\ell>r^3/128.
\]
Take \(r=16\ell^{1/3}\). Failure would force
\(\ell>32\ell\), an impossibility, proving (3) and (1).

The proof divides only by the positive original risk
denominators and \(sU_4\); it never divides by a label mass.
All zero-label and pure-posterior cases are therefore covered
by the continuous accepted entropy inequalities. All output
cells are original-state unions, and each displayed chain is
exact and nested, hence admissible for the unrestricted at-most
objective. No source atom is split.

The finite direct half-domain and second-crossing transfers
requested in QUESTION.md are checked in [direct_exits.md](direct_exits.md).
They are valid deductions, but the new product proof makes
them unnecessary for closing the central configuration.
The independent derivations and the completed portion of
the proposed 56-anchor route remain in
[tail56_anchor.md](tail56_anchor.md) and
[alternative_chains.md](alternative_chains.md).

The main new result is (16)--(18) combined with the actual
chain failures. No original M15 lower membership is used.
The affordable left class and the crossing-triple residual
remain outside this task, as do the full left class and
general \(G_6\). No external originality or actual neural
quality/scale/total-cost benefit is certified.
Scientific numerical executions and runtime: zero.
