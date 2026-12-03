# M10: unrestricted all-chain lower bound for the six-state b-family

2026-10-25. Independent analytic check of the proposed source family. The lower bound below covers arbitrary noncontiguous deterministic hierarchies and the at-most capacity convention. No numerical computation or older certificate was used. The separate adjacent-price and shared-ancestor upper bounds are not assumed in this proof; they require their own verification to turn the family into the full M10 counterexample.

## 1. Source, admissibility, and original entropy

Let b tend to infinity and define

\[
L=e^{b^5},\qquad w=e^{-L}.
\]

The six original masses are

\[
\begin{aligned}
m_1&=we^{b^4},&m_2&=w,&m_3&=w,\\
m_4&=we^{b^2}/b^2,&m_5&=we^{b^3}/b^2,&
m_6&=1-m_1-m_2-m_3-m_4-m_5,
\end{aligned}\tag{1}
\]

with posterior means

\[
(x_1,x_2,x_3,x_4,x_5,x_6)
=\left(w^2,b^{-3},1-b^{-1},1-e^{-b^2},
1-e^{-b^3}/b,1-w^2\right).\tag{2}
\]

For every sufficiently large b, the masses are positive, sum to one, and have actual minimum exactly gamma=w. The six means are strictly increasing and interior. In particular m6 tends to one while all other masses tend to zero. Thus this is a legal six-state source, with no padding, source-mass normalization, or limiting zero posterior used as an actual state.

Write H_i=m_i h(x_i) and H0=sum_i H_i. The useful exact minority masses are

\[
m_2x_2=w/b^3,\quad m_3(1-x_3)=w/b,\quad
m_4(1-x_4)=w/b^2,\quad m_5(1-x_5)=w/b^3.
\tag{3}
\]

The standard entropy expansion

\[
M h(z/M)=z\log(M/z)+z+O(z^2/M),\qquad z/M\to0,
\tag{4}
\]

gives

\[
\begin{aligned}
H_1+H_6&=o(w),\\
H_2&=O(w\log b/b^3)=o(w),\\
H_3&=O(w\log b/b)=o(w),\\
H_4&=(1+o(1))w,\qquad H_5=(1+o(1))w.
\end{aligned}
\]

Consequently

\[
\boxed{H_0=(2+o(1))w.}\tag{5}
\]

For example, H1 is asymptotic to 2Lw^3 e^(b^4), and H6 to 2Lw^2; both are o(w). All estimates are on the original mass scale.

## 2. Every original pair, including all pairs involving atom 6

Let R(ij) be the total entropy of the merged pair and d_ij=R(ij)-H_i-H_j its Jensen gap. The following table covers all fifteen pairs. For 23 the two original entropies are o(w); every other displayed risk is much larger than H_i+H_j=O(w). Thus the total pair risk and its gap have the same leading term in every row.

| Pair | Leading total risk and gap |
|---|---|
| 23 | (2 log 2+o(1))w |
| 12, 34, 45 | (1+o(1))wb |
| 24, 35 | (1+o(1))wb^2 |
| 25 | (1+o(1))wb^3 |
| 13 | (1+o(1))wb^4 |
| 14 | (1+o(1))w exp(b^2)b^2 |
| 15 | (1+o(1))w exp(b^3)b^2 |
| 16 | (1+o(1))w exp(b^4)L |
| 26 | (1+o(1))wL |
| 36 | (1+o(1))wL/b |
| 46 | (1+o(1))wL/b^2 |
| 56 | (1+o(1))wL/b^3 |

Here is a direct audit of the scales rather than an appeal to an adjacent-pair principle. Pair 23 has mass 2w and mean (1-b^(-1)+b^(-3))/2, tending to 1/2; its two original entropies are o(w). For the other pairs within atoms 1 through 5, the minority-label masses z, total masses M, and logarithmic factors in (4) are:

