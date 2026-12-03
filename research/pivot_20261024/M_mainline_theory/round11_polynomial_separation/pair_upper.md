# M11: legality, fifteen pair costs, adjacent witnesses, and a full-chain upper bound

P09-M11-POLYNOMIAL-SEPARATION, 2026-10-25. The fixed candidate in QUESTION.md and protocol.md is used without modification. Live controls matched CONTINUE25/RESUME10 and active M11; all three live STOP paths were absent. This is a pure analytical check, with no numerical computation. Only the current M11 directory is written.

## 1. The fixed source is legal

Let b tend to infinity, set L=2b^4 and w=e^(−L), and use original masses

\[
m_1=we^{b^4},\quad m_2=m_3=w,\quad
m_4=we^{b^2}/b^2,\quad m_5=we^{b^3}/b^2,
\quad m_6=1-\sum_{i=1}^5m_i.
\]

The original posteriors are

\[
x_1=w^2,\quad x_2=b^{-3},\quad x_3=1-b^{-1},\quad
x_4=1-e^{-b^2},\quad
x_5=1-e^{-b^3}/b,\quad x_6=1-w^2.
\]

For all sufficiently large b these means are strictly increasing, distinct, and in (0,1). The first five masses tend to zero, so m6 tends to one and is positive. Also m1/w=e^(b^4), m4/w=e^(b^2)/b² and m5/w=e^(b^3)/b² exceed one. Thus the original minimum mass is exactly gamma=w, attained at atoms 2 and 3, and log(1/gamma)=L=2b^4. No padding, rescaling, or additional state is used.

For a cell A define R(A)=m_A h(x_A), H_i=m_i h(x_i), H0=sum H_i, and d_ij=R(ij)−H_i−H_j. Every denominator below is the actual flat total-risk optimum Uk.

## 2. Baseline and the expansion used in the calculations

For minority-label mass z in a cell of mass M with z/M tending to zero,

\[
M h(z/M)=z\log(M/z)+z+O(z^2/M). \tag{1}
\]

The original minority-label masses of atoms 3,4,5 are respectively w/b,w/b²,w/b³. Therefore

\[
H_2=O(w\log b/b^3),\quad H_3=O(w\log b/b),
\quad H_4\sim w,\quad H_5\sim w.
\]

For the two extremes,

\[
H_1\sim4b^4e^{-5b^4}=o(w),\qquad
H_6\sim4b^4w^2=o(w).
\]

Consequently

\[
\boxed{H_0\sim2w.} \tag{2}
\]

All cell and pair calculations below follow from (1) or, for pair 23, direct convergence of its mean to 1/2. The finite number of comparisons makes their o(1) errors uniform when minima are taken.

## 3. All fifteen original pair gaps

| Pair | Merge gap |
|---|---:|
| 12 | (1+o(1))wb |
| 13 | (1+o(1))wb^4 |
| 14 | (1+o(1))we^(b²)b² |
| 15 | (1+o(1))we^(b³)b² |
| 16 | (1+o(1))m1 b^4 = (1+o(1))m1 L/2 |
| 23 | (2 log2+o(1))w |
| 24 | (1+o(1))wb² |
| 25 | (1+o(1))wb³ |
| 26 | (2+o(1))wb^4 |
| 34 | (1+o(1))wb |
| 35 | (1+o(1))wb² |
| 36 | (2+o(1))wb³ |
| 45 | (1+o(1))wb |
| 46 | (2+o(1))wb² |
| 56 | (2+o(1))wb |

To verify the ten pairs not involving 6 directly, the dominant mass and minority mass in (1) are as follows:

| Pair | Dominant total mass | Minority-label mass | Leading log(M/z) |
|---|---:|---:|---:|
| 12 | m1 | w/b³ | b^4 |
| 13 | m1 | w | b^4 |
| 14 | m1 | m4 | b^4 |
| 15 | m1 | m5 | b^4 |
| 24 | m4 | w | b² |
| 25 | m5 | w | b³ |
| 34 | m4 | w/b | b² |
| 35 | m5 | w/b | b³ |
| 45 | m5 | w/b² | b³ |

Each entry means asymptotic equivalence for the first two columns and the leading logarithm. Multiplication gives the claimed merged risks. Their original entropy subtraction is negligible on the displayed scales. For pair 23 the two masses are equal to w, its mean tends to 1/2, and H2+H3=o(w), giving its displayed gap.

For pairs with atom 6 the total mass tends to one. For 26,36,46,56, the minority masses are asymptotic to w,w/b,w/b²,w/b³, so log(M/z) is asymptotic to 2b^4. This gives their four new coefficients two. For 16 the minority mass is instead m1=e^(−b^4), so log(M/z) is asymptotic to b^4, not to L. This verifies the separately required factor one-half in that row. Original entropy subtraction remains negligible for all five pairs.

Thus 23 is uniquely cheapest for large b. Every other pair costs at least (1−o(1))wb. The pairs below the wb² scale are exactly the five edges of the ordered path

\[
12,\ 23,\ 34,\ 45,\ 56.
\]

Every nonpath pair costs at least (1−o(1))wb². The edge 56 now has order wb and must not be excluded using the old singleton-6 argument.

