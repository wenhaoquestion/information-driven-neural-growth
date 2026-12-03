# M11: a fourth-root logarithmic-mass lower bound for the extra hierarchy price

P09-M11-POLYNOMIAL-SEPARATION, 2026-10-25. All logarithms are natural.
This is a quantitative result in the general M9 model. No shared-optimal-
ancestor condition is imposed. The new flat coarse partitions and the
new retained-pair risk are proved below rather than imported from M10.

## 1. Statement

There are exactly six original states, masses m_i>=gamma>0 summing to one,
and six distinct interior binary posterior means x_i. For a cell A and
partition P let

\[
R(A)=m_Ah(x_A),\qquad R(P)=\sum_{A\in P}R(A),\qquad
H_0=\sum_i m_ih(x_i),\qquad
U_k=\min_{|P|\le k}R(P).
\]

All minima permit arbitrary noncontiguous deterministic cells. With Q
refining P, define

\[
\tau_{k,k+1}=\min_{Q\preceq P,\ |P|\le k,\ |Q|\le k+1}
\max\{R(P)/U_k,R(Q)/U_{k+1}\},\quad
T=\max(\tau_{23},\tau_{34},\tau_{45}).
\]

The full price tau2345 minimizes the maximum of all four ratios over
ONE nested at-most 2/3/4/5 chain. Write

\[
G_6(\gamma)=\sup_{\text{admissible six-state sources}}
\frac{\tau_{2345}}T.
\]

**Theorem.** For all sufficiently small gamma there is a legal source
with minimum mass exactly gamma such that

\[
\tau_{23}=\tau_{45}=1,\qquad 1\le T\le2+o(1),\qquad
\tau_{2345}=\Theta(b),\quad
b=\left(\frac{\log(1/\gamma)}2\right)^{1/4}.
\tag{1}
\]

Consequently a source-independent positive c exists with

\[
\boxed{G_6(\gamma)\ge c[\log(1/\gamma)]^{1/4}}
\quad\text{for every sufficiently small }\gamma.
\tag{2}
\]

The Theta statement in (1) is for the constructed family. It is not a
matching universal upper bound for G6. Together with accepted M8 and
T>=1, the established general bounds are now

\[
c[\log(1/\gamma)]^{1/4}\le G_6(\gamma)
\le C\sqrt{\log(1/\gamma)}
\tag{3}
\]

for sufficiently small gamma, with finite positive constants. No optimal
coefficient or sharp worst-source exponent is asserted.

## 2. The fixed polynomial-scale family is legal

Let b tend to infinity and set

\[
L=2b^4,\qquad w=e^{-L},\qquad\gamma=w.
\]

Define

\[
\begin{aligned}
m_1&=we^{b^4}=e^{-b^4},&m_2&=w,&m_3&=w,\\
m_4&=we^{b^2}/b^2,&m_5&=we^{b^3}/b^2,&
m_6&=1-\sum_{i=1}^5m_i,
\end{aligned}\tag{4}
\]

and

\[
x_1=w^2,\quad x_2=b^{-3},\quad x_3=1-b^{-1},\quad
x_4=1-e^{-b^2},\quad x_5=1-e^{-b^3}/b,\quad x_6=1-w^2.
\tag{5}
\]

For sufficiently large b, the first five masses tend to zero and m6
tends to one. Every mass is at least w, with equality for states 2 and 3.
All posterior means in (5) are strictly increasing and belong to (0,1).
In particular e^-b^3/b is much larger than w²=e^-4b^4. Thus the mass
floor and strict-interior requirements hold exactly, not only in a
limiting source with zero or repeated posteriors.

This is the initial candidate frozen in protocol.md, without subsequent
parameter tuning, scans, padding, or rescaling. Because L=log(1/gamma),
the inverse b=(L/2)^(1/4) covers every sufficiently small gamma.

## 3. Original entropy and all fifteen new pair gaps

Let H_i=m_i h(x_i) and d_ij=R(ij)-H_i-H_j. For a cell of total mass M
and minority-label mass z=o(M), use

\[
Mh(z/M)=z\log(M/z)+z+O(z^2/M).
\tag{6}
\]

Here

\[
H_1,H_6=o(w),\quad H_2=O(w\log b/b^3),\quad
H_3=O(w\log b/b),\quad H_4\sim w,\quad H_5\sim w,
\]

so

