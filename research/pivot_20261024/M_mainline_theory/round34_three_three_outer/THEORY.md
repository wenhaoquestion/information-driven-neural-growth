# M34: the three-plus-three parent and outer-singleton third

## 1. Model and theorem

There are six indivisible original atoms with \(m_i\ge\gamma>0\),
\(\sum_i m_i=1\), and \(0\le x_1\le\cdots\le x_6\le1\).
Endpoints and ties are allowed. Natural-log Shannon TOTAL risk is
\[
 R(A)=M_Ah(x_A),\quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,\quad
 d_A=R(A)-\sum_{i\in A}H_i,\quad \rho_A=H_0+d_A.
 \tag{1}
\]
Partition risk is the sum over its cells.
Write \(J(A,B)=R(AB)-R(A)-R(B)\ge0\) for disjoint cells.
The exact five-cell partition retaining only adjacent pair \(e\)
is \(S_e\), of risk \(\rho_e\).

Every \(U_k\) is the same original source's unrestricted deterministic
at-most \(k\)-cell flat optimum, including noncontiguous partitions.
The full price \(\tau\) minimizes the largest original normalized
risk over ONE nested at-most \(2,3,4,5\) chain. Let
\[
 v=U_5>0,\quad H_0\le v,\quad \ell=1+\log(1/\gamma),\quad c_0=2\log2>1,
 \quad p=U_2/v\ge u=U_3/v\ge\lambda=U_4/v\ge1.
 \tag{2}
\]
Keep the original benchmark
\[
 T=\max(\tau_{23},\tau_{34},\tau_{45}),\qquad t=2T.
 \tag{3}
\]
It is not a supplied certificate price; \(T\ge1\).

**Main theorem.** If the actual nested certificates
\[
 P_2=123|456,\qquad P_3=123|45|6
 \tag{4}
\]
have risks at most \(tU_2,tU_3\), then
\[
 \boxed{\tau/T\le32\ell^{1/3}.}
 \tag{5}
\]
For common \(s\ge2T\) and actual budgets \(sU_2,sU_3\), the
conclusion is \(\tau\le16s\ell^{1/3}\).

We prove a stronger explicit-input statement: for any \(s\ge2\),
assume (4) has those actual \(sU_k\) budgets and there is an ACTUAL
nested exact interval bottom edge
\[
 Q_5\text{ refines }Q_4,\qquad R(Q_4)\le sU_4,\quad R(Q_5)\le sv.
 \tag{6}
\]
Then
\[
 \boxed{\tau\le16s\ell^{1/3}.}
 \tag{7}
\]
The bottom edge is an extra hypothesis at arbitrary \(s\), supplied
by true \(T\) when \(s\ge2T\). No independent low 3/4 edge is needed.
There is no midpoint, prescribed cheap pair or affordable original
fourth-refinement hypothesis.

## 2. Accepted tools, guard and finite fourth-layer cover

Let \(Y_A=\sum_{i\in A}m_ix_i\) and
\(Z_A=\sum_{i\in A}m_i(1-x_i)\). We use the accepted
[M20 ordered product](../round20_right_matching_class/product_bridge.md),
[M21 directional, coordinate and true-flat-two bounds](../round21_right_same_half/THEORY.md),
and [M12 guard](../round12_normalized_upper/THEORY.md):
\[
 \begin{gathered}
 R(AB)R(BC)\le[R(A)+R(B)+R(C)]R(ABC)\quad(x_A\le x_B\le x_C),\\
 J(A,B)\le\ell\min(Z_A,Y_B)\quad(x_A\le x_B),\\
 R(E)\ge c_0\min(Z_A,Y_B)\quad(A,B\subseteq E\text{ disjoint}),
 \qquad p\le1+\ell/c_0,\\
 \min\{R(12),R(23)\}\le5\sqrt{(H_1+H_2+H_3)R(123)}.
 \end{gathered}
 \tag{8}
\]
All groups retain original masses; every directional group has mass
at least \(\gamma\). No common-half condition is used.

