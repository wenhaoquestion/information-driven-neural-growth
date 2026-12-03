# M32: the actual tail-triple third under the left two-plus-four parent

## 1. Original model and precise statements

There are six indivisible original atoms, with \(m_i\ge\gamma>0\),
\(\sum_i m_i=1\), and \(0\le x_1\le\cdots\le x_6\le1\).
Ties and endpoints are allowed. Entropy is natural-log Shannon TOTAL:
\[
 R(D)=M_Dh(x_D),\quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,\quad
 d_D=R(D)-\sum_{i\in D}H_i,\quad \rho_D=H_0+d_D.
 \tag{1}
\]
Partition risk is the sum of its cell risks. For disjoint cells write
\(J(A,B)=R(AB)-R(A)-R(B)\ge0\).
Every \(U_k\) is the same original source's unrestricted deterministic
at-most \(k\)-cell flat minimum, including noncontiguous partitions.
The full price \(\tau\) minimizes the largest original normalized
risk over ONE nested at-most \(2,3,4,5\) chain. Put
\[
 v=U_5>0,\quad \ell=1+\log(1/\gamma),\quad c_0=2\log2>1,\quad
 p=U_2/v\ge u=U_3/v\ge\lambda=U_4/v\ge1.
 \tag{2}
\]
Thus \(H_0\le v\). The exact five-cell partition retaining only pair
\(e\) is \(S_e\), with risk \(\rho_e\).
Retain the original same-source quantities
\[
 T=\max(\tau_{23},\tau_{34},\tau_{45}),\qquad t=2T.
 \tag{3}
\]
They are not redefined as prices of supplied certificates. Every
feasible normalized risk is at least one, so \(T\ge1\).

**Main theorem.** Suppose the actual nested certificates
\[
 P_2=12|3456,\qquad P_3=12|3|456
 \tag{4}
\]
have risks at most \(tU_2,tU_3\), respectively. Then
\[
 \boxed{\tau/T\le256\ell^{1/3}.}
 \tag{5}
\]
More generally, if their risks are at most \(sU_2,sU_3\) for a
common \(s\ge2T\), then
\[
 \boxed{\tau\le128s\ell^{1/3}.}
 \tag{6}
\]

The new local result needs only \(s\ge2\), the actual budgets (4)
at \(s\), and one of these actual bottom edges:
\[
 \begin{array}{c|c}
 Q_4&Q_5\\ \hline
 F=1|23|45|6&S_{23}\text{ or }S_{45}\\
 G=1|23|4|56&S_{23}\text{ or }S_{56}
 \end{array},
 \qquad R(Q_4)\le sU_4,\quad R(Q_5)\le sv.
 \tag{7}
\]
For all four such actual edges,
\[
 \boxed{\tau\le16s\ell^{1/3}.}
 \tag{8}
\]
No independent low 3/4 edge is needed for (8). The whole-class
statement (6) retains \(s\ge2T\) to supply the actual bottom edge
and the further actual adjacent budgets used by the old matching
corollary in the separate \(B\) branch. No midpoint, prescribed
cheap pair or original-third affordability hypothesis is added.

## 2. Accepted entropy inputs and the paid common third

Write \(Y_A=\sum_{i\in A}m_ix_i\) and
\(Z_A=\sum_{i\in A}m_i(1-x_i)\).
Use the accepted [M20 ordered product](../round20_right_matching_class/product_bridge.md),
[M21 directional, coordinate and true-flat-two bounds](../round21_right_same_half/THEORY.md),
and [M12 guard](../round12_normalized_upper/THEORY.md):
\[
 \begin{gathered}
 R(AB)R(BC)\le [R(A)+R(B)+R(C)]R(ABC)
       \quad(x_A\le x_B\le x_C),\\
 J(A,B)\le\ell\min(Z_A,Y_B)\quad(x_A\le x_B),\\
 R(D)\ge\Phi(Z_A,Y_B)\ge c_0\min(Z_A,Y_B)
       \quad(A,B\subseteq D\text{ disjoint}),\\
 \Phi(a,b)=(a+b)\log(a+b)-a\log a-b\log b,\qquad
 p\le1+\ell/c_0,\\
 \min\{R(45),R(56)\}
       \le5\sqrt{(H_4+H_5+H_6)R(456)}.
 \end{gathered}
 \tag{9}
\]
All masses remain on the original scale. Each directional group
has mass at least \(\gamma\); the guard and product have no
common-half condition.

