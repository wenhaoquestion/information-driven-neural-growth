# M30: a cubic-root bound for the five-atom 2+3 crossing

## 1. The actual source class and theorem

There are six indivisible original states, masses
\(m_i\ge\gamma>0\) summing to one, and ordered binary
posteriors \(0\le x_1\le\cdots\le x_6\le1\). Endpoints
and ties are permitted. Use natural-log Shannon TOTAL risks
\[
 R(D)=M_Dh(x_D),\quad R(P)=\sum_{D\in P}R(D),
 \quad H_i=m_ih(x_i),\quad H_0=\sum_iH_i,
\]
\[
 d_D=R(D)-\sum_{i\in D}H_i,\qquad\rho_D=H_0+d_D.
\]
For a pair \(e\), \(S_e\) is its exact-five partition of
risk \(\rho_e\). Each \(U_k\) is the same source's true
deterministic at-most \(k\)-cell minimum, allowing arbitrary
noncontiguous cells. Let
\[
 v=U_5>0,\quad\ell=1+\log(1/\gamma),\quad c_0=2\log2,
 \qquad p=U_2/v,\quad u=U_3/v,\quad\lambda=U_4/v.
\]
Thus \(p\ge u\ge\lambda\ge1\), \(H_0\le v\).
The full price \(\tau\) minimizes the largest original
normalized risk over one nested at-most 2/3/4/5 chain. Retain
the actual same-source benchmark
\[
 T=\max(\tau_{23},\tau_{34},\tau_{45}),\qquad t=2T.
\]
Each admissible normalized risk is at least1, so \(T\ge1\).

**Target theorem.** Assume the actual nested certificates
\[
 P_2=12345|6,\quad R(P_2)\le tU_2,
 \qquad P_3=12|345|6,\quad R(P_3)\le tU_3.
\tag{1}
\]
Then, without any midpoint, prescribed fine pair, shared middle
endpoint or original-third cheap-fourth hypothesis,
\[
                      \boxed{\tau/T\le256\ell^{1/3}.}
\tag{2}
\]
The larger constant comes from the supplied G transfer. The new
B/F configurations proved below have the stronger bound
\(\tau\le3t\ell^{1/3}\).

We also retain an explicit general-threshold form. If \(s\ge2T\)
and the original certificates have budgets \(sU_2,sU_3\), then
\[
                            \tau\le128s\ell^{1/3}.
\tag{3}
\]
This form keeps the actual independent witnesses guaranteed by
the original \(T\). For the local B/F lemma alone, arbitrary
\(s\ge2\) is enough when its actual bottom edge is explicitly
assumed. These two scopes are not identified.

## 2. Accepted inputs and the supplied direct exits

The accepted [M20 ordered entropy product](../round20_right_matching_class/product_bridge.md)
states, for ordered positive-mass aggregates \(A,B,C\),
\[
 R(AB)R(BC)\le[R(A)+R(B)+R(C)]R(ABC).
\tag{4}
\]
Here a juxtaposition denotes a disjoint union. The accepted
[M21 true-flat-two bound](../round21_right_same_half/THEORY.md)
gives
\[
                             p\le1+\ell/c_0.
\tag{5}
\]
We use these statements at their original TOTAL-risk scope.
No directional label-mass estimate or M12 guard is required
by the final new argument.

[M9 Theorem 2](../round9_adjacent_composition/THEORY.md)
applies to each \(k=2,3,4\). For \(s\ge2T\), choose
an actual exact interval bottom edge
\[
 Q_5\text{ refines }Q_4,\qquad
 R(Q_4)\le sU_4,\quad R(Q_5)\le sv.
\tag{6}
\]
It is independent of the original third layer. Endpoint extension
is justified in Section 6, with no persistence assumption for
the special original certificates on perturbing sources.

The following whole-cell reduction and G transfer were supplied
in QUESTION and are not new M30 discoveries. If an original
\(P_3\)-cell contains two whole \(Q_4\)-cells, merge them
to obtain \(V_3\) with risk at most \(s(U_3+U_4)\).
At most one \(V_3\)-cell contains6. The other two whole
cells lie inside12345; merging them gives \(V_2\) of risk
at most \(s(U_2+U_3+U_4)\). This is one complete chain
\(V_2,V_3,Q_4,Q_5\), of price at most \(3s\).

