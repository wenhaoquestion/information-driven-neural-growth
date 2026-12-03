# M15: independent coarse and membership check

The frozen new family passes. This note independently checks source
legality, every noncontiguous two- and three-cell possibility, the
actual adjacent \(2/3\) price, and the literal M15 hypotheses.
No numerical work or old-family certificate is used.

## 1. Source and original mass floor

For real \(b\to\infty\), put \(L=b^3\), \(w=e^{-L}\), and use
\[
\begin{split}
(m_1,\ldots,m_6)&=
\left(\sqrt w,w,w,\frac{we^{b^2}}{b^2},w,
1-\sqrt w-3w-\frac{we^{b^2}}{b^2}\right),\\
(x_1,\ldots,x_6)&=
\left(w^2,b^{-2},1-b^{-1},1-e^{-b^2},
1-e^{-2b^2},1-w^2\right).
\end{split}                                                   \tag{1}
\]
All first five masses tend to zero, so \(m_6\to1\). Eventually all
masses are positive, all six means are distinct and strictly ordered
inside \((0,1)\), and \(x_2<1/2<x_3\). The exact minimum original
mass is
\[
\gamma=w=m_2=m_3=m_5,\qquad \log(1/\gamma)=b^3=L.              \tag{2}
\]
Indeed \(m_1/w=e^{L/2}\), \(m_4/w=e^{b^2}/b^2\), and \(m_6/w\)
all exceed one eventually. There is no subsource renormalization.

Write \(H_i=m_ih(x_i)\), \(H_0=\sum_iH_i\), and
\(R(B)=M_Bh(p_B/M_B)\). For minority mass \(z=o(M)\), use
\[
Mh(z/M)=z\{\log(M/z)+1\}+O(z^2/M).                           \tag{3}
\]
This gives \(H_4\sim w\), \(H_2=O(w\log b/b^2)\),
\(H_3=O(w\log b/b)\), and \(H_1+H_5+H_6=o(w)\). Hence
\[
H_0\sim w.                                                  \tag{4}
\]

## 2. Independently checked pair and group estimates

The pair TOTAL risks needed for coarse exclusions are
\[
\begin{array}{c|c}
ij&R(ij)\\ \hline
12&(\frac12+o(1))wb\\
13,\ 15&(\frac12+o(1))wb^3\\
14&(\frac12+o(1))wb\,e^{b^2}\\
16&(\frac12+o(1))b^3e^{-b^3/2}\\
24&(1+o(1))wb^2\\
26&(1+o(1))wb^3\\
34,\ 46&(1+o(1))wb\\
36&(1+o(1))wb^2.
\end{array}                                                   \tag{5}
\]
For 12, the minority mass is \(w/b^2\) and its logarithm is
asymptotic to \(L/2\). For 13 and 15 it is \(w(1+o(1))\)
with the same logarithm. Pair 14 uses \(m_4(1+o(1))\) with
logarithm \(L/2-b^2+2\log b\sim L/2\). Pair 16 uses minority
mass \(m_1(1+o(1))\) in total mass tending to one.

Pairs 24 and 26 use zero mass \(w(1+o(1))\), with logarithms
asymptotic to \(b^2,L\), respectively. Pairs 34 and 36 use
zero mass \(w/b(1+o(1))\), with those same two logarithms.
Pair 46 uses zero mass \(w/b^2(1+o(1))\) with logarithm
asymptotic to \(L\).

The other pair TOTAL risks satisfy
\[
R(23)\sim R(25)\sim2w\log2,\quad R(35)=O(w\log b/b)=o(w),
\quad R(45)\sim w,\quad R(56)=o(w).                          \tag{6}
\]
In particular \(R(45)\sim w\) includes \(H_4\); its Jensen
gap is \(o(w)\), as required by the fine-pair census.

Direct group calculations give
\[
\begin{split}
R(456)&\sim wb,&R(345)&\sim wb,&R(3456)&\sim wb^2,\\
R(23456)&\sim wb^3,&
R(235)&\sim(3\log3-2\log2)w.
\end{split}                                                   \tag{7}
\]
The zero masses of 456, 345, and 3456 are asymptotic to
\(w/b^2,w/b,w/b\), against total masses asymptotic to
\(1,m_4,1\). Group 23456 has zero mass asymptotic to \(w\)
in mass tending to one. Group 235 has mass \(3w\) and limiting
label masses \(w,2w\).

All these estimates concern finitely many expressions and hold
simultaneously. A cell's risk is at least that of any contained
pair, with no contiguity restriction.

