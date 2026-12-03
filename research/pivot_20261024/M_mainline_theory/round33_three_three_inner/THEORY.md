# M33: the three-plus-three parent and inner-singleton third

## 1. Frozen model and theorem

There are six indivisible original atoms with masses \(m_i\ge\gamma>0\),
\(\sum_i m_i=1\), and ordered binary posteriors
\(0\le x_1\le\cdots\le x_6\le1\). Endpoints and ties are allowed.
Use natural-log Shannon TOTAL risk
\[
 R(A)=M_Ah(x_A),\quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,\quad
 d_A=R(A)-\sum_{i\in A}H_i,\quad \rho_A=H_0+d_A.
 \tag{1}
\]
Partition risk is the sum of its cell risks, and
\(J(A,B)=R(AB)-R(A)-R(B)\ge0\) for disjoint cells.
The exact five-cell partition retaining only pair \(e\) is \(S_e\),
of risk \(\rho_e\).

Every \(U_k\) is the original source's unrestricted deterministic
at-most \(k\)-cell flat optimum, including noncontiguous cells.
The full objective \(\tau\) minimizes the largest of the four
original normalized risks over ONE nested at-most \(2,3,4,5\) chain.
Put
\[
 v=U_5>0,\quad \ell=1+\log(1/\gamma),\quad c_0=2\log2>1,\quad
 p=U_2/v\ge u=U_3/v\ge\lambda=U_4/v\ge1.
 \tag{2}
\]
In particular \(H_0\le v\). Keep the actual same-source benchmark
\[
 T=\max(\tau_{23},\tau_{34},\tau_{45}),\qquad t=2T.
 \tag{3}
\]
It is not redefined by certificate prices; \(T\ge1\).

**Main theorem.** Suppose the actual nested certificates
\[
 P_2=123|456,\qquad P_3=123|4|56
 \tag{4}
\]
have risks at most \(tU_2,tU_3\). Then
\[
 \boxed{\tau/T\le32\ell^{1/3}.}
 \tag{5}
\]
More generally, if their budgets are \(sU_2,sU_3\) for \(s\ge2T\),
then \(\tau\le16s\ell^{1/3}\).

We prove the following stronger explicit-input statement: for any
\(s\ge2\), assume (4) has those \(sU_k\) budgets and there is an
ACTUAL nested exact interval bottom edge
\[
 Q_5\text{ refines }Q_4,\qquad R(Q_4)\le sU_4,\quad R(Q_5)\le sv.
 \tag{6}
\]
Then
\[
 \boxed{\tau\le16s\ell^{1/3}.}
 \tag{7}
\]
The additional bottom edge in (6) is a genuine hypothesis at
arbitrary \(s\); it is supplied by true \(T\) when \(s\ge2T\).
No independent low 3/4 edge, midpoint, prescribed cheap pair,
or affordability of an original-third fourth refinement is assumed.

## 2. Accepted inputs and the exact finite reduction

Let \(Y_A=\sum_{i\in A}m_ix_i\) and
\(Z_A=\sum_{i\in A}m_i(1-x_i)\). Use the accepted
[M20 ordered product](../round20_right_matching_class/product_bridge.md),
[M21 directional, coordinate and flat-two bounds](../round21_right_same_half/THEORY.md),
and [M12 guard](../round12_normalized_upper/THEORY.md):
\[
 \begin{gathered}
 R(AB)R(BC)\le [R(A)+R(B)+R(C)]R(ABC)
                       \quad(x_A\le x_B\le x_C),\\
 J(A,B)\le\ell\min(Z_A,Y_B)\quad(x_A\le x_B),\\
 R(E)\ge\Phi(Z_A,Y_B)\ge c_0\min(Z_A,Y_B)
                       \quad(A,B\subseteq E\text{ disjoint}),\\
 \Phi(a,b)=(a+b)\log(a+b)-a\log a-b\log b,\qquad
 p\le1+\ell/c_0,\\
 \min\{R(12),R(23)\}\le
           5\sqrt{(H_1+H_2+H_3)R(123)}.
 \end{gathered}
 \tag{8}
\]
Every group retains its original mass; none is renormalized.
All directional groups have mass at least \(\gamma\).

