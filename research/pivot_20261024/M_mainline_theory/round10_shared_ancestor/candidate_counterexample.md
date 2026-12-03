# M10: a six-state family with bounded adjacent prices and a diverging full price

P09-M10-SHARED-ANCESTOR, 2026-10-25. This is a fixed analytical family, with no parameter scan or numerical computation. The construction satisfies the shared-ancestor hypotheses using actual flat optima. Every lower bound below permits arbitrary noncontiguous deterministic partitions.

## 1. Statement and parameters

Let b tend to infinity, and set

\[
L=e^{b^5},\qquad w=e^{-L},\qquad \gamma=w,
\]
\[
m_1=we^{b^4},\quad m_2=m_3=w,\quad
m_4=\frac{we^{b^2}}{b^2},\quad
m_5=\frac{we^{b^3}}{b^2},\quad
m_6=1-\sum_{i=1}^5m_i.
\]

The six posterior means are

\[
x_1=w^2,\quad x_2=b^{-3},\quad x_3=1-b^{-1},\quad
x_4=1-e^{-b^2},\quad
x_5=1-b^{-1}e^{-b^3},\quad x_6=1-w^2. \tag{1}
\]

For all sufficiently large b, the six means are strictly increasing and lie in (0,1); all masses are positive and sum to one; and their actual minimum is exactly gamma=w, attained at atoms 2 and 3. In particular L is exactly log(1/gamma). No source extension, padding, rescaling, or posterior identification occurs.

For a cell A let R(A)=m_A h(x_A), where h is binary Shannon entropy. Let H0 be the original six-cell entropy, and let Uk be the actual at-most-capacity-k flat total-risk optimum. Define C0=2+2 log2. The claims proved below are

\[
\begin{aligned}
H_0&\sim2w,\quad U_5\sim C_0w,\quad U_4\sim wb,\\
U_3&\sim wb^2,\quad U_2\sim we^{b^3}b^2,
\end{aligned} \tag{2}
\]

and

\[
\tau_{23}=\tau_{45}=1,\qquad
\tau_{34}\longrightarrow2,\qquad
\tau_{2345}\sim\frac{b}{C_0}. \tag{3}
\]

Consequently T=max(tau23,tau34,tau45) tends to two and

\[
\boxed{\frac{\tau_{2345}}{T}
\sim\frac{b}{2(2+2\log2)}\longrightarrow\infty.} \tag{4}
\]

The family belongs to the M10 shared-ancestor subclass. It therefore also gives a negative answer to the unrestricted M9 sourcewise constant-composition question. The growth rate in (4) is a witness of divergence, not an asserted sharp envelope over sources.

## 2. Exact-capacity reduction and elementary risk identities

Use the accepted exact-capacity conversion: first split the finest partition to its exact allowed size; successively split each coarser level along whole cells of the next finer partition. All levels remain compatible, and every risk is nonincreasing. This applies both to full chains and adjacent pairs. Thus lower bounds for every exact chain also hold for at-most prices. Exact flat optima also suffice because splitting a nonsingleton cell of distinct original means strictly reduces risk.

Two elementary inequalities will be used without any continuity restriction on cells. For disjoint A,B, concavity gives R(A union B)>=R(A)+R(B). Thus if a cell contains a pair ij, its total risk is at least R(ij), and its merge excess is at least d_ij=R(ij)−H_i−H_j. Here H_i=m_i h(x_i).

For a cell of mass M and minority-label mass z with z/M tending to zero,

\[
M h(z/M)=z\log(M/z)+z+O(z^2/M). \tag{5}
\]

One may choose either label as the minority label. All expansions below concern this single prescribed family. There are finitely many relevant pairs and cells, so all displayed o(1) errors can be made uniform over each finite comparison.

## 3. Original entropy and all fifteen original pair gaps

The label-zero masses of atoms 3,4,5 are respectively

\[
\frac wb,\qquad\frac w{b^2},\qquad\frac w{b^3}.
\]

Their entropies, together with atom 2, satisfy

\[
H_2=O(w\log b/b^3),\qquad
H_3=O(w\log b/b),\qquad
H_4\sim w,\qquad H_5\sim w.
\]

The two extreme atoms have H1=o(w) and H6=o(w). For example H1=O(w^3 e^{b^4}L) and H6=O(w^2L), both negligible compared with w. Hence

\[
H_0\sim2w. \tag{6}
\]

Formula (5), with reflection where appropriate, gives the following exhaustive pair-gap table:

| Pair ij | d_ij |
|---|---:|
| 12 | (1+o(1))wb |
| 13 | (1+o(1))wb^4 |
| 14 | (1+o(1))we^(b^2)b^2 |
| 15 | (1+o(1))we^(b^3)b^2 |
| 16 | (1+o(1))we^(b^4)L |
| 23 | (2 log2+o(1))w |
| 24 | (1+o(1))wb^2 |
| 25 | (1+o(1))wb^3 |
| 26 | (1+o(1))wL |
| 34 | (1+o(1))wb |
| 35 | (1+o(1))wb^2 |
| 36 | (1+o(1))wL/b |
| 45 | (1+o(1))wb |
| 46 | (1+o(1))wL/b^2 |
| 56 | (1+o(1))wL/b^3 |

