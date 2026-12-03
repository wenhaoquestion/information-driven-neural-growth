# M13: unrestricted chain check for the unequal-mass counterexample

P09-M13-MATCHING-BRIDGE, 2026-10-25. This file independently checks the newly proposed fixed analytical family, its actual adjacent and full-chain risks, the unrestricted retained-pair lower bound, and its minimum-mass mapping. No numerical computation is used. The earlier within-parent route is paused; the family below is the current task.

## 1. Source and the corrected flat-two partition

Let b tend to infinity, q=log b, L=4b^3 q, and w=e^(−L). Use the six original masses

\[
m_1=e^{-L/2}=\sqrt w,\quad
m_2=\frac{wb}{q},\quad m_3=\frac wq,
\quad m_4=\frac{we^{2bq}}{2bq},\quad
m_5=\frac{we^{2b^2q}}{2b^2q},\quad
m_6=1-\sum_{i=1}^5m_i.
\]

Here m1 means exp(−L/2), not exp(−L)/2. The posteriors are

\[
x_1=w^2,\quad x_2=\frac1{2b^3},\quad x_3=\frac12,
\quad x_4=1-e^{-2bq},\quad
x_5=1-e^{-2b^2q},\quad x_6=1-w^2. \tag{1}
\]

For all sufficiently large b the means are strictly increasing and in (0,1), all masses are positive, and m6 tends to one. Their actual minimum is

\[
\boxed{\gamma=m_3=w/q,\qquad
\Lambda:=\log(1/\gamma)=4b^3\log b+\log\log b.} \tag{2}
\]

All six original states and masses remain unchanged in the arguments below. We use total Shannon risks R(A), original entropy H0, and actual unrestricted flat denominators Uk.

One proposed interface needs correction: the flat-two optimum is 123|456, with risk asymptotic to wb^3. The matching-compatible partition 12|3456 has asymptotic risk 2wb^3. It is a low-price coarse witness, but it is not flat optimal. This correction leaves all adjacent prices bounded and all desired full-chain conclusions intact.

## 2. Baseline, pairs, and the fine optima

For a cell of mass M with small minority-label mass z,

\[
M h(z/M)=z\log(M/z)+z+O(z^2/M). \tag{3}
\]

The relevant original minority masses are

\[
m_2x_2=\frac{w}{2b^2q},\quad
m_3x_3=m_3(1-x_3)=\frac{w}{2q},\quad
m_4(1-x_4)=\frac{w}{2bq},\quad
m_5(1-x_5)=\frac{w}{2b^2q}.
\]

Thus H2=O(w/b²), H3=w log2/q=o(w), H4~w, H5~w, and H1,H6=o(w). Consequently

\[
H_0\sim2w. \tag{4}
\]

The complete pair table, independently recomputed from (3), is:

| Pair | Jensen merge gap d_ij |
|---|---:|
| 12 | (1+o(1))wb |
| 13 | (1+o(1))wb³ |
| 14 | (1+o(1))we^(2bq)b² |
| 15 | (1+o(1))we^(2b²q)b |
| 16 | (2+o(1))m1 b³q |
| 23 | (1/2+o(1))w |
| 24 | (2+o(1))wb² |
| 25 | (2+o(1))wb³ |
| 26 | (4+o(1))wb^4 |
| 34 | (1+o(1))wb |
| 35 | (1+o(1))wb² |
| 36 | (2+o(1))wb³ |
| 45 | (1+o(1))wb |
| 46 | (2+o(1))wb² |
| 56 | (2+o(1))wb |

For the distinctive cheap pair 23, the merged mass is (1+o(1))wb/q and its label-one mass is (1+o(1))w/(2q). Its mean is asymptotic to 1/(2b), so (3) gives R23~w/2. Its original entropy is o(w), giving d23~w/2. For pair 12, multiply w/(2b²q) by log(m1/[w/(2b²q)])~L/2=2b³q to get wb. Pair 34 has minority mass asymptotic to w/(2q) and logarithmic factor 2bq, giving wb. Pair 45 has minority mass asymptotic to w/(2bq) and logarithmic factor 2b²q, again giving wb. Pair 56 uses minority mass w/(2b²q) and logarithm L, giving 2wb.

For pair 13 the minority mass is w/(2q) and the logarithm is L/2, giving wb³. Pairs 24 and 25 use minority mass asymptotic to m2=wb/q and logarithms 2bq and 2b²q, respectively. Pairs 26,36,46 use minority masses m2,w/(2q),w/(2bq), respectively, and logarithm L. Pairs 14,15 use minority masses m4,m5 and logarithm L/2; pair 16 uses minority mass m1 and logarithm L/2. These statements verify all remaining entries, including their constants. Original pair-entropy subtraction is negligible on every displayed scale.