The complete original chain
\[
 P_2\to P_3\to1|23|45|6\to S_{45}
 \tag{9}
\]
gives \(\tau\le su\), with its fifth price at most \(su\), not
necessarily \(s\). The guard chooses \(a=12\) or23; keep \(P_2,P_3\),
use fourth \(12|3|45|6\) or \(1|23|45|6\), and append \(S_a\).
Thus another complete chain gives
\[
 \tau\le\max\{s,su/\lambda,1+5\sqrt{su}\}.
 \tag{10}
\]
Fix for the proof
\[
 r\ge16,\qquad q=r-1,\qquad \tau>rs.
 \tag{11}
\]
Then \(u>r\). If \(\lambda>r\), (10) implies either \(u>r\lambda>r^2\),
or
\[
 u>(rs-1)^2/(25s)\ge r^2s/100\ge r^2/50.
 \tag{12}
\]
Hence always \(p\ge u>r^2/50\) in that large-\(\lambda\) failure.

Six of the ten exact interval fourth shapes refine \(P_2\);
the accepted [M9 common-3+3-parent exchange](../round9_adjacent_composition/threshold_sets.md)
gives price at most \(2s\) for those. The four remaining shapes are:

| Actual \(Q_4\) | Actual \(Q_5\) | Third \(V\) retaining the actual bottom edge |
| --- | --- | --- |
| \(B=1\mid234\mid5\mid6\) | \(S_{23},S_{34}\) | \(1\mid234\mid56\) |
| \(C=1\mid2\mid345\mid6\) | \(S_{34},S_{45}\) | \(12\mid345\mid6\) |
| \(D=12\mid34\mid5\mid6\) | \(S_{12},S_{34}\) | \(12\mid34\mid56\) |
| \(J=1\mid2\mid34\mid56\) | \(S_{34},S_{56}\) | \(12\mid34\mid56\) |

For C/J, \(R(V)=R(Q_4)+d_{12}\le sU_4+sU_3\le2sU_3\).
For B/D, only \(R(V)=R(Q_4)+d_{56}\) is initially known:
we do NOT assign \(d_{56}\) an original \(U_3\) budget.

## 3. Coarse failure bounds only after the third is paid

Each of the following coarse choices, followed by its row's
\(V,Q_4,Q_5\), forms a separate complete chain. The exact
differences below are all relative to original \(P_2\):

| Row | First coarse and difference | Second coarse and difference |
| --- | --- | --- |
| B | \(1234\mid56:\ J(123,4)-J(4,56)\le\ell Y_4\) | \(1\mid23456:\ J(23,456)-J(1,23)\le\ell Z_{23}\) |
| C | \(12\mid3456:\ J(3,456)-J(12,3)\le\ell Z_3\) | \(12345\mid6:\ J(123,45)-J(45,6)\le\ell Y_{45}\) |
| D/J | \(12\mid3456:\ J(3,456)-J(12,3)\le\ell Z_3\) | \(1234\mid56:\ J(123,4)-J(4,56)\le\ell Y_4\) |

When \(R(V)\le rsU_3\), failure (11) forces both coarse risks
above \(rsU_2\). The actual controlling cells \(234,345,34\)
have risk at most \(sU_4\), and pay their indicated two coordinates.
Only under that paid-third premise do we obtain
\[
 \ell>c_0q\,p/\lambda.
 \tag{13}
\]
For D/J with actual cheap34, the same premise gives
\(\ell>c_0q p\). The weak bound is always available for C/J,
and the strong bound for J with actual cheap34. For B/D the
corresponding bound is available in the branch
\[
 d_{56}\le qsU_3,
 \tag{14}
\]
since \(R(V)\le sU_4+qsU_3\le rsU_3\).
The B/D coarse bound is never used below outside a proved
third-layer budget.

## 4. Tested left internal pairs: low tail pays the third, high tail pays the proof

Take actual row B with \(e=23\), or actual row D with \(e=12\).
Assume only
\[
 \rho_e\le sU_4,\qquad \rho_e\le rsv.
 \tag{15}
\]
The first always follows from refinement of that actual \(Q_4\);
the second is an \(rs\) fifth-layer TEST, not a fixed-\(s\) certificate.
Let \(L_{12}=12|3,\ L_{23}=1|23\).

