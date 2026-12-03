# M31: the actual two-plus-four parent with a two-plus-three third

## 1. Frozen model and theorem

There are six indivisible original atoms, with masses \(m_i\ge\gamma>0\),
\(\sum_i m_i=1\), and ordered binary posteriors
\(0\le x_1\le\cdots\le x_6\le1\). Ties and endpoints are allowed.
Use natural-log Shannon TOTAL risk:
\[
 R(D)=M_Dh(x_D),\quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,\quad
 d_D=R(D)-\sum_{i\in D}H_i,\quad \rho_D=H_0+d_D.
\]
For a partition, its risk is the sum of its cell risks.
Write \(J(A,B)=R(AB)-R(A)-R(B)\ge0\) for disjoint cells.
Every \(U_k\) is the original source's unrestricted deterministic
at-most \(k\)-cell flat minimum, including noncontiguous partitions.
The full optimum \(\tau\) minimizes the largest of the four original
normalized risks over ONE nested at-most \(2,3,4,5\) chain. Set
\[
 v=U_5>0,\quad \ell=1+\log(1/\gamma),\quad c_0=2\log2>1,\quad
 p=U_2/v,\quad u=U_3/v,\quad \lambda=U_4/v.
 \tag{1}
\]
Thus \(p\ge u\ge\lambda\ge1\) and \(H_0\le v\).
The exact five-cell partition retaining only adjacent pair \(e\)
is \(S_e\), with risk \(\rho_e\).

Keep the actual same-source benchmark
\[
 T=\max(\tau_{23},\tau_{34},\tau_{45}),\qquad t=2T.
 \tag{2}
\]
It is not replaced by any supplied certificate price. Every feasible
normalized risk is at least one, so \(T\ge1\) and \(s\ge2T\) implies
\(s\ge2\).

**Main theorem.** Suppose the source has actual nested certificates
\[
 P_2=12|3456,\quad R(P_2)\le tU_2,\qquad
 P_3=12|345|6,\quad R(P_3)\le tU_3.
 \tag{3}
\]
Then
\[
 \boxed{\tau/T\le256\ell^{1/3}.}
 \tag{4}
\]
More generally, if (3) holds at a common \(s\ge2T\), then
\[
 \boxed{\tau\le128s\ell^{1/3}.}
 \tag{5}
\]
The new local result is stronger: for any \(s\ge2\), suppose (3)
holds at \(s\), and an actual nested bottom edge has budgets
\(R(Q_4)\le sU_4,\ R(Q_5)\le sv\), with
\[
 \begin{array}{c|c}
 Q_4&Q_5\\ \hline
 B=1|234|5|6&S_{23}\ \text{or}\ S_{34}\\
 F=1|23|45|6&S_{23}\ \text{or}\ S_{45}.
 \end{array}
 \tag{6}
\]
For these four actual edges alone,
\[
 \boxed{\tau\le16s\ell^{1/3}.}
 \tag{7}
\]
This local statement does not require an independent low 3/4 edge.
The whole-class statement (5) retains \(s\ge2T\): it supplies the
actual bottom edge and all extra adjacent budgets required by the
accepted matching corollary in the \(G\) branch.

## 2. Accepted tools and two original-parent chains

Let \(Y_A=\sum_{i\in A}m_ix_i\) and \(Z_A=\sum_{i\in A}m_i(1-x_i)\).
We use the accepted [M20 ordered product](../round20_right_matching_class/product_bridge.md),
[M21 directional and flat-two bounds](../round21_right_same_half/THEORY.md),
and [M12 guard](../round12_normalized_upper/THEORY.md):
\[
 \begin{gathered}
 R(AB)R(BC)\le [R(A)+R(B)+R(C)]R(ABC)
       \quad(x_A\le x_B\le x_C),\\
 J(A,B)\le\ell\min(Z_A,Y_B)\quad(x_A\le x_B),\qquad
 p\le1+\ell/c_0,\\
 R(D)\ge F(Z_A,Y_B)\ge c_0\min(Z_A,Y_B)
       \quad(A,B\subseteq D\text{ disjoint}),\\
 F(a,b)=(a+b)\log(a+b)-a\log a-b\log b,\\
 \min\{R(34),R(45)\}
       \le5\sqrt{(H_3+H_4+H_5)R(345)}.
 \end{gathered}
 \tag{8}
\]
The products and coordinates use the original masses; there is no
renormalization of a subset. Every directional group has mass at
least \(\gamma\). No common-half or midpoint premise is used.