Among the ten exact interval four-cell shapes, only
\[
 B=1|234|5|6,\qquad F=1|23|45|6,\qquad G=1|23|4|56
\tag{7}
\]
lack that first whole-cell containment. Their exact-five
refinements retain, respectively,23/34,23/45, and23/56.

For \(G\), the actual \(R(56)\le R(G)\le sU_4\)
allows the actual matching and right-parent certificates
\[
\begin{split}
 R(12|34|56)&\le R(P_3)+d_{56}\le2sU_3,\\
 R(1234|56)&\le R(12345)+R(56)\le2sU_2.
\end{split}
\tag{8}
\]
The first comparison uses \(R(34)+H_5\le R(345)\).
At the unchanged source's common threshold \(a=2s\ge2T\),
the accepted [M28 matching corollary](../round28_middle_cheap_pair/MATCHING_COROLLARY.md)
gives
\[
                        \tau\le64a\ell^{1/3}
                                  =128s\ell^{1/3}.
\tag{9}
\]
No cheap56 certificate is used. The independent M9 witnesses
required by that corollary still have budgets at most \(aU_k\).
This transfer does not redefine \(T\) or remove the factor2.

It remains to prove a uniform new bound for B/F.

## 3. New three-aggregate bridge inside the actual parent

Fix any \(s\ge2\). Assume the original \(P_2,P_3\)
have budgets \(sU_2,sU_3\), and explicitly assume a bottom
edge (6) of the form
\[
 Q_4=A|B'|C|6,
 \qquad A<B'<C,
 \qquad A\cup B'\cup C=\{1,2,3,4,5\}.
\tag{10}
\]
The three groups are nonempty ordered original-atom unions.
The letter \(B'\) denotes the middle aggregate, distinct
from the particular fourth shape B in (7).

First, one entire chain retaining the original witnesses is
\[
 P_2\longrightarrow P_3\longrightarrow12|34|5|6
                           \longrightarrow S_{12}.
\tag{11}
\]
Both finer risks are at most \(R(P_3)\le sU_3\).
Its fourth and fifth prices are at most \(su/\lambda\)
and \(su\), while its second and third prices are at most
\(s\). Consequently
\[
                               \tau/s\le u.
\tag{12}
\]
The fifth layer in (11) is not claimed cheap at threshold \(s\).
Its actual \(su\) bound is kept throughout.

Now consider the two third-layer candidates
\[
 V_L=(A\cup B')|C|6,
 \qquad V_R=A|(B'\cup C)|6.
\tag{13}
\]
Each is coarser than the same actual \(Q_4\), finer than
the original \(P_2\), and therefore gives a separate complete
chain \(P_2,V_j,Q_4,Q_5\). No budget for either new third
is assumed before it is proved.

The product (4) uses two actually paid quantities:
\[
 R(A)+R(B')+R(C)\le R(Q_4)\le sU_4,
 \qquad R(AB'C)=R(12345)\le R(P_2)\le sU_2.
\]
It follows that
\[
 R(AB')R(B'C)\le s^2U_2U_4,
 \qquad\min\{R(AB'),R(B'C)\}\le s\sqrt{U_2U_4}.
\tag{14}
\]
Choose the third candidate associated with the smaller raw merged
risk. Its other two cells have total risk at most
\(R(Q_4)\le sU_4\): these cells are \(C,6\) for
\(V_L\), or \(A,6\) for \(V_R\). Thus the selected
whole third partition satisfies
\[
                    R(V_j)\le s\sqrt{U_2U_4}+sU_4.
\tag{15}
\]
In particular the original TOTAL baseline, including atom6,
has not been dropped.

The corresponding full chain has all other prices at most \(s\),
so (15) proves
\[
 \tau/s\le
 \max\left\{1,\frac{\sqrt{p\lambda}}u+\frac\lambda u\right\}
                  \le1+\sqrt{p/u},
\tag{16}
\]
where \(\lambda\le u\) was used. Combining two bounds
on the **same full-chain optimum**, (12) and (16), gives
\[
            \boxed{\tau/s\le\min\{u,1+\sqrt{p/u}\}
                                      \le1+p^{1/3}.}
\tag{17}
\]
For the last step, if \(u\le p^{1/3}\), use the first
term; otherwise \(\sqrt{p/u}<p^{1/3}\), and use the
second. This selects one entire legal chain, rather than
splicing levels of the two chains.

Since \(c_0>1\), \(\ell\ge1\), and (5) implies
\(p\le1+\ell/c_0\le2\ell\), the new bridge proves
\[
                  \boxed{\tau\le s(1+p^{1/3})
                                      \le3s\ell^{1/3}.}
\tag{18}
\]
Every source-dependent ratio has been explicitly eliminated.
The local lemma uses its actual bottom budget; it does not
claim that the original two certificates alone provide (10).

## 4. The B/F applications and an independent failure derivation

For the particular bottom B in (7), take
\[
 A=1,\quad B'=234,\quad C=5.
\]
The two thirds in (13) are \(1234|5|6\) and
\(1|2345|6\). Both actual fine choices \(S_{23}\)
and \(S_{34}\) refine B, so the entire argument applies
without a fine-pair case split. In particular it does not
assume a nonexistent \(R(1234)\le sU_3\) budget.

For bottom F, take
\[
 A=1,\quad B'=23,\quad C=45.
\]
The two thirds are \(123|45|6\) and \(1|2345|6\),
and either actual \(S_{23}\) or \(S_{45}\) is compatible.
The leftover \(R(45)+H_6\) in the first third is paid by
the actual \(R(F)\le sU_4\). It is not an intrinsic
baseline to be discarded.

The B and F branches also derived the following equivalent
failure mechanism separately, retained in their notes. Suppose
\(\tau>rs\), \(r\ge16\), \(q=r-1\). From (12),
\(u>r\). In each of the two complete chains using (13),
only the third can exceed \(rs\). Subtracting its other
cells of total risk at most \(sU_4\le sU_3\), both
raw merged risks exceed \(qsU_3\). The product (14) gives
\[
                   p>q^2u^2/\lambda\ge q^2u>q^2r.
\tag{19}
\]
Then (5) gives \(\ell>c_0(q^2r-1)>r^3/8\), and the
looser local bound \(16s\ell^{1/3}\) follows. The direct
construction (18) is stronger and avoids a contradiction
threshold. Both derivations preserve the different \(U_2\),
\(U_3\), and \(U_4\) scales.

The new scientific ingredient is the use of two compatible
third candidates with their product paid by the actual fourth
and coarse parent, followed by the explicit optimization in (17).
Neither the old shape list nor the old whole-cell exchange alone
pays these crossing thirds.

## 5. Complete finite coverage and target normalization

At \(s\ge2T\), M9 provides (6). If the first whole-cell
merge exists, Section 2 gives \(\tau\le3s\). Otherwise
the only shapes are B/F/G. The two new B/F cases give
\(\tau\le3s\ell^{1/3}\), independently of which actual
fine pair they retain. The supplied G transfer gives (9).
Thus all actual bottom edges are covered, and the largest
coefficient is128, proving (3).

Taking the original \(s=t=2T\) gives
\(128s\ell^{1/3}=256T\ell^{1/3}\), establishing (2).
The proof never enlarges or redefines the same-source \(T\).
No independent middle witness is used in the new B/F proof;
the G call retains the actual adjacent-budget requirements of
the accepted matching corollary.

## 6. Endpoints, definitions and exact scope

All displayed partitions use nonempty unions of the six original
atoms, with the stated exact capacities and nesting. They are
therefore admissible for the unrestricted noncontiguous at-most
optimization; the denominator is never changed to an interval
minimum. Positive \(v\) keeps every original \(U_k\) and
the divisions by \(u\) positive.

The M20 product and the true-flat-two bound allow endpoints
and ties. The M9 witness is extended exactly as in M27--M29:
fix masses, use strictly ordered interior posterior perturbations,
and note continuity of each finite partition risk and all finite
normalized minima in a neighborhood where \(U_5>0\). From
finitely many exact interval bottom pairs take a constant
subsequence. The limit preserves its budgets and nesting, without
requiring the current special P2/P3 certificates on the
perturbing sources. The G call may obtain its independent 3/4
edge by the same argument.

The proof's branch-level contributions are in
[triple_b.md](triple_b.md), [pairs_f.md](pairs_f.md), and
[alternative.md](alternative.md). Their analyses are proof
authorship, distinct from the single formal independent review.
No M12 guard, fictitious shared middle endpoint, \(R(3456)\)
budget, or assumed \(R(1234)\) third budget is needed.

This is an upper theorem for precisely the frozen M30 class.
There is no matching lower family or Theta statement for it,
no automatic result for other 3+2+1 classes, and no general-G6
closure. The old full mathematical and actual neural quality,
scale and total-cost obligations remain open. Scientific numerical
executions, training, scans and numerical runtime are zero.
