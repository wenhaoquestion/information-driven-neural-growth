# M13: unequal crossing masses disprove the fourth-root normalized upper bound

P09-M13-MATCHING-BRIDGE, 2026-10-25. All logarithms are natural.
This is a complete counterexample in the specified matching-witness
subclass. It also strengthens the general six-state lower bound.
The source differs structurally from M11: its inexpensive crossing
pair has mass ratio b, and its third posterior stays at 1/2.

## 1. Statement and model

For six original atoms with masses m_i>=gamma summing to one and
distinct interior binary means x_i, define

\[
R(A)=m_Ah(x_A),\quad R(P)=\sum_{A\in P}R(A),\quad
H_0=\sum_i m_i h(x_i),\quad U_k=\min_{|P|\le k}R(P).
\]

All minima permit arbitrary noncontiguous deterministic partitions.
Let tau be the minimax of R(P_k)/U_k over one nested at-most
2/3/4/5 chain, and put T=max(tau23,tau34,tau45).
The task's mass parameter is L=log(1/gamma).

**Theorem.** For every sufficiently small gamma there is a legal
source with actual minimum mass gamma such that

\[
T\longrightarrow2,\qquad
\tau=\Theta(b),\qquad
b\sim\left(\frac{3L}{4\log L}\right)^{1/3}.
\tag{1}
\]

The source has an actual exact interval adjacent 2/3 optimum

\[
P_3=12\mid34\mid56\preceq P_2=12\mid3456
\tag{2}
\]

for all sufficiently large b. Its price tends to two. Thus it satisfies
the M13 hypothesis with t=2T; in fact this witness has price at most T.
It also lies in the branch C4(P3)<=2tU4, with inexpensive fine pair 23
crossing both P3 and P2.

Consequently, for a fixed c>0 and every sufficiently small gamma,

\[
\boxed{G_6(\gamma)\ge
c\left(\frac{\log(1/\gamma)}
{\log\log(1/\gamma)}\right)^{1/3}.}
\tag{3}
\]

This lower bound already holds in the matching-witness subclass.
Since (L/log L)^(1/3)/L^(1/4) tends to infinity, no absolute C can
satisfy tau<=C T(1+L)^(1/4), even in that subclass.
The general worst rate is not claimed sharp.

## 2. The fixed source and its actual minimum mass

Let b tend to infinity and set

\[
q=\log b,\quad \alpha=2bq,\quad \beta=2b^2q,\quad
\Lambda=4b^3q,\quad w=e^{-\Lambda}.
\tag{4}
\]

The outer scale Lambda is not the task's L. Define

\[
\begin{aligned}
m_1&=e^{-\Lambda/2}=\sqrt w,&
m_2&=\frac{wb}{q},&
m_3&=\frac wq,\\
m_4&=\frac{we^\alpha}{\alpha},&
m_5&=\frac{we^\beta}{\beta},&
m_6&=1-\sum_{i=1}^5m_i,
\end{aligned}
\tag{5}
\]

and

\[
x_1=w^2,\quad x_2=\frac1{2b^3},\quad x_3=\frac12,\quad
x_4=1-e^{-\alpha},\quad x_5=1-e^{-\beta},\quad x_6=1-w^2.
\tag{6}
\]

For sufficiently large b, each of the first five masses tends to zero
and m6 tends to one. All six are positive. Their smallest is m3:
m2/m3=b, m4/m3=exp(alpha)/(2b), m5/m3=exp(beta)/(2b²),
and m1/m3=q exp(Lambda/2), all eventually greater than one.
The six means are strictly ordered and lie in (0,1).
The value x3=1/2 is an allowed interior posterior, not a limiting
zero/one atom or a duplicate.

Thus

\[
\boxed{\gamma=w/q,\qquad
L=\log(1/\gamma)=4b^3\log b+\log\log b.}
\tag{7}
\]

No padding, duplication, renormalization or alteration of the original
source is used in any partition below.

## 3. Baseline and all fifteen pair gaps

