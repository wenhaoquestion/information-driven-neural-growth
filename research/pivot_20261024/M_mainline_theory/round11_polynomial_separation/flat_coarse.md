# M11: unrestricted flat two- and three-cell optima

P09-M11-POLYNOMIAL-SEPARATION, 2026-10-25. Independent pure analytic check of the frozen M11 family. Only round11_polynomial_separation is written. No numerical or training run is used; M1–M10 are not re-audited.

**Conclusion.** For all sufficiently large b, the actual unrestricted flat TOTAL-risk optima are uniquely

\[
\boxed{
P_2=12\mid3456,\qquad U_2\sim2wb^3,
}
\tag{1}
\]

and

\[
\boxed{
P_3=12\mid34\mid56,\qquad U_3\sim4wb.
}
\tag{2}
\]

These statements include arbitrary noncontiguous partitions and at-most capacities. The two displayed optima are nested, so tau23=1 exactly for all sufficiently large b. In particular the previous batch's isolation of atom 6 is invalid for this family and is not used.

## 1. Frozen source and the entropy expansion

Let

\[
L=2b^4,\qquad w=e^{-L},\qquad \gamma=w,
\]

and use masses

\[
(p_1,p_2,p_3,p_4,p_5,p_6)
=\left(w e^{b^4},w,w,\frac{w e^{b^2}}{b^2},
\frac{w e^{b^3}}{b^2},
1-w e^{b^4}-2w-\frac{w e^{b^2}}{b^2}-\frac{w e^{b^3}}{b^2}\right)
\tag{3}
\]

with means

\[
(x_1,x_2,x_3,x_4,x_5,x_6)
=\left(w^2,b^{-3},1-b^{-1},1-e^{-b^2},
1-e^{-b^3}/b,1-w^2\right).
\tag{4}
\]

For large b these are six distinct increasing interior means. The first five masses sum to o(1), p6 tends to one, and every mass is at least w, with equality at atoms 2 and 3. In particular p1=e^{-b^4}=sqrt(w), and log(1/p1)=b^4=L/2. The logarithm for merges involving atom 1 and atom 6 must therefore be recomputed, rather than copied from M10.

Write Hi=pi h(xi), H0=sum Hi, and R(A) for the total entropy of a cell A. For a cell of mass M and success mass z, when z/M tends to zero,

\[
Mh(z/M)=z\{\log(M/z)+1\}+O(z^2/M).
\tag{5}
\]

Reflection permits z to denote the minority label mass instead. The original baseline satisfies

\[
H_4=w(1+o(1)),\qquad H_5=w(1+o(1)),
\qquad H_1+H_2+H_3+H_6=o(w),
\]

so

\[
H_0=(2+o(1))w.
\tag{6}
\]

For example p1 h(w^2)=O(w^{5/2}b^4)=o(w), and p6 h(w^2)=O(w^2b^4)=o(w). These negligible terms remain negligible after changing L.

## 2. Pair inequalities needed for a noncontiguous lower bound

Let dij=R(ij)-Hi-Hj. Applying (5) at the new L gives the five path-edge gaps

| Pair | Gap |
|---|---:|
| 12 | \((1+o(1))wb\) |
| 23 | \((2\log2+o(1))w\) |
| 34 | \((1+o(1))wb\) |
| 45 | \((1+o(1))wb\) |
| 56 | \((2+o(1))wb\) |

The other ten pair gaps are

| Pair | Gap |
|---|---:|
| 13 | \((1+o(1))wb^4\) |
| 14 | \((1+o(1))w e^{b^2}b^2\) |
| 15 | \((1+o(1))w e^{b^3}b^2\) |
| 16 | \((1+o(1))p_1b^4\) |
| 24 | \((1+o(1))wb^2\) |
| 25 | \((1+o(1))wb^3\) |
| 26 | \((2+o(1))wb^4\) |
| 35 | \((1+o(1))wb^2\) |
| 36 | \((2+o(1))wb^3\) |
| 46 | \((2+o(1))wb^2\) |

For the new rows involving atom 6, the minority masses of pairs 16,26,36,46,56 are asymptotic to p1,w,w/b,w/b^2,w/b^3, respectively. Their masses tend to one. The corresponding large logarithms are b^4 for 16 and 2b^4+O(log b) for the other four pairs, proving all five rows. This is also why pair 56 now has order wb and cannot force atom 6 to stay singleton.

For completeness, the three non-6 neighboring pairs 12,34,45 use success/minority masses respectively

\[
w/b^3\,(1+o(1)),\qquad w/b+w/b^2,
\qquad w/b^2+w/b^3,
\]

and dominant total masses p1,p4,p5. Formula (5) gives each gap asymptotic to wb. Pair 23 is evaluated directly at a merged mean tending to one half. The remaining non-6 rows follow from the same minority/success-mass substitution; their baselines are O(w) and do not affect the displayed larger scales.

Consequently every non-path pair, meaning any pair outside

\[
E=\{12,23,34,45,56\},
\]

has gap at least

\[
(1-o(1))wb^2.
\tag{7}
\]

There are finitely many pairs, so (7) holds simultaneously. A cell's Jensen excess is at least the gap of any pair contained in it: partition the cell into that pair and remaining singletons, and use nonnegative between-cell excess. Thus (7) can be applied to arbitrary cell memberships, without first assuming interval cells.

## 3. Exact three cells: the path's unique perfect matching

An exact-three partition of six atoms has shape 4+1+1, 3+2+1, or 2+2+2.