| Pair | z, to leading order | M, to leading order | log(M/z), to leading order |
|---|---|---|---|
| 12 | w/b^3 | m1 | b^4 |
| 13 | w | m1 | b^4 |
| 14 | m4 | m1 | b^4 |
| 15 | m5 | m1 | b^4 |
| 24 | w | m4 | b^2 |
| 25 | w | m5 | b^3 |
| 34 | w/b | m4 | b^2 |
| 35 | w/b | m5 | b^3 |
| 45 | w/b^2 | m5 | b^3 |

For pair 25 the minority mass is exactly w. For pairs 34,35,45 it is respectively w/b+w/b^2, w/b+w/b^3, and w/b^2+w/b^3. All these minority fractions tend to zero, so (4) applies.

For a pair i6 the total mass tends to one. Its minority-zero mass is asymptotic to m1, w, w/b, w/b^2, or w/b^3 for i=1,2,3,4,5, respectively. Their logarithms are all asymptotic to L, including log(1/m1)=L-b^4. This proves every atom-6 entry without assuming where that atom will be placed in a hierarchy.

The table has two useful uniform consequences:

\[
\min_{ij\ne23}d_{ij}=(1+o(1))wb,
\qquad
\min_{i<6}R(i6)=(1+o(1))wL/b^3.\tag{6}
\]

There are finitely many pairs, so the errors in these minima can be chosen uniformly over the listed possibilities. In particular 23 is the unique globally cheapest pair for large b.

An exact-five partition on six original atoms merges exactly one pair. Refining any lower-capacity partition to five cannot increase total risk. Thus the true unrestricted flat-five denominator is

\[
\boxed{U_5=H_0+d_{23}=(2+2\log2+o(1))w.}\tag{7}
\]

This computation covers noncontiguous pairs as well as adjacent ones.

## 3. The only flat-three estimate needed by the lower proof

The explicit partition 12|345|6 has

\[
R(12)=(1+o(1))wb.
\]

The cell 345 has mass asymptotic to m5 and minority-zero mass

\[
w/b+w/b^2+w/b^3=(1+o(1))w/b.
\]

Its logarithmic factor is asymptotic to b^3. Consequently

\[
R(345)=(1+o(1))wb^2,
\qquad
\boxed{U_3\le R(12\mid345\mid6)=(1+o(1))wb^2.}\tag{8}
\]

Only this upper bound on the actual flat U3 is used below. No assumption that this partition is globally optimal, and no restricted or excess-risk denominator, enters the chain lower bound.

## 4. All seven noncontiguous two-cell partitions after retaining 23

Suppose a three-cell layer retains the pair 23 and has atom 6 as a singleton. Its other five atoms form two cells, with 23 indivisible. Write G=23. The remaining four indivisible aggregates are 1,G,4,5.

The aggregate G has mass 2w and minority-zero mass

\[
w(1+b^{-1}-b^{-3})=(1+o(1))w.
\]

Compressing G is only a way of enumerating these permissible cells: their total entropy risks agree exactly with the original source. No denominator or mass is changed.

There are seven unordered exact-two partitions. Their leading risks, before adding the negligible H6, are:

| Partition of {1,G,4,5} | Total risk |
|---|---|
| 1 \| G45 | (1+o(1))wb^3 |
| G \| 145 | (1+o(1))w exp(b^3)b^2 |
| 4 \| 1G5 | (1+o(1))w exp(b^3)b^2 |
| 5 \| 1G4 | (1+o(1))w exp(b^2)b^2 |
| 1G \| 45 | (1+o(1))wb^4 |
| 14 \| G5 | (1+o(1))w exp(b^2)b^2 |
| 15 \| G4 | (1+o(1))w exp(b^3)b^2 |

For the first row, G45 has mass asymptotic to m5 and minority-zero mass

\[
w(1+b^{-1}-b^{-3})+w/b^2+w/b^3
=w(1+b^{-1}+b^{-2}).
\]

Equation (4) therefore gives risk (1+o(1))wb^3. For the fifth row, 1G=123 has mass asymptotic to m1 and positive-label mass w(1-b^(-1)+b^(-3))+o(w), so its risk is (1+o(1))wb^4; the additional risk of 45 is only O(wb). In every other row the leading cell contains 14 or 15. Adding G or the smaller high atom changes neither the dominant minority mass nor its logarithmic scale, giving the table.

