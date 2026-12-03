# M10: bounded adjacent prices do not compose, even with a shared optimal ancestor

P09-M10-SHARED-ANCESTOR, 2026-10-25. Natural logarithms are used throughout.
This is the main completed result. The counterexample satisfies the exact
shared-ancestor hypotheses and covers every noncontiguous deterministic
full chain. It therefore also answers the general M9 constant-composition
question negatively. The rate of the worst separation is not determined.

## 1. Model and theorem

There are exactly six original states with masses m_i>=gamma summing to
one and distinct interior binary posterior means x_i. For a cell A write

\[
R(A)=m_Ah(x_A),\qquad R(P)=\sum_{A\in P}R(A),\qquad
H_0=\sum_i m_ih(x_i),\qquad U_k=\min_{|P|\le k}R(P).
\]

The flat minima permit arbitrary deterministic cells. If Q preceq P means
that Q refines P, define the adjacent prices using |P|<=k, |Q|<=k+1,

\[
\tau_{k,k+1}=\min_{Q\preceq P}
\max\{R(P)/U_k,R(Q)/U_{k+1}\},\qquad
T=\max\{\tau_{23},\tau_{34},\tau_{45}\}.
\]

The full price tau2345 uses one nested at-most 2/3/4/5 chain and all four
actual flat TOTAL-risk denominators. All partitions in the lower bounds
below may be noncontiguous.

**Theorem.** There is an explicit legal six-state family, with minimum
mass exactly gamma tending to zero, such that

\[
\tau_{23}=\tau_{45}=1,\qquad \tau_{34}\to2,
\qquad \tau_{2345}\sim\frac{b}{2+2\log2},
\tag{1}
\]

where b tends to infinity. Its shared-ancestor witnesses P2,P3,Q4,Q5
are all true flat optima, all contiguous, and satisfy

\[
P_3\preceq P_2,\qquad Q_5\preceq Q_4\preceq P_2.
\]

It also has an explicit independent contiguous 3/4 witness within the
required threshold t=2T. Consequently

\[
\boxed{\frac{\tau_{2345}}{T}
\sim\frac{b}{4+4\log2}\longrightarrow\infty.}\tag{2}
\]

Thus no source- and gamma-independent finite C can satisfy tau2345<=C T
even on the M10 shared-ancestor subclass. Because that subclass is
contained in the original M9 model, the same family disproves the general
M9 assertion. This implication comes from a counterexample, not from
extending a positive subclass theorem to all sources.

## 2. One fixed analytic family

Let b tend to infinity and set

\[
L=e^{b^5},\qquad w=e^{-L},\qquad\gamma=w.
\]

The masses are

\[
\begin{aligned}
m_1&=we^{b^4},&m_2&=w,&m_3&=w,\\
m_4&=we^{b^2}/b^2,&m_5&=we^{b^3}/b^2,&
m_6&=1-\sum_{i=1}^5m_i.
\end{aligned}\tag{3}
\]

The posterior means, in increasing order, are

\[
\boxed{
x_1=w^2,\quad x_2=b^{-3},\quad x_3=1-b^{-1},\quad
x_4=1-e^{-b^2},\quad x_5=1-b^{-1}e^{-b^3},\quad
x_6=1-w^2.}\tag{4}
\]

For all sufficiently large b, every mass is positive, m6 tends to one,
and m2=m3=w are the smallest masses. All means in (4) are strictly
different and interior. Their order follows from
w^2<<b^-3, b^-1>>e^-b^2>>e^-b^3/b>>w^2.
The first five masses tend to zero because L=e^{b^5} dominates b^4.
There is no padding, duplicated posterior, stochastic encoder, or
renormalization of a subcollection.

These parameters remain fixed throughout the proof. There was no
numerical parameter search. Since L=log(1/gamma),

\[
b=\bigl[\log\log(1/\gamma)\bigr]^{1/5}.\tag{5}
\]

Real b covers every sufficiently small gamma, not only a subsequence.

## 3. Entropy calculations on the original mass scale

For a cell of mass M and minority-label mass z=o(M), use

\[
Mh(z/M)=z\log(M/z)+z+O(z^2/M).\tag{6}
\]

For each original state let H_i=m_i h(x_i). In this family,

\[
H_1,H_6=o(w),\quad H_2=O(w\log b/b^3),\quad
H_3=O(w\log b/b),\quad H_4\sim w,\quad H_5\sim w.
\]