If actual \(Q_4\) refines \(P_2\), the accepted
[M9 common-parent containment exchange](../round9_adjacent_composition/threshold_sets.md)
for a \(3+3\) parent gives a complete chain of price at most \(2s\).
Among the ten exact interval fourth shapes, six have this property.
The other four and their actual possible fine layers are:

| Actual fourth \(Q_4\) | Actual fifth \(Q_5\) | Paid third \(V\) | Added merge |
| --- | --- | --- | --- |
| \(B=1\mid234\mid5\mid6\) | \(S_{23},S_{34}\) | \(1\mid234\mid56\) | \(d_{56}\) |
| \(C=1\mid2\mid345\mid6\) | \(S_{34},S_{45}\) | \(12\mid345\mid6\) | \(d_{12}\) |
| \(D=12\mid34\mid5\mid6\) | \(S_{12},S_{34}\) | \(12\mid34\mid56\) | \(d_{56}\) |
| \(J=1\mid2\mid34\mid56\) | \(S_{34},S_{56}\) | \(12\mid34\mid56\) | \(d_{12}\) |

Since \(d_{12}\le R(123)\le sU_3\) and \(d_{56}\le R(P_3)\le sU_3\),
each row has
\[
 R(V)\le s(U_3+U_4)\le2sU_3.
 \tag{9}
\]
Thus either coarse ancestor displayed below, followed by that
row's \(V,Q_4,Q_5\), is one complete chain. The exact coarse
risk differences relative to the SAME actual \(P_2\) are:

| Row | Coarse ancestor and exact difference | Other ancestor and exact difference |
| --- | --- | --- |
| B | \(1234\mid56:\ J(123,4)-J(4,56)\le\ell Y_4\) | \(1\mid23456:\ J(23,456)-J(1,23)\le\ell Z_{23}\) |
| C | \(12\mid3456:\ J(3,456)-J(12,3)\le\ell Z_3\) | \(12345\mid6:\ J(123,45)-J(45,6)\le\ell Y_{45}\) |
| D/J | \(12\mid3456:\ J(3,456)-J(12,3)\le\ell Z_3\) | \(1234\mid56:\ J(123,4)-J(4,56)\le\ell Y_4\) |

The controlling actual cells are respectively \(234,345,34\),
each at most \(sU_4\), and each paying the two indicated coordinates
by (8). This finite reduction and coarse entrance were already
frozen in [QUESTION.md](QUESTION.md).

For the new proof fix
\[
 r\ge16,\qquad q=r-1,\qquad \tau>rs.
 \tag{10}
\]
In every row both complete chains have their lower three prices
at most \(2s,s,s\), so both coarse risks exceed \(rsU_2\).
Using the exact differences and the actual controlling cell gives
the already-known failure consequence
\[
 \boxed{\ell>c_0q\,p/\lambda.}
 \tag{11}
\]
For D/J with actual \(Q_5=S_{34}\), \(R(34)\le sv\) gives
\[
 \boxed{\ell>c_0q\,p.}
 \tag{12}
\]
For B/C, cheap34 alone does NOT change their grouped coordinates
to the \(v\) scale. Section 5 explicitly supplies the missing test.

## 3. New internal-pair tests inside the original parent cells

For any one of the internal pairs \(e\in\{12,23,45,56\}\), suppose
\[
 \rho_e\le sU_4,\qquad \rho_e\le rsv.
 \tag{13}
\]
The second is only a fifth-layer TEST at the current threshold
\(rs\), not a fixed-\(s\) cheap-pair premise. We prove
\[
 \boxed{p>q^2s\lambda^2.}
 \tag{14}
\]

### 3.1 Tested12 or tested23 forces both right-tail pairs expensive