Here is sufficient detail to verify every scale. For pair 12, the merged label-one mass is (1+o(1))w/b^3, the merged total mass is (1+o(1))we^{b^4}, and log(M/z)=b^4+3 log b+o(1), giving risk asymptotic to wb. For pair 13 the corresponding label-one mass is asymptotic to w, giving wb^4. Pairs 14 and 15 have label-one masses asymptotic to m4 and m5 and dominant total mass m1, so their logarithmic factors are asymptotic to b^4. These give the displayed risks we^{b^2}b^2 and we^{b^3}b^2.

Pair 23 has two equal masses w and its mean tends to 1/2. Its total risk is asymptotic to 2w log2, whereas H2+H3=o(w). Pairs 24 and 25 have minority masses asymptotic to w and dominant masses m4 and m5, giving logarithmic factors b^2 and b^3. Pair 34 has minority mass (1+o(1))w/b and dominant mass m4, so its risk is asymptotic to wb. Pair 35 replaces m4 by m5 and therefore has risk asymptotic to wb^2. Pair 45 has minority mass (1+o(1))w/b^2 and dominant mass m5, giving wb.

For every pair involving atom 6, the total mass tends to one. Its minority mass is asymptotic to m1, w, w/b, w/b^2, or w/b^3 for the other atom 1,2,3,4,5 respectively. All corresponding logarithms are asymptotic to L. This verifies the five entries involving 6. Subtracting the original pair entropies is negligible on all these scales except 23, already treated directly.

Thus pair 23 is uniquely cheapest for sufficiently large b. Every other pair has gap at least (1−o(1))wb. Among those other pairs, exactly 12,34,45 have that leading scale; all remaining pairs have gaps at least (1−o(1))wb^2.

## 4. The flat-five and flat-four optima

An exact-five partition has one pair and four singletons. Therefore the unique flat-five optimum for sufficiently large b is

\[
Q_5=1\mid23\mid4\mid5\mid6,
\quad U_5=H_0+d_{23}\sim C_0w. \tag{7}
\]

An exact-four partition has either one triple or two disjoint pairs. Any triple contains at least one pair outside the edge set {12,23,34,45}: that graph is a path and has no triangle. The pair table therefore shows that every triple has excess at least (1−o(1))wb^2.

For two disjoint pairs, a matching not containing 23 has total gap at least (2−o(1))wb. If the matching contains 23, its other pair lies among {1,4,5,6}. The uniquely cheapest available pair is 45, with gap asymptotic to wb; every other choice has a much larger gap. Consequently the unique flat-four optimum for sufficiently large b is

\[
Q_4=1\mid23\mid45\mid6,
\quad U_4=H_0+d_{23}+d_{45}\sim wb. \tag{8}
\]

The exact containment Q5 preceq Q4 proves tau45=1. These comparisons cover noncontiguous pairings and triples as well as contiguous ones.

## 5. The flat-three and flat-two optima, without restricting contiguity

The needed cell risks follow from (5):

\[
\begin{aligned}
R(345)&\sim wb^2,& R(2345)&\sim wb^3,\\
R(123)&\sim wb^4,& R(12345)&\sim we^{b^3}b^2.
\end{aligned} \tag{9}
\]

For 345 the minority mass is asymptotic to w/b and the dominant total mass is m5; its logarithm is asymptotic to b^3. For 2345 the additional atom 2 changes that minority mass to asymptotic w, giving wb^3. For 123 the minority label-one mass is asymptotic to w and the dominant mass is m1, giving wb^4. Finally 12345 has dominant mass m1 and minority label-one mass asymptotic to m5, whose logarithmic ratio is asymptotic to b^4; this gives m5 b^4=we^{b^3}b^2.

The smallest total pair risk involving atom 6 is

\[
\min_{i\ne6}R(i6)\sim wL/b^3. \tag{10}
\]

This scale is much larger than every candidate in (9) relevant below; in particular

\[
\frac{wL/b^3}{we^{b^3}b^2}
=\frac{e^{b^5-b^3}}{b^5}\longrightarrow\infty.
\]

For any exact-two partition other than 12345|6, the cell containing 6 contains another atom, so its risk is at least (10). The partition 12345|6 has risk asymptotic to the smaller scale in (9). Hence

\[
P_2=12345\mid6
\]

is the unique flat-two optimum for sufficiently large b, and

\[
U_2=R(12345)+H_6\sim we^{b^3}b^2. \tag{11}
\]

For exact three, the candidate 12|345|6 has risk asymptotic to wb^2. Every competitor in which 6 is not a singleton has risk at least (10), and is therefore worse. With 6 singleton, the other two cells partition {1,2,3,4,5}. If the cell containing 1 also contains 3,4, or 5, its risk is at least

\[
\min\{R(13),R(14),R(15)\}\sim wb^4\gg wb^2.
\]

Otherwise the cell containing 1 is either {1} or {1,2}. The first choice forces the other cell to be 2345 and has risk asymptotic to wb^3. The second choice is exactly 12|345. Thus