Write H_i=m_i h(x_i) and d_ij=R(ij)-H_i-H_j. For minority-label
mass z=o(M), the entropy expansion is

\[
Mh(z/M)=z\log(M/z)+z+O(z^2/M).
\tag{8}
\]

Here

\[
m_2x_2=\frac{w}{2b^2q},\quad
m_3x_3=m_3(1-x_3)=\frac{w}{2q},\quad
m_4(1-x_4)=\frac{w}{2bq},\quad
m_5(1-x_5)=\frac{w}{2b^2q}.
\]

It follows that H2=O(w/b²), H3=w log2/q=o(w),
H4~w, H5~w, and H1,H6=o(w). Therefore

\[
\boxed{H_0\sim2w.}
\tag{9}
\]

The exhaustive new pair table is:

| Pair | Leading Jensen gap d_ij |
|---|---:|
| 12 | wb |
| 13 | wb³ |
| 14 | w exp(alpha) b² |
| 15 | w exp(beta) b |
| 16 | m1 Lambda/2 |
| 23 | w/2 |
| 24 | 2wb² |
| 25 | 2wb³ |
| 26 | 4wb⁴ |
| 34 | wb |
| 35 | wb² |
| 36 | 2wb³ |
| 45 | wb |
| 46 | 2wb² |
| 56 | 2wb |

Each entry means asymptotic equivalence. Original pair entropies are
negligible on the displayed scale, including H2+H3=o(w) for pair 23,
so the merged pair TOTAL risks have the same leading terms.

For direct verification, pair 23 has mass w(b+1)/q and positive-label
mass (1+o(1))w/(2q), hence posterior (1+o(1))/(2b).
Its risk is
(1+o(1))[w/(2q)]log(2b)~w/2. This is the key unequal-mass effect.

Pair 12 uses positive mass w/(2b²q) and logarithm
log(m1/[w/(2b²q)])~Lambda/2=2b³q. Pair 13 uses positive
mass w/(2q) and the same leading logarithm. Pairs 14,15 use masses
m4,m5 and again logarithm Lambda/2. Pair 16 uses minority mass
m1 and log(1/m1)=Lambda/2.

Pairs 24,25 use zero mass asymptotic to m2=wb/q and logarithms
alpha,beta. Pairs 34,35 use zero mass asymptotic to w/(2q)
with the same two logarithms. Pair 45 uses zero mass w/(2bq)
and logarithm beta. Finally pairs 26,36,46,56 use zero masses
wb/q,w/(2q),w/(2bq),w/(2b²q), respectively, and logarithm
Lambda. These calculations prove every table entry.

The errors are uniform over this finite table. Only 23 costs order w.
Every other pair has gap at least (1-o(1))wb. The low-order
pairs form the path

\[
12,\quad23,\quad34,\quad45,\quad56;
\tag{10}
\]

every nonpath pair has gap at least (1-o(1))wb².

## 4. The true unrestricted flat minima

Concavity implies R(A union B)>=R(A)+R(B) for disjoint cells,
and a cell's excess is at least the gap of any pair it contains.
Consequently a triple contains a nonpath pair of (10) and costs at
least (1-o(1))wb². This argument uses membership only, not continuity.

### 4.1 Five and four cells

Every exact-five partition retains one pair, so eventually its unique
optimum is

\[
Q_5=1\mid23\mid4\mid5\mid6,\qquad
U_5=H_0+d_{23}\sim\frac52w.
\tag{11}
\]

An exact-four partition has a triple or two pairs. A triple is too
expensive. Two pairs avoiding 23 cost at least (2-o(1))wb.
If 23 is retained, the cheapest disjoint pair is eventually 45:
56 has leading gap 2wb and all other disjoint choices are larger.
Hence

\[
Q_4=1\mid23\mid45\mid6,\qquad
U_4=H_0+d_{23}+d_{45}\sim wb,
\tag{12}
\]

again uniquely for sufficiently large b.

### 4.2 Three cells