\[
\boxed{H_0\sim2w.}\tag{7}
\]

For example H1=O(w^3 e^{b^4}b^4)=o(w) and H6=O(w²b^4)=o(w).
States 4 and 5 have minority-label masses w/b² and w/b³, with posterior
logarithms b² and b³+log b respectively.

The exhaustive pair table, recalculated at L=2b^4, is as follows.
Every entry means that the gap is asymptotic to the displayed quantity.

| Pair | Jensen gap d_ij |
|---|---:|
| 12 | wb |
| 13 | wb^4 |
| 14 | we^(b²)b² |
| 15 | we^(b³)b² |
| 16 | m1 b^4 = m1 L/2 |
| 23 | 2w log2 |
| 24 | wb² |
| 25 | wb³ |
| 26 | 2wb^4 |
| 34 | wb |
| 35 | wb² |
| 36 | 2wb³ |
| 45 | wb |
| 46 | 2wb² |
| 56 | 2wb |

For pairs not involving 6, the raw mass ratios give the logarithms
b^4,b²,b³ as appropriate. In particular 12 has minority mass ~w/b³ and
dominant mass ~we^{b^4}; 34 has minority mass ~w/b and dominant mass m4;
45 has minority mass ~w/b² and dominant mass m5. Pair 23 has equal
masses and mean tending to 1/2, giving its risk directly. Subtracting
H2+H3=o(w) yields the stated gap for 23; all other displayed pair risks
are much larger than their subtracted original entropies.

Pairs involving 6 require the new logarithms. Their minority masses are
asymptotic to m1,w,w/b,w/b²,w/b³ for i=1,2,3,4,5. For i=1,
log(1/m1)=b^4=L/2, whereas for i=2,...,5 the logarithms are asymptotic
to L=2b^4. This proves the five changed rows. In particular d56~2wb;
merging state 6 is no longer excluded at the relevant risk scales.

The same leading terms hold for the merged pair TOTAL risks. All errors
are uniform over this finite table. Pair 23 is uniquely cheapest for
sufficiently large b. Every other pair costs at least (1-o(1))wb.
The pairs of order at most wb form the path

\[
12,\quad23,\quad34,\quad45,\quad56,
\tag{8}
\]

where 23 has the smaller order w and 56 has coefficient two. Every
nonpath pair has gap at least (1-o(1))wb².

## 4. Flat five, four, and three: the path and its unique perfect matching

For disjoint A,B, concavity gives R(A union B)>=R(A)+R(B). A cell's
total risk and excess are therefore at least, respectively, the total
risk and gap of any pair it contains. These facts hold for arbitrary
cell membership.

An exact-five partition retains one pair. Thus, for sufficiently large b,

\[
Q_5=1\mid23\mid4\mid5\mid6,
\qquad U_5=H_0+d_{23}\sim C_0w,
\quad C_0=2+2\log2.
\tag{9}
\]

An exact-four partition has a triple or two pairs. Every triple contains
a nonpath pair because the graph (8) has no triangle, so it has excess
at least (1-o(1))wb². A two-pair matching without 23 costs at least
(2-o(1))wb. With 23, the cheapest disjoint pair is 45, of gap ~wb;
56 costs ~2wb and all other disjoint choices are more expensive. Hence

\[
Q_4=1\mid23\mid45\mid6,
\qquad U_4=H_0+d_{23}+d_{45}\sim wb.
\tag{10}
\]

An exact-three partition has cell sizes 4+1+1, 3+2+1, or 2+2+2. In
the first two cases a cell contains a triple, hence a nonpath pair,
and its risk is at least (1-o(1))wb². In the last case, any matching
using a nonpath pair has that same larger scale. The path (8) has only
one perfect matching on all six vertices: 1 must pair with 2, then 3
with 4, then 5 with 6. Thus

\[
P_3=12\mid34\mid56,
\qquad U_3=H_0+d_{12}+d_{34}+d_{56}\sim4wb.
\tag{11}
\]

The strict asymptotic gaps show eventual uniqueness in (9)--(11).
This proof covers all noncontiguous pairings and larger cells. It does
not restrict the flat optimization to cuts in the posterior order.

## 5. Flat two: exhaust the cell containing state 1