## 3. Every two-cell partition

The actual candidate
\[
P_2=12\mid3456
\]
has risk \((1+o(1))wb^2\). At that scale, a partition cannot
contain any of \(13,14,15,16,26\), since each costs at least
\((1/2+o(1))wb^3\). The cell of atom 1 must therefore be
singleton 1 or exactly 12. In the singleton case its complement
contains 26. Thus the only possible two-cell partition on the
\(O(wb^2)\) scale is \(12\mid3456\). Consequently
\[
\boxed{U_2\sim wb^2,\qquad 12\mid3456
\text{ is eventually the unique flat-two minimizer}.}       \tag{8}
\]
This exhausts noncontiguous partitions as well as interval ones.

## 4. Every three-cell partition

A three-cell partition at scale \(O(wb)\) must avoid
\[
\mathcal F=\{13,14,15,16,24,26,36\}.                        \tag{9}
\]
The minimum pair scale in this finite set is
\((1+o(1))wb^2\). Atom 1 is therefore singleton or belongs
to exactly the cell 12.

If its cell is 12, the other two cells partition \(3,4,5,6\).
The cell containing 3 cannot contain 6. It is exactly one of
\(3,34,35,345\), and the complement is forced. The four
possibilities are
\[
12\mid3\mid456,\quad12\mid34\mid56,\quad
12\mid35\mid46,\quad12\mid345\mid6.                          \tag{10}
\]
Each has total risk \((3/2+o(1))wb\): its 12 cell costs
\(wb/2\), while the other two cells together cost \((1+o(1))wb\).

If 1 is singleton, the cell containing 2 cannot contain 4 or 6,
so it is one of \(2,23,25,235\). Choices 2 and 25 leave
36 together in the complement and are excluded. The only
surviving partitions are
\[
1\mid23\mid456,\qquad1\mid235\mid46.                         \tag{11}
\]
Both have risk \((1+o(1))wb\). Thus
\[
\boxed{U_3\sim wb.}                                         \tag{12}
\]
The comparison is exhaustive for arbitrary cell memberships.
All other three-cell partitions contain a pair from (9).
The leading equivalents of the two rows (11) do not determine
which is the exact minimizer, and no uniqueness is asserted.

## 5. The actual adjacent \(2/3\) price

Every row in (10) refines \(12\mid3456\), so in particular
the required matching chain has price tending to \(3/2\).

Every three-cell partition outside (10)--(11) has its
level-three ratio diverging. For either row of (11), a
two-cell ancestor either joins its two cells other than 1,
giving 23456 and hence pair 26, or joins singleton 1 to
a cell containing one of \(3,4,5,6\). The latter case
contains one of \(13,14,15,16\). Thus every such ancestor
has risk at least \((1/2+o(1))wb^3\), whose ratio to
\(U_2\sim wb^2\) diverges. Therefore
\[
\boxed{\tau_{23}\longrightarrow3/2.}                        \tag{13}
\]

This is the actual at-most price. Flat optima use exact capacity,
because a cell with distinct posterior means admits a strictly
improving split. For the adjacent chain, accepted compatible
exactification does not increase either risk, so no omitted
lower-capacity chain improves the value. The matching chain
need not be the exact finite-\(b\) optimizer; convergence with
a strict threshold margin is sufficient below.

## 6. Fine interfaces, \(T\), and literal M15 membership

The \(O(w)\) Jensen-gap graph is
\[
\{23,25,35,45,56\}.
\]
Its only disjoint-pair choices are \(23+45\) and \(23+56\);
its only triangle is 235. The triangle's entropy coefficient
\(3\log3-2\log2\) is larger than \(2\log2\), since
\(\log(27/16)>0\). All other pair choices cost at least
\((1/2+o(1))wb\). Along with \(H_0\sim w\), this verifies
\[
U_5\sim w,\qquad U_4\sim c_0w,\qquad c_0=1+2\log2<3.         \tag{14}
\]

The actual interval chain
\[
1\mid23\mid4\mid56\preceq1\mid23\mid456
\]
has its 3/4 ratios tending to one. Refining its fourth layer
to the five-cell partition retaining 56 gives 4/5 ratios
also tending to one. Adjacent prices are at least one, hence
\[
\tau_{34}\to1,\quad\tau_{45}\to1,\quad T\to3/2,\quad t=2T\to3.
                                                                    \tag{15}
\]
The matching 2/3 witness has ratios exactly one at level two
eventually and tending to \(3/2\) at level three. Both are
strictly below \(t\) eventually. Also
\[
\rho(23)/U_5\to c_0<3=\lim t.
\]
The strict limiting margin proves the literal eventual
inequality \(\rho(23)\le tU_5\).