Exact-three shapes are 4+1+1, 3+2+1, or 2+2+2. The first two
contain a triple and cost at least (1-o(1))wb². A perfect matching
with a nonpath pair has the same larger scale. The path (10) has
only one perfect matching, namely 12,34,56. Therefore

\[
\boxed{P_3=12\mid34\mid56,\qquad
U_3=H_0+d_{12}+d_{34}+d_{56}\sim4wb.}
\tag{13}
\]

The optimum is eventually unique. Every other exact-three partition
has risk at least (1-o(1))wb².

### 4.3 Two cells: the original coarse guess fails

The partition 123|456 has risk asymptotic to wb³. A competitive
two-cell partition cannot place state 1 with 4,5, or 6, because
R14,R15,R16 are all much larger than wb³. Thus its cell containing
1 must be exactly one of 1,12,13,123. These four possibilities,
including all noncontiguous membership choices, have total risks

| Partition | Total risk |
|---|---:|
| 1 \| 23456 | (4+o(1))wb⁴ |
| 12 \| 3456 | (2+o(1))wb³ |
| 13 \| 2456 | (4+o(1))wb⁴ |
| 123 \| 456 | (1+o(1))wb³ |

For cells containing 6, total mass tends to one. Their zero masses
for 23456,3456,2456,456 are respectively asymptotic to
wb/q,w/(2q),wb/q,w/(2bq). Equation (8) with logarithm Lambda
gives 4wb⁴,2wb³,4wb⁴,2wb². The other-cell risks are
R12~wb and R13~R123~wb³. Adding yields the table.

In particular the actual flat-two optimum is

\[
\boxed{P_2^*=123\mid456,\qquad U_2\sim wb^3,}
\tag{14}
\]

eventually uniquely. The initial conjecture that 12|3456 remained
flat optimal was incorrect and has been replaced, not used in any
denominator. Its risk is still only asymptotically twice U2.

The actual at-most flat minima equal these exact minima: distinct
posterior means permit a strict risk-decreasing split of an appropriate
nonsingleton cell until the stated capacity is reached.

## 5. Same-source adjacent prices and membership in the M13 subclass

The nesting Q5 refining Q4 proves tau45=1.
Use P3 from (13) and

\[
S_4=12\mid34\mid5\mid6\preceq P_3.
\]

Its fourth risk H0+d12+d34 is asymptotic to 2wb, so

\[
\tau_{34}\le2+o(1).
\tag{15}
\]

For the coarse adjacent problem, retain P3 and take

\[
P_2=12\mid3456.
\]

Its two ratios are R(P2)/U2=2+o(1) and R(P3)/U3=1.
Every other exact-three partition has normalized risk at least
(1-o(1))b/4, which diverges. Thus any eventually optimal adjacent
2/3 chain must use this P3. Its other two two-cell ancestors are
34|1256 and 56|1234; they contain respectively pair 16 or pair 14
and are much more expensive. Therefore the displayed matching chain
is the actual adjacent optimum for sufficiently large b, and

\[
\boxed{\tau_{23}=R(12\mid3456)/U_2\longrightarrow2,\qquad
T\longrightarrow2.}
\tag{16}
\]

The accepted compatible at-most/exact conversion applies here as well,
so no smaller at-most adjacent chain is omitted.

This proves the exact M13 witness requirement: the matching P3 has
the interval parent 12|3456, and its actual price is tau23<=T<=t=2T.
The independent 3/4 witness above and the flat 4/5 witness are also
interval and eventually have price below t. They have not been
concatenated as if they were one chain.

For this matching P3 the best four-cell refinement retains the two
smaller matching gaps, namely 12 and 34, for sufficiently large b.
Hence

\[
C_4(P_3)=H_0+d_{12}+d_{34}\sim2wb,\qquad
C_4(P_3)/U_4\longrightarrow2.
\tag{17}
\]

