# M26: the affordable pair12/pair45 repair and nonmatching transfers

This is a bounded analytic subtask, not the formal independent review.
QUESTION.md, protocol.md and the entire M22 affordable_left.md were
read. The M22 scope and the actual M23--M25 theorem inputs were
checked without rerunning their accepted proofs. Only this file is
written. Scientific numerical executions and runtime are zero.

## 1. Assumptions and the new result

Keep the six original indivisible ordered binary states, masses at
least gamma, the true unrestricted deterministic at-most TOTAL flat
minima, and the original whole-chain objective. At an actual common
threshold \(s\ge2\), assume
\[
 P_2=12|3456,\quad P_3=12|34|56,\quad
 R(P_k)\le sU_k,\quad \rho_{23}\le sv,\quad
 C_4(P_3)\le2sU_4,\qquad v=U_5>0.
\tag{1}
\]
Write \(H_0=\sum_iH_i\le v\), \(\ell=1+\log(1/\gamma)\),
\(c_0=2\log2\), \(u=U_3/v\), and \(\rho_e=H_0+d_e\).
Additional actual witnesses used below have their budgets stated
explicitly; they are not inferred from (1) at arbitrary \(s\).

The new lemma concerns
\[
 E=12|3|45|6,\qquad R(E)\le sU_4,
\]
and either actual third ancestor
\[
 S_A=12|345|6,\qquad S_B=12|3|456,
 \qquad R(S_A)\le sU_3\ \text{or}\ R(S_B)\le sU_3.
\tag{2}
\]
There is no costly-matching assumption and no midpoint condition.
We prove
\[
 \boxed{\tau\le16s\ell^{1/3}.}
\tag{3}
\]
The key addition to M22 is to replace its costly comparison of
34 and 56 with the simultaneous fine-price obstruction supplied
by the affordable matching chain itself.

## 2. All matching pairs are expensive under full failure

Let \(r\ge16\) and suppose \(\tau>rs\). Fix an affordable
matching fourth refinement \(Q_4\) from (1). For any
\(e\in\{12,34,56\}\), there is an exact matching fourth
refinement \(Q_4^{(e)}\) retaining \(e\), with
\[
 R(Q_4^{(e)})\le R(Q_4)+d_e\le2sU_4+d_e.
\]
If \(e\) is absent, keep it and either retained pair of \(Q_4\),
splitting the other original pair. The displayed bound is then
immediate from the exact TOTAL baseline \(H_0\).

If \(\rho_e\le(r-2)sv\), the single complete chain
\[
 P_2\longrightarrow P_3\longrightarrow Q_4^{(e)}
 \longrightarrow S_e
\]
has four prices at most
\[
 s,\qquad s,\qquad
 2s+(r-2)s\,v/U_4\le rs,\qquad(r-2)s.
\]
This contradicts full failure. Thus the accepted M22 insertion
necessity applies simultaneously:
\[
 \rho_{12},\rho_{34},\rho_{56}>(r-2)sv.
\tag{4}
\]
This finite implication supplies no comparison of these risks
with \(sU_4\). No such comparison is needed below.

## 3. A genuine quadratic amplification at the third level

Both \(S_A\) and \(S_B\) refine the actual \(P_2\). Therefore
\[
 P_2\longrightarrow S_A\ \text{or}\ S_B
 \longrightarrow E\longrightarrow S_{45}
\tag{5}
\]
is a complete exact chain. Its first three prices are at most
\(s\), so full failure forces
\[
 \rho_{45}>rsv.
\tag{6}
\]
For every pair \(ij\),
\(\rho_{ij}-R(ij)=H_0-H_i-H_j\le v\). Consequently
\[
 R(34),R(56)>[(r-2)s-1]v,\qquad
 R(45)>(rs-1)v.
\tag{7}
\]
Apply the accepted ordered original-three-atom entropy product:
\[
 R(34)R(45)\le(H_3+H_4+H_5)R(345)\le vR(345)
\]
in case \(S_A\), or
\[
 R(45)R(56)\le(H_4+H_5+H_6)R(456)\le vR(456)
\]
in case \(S_B\). The selected triple is a cell of the actual
third witness and hence has risk at most \(sU_3\). We obtain
the actual middle-scale lower bound
\[
 \boxed{u>
 \frac{[(r-2)s-1](rs-1)}{s}.}
\tag{8}
\]
This is a new consequence of simultaneous full-chain failures.
It is not obtained by replacing \(p=U_2/v\) with \(u\), and
does not use an unproved costly inequality such as
\(d_{34}\ge\rho_{45}\).