The candidate 12|3456 has risk asymptotic to 2wb³. If the cell containing
1 also contains 4,5, or 6, its risk is at least R14,R15, or R16. Each
of those is much larger than wb³ by the new pair table. Any competitive
two-cell partition therefore has its cell of 1 equal to one of
{1},{1,2},{1,3},{1,2,3}. This exhausts arbitrary noncontiguous partitions.

The four possibilities have the following total risks:

| Two-cell partition | Total risk |
|---|---:|
| 1 \| 23456 | (2+o(1))wb^4 |
| 12 \| 3456 | (2+o(1))wb³ |
| 13 \| 2456 | (3+o(1))wb^4 |
| 123 \| 456 | (1+o(1))wb^4 |

For direct verification, the cells containing 6 have total mass tending
to one. Their minority masses, in the order 23456,3456,2456,456, are
asymptotic to w,w/b,w,w/b². Formula (6) gives respectively
2wb^4,2wb³,2wb^4,2wb². The other cells have
R12~wb and R13~R123~wb^4. Adding the two cell risks gives the table.
Consequently

\[
\boxed{P_2=12\mid3456,\qquad U_2\sim2wb^3.}\tag{12}
\]

again uniquely for all sufficiently large b. This differs essentially
from the old optimum that isolated 6. Exact flat capacities suffice for
the at-most minima because the original means are distinct and a suitable
split of any nonsingleton cell strictly decreases entropy.

## 6. The same source has three inexpensive adjacent problems

The new flat partitions satisfy

\[
P_3\preceq P_2,\qquad Q_5\preceq Q_4,
\]

so tau23=tau45=1. For the middle pair, use

\[
S_4=12\mid34\mid5\mid6\preceq P_3=12\mid34\mid56.
\tag{13}
\]

Its fourth-level risk is H0+d12+d34~2wb, while its three-cell layer is
flat optimal. Therefore

\[
\tau_{34}\le2+o(1),\qquad 1\le T\le2+o(1).
\tag{14}
\]

Only this uniform upper bound on T is needed. No optimization of its
leading constant is pursued. All three adjacent bounds use the actual
same-source total-risk minima (9)--(12).

There is no asserted M10 shared optimal ancestor: the unique flat Q4
keeps 23 together and thus crosses the new unique flat P2=12|3456.
No claim about the existence or absence of other approximate shared
ancestors is needed in this general M9 problem.

## 7. Recalculate the three-cell cost of retaining pair 23

Let V3(23) be the minimum risk of an exact-three partition keeping 2 and
3 in the same cell. The correct new value is

\[
\boxed{V_3(23)\sim wb^2,}\tag{15}
\]

not the old scale wb³.

The partition 1|234|56 gives the upper bound in (15). For the lower
bound, if the cell containing 1 is not singleton, it contains unit 23
or one of 4,5,6. It then contains one of the pairs 13,14,15,16 and has
risk at least (1-o(1))wb^4, much larger than the candidate wb².
Thus a competitive partition isolates 1. The remaining two cells
partition the four indivisible units G={23}, {4}, {5}, {6}.

All seven unordered bipartitions, without any continuity restriction,
have the following total risks, excluding the negligible singleton H1:

| Partition of G,4,5,6 | Total risk |
|---|---:|
| G \| 456 | (2+o(1))wb² |
| 4 \| G56 | (2+o(1))wb^4 |
| 5 \| G46 | (2+o(1))wb^4 |
| 6 \| G45 | (1+o(1))wb³ |
| G4 \| 56 | (1+o(1))wb² |
| G5 \| 46 | (1+o(1))wb³ |
| G6 \| 45 | (2+o(1))wb^4 |

For the three larger cells without 6, (6) gives
R234~wb² and R2345~R235~wb³. Their minority masses are asymptotic to w,
and their dominant masses are m4 or m5. Cells G56,G46,G6 contain 6,
have mass tending to one and minority mass asymptotic to w, giving
2wb^4. The remaining terms R456~2wb², R56~2wb, R46~2wb², and
R45~wb are already verified. This proves the entire table and (15).
The least retained-pair three-cell partition is eventually 1|234|56.

## 8. Lower bound for every unrestricted full chain

Use the accepted compatible at-most/exact conversion from M9: refine the
finest level to exact five, then choose exact coarser levels along whole
cells of that finer partition, retaining refinement of each corresponding
old level. Every risk weakly decreases, so a lower bound for ALL exact
chains also lower-bounds the original at-most objective.