Since t=2T tends to four, C4(P3)<=2tU4 eventually. The fine pair
23 satisfies rho(23)=U5<=tU5 and crosses both the matching and its
two-cell parent. Its larger posterior is the legal value 1/2;
no strict-half assumption is needed in this counterexample.

## 6. Every three-cell ancestor retaining 23 is expensive

Let V3(23) be the minimum total risk over all exact-three partitions
keeping states 2 and 3 together. The correct value is

\[
\boxed{V_3(23)\sim2wb^2.}
\tag{18}
\]

For the lower bound, if state 1 is not singleton its cell must contain
the whole unit 23 or one of 4,5,6. It then contains a pair with
risk at least (1-o(1))wb³, much larger than the candidate scale
wb². Therefore a competitive partition isolates 1.

The other two cells partition four indivisible units G={23},4,5,6.
All seven unordered bipartitions have the following total risks
(excluding negligible H1):

| Bipartition | Total risk |
|---|---:|
| G \| 456 | (2+o(1))wb² |
| 4 \| G56 | (4+o(1))wb⁴ |
| 5 \| G46 | (4+o(1))wb⁴ |
| 6 \| G45 | (2+o(1))wb³ |
| G4 \| 56 | (2+o(1))wb² |
| G5 \| 46 | (2+o(1))wb³ |
| G6 \| 45 | (4+o(1))wb⁴ |

Indeed G has zero mass asymptotic to wb/q. Appending 4 or 5
gives logarithms alpha or beta and risks 2wb² or 2wb³.
Appending 6 gives logarithm Lambda and risk 4wb⁴.
The remaining terms R456~2wb², R56~2wb, R46~2wb²,
R45~wb and R(G)~w/2 were established above. This proves all
seven rows and (18) for arbitrary memberships.

The two candidates 1|23|456 and 1|234|56 have the same leading
scale. No eventual uniqueness or comparison of their lower-order
terms is required or claimed.

## 7. Lower bound for every full chain and one matching-order upper chain

Use the accepted whole-chain exactification: from any at-most chain
one can refine its finest layer to exact five and choose exact coarser
layers along whole cells, refining each corresponding old layer and
weakly decreasing every risk. It therefore suffices to bound ALL exact
chains from below; no continuity restriction is introduced.

An exact-five partition retains exactly one original pair e.

* If e is not 23, the exhaustive pair table and (11) imply
  \[
  R(P_5)/U_5\ge(2/5-o(1))b.
  \]
* If e is 23, its three-cell ancestor also keeps that pair. Equations
  (13) and (18) imply
  \[
  R(P_3)/U_3\ge(1/2-o(1))b.
  \]

This covers every fine pair and every noncontiguous ancestor. The
finite tables make the bounds uniform over all chains. A convenient
nonoptimized finite conclusion is

\[
\boxed{\tau\ge b/8}
\quad\text{for all sufficiently large }b.
\tag{19}
\]

For example, simultaneously take
min_{e!=23}d_e>=wb/2, U5<=3w, V3(23)>=wb² and U3<=5wb.
The two branches then give b/6 and b/5, both exceeding b/8.

For the upper bound use the single exact hierarchy

\[
\begin{aligned}
F_5&=1\mid2\mid34\mid5\mid6,\\
F_4&=12\mid34\mid5\mid6,\\
F_3&=12\mid34\mid56,\\
F_2&=12\mid3456.
\end{aligned}
\tag{20}
\]

Its four actual ratios, in capacity order 2,3,4,5, are

\[
\boxed{2+o(1),\quad1,\quad2+o(1),\quad(2/5+o(1))b.}
\tag{21}
\]

All layers belong to this same chain. In particular tau<=b eventually,
and (19) proves tau=Theta(b). The displayed coefficients already show
the order separation; no further optimization of leading constants
is needed for the question.

## 8. The actual mass parameter and failure of the proposed upper bound

The map b -> L=4b³ log b+log log b is continuous, strictly increasing
for b>e, and tends to infinity. Thus it can be inverted for every
sufficiently large prescribed L, not just along a subsequence.
Equation (7) then gives minimum mass exactly gamma=exp(-L).

