# Independent analytic check: a shared-ancestor counterexample

P09-M10-SHARED-ANCESTOR, 2026-10-25. This independently checks the root agent's new six-state family, including all fifteen pair scales, the actual unrestricted flat denominators, adjacent prices, the exact shared-ancestor threshold, and a lower bound for every deterministic full chain. No numerical or training computation is used. Only this new M10 directory is written.

**Conclusion.** The family is valid for all sufficiently large b and satisfies

\[
T=\max(\tau_{23},\tau_{34},\tau_{45})\longrightarrow2,
\qquad
\tau_{2345}\sim\frac{b}{2+2\log2}.
\tag{1}
\]

It obeys the M10 shared-ancestor hypotheses with their actual prescribed t=2T. Thus tau2345/T diverges even in that subclass. Since this is a subclass of the general M9 model, it also disproves a source-independent constant bound in the general M9 question. This negative implication does not rely on extrapolating a positive subclass theorem.

## 1. A lawful family on exactly six original atoms

Let b tend to infinity, and define

\[
L=e^{b^5},\qquad w=e^{-L},\qquad \gamma=w.
\]

The original masses are

\[
\begin{aligned}
p_1&=w e^{b^4},&p_2&=w,&p_3&=w,\\
p_4&=\frac{w e^{b^2}}{b^2},&
p_5&=\frac{w e^{b^3}}{b^2},&
p_6&=1-p_1-p_2-p_3-p_4-p_5.
\end{aligned}
\tag{2}
\]

The posterior means are

\[
x_1=w^2,\quad x_2=b^{-3},\quad x_3=1-b^{-1},\quad
x_4=1-e^{-b^2},\quad
x_5=1-\frac{e^{-b^3}}b,\quad x_6=1-w^2.
\tag{3}
\]

For sufficiently large b the six means are strictly increasing and belong to (0,1). The first five masses sum to o(1), so p6 tends to one. Each mass is at least w, with equality at atoms 2 and 3. Thus gamma is the actual minimum original mass and log(1/gamma)=L exactly. There is no normalization of a rare subsource, padding, duplication, or perturbation of a different model.

Write h for natural-log binary Shannon entropy. For a group with mass M and success mass z, let F(M,z)=M h(z/M). Whenever z/M tends to zero,

\[
F(M,z)=z\{\log(M/z)+1\}+O(z^2/M).
\tag{4}
\]

The same formula applies to the minority label mass after reflection. All uses of (4) below have z/M tending to zero; the central pair 23 is evaluated near mean one half directly.

## 2. Original baseline and all fifteen pair gaps

Let Hi=pi h(xi) and H0=sum Hi. The two non-negligible leading baseline terms are

\[
H_4=w\left(1+b^{-2}+o(b^{-2})\right),
\qquad
H_5=w\left(1+\frac{\log b+1}{b^3}+o(b^{-3})\right).
\]

Meanwhile H2=O(w log(b)/b^3), H3=O(w log(b)/b), and H1,H6=o(w). In particular

\[
\boxed{H_0=(2+o(1))w.}
\tag{5}
\]

For an original pair ij let dij=R(ij)-Hi-Hj be its Jensen gap. Independent substitution into (4) gives the following exhaustive leading scales:

| Pair | Jensen gap |
|---|---:|
| 12 | \((1+o(1))wb\) |
| 13 | \((1+o(1))wb^4\) |
| 14 | \((1+o(1))w e^{b^2}b^2\) |
| 15 | \((1+o(1))w e^{b^3}b^2\) |
| 16 | \((1+o(1))w e^{b^4}L\) |
| 23 | \((2\log2+o(1))w\) |
| 24 | \((1+o(1))wb^2\) |
| 25 | \((1+o(1))wb^3\) |
| 26 | \((1+o(1))wL\) |
| 34 | \((1+o(1))wb\) |
| 35 | \((1+o(1))wb^2\) |
| 36 | \((1+o(1))wL/b\) |
| 45 | \((1+o(1))wb\) |
| 46 | \((1+o(1))wL/b^2\) |
| 56 | \((1+o(1))wL/b^3\) |

Here each o(1) is along this single b-family; there are only fifteen pairs, so the finitely many lower bounds can be used uniformly when comparing partitions.

Some intermediate quantities make the critical scales directly checkable. For pair 12 the success mass is (1+o(1))w/b^3 and the total mass is (1+o(1))w e^{b^4}; hence its merged entropy is (1+o(1))wb. For pair 34 its minority mass is

\[
z_{34}=w/b+w/b^2,
\qquad M_{34}\sim w e^{b^2}/b^2,
\]

and for pair 45 it is

\[
z_{45}=w/b^2+w/b^3,
\qquad M_{45}\sim w e^{b^3}/b^2.
\]