For example the minority-label masses of states 3,4,5 are w/b,w/b^2,w/b^3,
respectively. Their posterior logarithms have scales log b,b^2,b^3,
respectively. For the extremes, H1=O(w^3 e^{b^4}L) and H6=O(w^2L).
Thus

\[
\boxed{H_0\sim2w.}\tag{7}
\]

For a pair ij let d_ij=R(ij)-H_i-H_j. The exhaustive table is

| Pair | Merge excess d_ij, asymptotic to the displayed quantity |
|---|---:|
| 12 | wb |
| 13 | wb^4 |
| 14 | we^(b^2)b^2 |
| 15 | we^(b^3)b^2 |
| 16 | we^(b^4)L |
| 23 | 2w log2 |
| 24 | wb^2 |
| 25 | wb^3 |
| 26 | wL |
| 34 | wb |
| 35 | wb^2 |
| 36 | wL/b |
| 45 | wb |
| 46 | wL/b^2 |
| 56 | wL/b^3 |

The same leading terms hold for merged pair TOTAL risks, including 23,
since H2+H3=o(w). For clarity, pair 12 has z~w/b^3, M~we^{b^4}, and
log(M/z)~b^4. Pairs 24 and 25 have z~w and logarithms b^2 and b^3.
Pairs 34,35 have z~w/b and logarithms b^2,b^3. Pair 45 has z~w/b^2 and
logarithm b^3. Pair 23 has total mass 2w and mean tending to 1/2.
Pairs 13,14,15 use minority label one, with masses asymptotic to w,m4,m5
and dominant mass m1. Pairs with 6 have total mass tending to one and
minority masses asymptotic to m1,w,w/b,w/b^2,w/b^3; all their logarithms
are asymptotic to L. These observations and (6) verify all fifteen rows.

All subtracted original entropies are negligible on the displayed scales.
Since the comparison sets are finite, the relative o(1) errors can be
chosen uniformly across them. In particular 23 is uniquely cheapest;
every other pair costs at least (1-o(1))wb; only 12,34,45 have that next
scale, and all other pairs cost at least (1-o(1))wb^2.

We also need four cell totals:

\[
\begin{aligned}
R(345)&\sim wb^2,& R(2345)&\sim wb^3,\\
R(123)&\sim wb^4,& R(12345)&\sim we^{b^3}b^2.
\end{aligned}\tag{8}
\]

The first two have dominant mass m5 and minority masses w/b and w,
respectively. Cell 123 has dominant mass m1 and minority mass w.
Cell 12345 has dominant mass m1 and minority mass m5, with logarithmic
ratio asymptotic to b^4. Formula (6) gives (8).

Finally,

\[
\min_{i\ne6}R(i6)\sim wL/b^3
\gg we^{b^3}b^2,
\tag{9}
\]

because their ratio is e^{b^5-b^3}/b^5. This strict separation will force
state 6 to remain singleton in every relevant low-risk coarse partition.

## 4. The four true flat denominators, including noncontiguous competitors

For disjoint cells A,B, entropy concavity gives
R(A union B)>=R(A)+R(B). A cell containing ij therefore has total risk
at least R(ij), and its excess is at least d_ij. These statements do not
require intervals.

An exact-five partition retains one pair. The pair table proves the
unique optimum, for all sufficiently large b,

\[
Q_5=1\mid23\mid4\mid5\mid6,\qquad
U_5=H_0+d_{23}\sim C_0w,\quad C_0=2+2\log2.
\tag{10}
\]

An exact-four partition has a triple or two disjoint pairs. Every triple
contains a pair outside {12,23,34,45}, since that edge set is a path and
contains no triangle. Its excess is therefore at least (1-o(1))wb^2.
A matching not containing 23 costs at least (2-o(1))wb. A matching
containing 23 has its other pair among {1,4,5,6}; the only inexpensive
choice is 45. Thus the unique flat-four optimum is

\[
Q_4=1\mid23\mid45\mid6,\qquad
U_4=H_0+d_{23}+d_{45}\sim wb.
\tag{11}
\]

For exact two, any partition other than 12345|6 puts another state with
6, and by (9) its risk exceeds the risk of 12345|6 by a diverging factor.
Consequently the unique flat-two optimum is