## 4. The two complete recoded chains give the same U3 scale

Let
\[
 W_4=1|23|45|6.
\]
Its exact difference from the actual fourth layer is
\[
 R(W_4)-R(E)=d_{23}-d_{12}\le d_{23}\le sv,
\]
so
\[
 R(W_4)\le sU_4+sv\le2sU_4.
\tag{9}
\]
Let \(Y_3=m_3x_3\), \(Z_2=m_2(1-x_2)\), and define
\(C_L=123|456\), \(C_R=1|23456\). The accepted ordered
directional estimates give
\[
\begin{split}
 R(C_L)-R(P_2)&=J(12,3)-J(3,456)\le\ell Y_3,\\
 R(C_R)-R(P_2)&=J(2,3456)-d_{12}\le\ell Z_2.
\end{split}
\tag{10}
\]

### Case SA

Use the two whole chains
\[
\begin{split}
 C_L&\longrightarrow123|45|6\longrightarrow W_4
      \longrightarrow S_{23},\\
 C_R&\longrightarrow1|2345|6\longrightarrow W_4
      \longrightarrow S_{23}.
\end{split}
\tag{11}
\]
The third-layer differences from the same actual \(S_A\) are
\[
\begin{split}
 R(123|45|6)-R(S_A)&=J(12,3)-J(3,45)\le\ell Y_3,\\
 R(1|2345|6)-R(S_A)&=J(2,345)-d_{12}\le\ell Z_2.
\end{split}
\tag{12}
\]
For either whole chain, put \(a=Y_3\) or \(a=Z_2\),
respectively. Its four prices are at most
\[
 s+\ell a/U_2,\qquad s+\ell a/U_3,\qquad2s,\qquad s.
\tag{13}
\]
Thus \(\ell a\le(r-1)sU_3\) would pay the entire chain
at \(rs\), since \(U_2\ge U_3\) and \(r\ge2\).

### Case SB

The left chain is the first chain in (11); its third difference
from \(S_B\) is
\[
 R(123|45|6)-R(S_B)
 =J(12,3)+R(45)+H_6-R(456)\le\ell Y_3.
\tag{14}
\]
For the right chain use
\[
 C_R\longrightarrow1|23|456\longrightarrow W_4
 \longrightarrow S_{23}.
\tag{15}
\]
Its third risk is at most
\[
 R(S_B)+d_{23}-d_{12}\le sU_3+sv\le2sU_3.
\]
The left chain has the prices (13) with \(a=Y_3\), while
the right chain has prices at most
\[
 s+\ell Z_2/U_2,\qquad2s,\qquad2s,\qquad s.
\tag{16}
\]
If \(\ell Z_2\le(r-1)sU_3\), this entire right chain is
again paid at \(rs\).

In both cases, full failure therefore gives the simultaneous
strict inequalities
\[
 \ell Y_3>(r-1)sU_3,\qquad
 \ell Z_2>(r-1)sU_3.
\]
The actual cheap23 budget pays
\[
 sv\ge\rho_{23}\ge F(Z_2,Y_3)
    \ge c_0\min(Z_2,Y_3),
\]
which yields
\[
 \boxed{\ell>c_0(r-1)u.}
\tag{17}
\]
This sharpening from \(r-2\) to \(r-1\) is only the
explicit budget computation above, not a needed sharp-constant
claim. Using the weaker \(r-2\) would also close the result.

## 5. Finite conclusion and endpoints

For \(r\ge16\), \(s\ge2\), both
\([(r-2)s-1]\) and \((rs-1)\) are at least \(rs/2\).
Thus (8) gives \(u>r^2s/4\ge r^2/2\). Equations (8),(17)
prove, for either actual third witness in (2),
\[
 \ell>c_0(r-1)
       \frac{[(r-2)s-1](rs-1)}s>r^3/8.
\tag{18}
\]
Taking \(r=16\ell^{1/3}\) rules out strict failure and
proves (3). There is no division by a label mass. If \(Y_3\)
or \(Z_2\) vanishes, its entire recoded chain already has
constant price. All product and directional inputs permit tied
and endpoint posteriors. Positive \(v\) keeps the original
normalized denominators positive. All displayed cells are
nonempty unions of the original states.

The remaining actual third ancestor of E is \(123|45|6\).
For it, the chain
\[
 123|456\longrightarrow123|45|6\longrightarrow W_4
 \longrightarrow S_{23}
\]
has prices at most \(2s,s,2s,s\): the coarse bound uses
\(R(123)\le sU_3\) and the actual left-parent bound
\(R(456)\le R(3456)\le sU_2\). It requires no entropy
amplification and no costly condition.