\[
P_3=12\mid345\mid6
\]

is the unique flat-three optimum for sufficiently large b, and

\[
U_3=R(12)+R(345)+H_6\sim wb^2. \tag{12}
\]

This argument exhausts every noncontiguous partition because it conditions only on cell membership. The containment P3 preceq P2 proves tau23=1.

## 6. Every three-cell partition retaining pair 23 is expensive

**Lemma.** The minimum total risk among exact-three partitions whose cells keep atoms 2 and 3 together is

\[
V_3^{23}\sim wb^3. \tag{13}
\]

The upper bound is witnessed by 1|2345|6. For the lower bound, if 6 is not singleton, (10) gives a much larger risk. Otherwise the remaining two cells partition the four indivisible units 1,23,4,5. If the cell containing 1 contains 4 or 5, it costs at least min(R14,R15), much larger than wb^3. If it contains the unit 23, it costs at least R123, asymptotic to wb^4. The only other possibility is that 1 is singleton, forcing the other cell to be 2345, of risk asymptotic to wb^3. This exhausts all unordered bipartitions of the four units, including every noncontiguous one.

The same lower bound applies to any at-most-three partition retaining 23: it can be refined along whole 23-preserving units to three cells without increasing risk. In subsequent exact-chain arguments, only the exact form is needed.

## 7. All three adjacent prices on this same family

Sections 4 and 5 already prove tau23=tau45=1. For the middle adjacent problem use

\[
S_4=12\mid3\mid45\mid6\preceq P_3=12\mid345\mid6.
\]

Its fourth-level risk is

\[
R(S_4)=H_0+d_{12}+d_{45}\sim2wb,
\]

and its three-cell level is flat optimal. Hence tau34<=2+o(1).

Conversely, consider any exact 3/4 hierarchy. If the four-cell partition keeps 23 in a common cell, its three-cell ancestor also keeps that pair, so (13) gives a third-level ratio at least (1−o(1))b. If the four-cell partition does not keep 23 together, its possible triple has excess at least (1−o(1))wb^2, or its two pairs both differ from 23 and have total excess at least (2−o(1))wb. Therefore its fourth-level ratio is at least 2−o(1). These two cases prove

\[
\tau_{34}\longrightarrow2,\qquad T\longrightarrow2. \tag{14}
\]

No adjacent witness was evaluated against modified or excess-risk denominators.

## 8. The full price and the shared-ancestor hypotheses

Consider any exact full hierarchy. Its five-cell level retains a single pair e.

- If e is not 23, the pair table gives fifth-level risk at least (1−o(1))wb. Dividing by U5 gives price at least (1−o(1))b/C0.
- If e is 23, its three-cell ancestor retains 23, so (13) and (12) give price at least (1−o(1))b.

Since C0>1, every full hierarchy therefore has price at least (1−o(1))b/C0. The exact-capacity reduction makes this an unrestricted at-most lower bound as well.

The matching upper bound is the single hierarchy

\[
1\mid2\mid3\mid45\mid6
\preceq12\mid3\mid45\mid6
\preceq12\mid345\mid6
\preceq12345\mid6. \tag{15}
\]

Its capacity-two and capacity-three ratios are one, its fourth-level ratio tends to two, and its fifth-level ratio is

\[
\frac{H_0+d_{45}}{U_5}\sim\frac{b}{C_0}.
\]

This proves tau2345~b/C0 and hence (4).

The M10 common-ancestor witnesses are exactly the flat partitions

\[
P_3\preceq P_2,
\qquad Q_5\preceq Q_4\preceq P_2,
\]

specified in (7), (8), (11), and (12). They are contiguous, exact, and each has ratio one. The outside cell O={6} is singleton; the local residual pattern is precisely P3|S=12|345 and Q4|S=1|23|45. The independent middle witness is S4 preceq P3 from Section 7. Its ratios tend to two and one, respectively; since t=2T tends to four, these are at most t for all sufficiently large b. Thus every stated shared-ancestor hypothesis is satisfied on this one family.

The fifth-level pair can be replaced in an unrestricted full chain, and (15) does so. The lower bound explicitly charges the actual fine denominator for that replacement. Conversely, retaining 23 is charged at the actual three-cell denominator. This is why the argument is a full-chain obstruction rather than a fixed-flat-layer restriction.

## 9. Scope and provenance

The construction is a genuine same-family separation: all three adjacent prices are bounded, the common-ancestor hypotheses hold, and every unrestricted full hierarchy has a diverging price. It requires widely separated, explicitly fixed analytic scales. Expressed through the actual minimum mass, b=(log L)^(1/5), so the displayed divergence is of order (log log(1/gamma))^(1/5). No optimal rate or constant over the full source class is claimed.

All absolute risks in this family vanish. The result concerns ratios of total Shannon risks and does not imply nonvanishing prediction loss, a neural-network training benefit, or computational efficiency. M1–M9 are used at accepted interfaces; their certificates were not rerun. Numerical and training runs: zero. Only the authorized M10 directory was written.