The complete chain \(P_2\to P_3\to L_e|45|6\to S_e\)
has fourth risk \(\rho_e+d_{45}\), with its other three layers paid.
Failure therefore gives \(d_{45}>qsU_4\).
If \(d_{56}\le qsU_4\), the OTHER complete chain
\[
 P_2\to P^{\rm in}_3=123|4|56\to L_e|4|56\to S_e
 \tag{16}
\]
would also be paid:
\[
 R(P^{\rm in}_3)=R(P_3)+d_{56}-d_{45}\le sU_3+qsU_4\le rsU_3,
 \quad R(L_e|4|56)=\rho_e+d_{56}\le rsU_4.
 \tag{17}
\]
Consequently \(d_{56}>qsU_4\) as well.
The product inside the three ORIGINAL tail atoms gives
\[
 R(45)R(56)\le(H_4+H_5+H_6)R(456)\le v\,sU_2.
 \tag{18}
\]
Thus
\[
 p>q^2s\lambda^2.
 \tag{19}
\]
This alone is not yet a B/D conclusion, since their third might
be unaffordable. The following split supplies the missing step.

If (14) holds, the third and both complete coarse tests are paid
as in Section 3. Now, and only now, (13) and (19) give
\[
 \ell>c_0q^3s\lambda>r^3/8.
 \tag{20}
\]
If instead \(d_{56}>qsU_3\), use it as an additional lower factor
in the SAME legitimate product (18), together with \(d_{45}>qsU_4\):
\[
 p>q^2s\lambda u>r^3/2,\qquad
 \ell\ge c_0(p-1)>r^3/8.
 \tag{21}
\]
Here \(u>r,\ q\ge r/2,\ s\ge2,\lambda\ge1\).
The high-tail branch uses no unpriced B/D third or coarse bound.
Equations (20)--(21) close every B/D case satisfying (15).

## 5. Tested right internal pairs and a finite direct J application

For actual C take \(e=45\); for actual J take \(e=56\).
Assume \(\rho_e\le sU_4\) and \(\rho_e\le rsv\).
For45, retain original \(P_3\). For56, the actual test budget gives
\[
 R(P^{\rm in}_3)\le R(P_3)+d_{56}\le sU_3+sU_4\le2sU_3.
 \tag{22}
\]
Use each of the left splits \(12|3,\ 1|23\) in the chosen third,
then append \(S_e\). The complete chains have fourth risks
\(\rho_e+d_{12}\) and \(\rho_e+d_{23}\); their other layers are
priced at most \(s,2s,rs\). Failure forces both
\(d_{12},d_{23}>qsU_4\). The original123 product gives
\[
 R(12)R(23)\le(H_1+H_2+H_3)R(123)\le v\,sU_3,
 \quad u>q^2s\lambda^2.
 \tag{23}
\]
C/J already have their row's third at \(2sU_3\), so (13) is
available and (23) yields \(\ell>c_0q^3s\lambda>r^3/8\).

This closes actual45 in C and actual56 in J for all \(\lambda\).
It also covers their cheap34 cases when \(\lambda\le r\), because
the internal pair satisfies \(\rho_e\le sU_4\le rsv\).
For J with actual cheap34 and \(\lambda>r\), its paid third in
Section 2 and actual \(R(34)\le sv\) give the strong version of
(13), so the guard gives
\[
 \ell>c_0q p\ge c_0q u>c_0q r^2/50>r^3/100>r^3/128.
 \tag{24}
\]
Thus all J edges have the same \(16s\) local bound.
This is only a finite application of the explicit right-pair
test just proved. The already-known M33 transfer at \(a=2s\)
would instead give \(32s\) for J; we do not count that old exit
or this bookkeeping application as a separate scientific result.

## 6. New cheap34 upper-layer repair for D and B

