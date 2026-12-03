# M11: unrestricted full-chain lower bound for the fixed polynomial-scale family

2026-10-25. Independent pure analytic lower-bound subtask. The scale is fixed at L=2b^4; neither the old rule isolating state 6 nor the old retained-23 cost is used. This note proves tau2345>=c b for every sufficiently large b, uniformly over all noncontiguous deterministic at-most hierarchies. It does not optimize the leading coefficient.

## 1. Fixed source and the finest-pair scale

Let b tend to infinity, L=2b^4, and w=e^(-L). The source is

\[
\begin{aligned}
m_1&=we^{b^4}=e^{-b^4},&m_2&=w,&m_3&=w,\\
m_4&=we^{b^2}/b^2,&m_5&=we^{b^3}/b^2,&
m_6&=1-\sum_{i=1}^5m_i,
\end{aligned}
\]

with posterior means

\[
w^2,\quad b^{-3},\quad1-b^{-1},\quad1-e^{-b^2},
\quad1-b^{-1}e^{-b^3},\quad1-w^2.
\tag{1}
\]

For all sufficiently large b these are six distinct interior values in increasing order. All masses are positive, m6 tends to one, and the exact minimum mass is gamma=w, attained at states 2 and 3. These assertions concern the new L=2b^4 family itself.

Write H_i=m_i h(x_i), H0=sum H_i, and d_ij=R(ij)-H_i-H_j. The elementary expansion

\[
M h(z/M)=z\log(M/z)+z+O(z^2/M),\qquad z/M\to0,
\tag{2}
\]

applies to a cell's minority-label mass z. The original entropy contributions satisfy

\[
H_1,H_6=o(w),\quad H_2=O(w\log b/b^3),\quad
H_3=O(w\log b/b),\quad H_4\sim w,\quad H_5\sim w.
\]

For example H1=O(b^4 w^(5/2)) and H6=O(b^4w^2). Therefore

\[
H_0=(2+o(1))w. \tag{3}
\]

Direct application of (2) gives the following complete pair-gap table. For pair 23 the merged mean tends to one half and is evaluated directly; its two original entropy terms are o(w). For every other pair, subtracting the O(w) original entropies does not change its leading term.

| Pair | Gap, asymptotic to |
|---|---:|
| 12 | wb |
| 13 | wb^4 |
| 14 | w exp(b^2)b^2 |
| 15 | w exp(b^3)b^2 |
| 16 | m1 b^4 = w exp(b^4)b^4 |
| 23 | 2w log 2 |
| 24 | wb^2 |
| 25 | wb^3 |
| 26 | 2wb^4 |
| 34 | wb |
| 35 | wb^2 |
| 36 | 2wb^3 |
| 45 | wb |
| 46 | 2wb^2 |
| 56 | 2wb |

To check the change involving state 6 explicitly, its pair minority masses are asymptotic to m1,w,w/b,w/b^2,w/b^3 for partners 1,2,3,4,5. The first has logarithm log(1/m1)=b^4; the remaining four have logarithm 2b^4+O(log b). This yields the displayed coefficient for 16 and the factors two for 26,36,46,56. In particular pairing 56 is now on the wb scale and cannot be excluded by the old scale argument.

For pairs not involving 6, their mass ratios in (2) give logarithms b^4 for 12,13,14,15; b^2 for 24,34; and b^3 for 25,35,45. Their respective minority masses are w/b^3,w,m4,m5,w,w/b,w,w/b,w/b^2. These facts directly verify the other rows on the fixed new source.

The finite table implies uniformly

\[
\min_{ij\ne23}d_{ij}=(1+o(1))wb.
\tag{4}
\]

The unique cheapest pair for large b is 23. An exact-five partition retains one original pair, and a lower-capacity flat partition can be refined to five without increasing risk. Hence the actual unrestricted denominator is

\[
\boxed{U_5=H_0+d_{23}=(C_0+o(1))w,
\qquad C_0=2+2\log2.}\tag{5}
\]

## 2. The flat-three upper bound needed here

The partition 12|34|56 is admissible and has

\[
R(12\mid34\mid56)
=H_0+d_{12}+d_{34}+d_{56}
=(4+o(1))wb.
\]

Consequently

\[
\boxed{U_3\le(4+o(1))wb.}\tag{6}
\]

Only this upper bound on the true unrestricted U3 is needed for the lower proof. Its global optimality is a separate flat-denominator question. In particular no value for U3 from the previous scale family is imported.

## 3. A three-cell partition retaining 23 must isolate atom 1 at low risk

Let P3 be an arbitrary exact-three partition retaining states 2 and 3 in the same cell. If atom 1 is not singleton, its cell either contains the retained pair 23, or contains at least one of 4,5,6. In the first case it contains original pair 13; otherwise it contains 14,15, or 16. For disjoint cells A,B, entropy concavity gives R(A union B)>=R(A)+R(B), so adding atoms to a cell cannot reduce its total risk. The pair table therefore implies

\[
R(P_3)\ge\min\{R(13),R(14),R(15),R(16)\}
=(1+o(1))wb^4.
\tag{7}
\]