If any cell has at least three atoms, those atoms include a pair outside E, since a path has no triangle. That cell's excess, and hence the partition risk, is at least (1-o(1))wb^2 by (7). Such a partition is much more expensive than a candidate with risk of order wb.

If all three cells are pairs, they form a perfect matching of the six original vertices. Any matching using a non-path edge also costs at least (1-o(1))wb^2. A perfect matching using only E is unique: vertex 1 must pair with 2, vertex 3 must then pair with 4, and vertices 5 and 6 must pair. Hence the sole order-wb candidate is

\[
P_3=12\mid34\mid56.
\]

Its actual TOTAL risk is

\[
R(P_3)=H_0+d_{12}+d_{34}+d_{56}
=(4+o(1))wb.
\tag{8}
\]

Every other exact-three partition costs at least order wb^2, so this partition is the unique optimum for all sufficiently large b. This establishes (2) over all noncontiguous partitions.

## 4. Exact two cells: exhaust the cell containing atom 1

The partition 12|3456 will be shown to have risk asymptotic to 2wb^3. Consider any exact-two partition, and call its cell containing atom 1 A. If A contains any of atoms 4,5,6, its risk is at least the total risk of the pair 14,15,16, respectively. Each is much larger than wb^3:

\[
\frac{R(14)}{wb^3}\sim\frac{e^{b^2}}b\to\infty,
\quad
\frac{R(15)}{wb^3}\sim\frac{e^{b^3}}b\to\infty,
\quad
\frac{R(16)}{wb^3}\sim e^{b^4}b\to\infty.
\tag{9}
\]

Here total group risk is nondecreasing when another positive-mass atom is added, by entropy concavity. Thus an optimal A must be one of exactly four sets:

\[
\{1\},\quad\{1,2\},\quad\{1,3\},\quad\{1,2,3\}.
\tag{10}
\]

This is an exhaustive membership reduction, including the noncontiguous possibility A=13. The second cell is forced to be the complement. We now compute each total.

### A=1

The cell 23456 has mass 1-p1 tending to one and minority mass

\[
z_{23456}=w(1+b^{-1}+b^{-2})+p_6w^2.
\]

The terms -w/b^3 from atom 2 and +w/b^3 from atom 5 cancel. Formula (5), with log(1/w)=2b^4, gives

\[
R(23456)\sim2wb^4,
\qquad R(1\mid23456)\sim2wb^4.
\tag{11}
\]

### A=12

The complementary cell 3456 has mass 1-p1-p2 tending to one and minority mass

\[
z_{3456}=w/b+w/b^2+w/b^3+p_6w^2.
\]

Therefore

\[
\log\frac{M_{3456}}{z_{3456}}
=2b^4+\log b-\log(1+b^{-1}+b^{-2})+o(1),
\]

and

\[
R(3456)\sim2wb^3.
\]

Since R(12)~wb is lower order,

\[
R(12\mid3456)\sim2wb^3.
\tag{12}
\]

### A=13

The cell 13 has mass asymptotic to p1 and success mass asymptotic to w(1-1/b), so R(13)~wb^4. The complementary cell 2456 has mass tending to one and minority mass

\[
z_{2456}=w(1+b^{-2})+p_6w^2.
\]

Thus R(2456)~2wb^4, and

\[
R(13\mid2456)\sim3wb^4.
\tag{13}
\]

This explicitly checks the noncontiguous competitor rather than excluding it by an interval argument.

### A=123

The cell 123 has mass asymptotic to p1 and success mass

\[
z_{123}=w(1-b^{-1}+b^{-3})+p_1w^2.
\]

Hence R(123)~wb^4. The complement 456 has mass tending to one and minority mass

\[
z_{456}=w/b^2+w/b^3+p_6w^2,
\]

so R(456)~2wb^2. Consequently

\[
R(123\mid456)\sim wb^4.
\tag{14}
\]

Equations (11)–(14) show that the sole smallest candidate in (10) is 12|3456, with scale 2wb^3. All excluded memberships are still more expensive by (9). This proves (1), including eventual uniqueness, without imposing a contiguity restriction on the comparison partitions.

## 5. At-most capacities and the adjacent interface

Both proofs above used exact capacities. They also give the actual at-most flat minima. If a partition has fewer than k<6 cells, it contains a nonsingleton cell. Split its smallest-posterior original atom from the remainder. Since all original posteriors are distinct, the singleton posterior differs from the remainder mean; strict concavity of binary entropy therefore strictly lowers risk. Repeating reaches k cells. Thus a flat at-most optimum at capacity two or three cannot use fewer cells, and the proven unique exact optima are the unique at-most optima as well.

Finally,

\[
12\mid34\mid56\quad\text{refines}\quad12\mid3456.
\]

Both layers attain their actual flat total denominators. Every normalized risk is at least one, so this exact adjacent chain proves

\[
\boxed{\tau_{23}=1}
\]

for sufficiently large b. No statement that all full hierarchies are interval is used or needed. The result is a new denominator calculation for the L=2b^4 source; the M10 denominators and the old forced-isolation argument play no role.

## 6. Check outcome

The frozen candidate passes this coarse-flat subtask. The leading 56 gap is 2wb, state 6 joins the unique optimal three-cell matching, and it also joins the four-atom right cell of the unique optimal two-cell partition. All alternative three-cell shapes and all two-cell memberships have been covered. Eventual strict separation of their scales proves uniqueness, rather than an unverified finite-b numerical comparison. Numerical/training usage remains zero.