Their merged entropies are both asymptotic to wb; subtracting the O(w) baselines does not change that leading scale. The pair 23 has equal masses w and mean tending to one half, so its merged entropy is (2 log2+o(1))w, while H2+H3=o(w).

For pair 15, the success mass is asymptotic to p5, its total mass is asymptotic to p1, and

\[
\log(p_1/p_5)=b^4-b^3+2\log b.
\]

This gives d15 asymptotic to w e^{b^3}b^2. For every pair with atom 6, p6 tends to one; the minority masses are asymptotic respectively to p1,w,w/b,w/b^2,w/b^3. Formula (4) gives the last-column scales involving L. In particular

\[
\min_{i<6}R(i6)\sim wL/b^3.
\tag{6}
\]

## 3. Three required larger-cell totals

The key group risks, computed by (4), are

\[
\begin{aligned}
R(345)&\sim wb^2,\\
R(2345)&\sim wb^3,\\
R(12345)&\sim w e^{b^3}b^2.
\end{aligned}
\tag{7}
\]

For 345, the total mass is asymptotic to p5 and the minority mass is

\[
z_{345}=w/b+w/b^2+w/b^3.
\]

The logarithm of mass divided by minority mass is b^3-log b+o(1), giving the first line of (7). For 2345 the minority mass is exactly

\[
z_{2345}=w(1+b^{-1}+b^{-2}),
\]

because the -w/b^3 term from atom 2 cancels the +w/b^3 term from atom 5. Its total mass is again asymptotic to p5, giving the second line. For 12345 its total mass is asymptotic to p1, whereas its success mass is asymptotic to p5. The logarithm is b^4-b^3+2 log b+o(1), proving the third line.

The negligible H6 term may be added to these quantities without changing their asymptotics. All are TOTAL group entropies.

## 4. The actual unrestricted flat denominators and their unique optima

The following comparisons cover arbitrary noncontiguous partitions directly. No interval restriction is used to establish the denominators.

Two elementary monotonicity facts suffice: R(A union B)>=R(A)+R(B) for disjoint groups, and a cell's Jensen excess is at least the Jensen gap of any pair it contains. The second follows by partitioning the cell into that pair and its remaining singleton atoms and using nonnegative between-cell excess.

**Capacity two.** If atom 6 is not singleton, the risk is at least the pair lower bound (6). But

\[
\frac{wL/b^3}{w e^{b^3}b^2}
=\frac{e^{b^5-b^3}}{b^5}\longrightarrow\infty.
\]

Thus every optimal two-cell partition isolates atom 6. The remaining five atoms must be the other cell, so for all sufficiently large b the unique flat optimum is

\[
P_2=12345\mid6,
\qquad U_2=R(12345)+H_6\sim w e^{b^3}b^2.
\tag{8}
\]

**Capacity three.** A partition not isolating 6 again costs much more than wb^2. With 6 isolated, the remaining five atoms form two cells. If atom 1 shares a cell with any of 3,4,5, that cell costs at least R(13), R(14), or R(15), respectively, all at least order wb^4. If atom 1 is singleton, the other cell is 2345 and costs asymptotic to wb^3. The only remaining possibility is the cell 12 together with 345. Consequently the unique optimum for sufficiently large b is

\[
P_3=12\mid345\mid6,
\qquad U_3=R(12)+R(345)+H_6\sim wb^2.
\tag{9}
\]

**Capacity four.** An exact-four partition has one triple or two disjoint pairs. Every triple contains a pair outside the set {12,23,34,45}; the table implies its excess is at least (1+o(1))wb^2. In a two-pair partition without pair 23, both pair gaps are at least (1+o(1))wb, for a total at least (2+o(1))wb. If pair 23 is retained, the only asymptotically cheapest pair disjoint from it is 45, with gap asymptotic to wb; all other pairs on {1,4,5,6} have much larger gaps. Hence the unique optimum for sufficiently large b is

\[
Q_4=1\mid23\mid45\mid6,
\qquad U_4=H_0+d_{23}+d_{45}\sim wb.
\tag{10}
\]

**Capacity five.** An exact-five partition retains one pair. Pair 23 is uniquely cheapest for sufficiently large b, so

\[
Q_5=1\mid23\mid4\mid5\mid6,
\qquad U_5=H_0+d_{23}\sim c_0w,
\quad c_0=2+2\log2.
\tag{11}
\]

The exact-capacity comparisons also establish the at-most denominators. With distinct positive-mass original posteriors, any partition with fewer than k<6 cells has a nonsingleton cell that can be split with strictly smaller risk. Alternatively one may use the accepted at-most/exact conversion. Uniqueness is not assumed from a numerical gap: it follows from the strict separated asymptotic scales above, including the factor-two separation for competing two-pair four-cell partitions.

## 5. Adjacent prices and the literal M10 threshold t=2T

The unique flat partitions in (8)–(11) satisfy