The original complete chain
\[
 P_2\longrightarrow P_3\longrightarrow12|34|5|6
       \longrightarrow S_{12}
 \tag{9}
\]
has prices at most \(s,s,su/\lambda,su\). Hence
\[
 \tau\le su.
 \tag{10}
\]
Its fifth layer is not asserted to be \(s\)-cheap.

Choose the guard pair \(e\in\{34,45\}\) from (8). Keep \(P_2,P_3\),
choose the fourth refinement \(12|34|5|6\) or \(12|3|45|6\)
that retains \(e\), and append \(S_e\). This is a complete chain:
\[
 \tau\le\max\{s,su/\lambda,1+5\sqrt{su}\}.
 \tag{11}
\]
For the rest of the local proof assume strict failure
\[
 r\ge16,\qquad q=r-1,\qquad \tau>rs.
 \tag{12}
\]
Equation (10) gives \(u>r\). If \(\lambda>r\), (11) gives either
\(u>r\lambda>r^2\), or
\[
 u>\frac{(rs-1)^2}{25s}\ge\frac{r^2s}{100}\ge\frac{r^2}{50}.
 \tag{13}
\]
Thus \(\lambda>r\) always implies \(u>r^2/50\) under failure.

## 3. A tested internal pair closes the B edge

Assume the actual \(B,Q_5\) edge in (6), and in addition
\[
 \rho_{34}\le sU_4,\qquad \rho_{34}\le rsv.
 \tag{14}
\]
The first inequality already follows from refinement of actual \(B\).
The second makes \(S_{34}\) an affordable TEST at threshold \(rs\);
it need not be the actual \(Q_5\).

The two complete test chains are
\[
 P_2\to P_3\to12|34|5|6\to S_{34},\qquad
 P_2\to P_3\to1|2|345|6\to S_{34}.
 \tag{15}
\]
Only their fourth prices can exceed \(rs\). The fourth risks are
\(\rho_{34}+d_{12}\) and \(\rho_{345}\). Consequently
\[
 d_{12}>qsU_4,\qquad R(345)>qsU_4.
 \tag{16}
\]
For the second bound, subtract at most \(H_0\le v\) from
\(\rho_{345}>rsU_4\), and use \(v\le sU_4\).
The ordered product for \(34,5,6\), whose merged cell is the
ACTUAL parent cell \(3456\), gives
\[
 R(345)R(56)
 \le [R(34)+H_5+H_6]R(3456)
 \le s^2U_4U_2.
 \tag{17}
\]

If \(R(56)>qsU_3\), (16)--(17) give \(p>q^2u>q^2r\).
The flat-two bound then gives
\(\ell\ge c_0(p-1)>r^3/8\).

Otherwise \(R(56)\le qsU_3\). The complete chain
\[
 P_2\to12|34|56\to1|2|34|56\to S_{34}
 \tag{18}
\]
has third risk at most \(R(P_3)+d_{56}\le rsU_3\).
Its fourth risk is \(\rho_{34}+d_{56}\), so failure forces
\[
 d_{56}>qsU_4,\qquad p>q^2\lambda.
 \tag{19}
\]
The second assertion follows from (16)--(17) and \(R(56)\ge d_{56}\).