Taking logarithms of L~4b³ log b gives log L~3 log b, hence

\[
b\sim\left(\frac{3L}{4\log L}\right)^{1/3}.
\tag{22}
\]

A conservative bound sufficient for a fixed constant in (3) is
L<=2b³ log L for all sufficiently large b. Together with
T<=3 and (19), it gives

\[
\frac{\tau}{T}\ge\frac b{24}
\ge\frac1{24\,2^{1/3}}
\left(\frac L{\log L}\right)^{1/3}.
\tag{23}
\]

Every such source belongs to the matching-witness subclass proved
in Section 5, so taking its supremum proves (3) there and for
general G6. In particular

\[
\frac{\tau/T}{(1+L)^{1/4}}
\gtrsim\frac{L^{1/12}}{(\log L)^{1/3}}
\longrightarrow\infty.
\tag{24}
\]

This disproves the proposed absolute-C upper bound; it is not merely
a failure of a fixed witness or a restricted exchange algorithm.
Together with the accepted M8 upper bound, the general established
range is now

\[
c(L/\log L)^{1/3}\le G_6(\gamma)\le C\sqrt L.
\tag{25}
\]

No claim that either exponent or logarithmic correction is sharp
over all sources is made.

## 9. Why the previous conditional quartic mechanism does not apply universally

In the four-atom side {3,4,5,6}, the total zero-label mass is

\[
Z_{3456}\sim w/(2q),\qquad
H_{3456}\sim2w,\qquad
Z_{3456}/H_{3456}\sim1/(4q).
\]

Its three successive pair risks are of order bw, but its relative
minority mass shrinks only like 1/log b, not 1/b. The M12 product
bound is consistent with its combined risk of order wb³, and the
mass-sensitive amplification uses Lambda of order b³ log b.
The extra inverse-b depletion needed for a quartic bound is absent
on that four-atom side.

For the cheap pair 23, the endpoint zero and positive masses are
asymptotic to wb/q and w/(2q); their ratio is of order b.
The inexpensive total pair risk is nevertheless only w/2. Therefore
the smaller endpoint certificate can select the two-atom side, just
as the M12 theorem allowed. Nothing in this construction contradicts
that theorem or its explicitly conditional quartic corollary.

More explicitly, for the cheap middle refinement
12|34|5|6, its two receiving label masses at pair 23 satisfy
Z_L~w/(2b²q) and Z_R~w/(2q). The endpoint masses are
A~wb/q and B=w/(2q), so the two relabeling ratios are
A/Z_R~2b and B/Z_L~b². The small-budget certificate singles out
the left two-atom receiver; it does not give an inverse-b budget
for the right four-atom collection.

This explains the new mechanism without assuming that it exhausts
all sources or using it in place of the exhaustive lower proof.

## 10. Verification, failures, and one next question

Independent notes are family_fine.md (legality, entropy and all pairs),
family_coarse.md (all noncontiguous coarse optima and actual matching
adjacent witness), and family_chain.md (retained-pair dichotomy,
adjacent prices, full-chain ratios and mass mapping).
A final bounded independent review is recorded in final_check.md.

FAILED_ROUTES.md preserves the rejected initial U2 guess, the actual
minimum-mass correction, and the leading tie in V3(23). No later
parameter scan or modification of the frozen family was used.
Accepted M1--M12 and their costs were not rerun or altered.

The one suggested next question is whether the general six-state
normalized price admits an upper bound of order (L/log L)^(1/3),
or a genuinely different obstruction gives a larger rate. This is
a new remaining-rate question; the fourth-root upper candidate is
now refuted, including in the stated matching subclass. No next
batch is started here.

Numerical/training runs and runtime: zero. Only this round directory
was written. No installation, payment, upload, new/contacted user chat,
other-line work, external originality certification, or neural-network
benefit claim. Older project-wide final mathematical and actual
quality/scale/total-cost obligations remain unchanged.