\[
P_3\text{ refines }P_2,
\qquad Q_5\text{ refines }Q_4\text{ refines }P_2.
\tag{12}
\]

Thus tau23=tau45=1 exactly for all sufficiently large b. An explicit 3/4 witness is

\[
S_3=P_3=12\mid345\mid6,
\qquad S_4=12\mid3\mid45\mid6.
\tag{13}
\]

It satisfies

\[
R(S_3)/U_3=1,
\qquad R(S_4)/U_4
=\frac{H_0+d_{12}+d_{45}}{U_4}\longrightarrow2.
\tag{14}
\]

For a matching lower bound on tau34, consider any exact-four partition. If it does not contain pair 23 within a cell, the four-cell analysis above gives R4/U4>=2-o(1). If it does contain 23, every three-cell coarsening also retains that pair. Section 6 below proves that every such three-cell partition has risk at least (1+o(1))wb^3, hence normalized three-cell risk at least (1+o(1))b. This exhausts arbitrary four-cell partitions. Therefore

\[
\boxed{\tau_{34}\longrightarrow2,\quad T\longrightarrow2,\quad t=2T\longrightarrow4.}
\tag{15}
\]

The shared-ancestor witnesses P2,P3,Q4,Q5 in (12) are all exact flat optima, so all four ratios equal one and satisfy the required threshold t without any asymptotic factor ambiguity. The explicit independent witness (13) is continuous, has ratios tending to 1 and 2, and therefore also satisfies its prescribed bounds by t=2T for every sufficiently large b. One can, for example, choose a sufficiently large starting b so that T>3/2 and R(S4)/U4<5/2, making the latter inequality strict. Thus the family satisfies the actual definition of the M10 subclass, not a relaxed unspecified constant version of it.

## 6. Any three-cell ancestor retaining pair 23 is expensive

Consider any exact-three partition whose cells retain the pair 23. If atom 6 is not singleton, its risk is at least (1+o(1))wL/b^3, much larger than wb^3. Otherwise the four indivisible units {1},{23},{4},{5} must be placed into two nonempty cells.

If atom 1 shares a cell with any other unit, that cell contains one of the original pairs 13,14,15 and costs at least order wb^4. If atom 1 is singleton, the other cell is exactly 2345. This is the unique remaining partition. Consequently, for all sufficiently large b, the cheapest exact-three partition retaining 23 is

\[
1\mid2345\mid6,
\]

and

\[
\boxed{\min_{P_3\text{ retains }23} R(P_3)
=H_1+R(2345)+H_6\sim wb^3.}
\tag{16}
\]

This argument covers every noncontiguous coarsening. It uses indivisibility of the retained original pair, not a cut-position restriction.

## 7. The unrestricted full-chain price

Apply the accepted whole-chain exactification to any at-most 2/3/4/5 hierarchy. It suffices to lower-bound exact chains, and exactification preserves the one-chain requirement.

If the exact-five layer retains any pair other than 23, the pair table and (11) give

\[
\frac{R_5}{U_5}\geq (1-o(1))\frac b{c_0}.
\tag{17}
\]

If it retains 23, its three-cell ancestor also retains 23. Equations (9) and (16) give

\[
\frac{R_3}{U_3}\geq(1-o(1))b.
\tag{18}
\]

These alternatives cover every full hierarchy, regardless of whether it keeps any specified flat optimum. Thus tau2345 is at least (1-o(1))b/c0.

For a matching upper order and leading coefficient, take the one exact chain

\[
12345\mid6
\ \longleftarrow\ 
12\mid345\mid6
\ \longleftarrow\ 
12\mid3\mid45\mid6
\ \longleftarrow\ 
1\mid2\mid3\mid45\mid6.
\tag{19}
\]

The arrows point from a refinement to its coarser ancestor. Its four normalized risks are

\[
1,\quad1,\quad2+o(1),\quad
(1+o(1))b/c_0.
\]

Hence tau2345 is asymptotic to b/c0. Combining with (15),

\[
\boxed{\frac{\tau_{2345}}{T}
\sim\frac b{2c_0}
=\frac b{4+4\log2}\longrightarrow\infty.}
\tag{20}
\]

## 8. Audit outcome and scope

No blocking issue was found. The construction uses exactly six original atoms; gamma is the original minimum mass; all means are distinct interior values; all denominators include H0; the at-most and exact problems agree through a whole-chain conversion; every unrestricted flat comparison and full-chain lower bound covers noncontiguous partitions; and the required shared witnesses satisfy the literal threshold t=2T. The independent 3/4 witness is also explicitly provided.

This is a counterexample to constant composition within the M10 shared-ancestor subclass itself. It therefore supplies a negative answer to the general M9 constant-composition question as well. It does not contradict the accepted M8 worst-case bound: here L=e^{b^5}, so a price of order b is far below sqrt(L). No claim about best divergence rates, external novelty, or trainable neural-network benefits is made.