In any exact full chain, the fifth level retains exactly one original
pair e. If e differs from 23, the exhaustive pair table gives

\[
\frac{R_5}{U_5}\ge(1-o(1))\frac b{C_0}.
\tag{16}
\]

If e=23, its third-level ancestor must also retain that pair. Equations
(11) and (15) give

\[
\frac{R_3}{U_3}\ge(1-o(1))\frac b4.
\tag{17}
\]

Both bounds use actual total denominators including H0. The dichotomy
covers every fine choice and every noncontiguous coarser partition. The
finite comparison tables make the error bounds uniform over all chains.
In particular, without optimizing constants, for every sufficiently
large b,

\[
\boxed{\tau_{2345}\ge b/16.}\tag{18}
\]

The smaller conservative coefficient in (18) is only a convenient finite
inequality. No leading constant for the optimal full price is claimed.

## 9. A matching-order single complete chain

Take the exact hierarchy

\[
\begin{aligned}
F_5&=1\mid2\mid34\mid5\mid6,\\
F_4&=12\mid34\mid5\mid6,\\
F_3&=12\mid34\mid56,\\
F_2&=12\mid3456.
\end{aligned}\tag{19}
\]

It is one chain, not a combination of independent adjacent witnesses.
The four actual normalized risks, in capacity order 2,3,4,5, are

\[
\boxed{1,\quad1,\quad2+o(1),\quad(1+o(1))b/C_0.}\tag{20}
\]

Here the fifth risk is H0+d34~wb, and all other risks were computed
above. Hence tau2345=O(b), and together with (18) this proves the
family-specific Theta(b) result. In particular tau2345<=b for all
sufficiently large b, if one wants a simple finite bound rather than
the asymptotic upper ratio in (20).

## 10. Uniform mapping to the mass floor and the new bound on G6

For every sufficiently small gamma, set
b=[log(1/gamma)/2]^(1/4) and use (4)--(5). Its actual minimum mass is
exactly gamma. By (14), T<=3 for all sufficiently large b. Therefore

\[
\frac{\tau_{2345}}T\ge\frac b{48}
=\frac{1}{48\,2^{1/4}}[\log(1/\gamma)]^{1/4}
\tag{21}
\]

for all sufficiently small gamma. This is one explicit nonoptimized
constant that establishes (2). Taking the supremum is legitimate because
the constructed source belongs to the class with masses at least the
specified gamma for each such gamma, rather than only on a subsequence.

On this family tau2345/T is also O(b), since T>=1 and (20) bounds the
full price. Thus the example itself has Theta([log(1/gamma)]^(1/4))
separation. The global upper side of (3) comes only from accepted M8
and is not strengthened by this construction.

## 11. Verification, failures, and retained scope

`pair_upper.md` independently checks source legality, H0, all fifteen
new pair scales, U4/U5 and the adjacent/complete upper chains.
`flat_coarse.md` independently proves the new noncontiguous U2/U3 optima.
`chain_lower.md` independently checks all retained-23 bipartitions and
the unrestricted full-chain lower bound. A final bounded review of this
main statement is recorded in `final_check.md`.

The crucial changes are mathematical, not merely a parameter renaming:
56 now has gap of order wb and belongs to the unique optimal three-cell
matching; the optimal two-cell partition merges states 3,4,5,6; and the
best retained-23 three-cell risk drops from wb³ to wb². Using the former
state-6 isolation argument, the old denominators, or the old d16
coefficient would be incorrect. FAILED_ROUTES.md records these invalid
carryovers and the fact that the initial polynomial candidate succeeded
without a fallback or numerical search.

Numerical/training runs and numerical runtime: zero. No installation,
payment, upload, old-certificate rerun, other-line work, or new/contacted
user chat occurred. Only round11_polynomial_separation was written.
Internal analytic checking does not certify external originality,
neural-network training or compute advantages, or completion of the
project's older final mathematical and actual quality/scale/cost
obligations. All absolute risks in this family tend to zero; the theorem
concerns the stated total-risk ratios.

## 12. One next question

Does the same general six-state model satisfy a universal
G6(gamma)=O([log(1/gamma)]^(1/4)), matching this new lower bound, or can
one prove a larger exponent by a different structural construction?
This asks for the remaining separation rate within the original support
size and loss; it does not reopen the already disproved constant bound
or pursue the leading constant of this example. No next batch is started.