## 4. Fine flat optima, including all noncontiguous competitors

An exact-five partition consists of one pair and four singletons. Hence for all sufficiently large b its unique flat optimum is

\[
Q_5=1\mid23\mid4\mid5\mid6,
\quad U_5=H_0+d_{23}\sim C_0w,
\quad C_0=2+2\log2. \tag{3}
\]

At exact capacity four the shape is either one triple or two pairs. Any triple contains a pair outside the displayed path because that path has no triangle. The triple's excess is at least the gap of any pair it contains, and is therefore at least (1−o(1))wb². This excludes every triple at the O(wb) optimum scale, regardless of contiguity.

A matching of two pairs not containing 23 has total gap at least (2−o(1))wb. If it contains 23, the other pair is drawn from atoms {1,4,5,6}. Its uniquely cheapest choice for large b is 45, with gap asymptotic to wb; the next possible low choice 56 costs asymptotically 2wb, and all others are much larger. Consequently

\[
Q_4=1\mid23\mid45\mid6,
\quad U_4=H_0+d_{23}+d_{45}\sim wb \tag{4}
\]

is the unique flat-four optimum. Since Q5 refines Q4 exactly, tau45=1.

## 5. Independent denominator cross-check for the upper witnesses

The main flat-two/three proof is also being checked separately. The following short argument verifies the exact partitions needed by this subtask, without restricting any competitor to intervals.

At capacity three, a cell of size at least three contains a nonpath pair and therefore has risk at least (1−o(1))wb². The candidate

\[
P_3=12\mid34\mid56
\]

has risk

\[
R(P_3)=H_0+d_{12}+d_{34}+d_{56}\sim4wb.
\]

Any competitor at this smaller scale must therefore consist of three pairs, and each must be a path edge. The path on six vertices has exactly one perfect matching, namely 12,34,56. Thus for large b this P3 is the unique unrestricted flat-three optimum, and

\[
U_3\sim4wb. \tag{5}
\]

For capacity two, the candidate P2=12|3456 has risk asymptotic to 2wb³: R12~wb, while 3456 has minority mass asymptotic to w/b and total mass tending to one, giving R3456~2wb³.

Any competing partition with atom 1 grouped with 4,5, or 6 has risk at least min(R14,R15,R16), much larger than wb³. Otherwise the cell containing 1 is one of 1,12,13,123. If it is 1, the other cell is 23456, whose minority mass is asymptotic to w and whose risk is asymptotic to 2wb^4. If it is 13 or 123, its own risk is at least R13~wb^4. Only 12 remains, forcing the other cell to be 3456. Therefore P2 is the unique unrestricted flat-two optimum for large b, and

\[
U_2\sim2wb^3. \tag{6}
\]

The exact nesting P3 preceq P2 proves tau23=1.

## 6. Same-source adjacent upper bounds

Use the exact middle witness

\[
P_4=12\mid34\mid5\mid6\preceq P_3=12\mid34\mid56.
\]

Its coarse level is flat optimal, and

\[
R(P_4)=H_0+d_{12}+d_{34}\sim2wb.
\]

Dividing by the actual U4 in (4) gives

\[
\tau_{34}\le2+o(1),\qquad
T=\max(\tau_{23},\tau_{34},\tau_{45})\le2+o(1). \tag{7}
\]

Every adjacent price is at least one. These are three explicit adjacent witnesses on the same fixed source family. No conclusion about their exact minimax constants is required for the stated lower-bound objective.

## 7. A matching-order upper chain

The one complete hierarchy

\[
1\mid2\mid34\mid5\mid6
\preceq12\mid34\mid5\mid6
\preceq12\mid34\mid56
\preceq12\mid3456 \tag{8}
\]

has exact capacities 5,4,3,2, respectively. Its two coarsest levels are the actual flat optima, its fourth-level ratio tends to two, and its fifth-level risk is H0+d34~wb. Thus

\[
\frac{R(P_5)}{U_5}\sim\frac{b}{C_0},
\qquad
\tau_{2345}\le(1+o(1))\frac{b}{C_0}=O(b). \tag{9}
\]

This is the requested matching-order upper bound once combined with the separate unrestricted full-chain Omega(b) lower bound. It is not a claim that the constant 1/C0 is optimal for this family.

Since gamma=w and b=[log(1/gamma)/2]^(1/4), the family uses the requested polynomial logarithmic-mass scale. The source is not asserted to satisfy M10's shared-optimal-ancestor restriction: that restriction is absent from the present task.

## 8. Verification scope and cost

The fixed seed passed the legality, H0, all fifteen pairs, fine-optimum, adjacent-upper, and full-upper checks. The brief unrestricted flat-two/three argument additionally cross-checks the denominators used in the witnesses. The retained-23 full-chain lower bound is a separate proof obligation, not inferred from the upper construction.

All arguments retain the original masses, six distinct interior posteriors, total Shannon risks and actual denominators. Every lower comparison made in this file includes noncontiguous partitions. At-most statements follow from the accepted exact-capacity conversion by risk-decreasing splits; the constructed witnesses are already exact.

Numerical and training runs: zero. No old certificate was rerun, no model or parameter was changed, and no file outside the authorized M11 directory was modified.