Now use the ACTUAL bottom edge in both complete chains
\[
 \begin{split}
 1234|56&\to1|234|56\to B\to Q_5,\\
 1|23456&\to1|234|56\to B\to Q_5.
 \end{split}
 \tag{20}
\]
Their common third risk is \(R(B)+d_{56}\le sU_4+qsU_3\le rsU_3\).
Therefore both coarse risks exceed \(rsU_2\). Relative to the actual
original parent, their exact risk differences are
\[
 \begin{split}
 R(1234|56)-R(P_2)
   &=J(12,34)-J(34,56)\le\ell Y_{34},\\
 R(1|23456)-R(P_2)
   &=J(2,3456)-d_{12}\le\ell Z_2.
 \end{split}
 \tag{21}
\]
Thus both \(\ell Y_{34}\) and \(\ell Z_2\) exceed \(qsU_2\).
The actual \(B\) cell pays for these two coordinates:
\[
 sU_4\ge R(234)\ge c_0\min(Z_2,Y_{34})
       >c_0qsU_2/\ell.
 \tag{22}
\]
It follows that \(\ell>c_0qp/\lambda>c_0q^3>r^3/8\).
This proves that (12) and (14) imply \(\ell>r^3/8\).

In particular, actual \(Q_5=S_{34}\) satisfies (14) for every
\(\lambda\). If actual \(Q_5=S_{23}\) and \(\lambda\le r\),
refinement of \(B\) gives \(\rho_{34}\le sU_4\le rsv\), so
this entire small-\(\lambda\) case is covered too.

## 4. A tested internal pair closes the F edge

Assume the actual \(F,Q_5\) edge in (6), and
\[
 \rho_{45}\le sU_4,\qquad \rho_{45}\le rsv.
 \tag{23}
\]
Again the first inequality follows from actual \(F\), and the second
only asserts affordability of a test \(S_{45}\) at \(rs\).
The complete chains
\[
 P_2\to P_3\to12|3|45|6\to S_{45},\qquad
 P_2\to P_3\to1|2|345|6\to S_{45}
 \tag{24}
\]
force \(d_{12}>qsU_4\) and \(R(345)>qsU_4\), exactly as before.
Apply the ordered product to \(3,45,6\):
\[
 R(345)R(456)
 \le[H_3+R(45)+H_6]R(3456)\le s^2U_4U_2.
 \tag{25}
\]
If \(R(456)>qsU_3\), then \(p>q^2u>q^2r\), and
\(\ell>r^3/8\).

Otherwise \(R(456)\le qsU_3\). Use the additional complete chain
\[
 P_2\to12|3|456\to1|2|3|456\to S_{45}.
 \tag{26}
\]
Its third risk is at most \(R(P_3)+R(456)\le rsU_3\),
and its fourth risk is \(\rho_{456}\). Failure gives
\(R(456)>qsU_4\), and (25) now gives \(p>q^2\lambda\).

The two complete chains using the actual bottom edge are
\[
 \begin{split}
 123|456&\to1|23|456\to F\to Q_5,\\
 1|23456&\to1|23|456\to F\to Q_5.
 \end{split}
 \tag{27}
\]
Their common third risk is at most \(sU_4+qsU_3\le rsU_3\):
its part \(H_1+R(23)\) is paid by \(F\), and its \(456\) cell
by the current low-\(R(456)\) assumption. Both coarse risks must fail.
The exact differences from \(P_2\) satisfy
\[
 \begin{split}
 R(123|456)-R(P_2)
    &=J(12,3)-J(3,456)\le\ell Y_3,\\
 R(1|23456)-R(P_2)
    &=J(2,3456)-d_{12}\le\ell Z_2.
 \end{split}
 \tag{28}
\]
Thus \(\ell\min(Z_2,Y_3)>qsU_2\), and the actual \(F\) cell gives
\[
 sU_4\ge R(23)\ge c_0\min(Z_2,Y_3)>c_0qsU_2/\ell.
 \tag{29}
\]
It follows that \(\ell>c_0qp/\lambda>c_0q^3>r^3/8\).

This covers actual \(Q_5=S_{45}\) for every \(\lambda\), and
actual \(Q_5=S_{23}\) whenever \(\lambda\le r\), since in that
case \(\rho_{45}\le R(F)\le sU_4\le rsv\).

## 5. Cheap23: two directions repair both upper layers