Finally,
\[
C_4(12\mid34\mid56)
=H_0+\min\{d_{12}+d_{34},d_{12}+d_{56},d_{34}+d_{56}\}
\sim\tfrac12wb,
\]
whereas \(2tU_4\sim6c_0w\). Thus \(C_4(P_3)>2tU_4\)
eventually. The source satisfies all stated M15 assumptions
and is outside the accepted M14 cheap-middle hypothesis.

## 7. Bounded consistency check of the full-chain conclusion

If a full chain had price below \(b/16\), its fourth-layer
risk would eventually be below \(wb/4\). It could contain
no pair outside the \(O(w)\) gap graph, and could not use
at most three cells because \(U_3\sim wb\). Its only possibilities
would be
\[
1\mid23\mid45\mid6,\quad1\mid23\mid4\mid56,\quad
1\mid235\mid4\mid6.
\]
For any at-most-two ancestor, either 1 is singleton and the
other cell is 23456, or its cell contains one of
\(13,14,15,16\). The resulting risk is at least
\((1/2+o(1))wb^3\), contradicting the presumed two-cell
ratio. This covers at-most capacities directly and places
no restriction on the third or fifth layer.

The explicit full upper chain in family_fine.md has ratios
\(1+o(1),3/2+o(1),(1/(2c_0)+o(1))b,1+o(1)\).
Thus \(\tau_{2345}=\Theta(b)\) and
\(\tau_{2345}/T=\Theta(L^{1/3})\) follow. This exceeds
the proposed \((1+L/\log(e+L))^{1/3}\) rate by an
unbounded factor.

## 8. Uniformity and check outcome

One finite \(b_0\) can be chosen after all finite pair comparisons,
source legality, and strict threshold margins hold. The claims
then hold for every real \(b\ge b_0\). Since
\(\gamma=e^{-b^3}\), every sufficiently small minimum mass is
realized, not only a subsequence.

No blocking issue was found. This is a legal negative result
within the stated M15 subclass, not a general upper bound,
a sharp source-class constant, or an external originality claim.
Numerical usage is zero.

## 9. Bounded integrated review of THEORY.md

The completed main manuscript was then read once, with particular
attention to Sections 4--7. No blocking correction is required.

- Section 4 uses the actual unrestricted TOTAL-risk denominators.
  Its cheap-graph census includes the extra noncontiguous cheap
  edges 25 and 35 and the triangle 235. Its two-cell uniqueness
  and complete three-cell list agree with the independent
  calculations above. It correctly avoids a three-cell uniqueness
  claim.
- Section 5's adjacent lower bound can equivalently start from
  the eventual uniqueness of the cheap coarse partition:
  any other coarse partition has a diverging normalized risk.
  The seven bipartitions of 3456 consist of the four low-risk
  cases and three cases containing 36. Thus its derivation of
  \(\tau_{23}\to3/2\) is complete. The compatible exactification
  summary retains refinement of the old levels throughout and
  does not assert intervalization of full chains. The strict
  limits \(3/2<3\) and \(c_0<3\) establish the actual eventual
  \(t=2T\) witness and fine-pair inequalities.
- Section 6 proves the lower bound directly for all at-most
  noncontiguous chains. A sufficiently cheap fourth layer must
  have exactly four cells and one of the three listed cheap
  shapes; its actual at-most-two ancestor then has the stated
  risk lower bound. No fourth-to-third or third-to-second
  compatibility is silently replaced by independently chosen
  minimizers, and no fifth pair is fixed.
- Section 7's explicit upper chain is nested at every layer.
  Its first ratio is exactly one eventually, while the other
  three ratios have the displayed equivalents. The map
  \(\gamma=e^{-b^3}\) gives every sufficiently small mass floor.
  The family-specific \(\Theta(L^{1/3})\) is kept distinct
  from the source-class supremum. Its lower bound for the
  general \(G_6\) follows by subclass inclusion. The displayed
  general \(O(\sqrt L)\) upper bound is explicitly identified
  as an accepted earlier input; it was not re-audited here.

The model statement, fifteen-pair interface, and proposed next
question are consistent with these checks. The M14 theorem is
not contradicted: this family's \(C_4(P_3)/U_4\) diverges.
The main manuscript has therefore passed this bounded independent
integration review. No additional numerical or follow-up research
was performed.