Both fourth shapes in (7) refine
\[
 D=1|23|456,\qquad
 R(D)=R(P_3)+d_{23}-d_{12}\le sU_3+sU_4\le2sU_3.
 \tag{10}
\]
Here \(d_{23}\le R(23)\le R(Q_4)\le sU_4\).
The following are two separate complete chains:
\[
 \begin{split}
 C_L=123|456&\longrightarrow D\longrightarrow Q_4\longrightarrow Q_5,\\
 C_R=1|23456&\longrightarrow D\longrightarrow Q_4\longrightarrow Q_5.
 \end{split}
 \tag{11}
\]
Their third, fourth and fifth prices are at most \(2s,s,s\).
Their exact coarse differences from the actual parent satisfy
\[
 \begin{split}
 R(C_L)-R(P_2)&=J(12,3)-J(3,456)\le\ell Y_3,\\
 R(C_R)-R(P_2)&=J(2,3456)-d_{12}\le\ell Z_2.
 \end{split}
 \tag{12}
\]
These are the already-paid common-third/coarse interfaces frozen
in [QUESTION.md](QUESTION.md), not new M32 claims.

For the local proof fix
\[
 r\ge16,\qquad q=r-1,\qquad \tau>rs.
 \tag{13}
\]
Since \(r\ge2\), the lower three layers of (11) are affordable.
Each coarse layer must therefore exceed \(rsU_2\). Equation (12)
forces both \(\ell Y_3>qsU_2\) and \(\ell Z_2>qsU_2\).
Actual \(R(23)\le sU_4\) and (9) give
\[
 \boxed{\ell>c_0q\,p/\lambda.}
 \tag{14}
\]
If the actual fifth layer is \(S_{23}\), then \(R(23)\le sv\)
gives the stronger failure consequence
\[
 \boxed{\ell>c_0q\,p.}
 \tag{15}
\]
Equivalently, choosing the smaller coordinate in (12) for that
actual cheap23 edge gives the known entrance bound
\(\tau/s\le\max\{2,1+\ell/(c_0p)\}\).
Without actual cheap23 only (14), with its genuine \(\lambda\)
denominator, is used.

## 3. New unified internal-test product lemma

Represent the two actual fourth shapes by ordered aggregates
\[
 Q_4=1|23|B|C,\qquad
 (A,B,C)=
 \begin{cases}
 (3,45,6),&Q_4=F,\\
 (3,4,56),&Q_4=G.
 \end{cases}
 \tag{16}
\]
Thus \(A=3\), \(BC=456\), \(ABC=3456\).
Let \(e=45\) in the first case and \(e=56\) in the second.
The exact five-cell partition is \(S_e=1|2|A|B|C\).
Assume only the test affordability
\[
 \rho_e\le sU_4,\qquad \rho_e\le rsv.
 \tag{17}
\]
The first inequality follows automatically from refinement of
actual \(Q_4\). The second permits a fifth-layer TEST at threshold
\(rs\); it need not be the actual \(Q_5\) in (7).

First use the complete test chain
\[
 P_2\longrightarrow P_3=12|A|BC
       \longrightarrow1|2|A|BC\longrightarrow S_e.
 \tag{18}
\]
Its first, second and fourth displayed layers (capacities 2,3,5)
have prices at most \(s,s,rs\). Its capacity-four risk is
\(\rho_{BC}=H_1+H_2+H_3+R(456)\). Failure gives
\[
 R(BC)>rsU_4-(H_1+H_2+H_3)
       \ge rsU_4-v\ge qsU_4.
 \tag{19}
\]
The last inequality uses \(v\le sU_4\).

Next, if \(R(AB)\le qsU_4\), consider the OTHER complete chain
\[
 P_2\longrightarrow12|AB|C
       \longrightarrow1|2|AB|C\longrightarrow S_e.
 \tag{20}
\]
All four layers are legitimate for both choices in (16).
For F, its third/fourth are \(12|345|6\), \(1|2|345|6\);
for G, they are \(12|34|56\), \(1|2|34|56\).
The new third is explicitly paid:
\[
 \begin{split}
 R(12|AB|C)
  &=R(12)+R(AB)+R(C)\\
  &\le R(P_3)+R(AB)
   \le sU_3+qsU_4\le rsU_3,
 \end{split}
 \tag{21}
\]
since \(R(C)\le R(BC)\). The new fourth is explicitly paid too:
\[
 \begin{split}
 R(1|2|AB|C)
  &=H_1+H_2+R(AB)+R(C)\\
  &\le R(AB)+\rho_e
   \le qsU_4+sU_4=rsU_4.
 \end{split}
 \tag{22}
\]
Here \(\rho_e=H_1+H_2+H_3+R(B)+R(C)\).
The original parent is at most \(sU_2\), and (17) pays the fifth.
Thus (20) would have price at most \(rs\), contradicting (13).
It follows that
\[
 R(AB)>qsU_4.
 \tag{23}
\]
This conditional test is the new step: neither \(345\) nor \(34\)
is assigned an original \(U_3\) budget. When their raw risk is
small at the tested \(U_4\) scale, the new third and fourth in
the SAME chain are both paid by (21)--(22).