The following four EXACT differences simultaneously control a
coarse and a third layer in the same direction:
\[
 \begin{array}{ll}
 R(12|3456)-R(P_2)=J(3,456)-J(12,3)&\le\ell Z_3,\\
 R(12|345|6)-R(P_3)=J(3,45)-J(12,3)&\le\ell Z_3,\\
 R(1234|56)-R(P_2)=J(123,4)-J(4,56)&\le\ell Y_4,\\
 R(1234|5|6)-R(P_3)=J(123,4)-d_{45}&\le\ell Y_4.
 \end{array}
 \tag{25}
\]
All directional groups are ordered. No \(U_3\) budget for56,
345 or1234 is inserted into these differences.

### 6.1 Actual D and cheap34: a bound without any tail condition

Both of these are complete chains retaining the actual D bottom:
\[
 \begin{split}
 12|3456&\to12|345|6\to D\to S_{34},\\
 1234|56&\to1234|5|6\to D\to S_{34}.
 \end{split}
 \tag{26}
\]
Actual cheap34 gives \(\min(Z_3,Y_4)\le sv/c_0\).
Choose the smaller coordinate's ENTIRE chain. Its coarse and
third prices are at most \(s+\ell sv/(c_0U_2)\) and
\(s+\ell sv/(c_0U_3)\), while its lower prices are at most \(s\).
Thus the new direct bound is
\[
 \boxed{\tau/s\le1+\ell/(c_0u).}
 \tag{27}
\]
There is no assumption on \(d_{56}\) here.
For actual D cheap34 with \(\lambda>r\), failure gives
\(\ell>c_0q u\), and (12) yields the cubic consequence (24).
For \(\lambda\le r\), tested12 already closes D by Section 4.

### 6.2 Actual B and cheap34: one actual and one tested fourth

If \(\rho_{23}\le rsv\), Section 4 already closes B.
Otherwise \(\rho_{23}>rsv\), which implies \(\lambda>r\) because
\(\rho_{23}\le R(B)\le sU_4\). The guard (12) applies.

If \(d_{12}\le qsU_4\), construct test fourth
\[
 D'=12|34|5|6,\qquad R(D')=\rho_{34}+d_{12}\le rsU_4.
 \tag{28}
\]
Use the two complete chains
\[
 \begin{split}
 12|3456&\to12|345|6\to D'\to S_{34},\\
 1234|56&\to1234|5|6\to B\to S_{34}.
 \end{split}
 \tag{29}
\]
The first has its tested fourth at \(rs\); the second retains
actual B. By (25), if \(\ell Z_3\le qsU_3\) or
\(\ell Y_4\le qsU_3\), the corresponding complete chain would
have ALL four prices at most \(rs\), using \(U_3\le U_2\).
Failure forces both coordinates above \(qsU_3/\ell\).
Actual cheap34 therefore gives \(\ell>c_0q u\); (12) closes it.
This route never needs to merge56 into B's third.

If instead \(d_{12}>qsU_4\), then
\[
 R(12)>qs\lambda v,\qquad R(23)>(rs-1)v
 \tag{30}
\]
by \(\rho_{23}\le v+R(23)\). The original123 product gives
\[
 u>q\lambda(rs-1)>r^3/2,\qquad
 \ell\ge c_0(p-1)\ge c_0(u-1)>r^3/8.
 \tag{31}
\]
This closes all B cheap34 cases. The separately recorded
high/low-tail alternative in [b_branch.md](b_branch.md), which
reserves two \(U_3\) budget slots, is valid but not used here.

## 7. Cheap34 in C: retain the negative increment before paying matching

Section 5 covers C whenever \(\rho_{45}\le rsv\).
The only remaining C case has
\[
 \rho_{34}\le sv,\qquad \rho_{45}>rsv,\qquad \lambda>r.
 \tag{32}
\]
Hence
\[
 d_{34}-d_{45}=\rho_{34}-\rho_{45}<-qsv<0.
 \tag{33}
\]
If \(d_{56}\le qsU_4\), matching \(M=12|34|56\) satisfies
\[
 \begin{split}
 R(M)-R(P_3)
 &=d_{12}-d_{123}+d_{34}+d_{56}-d_{45}\\
 &\le d_{56},
 \end{split}
 \tag{34}
\]
using \(d_{12}\le d_{123}\) and the negative difference (33).
Thus \(R(M)\le sU_3+qsU_4\le rsU_3\), while the TEST fourth
\[
 J'=1|2|34|56,\qquad R(J')=\rho_{34}+d_{56}\le rsU_4
 \tag{35}