This is much larger than wb^2. Notice the isolated state in this argument is 1, not 6. The argument covers arbitrary noncontiguous memberships.

## 4. Every bipartition when atom 1 is singleton

Write G=23. It has mass 2w and label-zero mass

\[
z_G=w(1+b^{-1}-b^{-3}).
\]

With atom 1 singleton, an exact-three partition retaining 23 has two remaining cells partitioning the four indivisible units G,4,5,6. There are exactly seven unordered bipartitions. Their total risks, before adding H1=o(w), are:

| Bipartition | Leading total risk |
|---|---:|
| G \| 456 | (2+o(1))wb^2 |
| 4 \| G56 | (2+o(1))wb^4 |
| 5 \| G46 | (2+o(1))wb^4 |
| 6 \| G45 | (1+o(1))wb^3 |
| G4 \| 56 | (1+o(1))wb^2 |
| G5 \| 46 | (1+o(1))wb^3 |
| G6 \| 45 | (2+o(1))wb^4 |

Here is a direct calculation of all required cells:

- Cell 456 has mass tending to one and minority mass w/b^2+w/b^3+O(w^2). Equation (2) gives R456~2wb^2.
- Cells G56, G46, and G6 have mass tending to one and minority mass asymptotic to w, so each has risk asymptotic to 2wb^4.
- Cell G45=2345 has mass asymptotic to m5 and minority mass exactly w(1+b^(-1)+b^(-2)); its logarithmic factor is asymptotic to b^3, giving wb^3.
- Cell G4=234 has mass asymptotic to m4 and minority mass w(1+b^(-1)+b^(-2)-b^(-3)); its logarithmic factor is asymptotic to b^2, giving wb^2. Adding R56~2wb does not change that leading scale.
- Cell G5=235 has mass asymptotic to m5 and minority mass w(1+b^(-1)); its risk is asymptotic to wb^3. The accompanying R46~2wb^2 is smaller.
- The other accompanying cells in the table have entropy O(w), except 45 with risk asymptotic to wb; those terms are negligible on their rows' displayed scales.

Compression of G only records that 2 and 3 must be together in these cells. It preserves their actual total risks and introduces neither a new source nor new denominators.

The uniquely smallest row for sufficiently large b is G4|56, corresponding to

\[
1\mid234\mid56.
\]

Together with (7), this proves

\[
\boxed{
V_3(23):=\min_{\substack{|P_3|=3\\2,3\text{ in one cell}}}R(P_3)
=(1+o(1))wb^2.
}\tag{8}
\]

In contrast to the previous scale family, the minimizing partition here pairs atom 6 with 5. The noncontiguous alternatives have all been included in the seven rows.

## 5. Uniform lower bound for every full hierarchy

Consider any exact 2/3/4/5 hierarchy. Its exact-five partition has one original pair f.

If f is not 23, (4)–(5) imply

\[
\frac{R(P_5)}{U_5}
\ge\frac{H_0+\min_{ij\ne23}d_{ij}}{U_5}
\ge(1-o(1))\frac b{C_0}.
\tag{9}
\]

If f=23, nestedness keeps 23 together at level three. Equations (6) and (8) imply

\[
\frac{R(P_3)}{U_3}
\ge\frac{V_3(23)}{(4+o(1))wb}
\ge(1-o(1))\frac b4.
\tag{10}
\]

These alternatives exhaust every exact hierarchy. They do not require any specified middle partition, coarse ancestor, or interval structure. The finest-pair alternative explicitly handles chains that discard the cheap pair 23.

A convenient non-sharp uniform statement is

\[
\boxed{\tau_{2345}\ge b/16\qquad
\text{for every sufficiently large }b.}\tag{11}
\]

To make the common quantifier explicit, choose one b0 such that for every b>=b0 the finitely many pair and bipartition estimates give

\[
\min_{ij\ne23}d_{ij}\ge\tfrac12wb,\quad
U_5\le4w,\quad U_3\le8wb,\quad
V_3(23)\ge\tfrac12wb^2.
\]

Such a b0 exists by (4)–(8), since C0<4. The first case then gives at least b/8 and the second at least b/16. This common b0 and the resulting bound do not depend on the selected hierarchy.

For an at-most hierarchy, apply the accepted compatible whole-chain exactification: refine the finest level to five, then work downward along whole cells so that the new kth partition refines its old counterpart. Every risk weakly decreases. Since every resulting exact chain obeys (11), the original at-most chain obeys it as well. Original atoms remain indivisible, and no contiguity assumption is introduced.

## 6. Scope and cost

This proves the required order-b full-chain lower bound for the frozen L=2b^4 family. The bounded adjacent prices and a matching-order complete chain are separate constructive checks. Once those same-source bounds are supplied, (11) yields the desired separation of order [log(1/gamma)]^(1/4), because b=(log(1/gamma)/2)^(1/4).

No shared-optimal-ancestor condition is asserted for this new family. No old singleton-6 argument, old U3, or old retained-23 cost is reused. Numerical/training runs and runtime: zero. No parameter search, installation, upload, old-proof rerun, or edits outside this new directory occurred. Only this lower-bound note was written in this subtask.