## 6. Bounded coverage of the other nonmatching fourth shapes

Assume now that an actual exact interval pair \(S_3,S_4\)
is supplied at budgets \(sU_3,sU_4\), with \(S_4\) refining
\(S_3\). This pair is an additional input at general \(s\).
At \(s=2T\), the accepted M9 reduction supplies it.
The following transfers keep the same original \(T\) and all
true denominators. They do not exclude any matching fourth shape.

* **123|4|5|6.** Use
  \(123|456\to123|4|56\to S_4\to S_{23}\).
  The coarse risk is at most \(sU_4+sU_2\le2sU_2\);
  the third risk is \(R(S_4)+d_{56}\le sU_4+sU_3\le2sU_3\).
  The last two prices are at most \(s,s\). Thus \(\tau\le2s\).

* **1|234|5|6.** Construct \(S'_3=1|234|56\), with exact
  risk \(R(S_4)+d_{56}\le sU_4+sU_3\le2sU_3\).
  Keep \(S'_4=S_4\). Every original certificate and both
  new witnesses fit the common threshold \(2s\). The accepted
  midpoint-free M25 theorem gives \(\tau\le32s\ell^{1/3}\).
  No actual-right-parent budget is used.

* **1|2|345|6.** M22 THEORY Section 8 / remaining_interfaces
  Section 10.1 proves \(\tau\le16s\ell^{1/3}\) from this
  actual fourth budget alone. Its proof has no costly hypothesis
  and needs no particular actual third ancestor.

* **1|2|3|456.** Construct \(S'_3=1|23|456\) and
  \(S'_4=1|23|4|56\). The third risk is
  \(R(S_4)+d_{23}\le2sU_3\); the fourth risk is no larger
  than that same quantity and, more specifically, at most
  \(R(S_4)+d_{23}\le2sU_4\). They are nested. Applying
  M22's retained23 theorem at the common threshold \(2s\)
  gives \(\tau\le32s\ell^{1/3}\).

* **12|3|45|6.** Sections 1--5 above prove
  \(\tau\le16s\ell^{1/3}\) for both non-direct third
  ancestors using (1); the third ancestor \(123|45|6\)
  gives \(\tau\le2s\). This is the new affordable-branch
  repair, not a use of the old costly exclusion.

* **1|23|45|6.** Its three interval third ancestors are
  \(123|45|6\), \(1|2345|6\), and \(1|23|456\).
  For the first, \(123|456\to S_3\to S_4\to S_{23}\)
  has prices at most \(2s,s,s,s\), since
  \(R(123)\le sU_3\) and \(R(456)\le sU_2\).
  The second is exactly the accepted M24 central theorem,
  and the third is exactly the M22 retained23 theorem;
  each has \(\tau\le16s\ell^{1/3}\) at threshold \(s\).

* **1|23|4|56.** Its three interval third ancestors are
  \(123|4|56\), \(1|234|56\), and \(1|23|456\).
  The first has the same direct chain and prices
  \(2s,s,s,s\). The second is the accepted M23 second
  crossing, together with its already accepted two half-domain
  extensions; the third is M22 retained23. Each has the
  uniform bound \(\tau\le16s\ell^{1/3}\).

An exact interval four-cell partition of six atoms has either one
triple and three singletons, or two pairs and two singletons.
The seven shapes above are precisely the nonmatching possibilities;
the other three are the matching refinements of P3 and remain
separate cases. No costly exclusion is invoked to delete them.
For all seven nonmatching shapes under (1) and their stated actual
witness budgets, the uniform bound supplied here is
\[
                         \tau\le32s\ell^{1/3}.
\tag{19}
\]
At \(s=2T\), this is normalized constant 64 for this part of
the affordable class. It is not by itself a theorem for the three
remaining matching shapes or the full M26 class.

## 7. Failure history and exact scope

The old costly relation \(d_{34},d_{56}\ge\rho_{45}\)
cannot be imported into (1). This note does not attempt to prove
it. The successful replacement uses the weaker but simultaneous
fine-scale lower bounds (4),(6), with their exact \(-v\) TOTAL
baseline corrections. The selected raw triple then has a genuine
actual \(sU_3\) upper budget. No \(U_2/v\) lower bound is
substituted for this middle-scale calculation.

No faster-family search, numerical batch, installation, paid
computation, upload, user-chat creation or message was performed.
No matching lower bound, Theta claim, full-left-class theorem,
general G6 closure, external originality claim, or actual neural
quality/scale/total-cost benefit is established by this note.