For \(e=12\) or \(23\), let \(L_e\) be the corresponding two-cell
split \(12|3\) or \(1|23\) of123. The original complete chain
\[
 P_2\longrightarrow P_3\longrightarrow L_e|4|56
                                      \longrightarrow S_e
 \tag{15}
\]
has only its fourth capacity unpriced at \(rs\). Its fourth risk
is \(\rho_e+d_{56}\), so failure gives
\[
 d_{56}>qsU_4.
 \tag{16}
\]
If \(d_{45}\le qsU_4\), the OTHER complete chain
\[
 P_2\longrightarrow P'_3=123|45|6
              \longrightarrow L_e|45|6\longrightarrow S_e
 \tag{17}
\]
would also be fully paid. In fact the exact third-risk difference is
\[
 R(P'_3)-R(P_3)=d_{45}-d_{56}\le d_{45},
 \tag{18}
\]
so the third risk is at most \(sU_3+qsU_4\le rsU_3\);
the fourth risk is \(\rho_e+d_{45}\le rsU_4\).
The original parent and test fifth are already paid.
Hence failure forces
\[
 d_{45}>qsU_4.
 \tag{19}
\]
The appearance of \(123|45|6\) in (17) is only this conditional
complete-chain test; it is not a theorem for the other 3+3 source class.

Now use the product for the three ORIGINAL atoms \(4,5,6\):
\[
 R(45)R(56)\le(H_4+H_5+H_6)R(456)\le v\,sU_2.
 \tag{20}
\]
The actual original parent supplies \(R(456)\le sU_2\).
The two factors are larger than \(qsU_4\) by (16),(19).
Dividing gives \(p>q^2s\lambda^2\), proving (14) in these cases.

### 3.2 Tested45 or tested56 forces both left pairs expensive

For \(e=56\), keep original \(P_3\). For \(e=45\), use
\(P'_3=123|45|6\). Equation (18) and (13) give
\[
 R(P'_3)\le R(P_3)+d_{45}\le sU_3+sU_4\le2sU_3.
 \tag{21}
\]
Here \(d_{45}\le\rho_{45}\le sU_4\). Thus the chosen third is
at most \(2sU_3\) in either case, and is affordable at \(rs\).

For \(e=56\), the two complete test chains have fourth layers
\(12|3|4|56\) and \(1|23|4|56\), followed by \(S_{56}\).
For \(e=45\), use fourth layers \(12|3|45|6\) and \(1|23|45|6\),
followed by \(S_{45}\). In all four chains the first layer is
actual \(P_2\), the chosen third is as just paid, and the fifth is
paid by (13). The fourth risks are respectively
\(\rho_e+d_{12}\) and \(\rho_e+d_{23}\). Therefore
\[
 d_{12}>qsU_4,\qquad d_{23}>qsU_4.
 \tag{22}
\]
The product inside the three original atoms \(1,2,3\) has the
actual third-cell budget:
\[
 R(12)R(23)\le(H_1+H_2+H_3)R(123)\le v\,sU_3.
 \tag{23}
\]
Consequently \(u>q^2s\lambda^2\), and \(p\ge u\) proves (14).
Neither product (20) nor (23) crosses the original \(3|4\) parent cut.

Combining (14) with the actual row's coarse bound (11), we obtain
\[
 \ell>c_0q^3s\lambda>r^3/8.
 \tag{24}
\]
This proves the internal-test exit whenever (13) holds.

## 4. Actual internal fine layers and the first cheap34 cases

Associate one internal pair with each actual fourth row:
\[
 (B,e)=(B,23),\quad(C,e)=(C,45),\quad
 (D,e)=(D,12),\quad(J,e)=(J,56).
 \tag{25}
\]
In every row \(S_e\) refines actual \(Q_4\), so
\(\rho_e\le R(Q_4)\le sU_4\).
If actual \(Q_5=S_e\), then \(\rho_e\le sv\); Section 3 covers
all \(\lambda\).
If actual \(Q_5=S_{34}\) and \(\lambda\le r\), then
\[
 \rho_e\le sU_4=s\lambda v\le rsv,
 \tag{26}
\]
so the same test exit applies. More generally it applies whenever
that internal pair happens to have \(\rho_e\le rsv\).

We record the original123 guard for the remaining \(\lambda>r\)
cases. Choose \(a\in\{12,23\}\) from (8), retain \(P_2,P_3\),
choose fourth \(12|3|4|56\) or \(1|23|4|56\), and append \(S_a\).
Its fourth risk is at most \(sU_3\), and its fifth risk at most
\(v(1+5\sqrt{su})\). Thus
\[
 \tau\le\max\{s,su/\lambda,1+5\sqrt{su}\}.
 \tag{27}
\]
Under (10) and \(\lambda>r\), either \(u>r\lambda>r^2\), or
\[
 u>\frac{(rs-1)^2}{25s}\ge\frac{r^2s}{100}\ge\frac{r^2}{50}.
 \tag{28}
\]
Hence in every such failure \(p\ge u>r^2/50\).
The separate original chain
\(P_2\to P_3\to1|23|4|56\to S_{56}\)
also gives \(\tau\le su\), but its fifth layer is not fixed-\(s\) cheap.

For D/J with actual cheap34 and \(\lambda>r\), the strong actual
coarse bound (12) immediately yields
\[
 \ell>c_0q p>c_0q r^2/50>r^3/100>r^3/128.
 \tag{29}
\]
This closes all D/J edges. B/C require the next additional step,
because their original coarse coordinates were grouped differently.

## 5. Cheap34 in B/C: a tested fourth or an original-cell product

Only actual \(Q_5=S_{34}\) remains. If the internal pair (25) is
affordable at \(rs\), Section 3 already applies. Otherwise the
remaining hypotheses are
\[
 \begin{array}{c|c|c|c}
 \text{actual row}&e&\rho_e>rsv&
              \text{complementary pair }f\\ \hline
 B&23&\rho_{23}>rsv&12\\
 C&45&\rho_{45}>rsv&56 .
 \end{array}
 \tag{30}
\]
Since \(\rho_e\le sU_4\), both rows have \(\lambda>r\),
and the guard conclusion (28) is available.

### 5.1 If the complementary increment is small, pay a matching test

Suppose \(d_f\le qsU_4\). Construct the TEST fourth
\[
 Q'_4=
 \begin{cases}
 D=12|34|5|6,&\text{actual row }B,\ f=12,\\
 J=1|2|34|56,&\text{actual row }C,\ f=56 .
 \end{cases}
 \tag{31}
\]
It has risk \(\rho_{34}+d_f\le sv+qsU_4\le rsU_4\).
This is only an \(rs\)-level test, not an actual \(s\)-level bottom
edge. Its matching third \(M=12|34|56\) is explicitly paid:
\[
 \begin{split}
 R(M)
 &=H_0+d_{12}+d_{34}+d_{56}\\
 &\le H_0+d_{123}+d_{56}+d_{34}
  =R(P_3)+d_{34}\le sU_3+sv\le2sU_3.
 \end{split}
 \tag{32}
\]
This uses \(d_{12}\le d_{123}\) and actual cheap34,
not any fixed price for a compatible coarse parent.

Now test the two complete chains separately:
\[
 \begin{split}
 12|3456&\longrightarrow M\longrightarrow Q'_4\longrightarrow S_{34},\\
 1234|56&\longrightarrow M\longrightarrow Q'_4\longrightarrow S_{34}.
 \end{split}
 \tag{33}
\]
Their lower three prices are at most \(2s,rs,s\). Failure therefore
forces BOTH coarse risks above \(rsU_2\). The exact differences
relative to original \(P_2\) are
\[
 \begin{split}
 R(12|3456)-R(P_2)&=J(3,456)-J(12,3)\le\ell Z_3,\\
 R(1234|56)-R(P_2)&=J(123,4)-J(4,56)\le\ell Y_4.
 \end{split}
 \tag{34}
\]
Thus \(\ell Z_3,\ell Y_4>qsU_2\), and ACTUAL cheap34 pays
\[
 sv\ge R(34)\ge c_0\min(Z_3,Y_4)>c_0qsU_2/\ell.
 \tag{35}
\]
We have now proved \(\ell>c_0q p\) for these B/C cases, rather
than merely assuming it from their original grouped coordinates.
Equation (28) gives exactly the cubic consequence (29).
No matching corollary is invoked: its coarse ancestors are each
tested as part of a displayed complete chain.

### 5.2 Otherwise two expensive internal pairs force cubic flat2 scale

Suppose instead \(d_f>qsU_4\). Equation (30), using
\(\rho_e\le v+R(e)\), gives
\[
 R(e)>(rs-1)v,\qquad R(f)\ge d_f>qs\lambda v.
 \tag{36}
\]
For B these are the original pairs \(23,12\), and
\[
 R(12)R(23)\le(H_1+H_2+H_3)R(123)\le v\,sU_3,
 \quad u>q\lambda(rs-1).
 \tag{37}
\]
For C they are the original pairs \(45,56\), and
\[
 R(45)R(56)\le(H_4+H_5+H_6)R(456)\le v\,sU_2,
 \quad p>q\lambda(rs-1).
 \tag{38}
\]
Thus in both cases \(p>q\lambda(rs-1)\).
Since \(\lambda>r,\ s\ge2,\ q\ge r/2\), we have \(rs-1\ge r\)
and
\[
 p>r^3/2,\qquad
 \ell\ge c_0(p-1)>r^3/8.
 \tag{39}
\]
All product inputs are original intrinsic entropy, and the merged
cells are exactly original123 or456. There is no cross-parent
budget such as \(R(3456)\le sU_2\).

## 6. Complete local cover, target constant and endpoints

The cross-parent fourth shapes B/C/D/J have eight actual fine
edges in total. Actual internal fine layers and all
cheap34 cases with an affordable internal test are covered by
Section 3. The cheap34 cases with \(\lambda\le r\) always have
such a test. For the remaining \(\lambda>r\) cases, D/J use
Section 4, while B/C use the exhaustive \(d_f\) split in Section 5.
Therefore every cross-parent row satisfies
\[
 r\ge16,\quad\tau>rs\quad\Longrightarrow\quad\ell>r^3/128.
 \tag{40}
\]
Set \(r=16\ell^{1/3}\ge16\). Strict failure would imply
\(\ell>32\ell\), which is impossible. The other six fourth shapes
already give \(2s\le16s\ell^{1/3}\). This proves (7) from the
explicit actual bottom edge (6).

For \(s\ge2T\), the accepted
[M9 exact interval adjacent witness](../round9_adjacent_composition/interval_witness.md)
supplies (6), since \(2\tau_{45}\le2T\le s\).
No independent 3/4 witness is needed by this proof; the definition
of \(T\) nevertheless remains the original maximum of all three
adjacent optima. Hence the common-threshold claim follows,
and \(s=t=2T\) gives the target constant32 in (5).

All displayed candidate partitions are nonempty original-atom cells
of exact capacities \(2,3,4,5\), with each next layer refining the
previous one. They are admissible competitors for the original
unrestricted noncontiguous at-most objective; that optimization
domain is not replaced by interval chains. Bounds from different
complete chains are compared, never spliced.

All strict lower bounds were derived from failure of complete
chains whose other layers are explicitly paid, or from current
case assumptions. Products are used forward with actual upper
budgets. Equalities \(d_{45}=qsU_4,\ d_f=qsU_4,\ \rho_e=rsv\),
and \(\lambda=r\) all belong to the affordable side of the splits.
No denominator is zero because \(v>0\).

The accepted entropy inequalities allow endpoint and tied posteriors
by continuity. For M9 keep masses fixed, perturb to strictly
ordered interior posteriors and take a subsequence with constant
finite interval witnesses. Because \(v>0\), all needed denominators
remain positive nearby; the finite minima over partitions and
chains, including the adjacent optima defining \(T\), are continuous.
The limit retains the original \(2T\) budgets in (6).
Only the global M9 statement is applied to the perturbed sources;
the special certificates (4) need not persist there. The present
proof is applied on the original source with the limiting witness.

## 7. Exact scope and costs

This is only an upper bound for actual \(P_2=123|456\) and
\(P_3=123|4|56\) under the stated original budgets. A conditional
test using \(123|45|6\) proves no theorem for that other 3+3
certificate class. No class-specific matching lower bound,
general \(G_6\) closure, or global \(\Theta\) result is claimed.
The M15 matching lower family is not imported into this class.
Old global mathematical-verification and neural-network
quality, scale and total-cost obligations remain open.

Scientific numerical executions, parameter scans, training and
scientific numerical runtime are all zero. Author notes are
[b_branch.md](b_branch.md), [c_branch.md](c_branch.md) and
[dj_branch.md](dj_branch.md). Their discussions and self-checks
are not the round's single independent formal review.