Alternatively, for the needed lower bounds one can simply use R(S union W)>=R(S)+R(W)>=R(S) to retain the 14 or 15 pair risk from Section 2. Thus the completeness of the lower argument does not depend on matching upper asymptotics in the expensive rows.

The first row is asymptotically strictly cheapest. Hence, uniformly over all such three-cell partitions,

\[
\boxed{R(P_3)\ge(1-o(1))wb^3.}\tag{9}
\]

If fewer than two cells were used for these four aggregates, the resulting cell would contain 15 and be even more expensive. The exact-capacity argument below already suffices, but the one-cell possibility causes no exception.

## 5. Lower bound for every full deterministic hierarchy

First consider an exact 2/3/4/5 hierarchy. Its five-cell partition retains exactly one original pair f.

**Case A: f is not 23.** Equations (6)–(7) give

\[
\frac{R(P_5)}{U_5}
\ge\frac{H_0+\min_{ij\ne23}d_{ij}}{U_5}
=\left(\frac1{2+2\log2}+o(1)\right)b.\tag{10}
\]

No later coarsening can evade this finest-level ratio.

**Case B: f=23 and atom 6 is not a singleton at level three.** Some other atom i shares its cell. Total entropy is monotone when more atoms are added to a cell, so (6) and (8) imply

\[
\frac{R(P_3)}{U_3}
\ge\frac{\min_{i<6}R(i6)}{(1+o(1))wb^2}
\ge(1-o(1))\frac{L}{b^5}.
\tag{11}
\]

This is much larger than b, because L=e^(b^5). The argument permits any number or arrangement of other atoms in that cell.

**Case C: f=23 and atom 6 is a singleton at level three.** Nestedness keeps 23 together. Section 4 exhausts all exact-two partitions of the remaining four aggregates, including the noncontiguous ones. Equations (8)–(9) yield

\[
\frac{R(P_3)}{U_3}\ge(1-o(1))b.\tag{12}
\]

All exact hierarchies are covered by A–C. The lower bounds are uniform over them: the pair and two-cell enumerations are finite, their error controls do not depend on the selected hierarchy, and (8) is one source-specific denominator bound. We conclude

\[
\boxed{
\liminf_{b\to\infty}\frac{\tau_{2345}}b
\ge\frac1{2+2\log2}>0.
}\tag{13}
\]

An explicit weaker uniform version is: for every sufficiently large b and every admissible full hierarchy,

\[
\boxed{
\max_{k=2,3,4,5}\frac{R(P_k)}{U_k}
\ge\frac{b}{4(2+2\log2)}.
}\tag{14}
\]

For example, select a single b0 such that the finitely many lower estimates in (6),(9) are at least half their displayed scales, U5<=2(2+2 log 2)w, U3<=2wb^2, and L>=b^6. Then Cases A–C give (14) for every b>=b0.

### At-most capacities

For an arbitrary at-most chain, use the accepted whole-chain exactification: refine its finest level to five, then work downward by merging two current cells lying within one corresponding old cell. The new kth level refines the old kth level, so its risk and normalized ratio do not increase. Since every resulting exact chain obeys (14), so does the original at-most chain. This step does not constrain cells to intervals and does not split original atoms.

## 6. Scope of the check

This proves a legal-source, unrestricted all-chain lower bound of order b. It is not merely a lower bound for chains retaining a fixed chosen witness: Case A explicitly covers every alternative finest pair. Cases B and C cover every placement of atom 6 and every noncontiguous level-three possibility after retaining 23. Levels two and four need no separate lower estimate because the full objective is already large at level five or three.

To finish the M10 counterexample, the independent adjacent-price upper bounds and the shared-ancestor threshold hypotheses must also be proved for this same family. Those are separate tasks; this note neither substitutes an auxiliary source nor assumes their conclusion.

Numerical/training runs and runtime: zero. No installation, upload, parameter search, old-proof rerun, or edit outside this new directory. Only this lower-check note was written in this subtask.