Only 23 costs order w. The five pairs 12,23,34,45,56 form a path, and every nonpath pair costs at least (1−o(1))wb². Thus any triple has excess at least (1−o(1))wb², since it contains a nonpath pair and its excess dominates that pair's gap.

It follows that for sufficiently large b the unique fine optima are

\[
Q_5=1\mid23\mid4\mid5\mid6,
\qquad U_5=H_0+d_{23}\sim\frac52w,
\]
\[
Q_4=1\mid23\mid45\mid6,
\qquad U_4=H_0+d_{23}+d_{45}\sim wb. \tag{5}
\]

Indeed a four-cell triple is much more expensive; two pairs avoiding 23 cost at least (2−o(1))wb; and among pairs disjoint from 23, 45 is strictly cheaper asymptotically than 56 and all other choices. This covers arbitrary noncontiguous fine partitions. The exact nesting Q5 refining Q4 gives tau45=1.

## 3. Actual flat-three and flat-two denominators

Any three-cell partition with a cell of size at least three has risk at least (1−o(1))wb². A partition at the smaller O(wb) scale must be a perfect matching made solely of path edges. The path's unique perfect matching is 12,34,56. Hence the unique unrestricted flat-three optimum for sufficiently large b is

\[
P_3=12\mid34\mid56,
\qquad U_3=H_0+d_{12}+d_{34}+d_{56}\sim4wb. \tag{6}
\]

For flat two, a cell containing atom 1 and any of 4,5,6 has risk much larger than wb³, by the pair table. A candidate at the O(wb³) scale must therefore have the cell containing 1 equal to one of 1,12,13,123. The complementary cell is then forced. Formula (3) gives:

| Cell containing 1 | Leading full two-cell risk |
|---|---:|
| 1 | (4+o(1))wb^4, from 23456 |
| 12 | (2+o(1))wb³, from 3456 |
| 13 | (4+o(1))wb^4, from 2456 |
| 123 | (1+o(1))wb³, from 123 |

For the last row, R123~wb³: its dominant mass is m1, its label-one mass is asymptotic to w/(2q), and its logarithm is L/2. The complementary risk is R456~2wb², from minority mass asymptotic to w/(2bq) and logarithm L, and is lower order. For 3456 the minority mass is instead asymptotic to w/(2q), giving 2wb³. Each of 23456 and 2456 contains atom 2's label-zero mass asymptotic to wb/q, giving 4wb^4.

Therefore the unique unrestricted flat-two optimum is

\[
P_2^*=123\mid456,
\qquad U_2\sim wb^3. \tag{7}
\]

The membership argument is exhaustive without a contiguity assumption. In particular the 13 row cannot be rejected merely from R13~wb³; its complementary cell 2456 supplies the needed larger lower bound.

## 4. The retained-23 three-cell minimum: all seven bipartitions

Let V3(23) be the least risk of an exact-three partition that keeps atoms 2 and 3 together. If atom 1 is not singleton in such a partition, its cell contains either the unit 23 or an atom in {4,5,6}. The first case costs at least R123~wb³; the others cost still more by the pair table. These all exceed the candidate O(wb²) scale below. Thus every minimizing partition at that scale must have atom 1 singleton.

Put G={2,3}. The remaining two cells partition the four indivisible units G,4,5,6. The following table exhausts all seven unordered bipartitions. H1=o(w) is omitted from their displayed leading risks.

| Bipartition of G,4,5,6 | Leading risk |
|---|---:|
| G / 456 | (2+o(1))wb² |
| 4 / G56 | (4+o(1))wb^4 |
| 5 / G46 | (4+o(1))wb^4 |
| 6 / G45 | (2+o(1))wb³ |
| G4 / 56 | (2+o(1))wb² |
| G5 / 46 | (2+o(1))wb³ |
| G6 / 45 | (4+o(1))wb^4 |

For the first row, R456~2wb² and R23~w/2. For the fifth row, R234~2wb²: its minority mass is asymptotic to m2=wb/q and its dominant mass is m4, whose logarithmic ratio is asymptotic to 2bq. R56~2wb is lower order. For the fourth and sixth rows, R2345 and R235 are asymptotic to 2wb³, using the same leading minority mass m2 and logarithmic ratio 2b²q. The remaining large rows contain atom 6 together with G, so minority mass is asymptotic to m2 and logarithm is asymptotic to L, giving 4wb^4.

Consequently

\[
\boxed{V_3(23)\sim2wb^2.} \tag{8}
\]

There are two leading-order minimizing rows. No uniqueness of the retained-pair minimum is asserted or required. Both contiguity and noncontiguity are covered by the four-unit bipartition enumeration.

## 5. Adjacent witnesses and the matching-witness subclass

The matching P3 in (6) has the exact-two coarsening

\[
P_2=12\mid3456,
\qquad R(P_2)/U_2\longrightarrow2.
\]