\[
P_2=12345\mid6,\qquad U_2\sim we^{b^3}b^2.
\tag{12}
\]

For exact three, 12|345|6 has risk asymptotic to wb^2. A competing
partition with 6 in a nonsingleton cell is ruled out by (9). If 6 is
singleton, the other two cells partition {1,2,3,4,5}. A cell containing
1 and any of 3,4,5 costs at least
min(R13,R14,R15)~wb^4. Otherwise the cell of 1 is either {1} or {1,2}.
The first option forces the other cell to be 2345, of risk ~wb^3.
The second is exactly the candidate. Hence the unique flat-three optimum
is

\[
P_3=12\mid345\mid6,\qquad U_3\sim wb^2.
\tag{13}
\]

This is an exhaustive membership argument, not an enumeration restricted
to contiguous cuts. At-most flat optima have exact counts: a mixed cell
can be split to reduce entropy strictly because original means are
distinct. Thus (10)--(13) are the requested unrestricted total benchmarks.

## 5. Keeping pair 23 forces a larger three-cell cost

Let V3(23) be the minimum risk over exact-three partitions keeping 2 and
3 together. Then

\[
\boxed{V_3(23)\sim wb^3.}\tag{14}
\]

The upper bound is attained asymptotically by 1|2345|6. For the lower
bound, a nonsingleton cell containing 6 costs at least (9), much more.
With 6 singleton, the remaining two cells partition four indivisible
units {1,23,4,5}. If the cell of 1 also contains unit 23, its risk is at
least R123~wb^4. If it contains 4 or 5, its risk is at least R14 or R15,
even larger. Otherwise 1 is singleton and the other cell is 2345, whose
risk is ~wb^3. This covers all seven unordered bipartitions, including
every noncontiguous one.

Equation (14) is used only in a dichotomy that also handles chains
discarding pair 23. It is not, by itself, the full-chain lower bound.

## 6. All adjacent prices stay bounded on this same source

The flat containments P3 preceq P2 and Q5 preceq Q4 give exactly

\[
\tau_{23}=\tau_{45}=1.
\]

For the middle pair, take

\[
S_3=P_3=12\mid345\mid6,\qquad
S_4=12\mid3\mid45\mid6\preceq S_3.
\tag{15}
\]

The ratios are one and

\[
\frac{H_0+d_{12}+d_{45}}{U_4}\longrightarrow2.
\]

Thus tau34<=2+o(1). Conversely, in any exact 3/4 hierarchy, if the
four-cell partition keeps 23 together, its three-cell ancestor has ratio
at least V3(23)/U3~b. If it separates 23, a triple costs at least
(1-o(1))wb^2, or its two pairs cost at least (2-o(1))wb. Its fourth-level
ratio is therefore at least 2-o(1). These cases prove

\[
\boxed{\tau_{34}\to2,\qquad T\to2.}\tag{16}
\]

For at-most adjacent chains, apply the accepted M9 compatible exactification:
refine the finest level, then choose the coarser exact levels along whole
fine cells, retaining refinement of the corresponding original levels.
Every risk weakly decreases. Thus the exact-chain lower bounds also bound
all at-most chains. The same argument will be used for full hierarchies.

## 7. Every full hierarchy pays a diverging price

An exact-five partition in a full chain retains one original pair e.

* If e differs from 23, its fifth-level risk is at least (1-o(1))wb by
  the complete pair table. The fifth-level ratio is at least
  (1-o(1))b/C0.
* If e=23, every coarser level keeps that pair, so its third-level ratio
  is at least V3(23)/U3=(1-o(1))b by (14).

The errors are uniform over all chains because only finitely many pairs
and partitions are involved. Since C0>1, both cases imply

\[
\tau_{2345}\ge(1-o(1))b/C_0.
\tag{17}
\]

Compatible exactification transfers this lower bound to the requested
at-most objective without requiring the original chain to be contiguous.

A matching upper bound is an explicit single chain that switches to
pair 45 at its finest level:

\[
\begin{aligned}
F_5&=1\mid2\mid3\mid45\mid6,\\
F_4&=12\mid3\mid45\mid6,\\
F_3&=12\mid345\mid6,\\
F_2&=12345\mid6.
\end{aligned}\tag{18}
\]

The four ratios, in order of capacities 2,3,4,5, are