\]
is simultaneously paid. The complete chains
\[
 12|3456\to M\to J'\to S_{34},\qquad
 1234|56\to M\to J'\to S_{34}
 \tag{36}
\]
now have only their coarse prices unknown. Their exact coarse
differences are the first and third lines of (25); failure gives
\(\ell Z_3,\ell Y_4>qsU_2\). Actual cheap34 pays these coordinates,
so \(\ell>c_0q p\), and (12) closes the branch.
There is no unproved \(2sU_3\) matching bound here: the bound is
the conditional \(rsU_3\) in (34).

If \(d_{56}>qsU_4\), then (32) gives
\[
 R(45)>(rs-1)v,\qquad R(56)>qs\lambda v.
 \tag{37}
\]
The original456 product (18) yields
\[
 p>q\lambda(rs-1)>r^3/2,\qquad
 \ell\ge c_0(p-1)>r^3/8.
 \tag{38}
\]
Thus both actual fine edges of C are closed without a fixed
\(U_3\) budget for56 or a matching-parent theorem.

## 8. Conclusion, exact inputs and scope

For B/D, actual internal fine layers and cheap34 with
\(\lambda\le r\) satisfy (15), hence Section 4 applies.
Their remaining cheap34 cases are Section 6.
For C/J, actual internal fine layers and cheap34 with
\(\lambda\le r\) are Section 5; J's large-\(\lambda\) cheap34
is also Section 5, and C's remaining cases are Section 7.
All eight cross-parent fine edges therefore satisfy
\[
 r\ge16,\quad\tau>rs\quad\Longrightarrow\quad\ell>r^3/128.
 \tag{39}
\]
Take \(r=16\ell^{1/3}\). Strict failure would require
\(\ell>32\ell\), impossible. The six same-parent fourth shapes
already have \(2s\) price. This proves (7).

For \(s\ge2T\), the accepted
[M9 interval adjacent witness](../round9_adjacent_composition/interval_witness.md)
supplies actual (6), since \(2\tau_{45}\le2T\le s\).
The original maximum defining \(T\) remains unchanged even though
the proof does not need an independent 3/4 edge. Taking \(s=2T\)
gives (5).

All displayed candidates are complete nested exact-capacity
\(2,3,4,5\) chains of nonempty original-atom cells, hence legal for
the unrestricted noncontiguous at-most objective. Different
complete-chain bounds are compared; incompatible layers are never
spliced. The tests at \(rs\) are not used as fixed-\(s\) certificates.
Every product has original intrinsic input and original merged
cell123 at \(U_3\), or456 at \(U_2\). Cross-parent cells are only
tested or controlled by proved differences, never assigned
fictitious original budgets. The matching corollary is not invoked.

All boundary equalities in the tail, increment and test-price
splits belong to the affordable side; strict failure produces
the displayed strict bounds. The accepted entropy and guard
inequalities allow ties/endpoints by continuity. For M9 keep
masses fixed, perturb to strictly ordered interior posteriors and
take a subsequence with constant finite interval witnesses.
Since \(v>0\), all needed denominators are positive nearby;
finite partition and chain minima, including true \(T\), are
continuous. Limiting witnesses retain (6). Only global M9 is
applied on perturbed sources; the special certificates (4) need
not persist there. This proof is applied on the original source.

This is an upper bound for the specified outer-singleton
certificate class. No class-specific lower bound or global
\(G_6\)/\(\Theta\) conclusion follows without a separate finite
integration. Old mathematical-verification and neural-network
quality, scale and total-cost obligations remain open.
Scientific numerical executions, scans, training and scientific
numerical runtime are zero. Author notes are
[b_branch.md](b_branch.md), [c_branch.md](c_branch.md) and
[d_branch.md](d_branch.md); their self-checks are not the independent review.