The ordered product now has two actual large factors, (19) and
(23), and only genuinely paid upper inputs:
\[
 \begin{split}
 R(AB)R(BC)
 &\le[H_3+R(B)+R(C)]R(3456)\\
 &\le \rho_e\,sU_2
 \le s^2U_4U_2.
 \end{split}
 \tag{24}
\]
Its merged cell is the original \(3456\), not \(12345\).
Consequently
\[
 q^2s^2U_4^2<s^2U_4U_2,\qquad
 \boxed{p>q^2\lambda.}
 \tag{25}
\]
Combining with (14) cancels precisely the original ratio:
\[
 \ell>c_0q\,p/\lambda>c_0q^3>r^3/8.
 \tag{26}
\]
This proves the unified internal-test lemma under (17), regardless
of whether the actual bottom edge ends in \(S_e\) or \(S_{23}\).

## 4. Exhausting all four local edges

If the actual fifth layer is the internal pair, \(Q_5=S_{45}\)
for F or \(Q_5=S_{56}\) for G, then \(\rho_e\le sv\), so (17)
holds for every \(\lambda\). Section 3 applies.

If the actual fifth is \(S_{23}\) and \(\lambda\le r\), refinement
of the actual fourth gives
\[
 \rho_e\le R(Q_4)\le sU_4=s\lambda v\le rsv.
 \tag{27}
\]
Again Section 3 applies. This is only a test at \(rs\), not an
actual fixed-\(s\) cheap internal pair.

The only remaining case is actual \(Q_5=S_{23}\) and \(\lambda>r\).
The original complete chain
\[
 P_2\to P_3\to12|3|45|6\to S_{12}
 \tag{28}
\]
has prices at most \(s,s,su/\lambda,su\), so \(\tau\le su\).
Its fifth layer is not described as fixed-\(s\) cheap.

Choose the guard pair \(a\in\{45,56\}\) from the original \(456\):
\[
 R(a)\le5\sqrt{vR(456)}\le5v\sqrt{su},\qquad
 \rho_a\le v(1+5\sqrt{su}).
 \tag{29}
\]
Keep \(P_2,P_3\), use the fourth refinement \(12|3|45|6\)
or \(12|3|4|56\) containing \(a\), and append \(S_a\).
This is a complete chain and gives the accepted entrance
\[
 \tau\le\max\{s,su/\lambda,1+5\sqrt{su}\}.
 \tag{30}
\]
Under (13), either \(u>r\lambda>r^2\), or
\[
 u>\frac{(rs-1)^2}{25s}
    \ge\frac{r^2s}{100}\ge\frac{r^2}{50}.
 \tag{31}
\]
Therefore \(p\ge u>r^2/50\). The actual cheap23 failure bound (15)
now gives
\[
 \ell>c_0q p>c_0q r^2/50>r^3/100>r^3/128.
 \tag{32}
\]
No particular guard choice is forced, and its fifth-layer risk is
only used with the explicit budget in (29).

All four actual edges satisfy
\[
 r\ge16,\quad\tau>rs\quad\Longrightarrow\quad\ell>r^3/128.
 \tag{33}
\]
Taking \(r=16\ell^{1/3}\ge16\) would imply
\(\ell>32\ell\) under strict failure, which is impossible.
This proves the local theorem (8).

## 5. Whole-source integration with the unchanged true T

For \(s\ge2T\), the accepted
[M9 interval adjacent witness](../round9_adjacent_composition/interval_witness.md)
provides an actual nested exact interval \(Q_4,Q_5\) with
risks at most \(sU_4,sv\). The independent low 3/4 edge need not
share an endpoint with this bottom edge or the original \(P_3\).
The finite reduction in QUESTION is retained:

| Actual fourth | Complete-chain bound |
| --- | --- |
| Refines original \(P_2\) | \(2s\), old whole-cell exchange |
| \(123\mid4\mid5\mid6\) | \(3s\), two old whole-cell merges |
| \(B_0=1\mid234\mid5\mid6\) | \(128s\ell^{1/3}\), actual matching transfer |
| \(F=1\mid23\mid45\mid6\) | \(16s\ell^{1/3}\), new Section 3 |
| \(G=1\mid23\mid4\mid56\) | \(16s\ell^{1/3}\), new Section 3 |

There are ten exact interval fourth shapes: six refine \(P_2\);
the other four are exactly the four explicit shapes in the table.
The first row uses the accepted
[M9 containment exchange](../round9_adjacent_composition/threshold_sets.md):
the \(3456\) parent has the \(1+3\) original third split.

For \(Q_4=123|4|5|6\), use
\[
 123|456\to123|45|6\to Q_4\to Q_5.
 \tag{34}
\]
The first merge adds \(d_{45}\le R(456)\le sU_3\);
the next adds \(J(45,6)\le R(3456)\le sU_2\).
Its third price is at most \(2s\), coarse at most \(3s\).

For actual \(B_0=1|234|5|6\), refinement gives
\(d_{34}\le R(B_0)\le sU_4\), while
\(d_{56}\le d_{456}\) follows from refinement of \(456\).
Hence the actual matching third satisfies
\[
 \begin{split}
 R(12|34|56)
 &=H_0+d_{12}+d_{34}+d_{56}\\
 &\le R(P_3)+d_{34}\le2sU_3.
 \end{split}
 \tag{35}
\]
Keep its compatible actual parent \(P_2=12|3456\), still at most
\(sU_2\). The accepted
[M28 matching corollary](../round28_middle_cheap_pair/MATCHING_COROLLARY.md)
at common \(a=2s\ge2T\) gives
\[
 \tau\le64a\ell^{1/3}=128s\ell^{1/3}.
 \tag{36}
\]
All extra actual adjacent budgets used by that corollary are
provided by the unchanged true \(T\). There is no cheap34 or
cheap56 hypothesis. In particular, this transfer uses the actual
34 budget of \(B_0\); it is not asserted for G merely because G
contains56.

The maximum row yields (6); \(s=t=2T\) yields (5), with the
factor two from the matching transfer retained.

## 6. Endpoints, audit boundaries and scope

All candidates above are complete nested exact \(2,3,4,5\) chains
of nonempty original atom sets. They are admissible competitors for
the unrestricted noncontiguous at-most objective, whose domain has
not been restricted. Different chain bounds are compared, never
spliced layer by layer. The raw \(AB\) and \(BC\) lower bounds come
from explicitly paid complete tests; the entropy product is then
used in its forward direction with original masses.

The only original tail-cell budget used is \(R(456)\le sU_3\);
the only merged-cell parent budget is \(R(3456)\le sU_2\).
The new \(R(345)\) or \(R(34)\) scale appears only in the
conditional test (20)--(23). No original \(U_3\) budget for these
cells, or \(U_2\) budget for \(1234,12345\), is assumed.
M31's conditional occurrence of \(12|3|456\) is not used as an
already-proved theorem for this source class.

The entropy, coordinate, directional and guard inputs extend to
ties and endpoints by continuity. For M9, keep masses fixed,
perturb to strictly ordered interior posteriors and take a
subsequence with constant finite interval witnesses. Since \(v>0\),
all relevant denominators stay positive nearby; finite minima
over partitions and chains, including the adjacent optima defining
\(T\), are continuous. The limiting witnesses retain the original
\(2T\) budgets. The special certificates (4) need not persist on
the perturbed sources: only the global M9 interface is applied
there; the present proof uses the limiting witnesses on the
original source. This is the accepted M28 endpoint interface.

The theorem is only an upper bound for the precise actual
certificate class (4). It does not establish a class-specific
matching lower bound or a \(\Theta\) statement. Full two-plus-four
parent integration, the three-plus-three parent problem and
general \(G_6\) do not automatically follow. The old global
mathematical-verification and neural-network quality, scale and
total-cost obligations remain open.

Scientific numerical executions, parameter scans, training and
scientific numerical runtime in this round are zero. Author notes
are [f_branch.md](f_branch.md), [g_branch.md](g_branch.md) and
[shared_bridge.md](shared_bridge.md); their self-checks are not
the round's independent formal review.