\[
1,\quad1,\quad2+o(1),\quad(1+o(1))b/C_0.
\tag{19}
\]

Equations (17)--(19) prove tau2345~b/C0. Combining with (16) proves (2).
The argument explicitly allows changing the pair or any ancestor: keeping
23 incurs the third-level cost, while changing it incurs the actual
fifth-level cost. No fixed-witness restriction is imposed on the lower
bound.

## 8. The precise M10 shared-ancestor quantifiers

The four outer witnesses (10)--(13) are exact, contiguous and flat optimal.
Their ratios are all one, and

\[
P_3\preceq P_2,\qquad Q_5\preceq Q_4\preceq P_2.
\]

They therefore meet the stipulated threshold t=2T. Their shared ancestor
has S={1,2,3,4,5} and O={6}; locally the crossing is exactly

\[
P_3|_S=12\mid345,\qquad Q_4|_S=1\mid23\mid45.
\]

The independent middle witness (15) has ratios 1 and 2+o(1), whereas
t=2T tends to four. It is consequently within t for all sufficiently
large b. Every hypothesis is fulfilled on this ONE family, with the
actual T, not a separately assigned proxy threshold.

In this example the independent middle witness even has S3=P3, and
S4 also refines P2. Thus aligning all these coarse ancestors does not
remove the obstruction. The needed middle 3/4 edge and bottom 4/5 edge
require different four-cell partitions, and their separate good prices
do not guarantee a full chain of comparable price.

Using (5), the exhibited ratio is

\[
\frac{\tau_{2345}}T\sim
\frac{[\log\log(1/\gamma)]^{1/5}}{4+4\log2}.
\tag{20}
\]

This is a divergence example, not a sharp worst-source growth law.
It is consistent with M8's O(sqrt(log(1/gamma))) full-price upper bound.

## 9. Verification, positive branches, and failed approaches

`candidate_counterexample.md` gives the independently developed full
construction. `candidate_flat_check.md` independently checks all fifteen
pair gaps, the four unrestricted flat minima, the three adjacent prices,
and the shared-ancestor threshold. `candidate_chain_check.md` independently
checks the arbitrary noncontiguous chain lower bound, including every
two-cell split of {1,23,4,5} and the at-most transfer. The root also checked
the entropy expansions and all four ratios of (18). A final narrow check
of this main statement is recorded in `final_check.md`.

Earlier positive M10 results remain valid with their hypotheses:
`four_atom.md` proves the complete four-atom residual branch whose finest
pair is 56, and further conditional cases for pair 23;
`cross_pair.md` proves the simultaneous singleton-endpoint repair and its
complete-chain budget. `five_atom.md` preserves the valid singleton-outside
extensions and further conditional five-atom repairs. These do not cover the counterexample, whose
pair 23 crosses two nonsingleton three-cell blocks in the five-atom
two-pair pattern. Their provisional open-status discussions are
superseded by this negative theorem for the entire shared-ancestor class.

The complete failure record is in `FAILED_ROUTES.md`. The essential
change from earlier unsuccessful parameter intuitions is the separation
L=e^{b^5}: merging any state with 6 costs at least wL/b^3, much more than
the shared optimum's we^{b^3}b^2. Thus the shared ancestor really is
optimal even while the internal costs occupy the successive scales
w,wb,wb^2,wb^3. No unsupported mass-comparability hypothesis or square-root
entropy bound is treated as a constant bound.

Numerical/training runs and numerical runtime: zero. No parameter scan,
installation, payment, upload, old-certificate rerun, or other-line work
occurred. Only round10_shared_ancestor was written. Internal proof checks
do not certify external originality, neural-network training or compute
advantages, or completion of the project's older final mathematical and
actual quality/scale/cost obligations. All absolute risks here vanish;
the separation concerns their stated total-risk ratios.

## 10. One next question

In the same fixed six-state model, what is the worst growth of

\[
G_6(\gamma)=\sup\frac{\tau_{2345}}
{\max(\tau_{23},\tau_{34},\tau_{45})}
\]

over masses at least gamma? This batch gives a lower bound of order
[log log(1/gamma)]^(1/5), while M8 and T>=1 give an upper bound of order
sqrt(log(1/gamma)). Determining this separation rate is a distinct open
question; the constant-composition question itself is now answered.
No next batch is started here, and no optimal exponent is claimed from
the present choice of scales.