The remaining cases have actual \(Q_5=S_{23}\) and \(\lambda>r\).
The following four exact differences are the central new repair:
\[
 \begin{array}{ll}
 R(123|456)-R(P_2)=J(12,3)-J(3,456)&\le\ell Y_3,\\
 R(123|45|6)-R(P_3)=J(12,3)-J(3,45)&\le\ell Y_3,\\
 R(1|23456)-R(P_2)=J(2,3456)-d_{12}&\le\ell Z_2,\\
 R(1|2345|6)-R(P_3)=J(2,345)-d_{12}&\le\ell Z_2.
 \end{array}
 \tag{30}
\]
In each direction the SAME coordinate pays both upper layers.
All groups in the directional estimates are ordered.

For actual \(F,S_{23}\), use the two complete chains
\[
 \begin{split}
 123|456&\to123|45|6\to F\to S_{23},\\
 1|23456&\to1|2345|6\to F\to S_{23}.
 \end{split}
 \tag{31}
\]
Selecting the smaller coordinate in (30), the upper prices are at
most \(s+\ell\min(Z_2,Y_3)/U_3\), and the lower two prices at most
\(s\). Since \(R(23)\le\rho_{23}\le sv\), (8) gives
\[
 \tau/s\le1+\frac{\ell}{c_0u}.
 \tag{32}
\]
Under failure, \(\ell>c_0qu\); (13) implies
\[
 \ell>c_0q r^2/50>r^3/100>r^3/128.
 \tag{33}
\]
No separate budget for \(R(456)\) is assumed in this argument.

For actual \(B,S_{23}\), the second chain in (31) can instead
use actual \(B\):
\[
 1|23456\to1|2345|6\to B\to S_{23}.
 \tag{34}
\]
If \(d_{45}\le qsU_4\), the test fourth \(F\) has
\[
 R(F)=\rho_{23}+d_{45}\le sv+qsU_4\le rsU_4.
 \tag{35}
\]
Use the first chain in (31) with this tested \(F\), and (34).
If either \(\ell Y_3\le qsU_3\) or \(\ell Z_2\le qsU_3\),
the corresponding complete chain would have price at most \(rs\):
the coarse layer also fits since \(U_3\le U_2\).
Failure therefore forces both coordinates above \(qsU_3/\ell\).
Actual cheap23 gives \(\ell>c_0qu\), so (33) applies again.
Equation (35) is a TEST budget \(rs\), not an actual \(s\) bottom edge.

It remains to consider \(B,S_{23}\) with \(d_{45}>qsU_4\).
If \(\rho_{34}\le rsv\), Section 3 applies; its other hypothesis
\(\rho_{34}\le sU_4\) follows from actual \(B\).
If instead \(\rho_{34}>rsv\), then
\[
 R(34)>(rs-1)v,\qquad R(45)\ge d_{45}>qs\lambda v.
 \tag{36}
\]
The ordered product for the three ORIGINAL atoms \(3,4,5\) gives
\[
 R(34)R(45)\le(H_3+H_4+H_5)R(345)\le su\,v^2.
 \tag{37}
\]
Thus \(u>q\lambda(rs-1)\). Since \(\lambda>r\), \(s\ge2\),
and \(q\ge r/2\), we have \(u>r^3/2\), whence
\[
 \ell\ge c_0(p-1)\ge c_0(u-1)>r^3/8.
 \tag{38}
\]
This is an intrinsic-input product inside the ACTUAL \(345\) cell;
it does not charge \(1234\) or \(12345\) to that budget.

## 6. Local conclusion and exhaustive use of the actual bottom edge

Sections 3--5 prove for all four actual B/F edges that
\[
 r\ge16,\quad \tau>rs\quad\Longrightarrow\quad\ell>r^3/128.
 \tag{39}
\]
Set \(r=16\ell^{1/3}\ge16\). Strict failure would imply
\(\ell>32\ell\), a contradiction. This proves (7).

For the whole source class take \(s\ge2T\). The accepted
[M9 adjacent interval witness](../round9_adjacent_composition/interval_witness.md)
supplies an actual nested exact interval \(Q_4,Q_5\) at budgets
\(sU_4,sv\). The independently supplied exact interval 3/4 edge
need not share any endpoint with it or with \(P_3\).
The finite reduction frozen in [QUESTION.md](QUESTION.md) is:

| Actual \(Q_4\) | Full-chain conclusion |
| --- | --- |
| Refines \(P_2\) | At most \(2s\) by M9 whole-cell exchange |
| \(123\mid4\mid5\mid6\) | At most \(3s\) by the two whole-cell merges below |
| \(B=1\mid234\mid5\mid6\) | At most \(16s\ell^{1/3}\), Sections 3 and 5 |
| \(F=1\mid23\mid45\mid6\) | At most \(16s\ell^{1/3}\), Sections 4 and 5 |
| \(G=1\mid23\mid4\mid56\) | At most \(128s\ell^{1/3}\), matching transfer below |

These exhaust the ten exact interval fourth shapes: the four shapes
crossing original boundary \(2|3\) are exactly the last four rows; the other six shapes refine the original
parent. In the first row the accepted
[M9 whole-cell containment](../round9_adjacent_composition/threshold_sets.md)
applies to the actual \(3+1\) split inside \(3456\).
For the second row, the complete chain is
\[
 123|456\to123|45|6\to Q_4\to Q_5.
 \tag{40}
\]
The third risk is \(R(Q_4)+d_{45}\le sU_4+sU_3\).
The coarse risk adds \(J(45,6)\le R(3456)\le sU_2\);
its price is therefore at most \(3s\).

For \(G\), actual \(R(56)\le R(G)\le sU_4\) implies
\[
 R(12|34|56)\le R(P_3)+d_{56}\le2sU_3.
 \tag{41}
\]
The original \(P_2=12|3456\) is compatible with this actual matching
third and still has risk at most \(sU_2\).
Apply the accepted [M28 whole matching corollary](../round28_middle_cheap_pair/MATCHING_COROLLARY.md)
at common threshold \(a=2s\ge2T\); it gives
\[
 \tau\le64a\ell^{1/3}=128s\ell^{1/3}.
 \tag{42}
\]
Its extra actual adjacent witnesses are supplied by the unchanged
true \(T\). No cheap56 premise is needed, and \(T\) is not enlarged.
Taking the largest row proves (5); setting \(s=2T\) gives (4).

## 7. Endpoints, original denominators, and limits of the result

Every new displayed candidate is one complete, nested exact
\(2,3,4,5\) chain of the original atoms, so it is admissible for the
unrestricted noncontiguous at-most objective. We compare bounds
from separate complete chains; we never splice their incompatible
layers. Every product is used forward with an actual paid input and
merged cell. All strict lower bounds arise from failure of a
displayed complete chain, or from that product after such failure.
The actual \(R(3456)\) receives \(U_2\), and actual \(R(345)\)
receives \(U_3\); neither budget is assigned to \(12345\) or \(1234\).
The M30 five-atom bridge and the extra-premise M26 nonmatching
transfer are not invoked.

The entropy inequalities, refinement monotonicity and directional
bounds allow endpoints and ties by continuity. For the M9 interval
witness interface, keep masses fixed, perturb posteriors to strictly
ordered interior values, and take a subsequence with constant finite
interval witnesses. Because \(v>0\), all \(U_k\) stay positive nearby;
the finite minima and finite chain objectives defining \(T\) are
continuous. Limiting witnesses retain their \(2T\) budgets. The
special certificates (3) need not persist on the perturbing sources:
the global M9 theorem is only used there to obtain witnesses, and
the M31 proof is then applied on the original source. This is the
same accepted endpoint interface as the M28 corollary.

The result is an upper bound for the precise actual certificate
class (3). No class-specific matching lower bound or general
\(G_6\) theorem is asserted. The M15 matching-class lower family
is not imported into this different class. The old global
mathematical-verification and neural-network quality/scale/total-cost
obligations remain open.

Scientific numerical executions, scans, training runs and numerical
runtime in this round: zero. The author work notes are
[triple_b.md](triple_b.md), [pairs_f.md](pairs_f.md) and
[alternative.md](alternative.md). Only the first two feed the new
local theorem; the independent-middle alternatives are not needed.