Thus tau23<=2+o(1). In fact tau23 tends to two. Every other exact-three partition has risk at least (1−o(1))wb², while the matching has risk asymptotic to 4wb. A bounded-price adjacent 2/3 chain must therefore use this matching for sufficiently large b. Its three possible exact-two coarsenings are 12|3456, 1234|56, and 1256|34. The last two contain pairs 14 or 16 and have much larger risks. The first has ratio tending to two.

For 3/4 use

\[
12\mid34\mid5\mid6\preceq12\mid34\mid56.
\]

Its fourth-level risk is H0+d12+d34~2wb, so tau34<=2+o(1). Conversely, a four-cell partition retaining 23 has any three-cell ancestor bounded below by (8), hence a third-level ratio asymptotic to at least b/2. If it does not retain 23, its two pairs cost at least (2−o(1))wb, or its triple costs at least (1−o(1))wb². Thus tau34 tends to two. Together with tau45=1,

\[
\boxed{T\longrightarrow2.} \tag{9}
\]

The stipulated M13 matching 2/3 witness is the actual chain P3 refining P2=12|3456. Its maximum ratio tends to two, and it achieves the 2/3 optimum for sufficiently large b by the preceding finite-shape comparison. In particular it satisfies the required threshold t=2T. No shared optimal ancestor is imposed: P2 is deliberately distinguished from the flat P2* in (7).

## 6. Unrestricted full-chain lower and matching-order upper

Use the accepted exact-capacity conversion, which splits cells along finer whole cells without increasing any risk. It suffices to bound every exact 2/3/4/5 chain; this implies the same lower bound for arbitrary at-most chains.

Every exact-five partition retains exactly one original pair e. If e differs from 23, the pair table gives

\[
\frac{R(P_5)}{U_5}\ge\left(\frac25-o(1)\right)b.
\]

If e is 23, its three-cell ancestor retains 23, and (6), (8) give

\[
\frac{R(P_3)}{U_3}\ge\left(\frac12-o(1)\right)b.
\]

These cases exhaust all full chains, including every permitted change of layers and every noncontiguous partition. They give an Omega(b) lower bound.

For the upper bound use the single hierarchy

\[
1\mid2\mid34\mid5\mid6
\preceq12\mid34\mid5\mid6
\preceq12\mid34\mid56
\preceq12\mid3456. \tag{10}
\]

Its capacity-two ratio tends to two, its capacity-three ratio is one, its capacity-four ratio tends to two, and its capacity-five ratio is

\[
\frac{H_0+d_{34}}{U_5}\sim\frac25b.
\]

Therefore tau2345=Theta(b). The displayed estimates also imply the family-specific equivalence tau2345~(2/5)b, but no optimal source-class constant is being sought.

For a conservative finite statement, all sufficiently large b satisfy simultaneously

\[
\tau_{2345}\ge b/8,\qquad T\le3,
\qquad\tau_{2345}\le b.
\]

For example, the lower follows from min_non23 d_e>=wb/2, U5<=3w, V3(23)>=wb² and U3<=5wb: the two full-chain cases yield b/6 and b/5, so b/8 is safely below both. The upper and T bound follow from the explicit chains and their stated limits. Hence

\[
\boxed{\tau_{2345}/T\ge b/24} \tag{11}
\]

for all sufficiently large b.

## 7. Minimum-mass mapping and the disproved fourth-root candidate

Equation (2) gives

\[
\Lambda\sim4b^3\log b,\qquad
\log\Lambda\sim3\log b,
\qquad
b\sim\left(\frac{3\Lambda}{4\log\Lambda}\right)^{1/3}. \tag{12}
\]

The function Lambda(b)=4b³ log b+log log b is continuous and strictly increasing for b>1, and tends to infinity. Thus this family supplies a source for every sufficiently small gamma, not merely a subsequence of mass floors. In particular Lambda/log Lambda<=2b³ for sufficiently large b. Combining this with (11) yields the absolute lower bound

\[
\boxed{G_6(\gamma)\ge
\frac1{24\,2^{1/3}}
\left(\frac{\log(1/\gamma)}
{\log\log(1/\gamma)}\right)^{1/3}} \tag{13}
\]

for all sufficiently small gamma. The same lower applies within the stated M13 matching-witness subclass, since Section 5 verifies that hypothesis.

Because (Lambda/log Lambda)^(1/3)/(1+Lambda)^(1/4) tends to infinity, no universal constant can make the proposed normalized fourth-root upper bound hold in this subclass, and hence it cannot hold in the general six-state model either.

This corrects rather than silently reuses the candidate's flat-two assertion. All actual Uk, the same-source adjacent witnesses, the unrestricted full-chain dichotomy, and the original minimum mass have been checked anew for this family. No numerical scan, old-proof rerun, parameter retuning after the stated family, or modification outside M13 was used.
