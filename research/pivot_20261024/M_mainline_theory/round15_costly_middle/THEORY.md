# M15: costly middle removes the logarithmic improvement

P09-M15-COSTLY-MIDDLE. Local date 2026-10-25. All logarithms are
natural. This is a purely analytic counterexample inside the exact
subclass requested by QUESTION.md. It answers this round negatively;
it does not assert a matching upper bound for the expanded subclass.

## 1. Model, conclusion, and scope

For six original atoms of masses m_i and binary posterior means x_i,
write h(x)=-x log x-(1-x)log(1-x),

\[
R(A)=m_Ah(x_A),\qquad R(P)=\sum_{A\in P}R(A),\qquad
H_i=m_i h(x_i),\qquad H_0=\sum_iH_i.
\]

The actual flat benchmark is

\[
U_k=\min_{|P|\le k}R(P).
\]

Every partition in this minimum is allowed to be noncontiguous. The
full price tau minimizes max_{k=2,3,4,5} R(P_k)/U_k over nested
deterministic at-most-capacity chains. The three adjacent prices
tau23, tau34, tau45 are independently minimized on this same source;
T=max(tau23,tau34,tau45) and t=2T. For an original pair ij,

\[
d_{ij}=R(ij)-H_i-H_j,\qquad \rho_{ij}=H_0+d_{ij}.
\]

**Theorem.** There is a family with six distinct ordered interior means,
actual minimum original mass gamma, and L=log(1/gamma), such that:

- The actual matching chain P3=12|34|56 refining P2=12|3456 has
  R(Pk)<=tUk at both capacities 2 and 3.
- The cross-half pair 23 satisfies x2<1/2<x3 and rho23<=tU5.
- The matching middle is costly: C4(P3)>2tU4.
- On this same source, T tends to 3/2 and tau/T=Theta(L^(1/3)).

Consequently no constant C can give

\[
\tau/T\le C\left[1+\frac{L}{\log(e+L)}\right]^{1/3}
\tag{1}
\]

throughout the expanded M15 subclass. The accepted M14 theorem keeps
its affordable-middle hypothesis and is unaffected.

## 2. Legal source and TOTAL entropy baseline

Let b tend to infinity continuously, set L=b^3 and w=exp(-b^3), and
use precisely the following six original atoms:

| i | m_i | x_i |
|---|---|---|
| 1 | sqrt(w) | w^2 |
| 2 | w | b^-2 |
| 3 | w | 1-b^-1 |
| 4 | w exp(b^2)/b^2 | 1-exp(-b^2) |
| 5 | w | 1-exp(-2b^2) |
| 6 | 1-sum_{i=1}^5 m_i | 1-w^2 |

For all sufficiently large b, all masses are positive, m6 tends to
one, and the six means are distinct interior points in the displayed
order. Atoms 2 and 3 lie strictly on opposite sides of 1/2. The exact
minimum original mass is attained at atoms 2, 3, and 5:

\[
\boxed{\gamma=w,\qquad \log(1/\gamma)=b^3.}
\tag{2}
\]

There are no duplicate states, auxiliary atoms, random atom splits,
or aggregate-mass substitutions. To realize the joint distribution,
take P(X=i,Y=1)=m_i x_i and P(X=i,Y=0)=m_i(1-x_i).

The elementary expansion h(q)=q log(1/q)+q+O(q^2) gives

\[
\begin{aligned}
H_1&=O(b^3w^{5/2}),& H_2&\sim 2w\log b/b^2,\\
H_3&\sim w\log b/b,& H_4&\sim w,\\
H_5&\sim 2wb^2e^{-2b^2},& H_6&\sim 2b^3w^2.
\end{aligned}
\]

In particular,

\[
\boxed{H_0=(1+o(1))w.}
\tag{3}
\]

This baseline is retained in every denominator and fine-layer risk.

## 3. Fifteen pair gaps and the necessary aggregate risks

For label masses u,v let F(u,v)=(u+v)h(v/(u+v)). When v/u tends
to zero,

\[
F(u,v)=v\log(u/v)+v+O(v^2/u).
\tag{4}
\]

This formula applied to the sums of the original label masses yields
the entire pair table below. For every entry much larger than w,
R(ij) has the same leading term as d_ij, since Hi+Hj<=H0~w.
For the inexpensive entries one must still add the appropriate
intrinsic entropies; in particular R45~w despite d45=o(w).

| Pair | d_ij |
|---|---|
| 12 | (1/2+o(1)) w b |
| 13 | (1/2+o(1)) w b^3 |
| 14 | (1/2+o(1)) w b exp(b^2) |
| 15 | (1/2+o(1)) w b^3 |
| 16 | (1/2+o(1)) b^3 sqrt(w) |
| 23 | (2 log 2+o(1)) w |
| 24 | (1+o(1)) w b^2 |
| 25 | (2 log 2+o(1)) w |
| 26 | (1+o(1)) w b^3 |
| 34 | (1+o(1)) w b |
| 35 | (log 2+o(1)) w/b |
| 36 | (1+o(1)) w b^2 |
| 45 | o(w) |
| 46 | (1+o(1)) w b |
| 56 | o(w) |

Here are explicit verifications of the scales that organize the proof.
Pair 12 has one-label mass w/b^2(1+o(1)) against zero-label mass
sqrt(w)(1+o(1)); its logarithmic ratio is b^3/2+O(log b), so its
risk is wb/2(1+o(1)). For 34, the zero-label mass is
w/b+w/b^2 and the one-label mass is asymptotic to w exp(b^2)/b^2;
the logarithmic ratio is b^2+O(log b), giving wb(1+o(1)). For 46,
the zero-label mass is w/b^2(1+o(1)) against one-label mass tending
to one, giving wb(1+o(1)). Subtracting their old entropies does not
change these three leading terms.

Pairs 13 and 15 use one-label mass asymptotic to w against sqrt(w),
giving wb^3/2. Pair 14 uses one-label mass asymptotic to m4 against
sqrt(w); its logarithmic ratio is b^3/2-b^2+2 log b+o(1), giving
wb exp(b^2)/2. Pair 16 uses zero-label mass asymptotic to sqrt(w)
against one-label mass tending to one, giving b^3 sqrt(w)/2.
Pair 24 uses zero-label mass asymptotic to w against m4, with log
ratio b^2+O(log b). Pairs 26 and 36 use zero-label masses asymptotic
to w and w/b against mass tending to one. These give the remaining
large entries.

Pairs 23 and 25 each consist of two equal masses w with posteriors
tending to opposite pure labels; their intrinsic entropies are o(w),
so the gaps are (2 log 2+o(1))w. For 35, the combined zero-label
mass is w/b+o(w/b) and the total mass is 2w. Formula (4), followed
by subtraction of H3 and H5, gives (log 2+o(1))w/b.

For 45, evaluating both atoms at x4 bounds its gap by

\[
0\le d_{45}\le m_5 D(\operatorname{Ber}(x_5)\Vert
\operatorname{Ber}(x_4))\le -w\log(1-e^{-b^2})=o(w).
\]

The last inequality uses x4<=x5<=1 and monotonicity of this KL
divergence in its first parameter on [x4,1]. Similarly, evaluating
56 at x6 and dropping its nonpositive one-label term gives

\[
0\le d_{56}\le w e^{-2b^2}(2b^3-2b^2)=o(w).
\]

Thus the graph of all original pairs with gap O(w) is exactly

\[
E=\{23,25,35,45,56\}.
\tag{5}
\]

It is a triangle on {2,3,5}, together with edges 45 and 56. All ten
other pairs have gaps at least (1/2-o(1))wb. Extra cheap pairs 25
and 35 are essential to the exhaustive partition count; they are not
discarded because they are noncontiguous.

The same label-mass calculation gives

\[
\begin{aligned}
R(456)&\sim wb,& R(345)&\sim wb,\\
R(3456)&\sim wb^2,& R(23456)&\sim wb^3,\\
R(235)&=(3\log3-2\log2+o(1))w.
\end{aligned}
\tag{6}
\]

For 456, the zero-label mass is asymptotic to w/b^2 and the total
mass tends to one. For 345, it is asymptotic to w/b and the total
mass is asymptotic to m4, so the relevant logarithmic scale is b^2.
For 3456 and 23456, the zero-label masses are asymptotic to w/b
and w respectively and the total masses tend to one. Group 235 has
total mass 3w and label proportions tending to 1/3 and 2/3.

## 4. All four true unrestricted flat minima

Concavity and homogeneity imply that merging cells cannot decrease
risk. More precisely, if a partition contains i,j in one cell, then

\[
R(P)\ge H_0+d_{ij}\ge R(ij).
\tag{7}
\]

Indeed, first merge just ij and leave every other atom separate; P
is a coarsening of that partition. Since the six original means are
distinct, any partition with fewer than k cells, k<=5, has a
heterogeneous cell which can be split with a strict risk decrease.
Every flat optimum therefore uses exactly its capacity.

Let c0=1+2 log 2. We prove

\[
\boxed{U_2\sim wb^2,\qquad U_3\sim wb,\qquad
U_4\sim c_0w,\qquad U_5\sim w.}
\tag{8}
\]

**Capacity five.** Every partition has risk at least H0. The partition
1|2|3|4|56 has risk H0+d56~w, establishing U5~w.

**Capacity four.** Any cell containing a pair outside E has risk at
least (1/2-o(1))wb. At exact capacity four the nonsingleton cells
are either two disjoint pairs or one triple. The only two-edge
matchings in E are {23,45} and {23,56}; the only triangle is 235.
Hence every four-cell partition of risk O(w) is one of

\[
A=1\mid23\mid45\mid6,\qquad
B=1\mid23\mid4\mid56,\qquad
C=1\mid235\mid4\mid6.
\tag{9}
\]

Their risks are respectively c0w(1+o(1)), c0w(1+o(1)), and
(1+3 log 3-2 log 2+o(1))w. The third coefficient exceeds c0 by
log(27/16)>0. Thus U4~c0w. No claim about which of A and B is
the exact minimizer is needed.

**Capacity three.** At risk O(wb), no cell may contain any of

\[
13,14,15,16,24,26,36,
\tag{10}
\]

since each of these has risk much larger than wb. Atom 1 must be
alone or in the cell 12. If it is in 12, the remaining four atoms
must be split into two cells avoiding 36. The complete list is

\[
3\mid456,\quad34\mid56,\quad35\mid46,\quad345\mid6.
\tag{11}
\]

Each contributes (1+o(1))wb by the pair table and (6), in addition
to R12~wb/2. All four resulting three-cell risks are
(3/2+o(1))wb.

If atom 1 is alone, the cell containing 2 cannot contain 4 or 6.
Atom 3 must be in that cell, because otherwise the other cell would
contain both 3 and 6. Atom 5 can be on either side, giving precisely

\[
1\mid23\mid456,\qquad1\mid235\mid46.
\tag{12}
\]

Both have risk (1+o(1))wb. This proves U3~wb, including every
noncontiguous competitor. It does not assume uniqueness of a
three-cell optimum.

**Capacity two.** At risk O(wb^2), pairs 13,14,15,16,26 are
forbidden. Thus atom 1 is alone or paired only with 2. If alone,
the other cell contains 26. The sole remaining partition is

\[
P_2=12\mid3456,
\tag{13}
\]

whose risk is asymptotic to wb^2. Every other two-cell partition
has risk at least (1/2-o(1))wb^3. Therefore (13) is the unique
two-cell flat optimum for all sufficiently large b.

All enumerations above are over original-atom sets, with no interval
restriction. Since there are only finitely many such sets, their
individual asymptotic exclusions hold simultaneously.

## 5. The same-source adjacent price and exact subclass membership

We use the accepted whole-chain exactification from M9, recalled here
to specify its role. Split the finest at-most partition until it has
its exact capacity. Proceed downward: two current fine cells lie
inside a common old coarse cell whenever that old level has at most
its prescribed capacity. Merge such cells to obtain the next exact
level. The constructed level still refines its corresponding old
level and therefore has no larger risk. This preserves every
interface and applies to adjacent chains as well as the complete
2/3/4/5 chain. Exact and at-most objective values coincide. This is
not an assertion that complete chains can be intervalized.

For 3/4 use the actual interval chain

\[
S_4=B=1\mid23\mid4\mid56
\preceq S_3=1\mid23\mid456.
\tag{14}
\]

Both ratios tend to one by (8). Refine S4 to 1|2|3|4|56 for a
4/5 chain whose two ratios also tend to one. Since no ratio is
below one,

\[
\tau_{34}\longrightarrow1,\qquad\tau_{45}\longrightarrow1.
\tag{15}
\]

For 2/3, the matching chain

\[
P_3=12\mid34\mid56\preceq P_2=12\mid3456
\tag{16}
\]

has ratios tending to 3/2 and one. For the converse, every two-cell
partition other than P2 has ratio tending to infinity by §4, so a
bounded-price optimal adjacent chain eventually uses P2. Its exact
three-cell refinements either split 12, producing 1|2|3456 of
risk asymptotic to wb^2, or retain 12 and split 3456. The latter
splits are precisely the four low-risk cases (11) and three cases
containing pair 36. The four low-risk cases each have ratio
3/2+o(1), and every other refinement has diverging ratio. Therefore

\[
\boxed{\tau_{23}\longrightarrow3/2,\quad T\longrightarrow3/2,
\quad t=2T\longrightarrow3.}
\tag{17}
\]

This is the actual same-source denominator, not an assigned witness
threshold. In particular, both matching ratios in (16) are eventually
strictly below t. The independent interval S3/S4 in (14) also
satisfies its required threshold.

Moreover,

\[
\frac{\rho_{23}}{U_5}\longrightarrow1+2\log2=c_0<3.
\tag{18}
\]

Thus rho23<=tU5 eventually with a strict margin. Together with
x2<1/2<x3, this proves the prescribed inexpensive cross-half
condition at the exact threshold t=2T.

Finally the best exact-four refinement of the original matching is

\[
\begin{aligned}
C_4(P_3)
&=H_0+\min\{d_{12}+d_{34},d_{12}+d_{56},d_{34}+d_{56}\}\\
&=(1/2+o(1))wb.
\end{aligned}
\tag{19}
\]

Hence C4(P3)/U4~b/(2c0) tends to infinity and C4(P3)>2tU4
eventually. This source lies in the precise new costly-middle branch,
outside the accepted affordable-middle theorem.

## 6. Lower bound for every noncontiguous at-most full chain

For all sufficiently large b,

\[
\boxed{\tau\ge b/16.}
\tag{20}
\]

Suppose an arbitrary deterministic at-most chain had every ratio
below b/16. Its capacity-four layer would have risk

\[
R(P_4)<(c_0/16+o(1))wb<wb/4,
\]

using c0<3. It cannot have at most three cells because U3~wb.
It cannot contain a pair outside E because all those gaps are at
least (1/2-o(1))wb. It therefore has exactly four cells and must be
one of the three partitions A,B,C in (9).

Inspect any at-most-two ancestor of any of these three partitions.
If atom 1 remains a singleton, the other cell is 23456, whose risk
is (1+o(1))wb^3. If atom 1 is not a singleton, it joins at least
one whole four-layer cell. Every other cell in A,B,C contains at
least one of atoms 3,4,5,6: atom 2 is always grouped with 3. Thus
the new cell contains one of pairs 13,14,15,16 and has risk at
least (1/2-o(1))wb^3. This also covers a one-cell ancestor.

Consequently its two-layer ratio is at least

\[
\frac{(1/2-o(1))wb^3}{U_2}=(1/2-o(1))b>b/16,
\]

a contradiction. This proves (20) directly for at-most chains.
Neither the three-layer partition nor the five-layer pair was fixed;
the argument allows all original-atom cells, all ancestors, and all
noncontiguous full chains. It does not merely show failure when a
selected matching or a selected flat optimum is retained.

## 7. One complete upper chain and the actual gamma rate

Use the single exact interval chain, from finest to coarsest,

\[
1\mid2\mid3\mid4\mid56
\preceq12\mid3\mid4\mid56
\preceq12\mid34\mid56
\preceq12\mid3456.
\tag{21}
\]

The four true TOTAL-risk ratios, in capacity order 2,3,4,5, are

\[
1,\qquad 3/2+o(1),\qquad
\left(\frac1{2c_0}+o(1)\right)b,\qquad1+o(1).
\tag{22}
\]

The first ratio is exactly one for sufficiently large b by the
unique-flat-two result. Equations (20)–(22) and T->3/2 show

\[
\boxed{\tau/T=\Theta(b)=\Theta((\log(1/\gamma))^{1/3}).}
\tag{23}
\]

Because b is continuous, choosing b=(log(1/gamma))^(1/3) realizes
the construction for every sufficiently small gamma, not just along
a sparse sequence. Its ratio to the proposed rate in (1) diverges:

\[
\frac{L^{1/3}}{[1+L/\log(e+L)]^{1/3}}\longrightarrow\infty.
\tag{24}
\]

In particular the general six-state normalized worst-case function
G6(gamma) now has the lower bound c L^(1/3). Together with the
already accepted general O(sqrt L) upper bound, the remaining general
range is

\[
cL^{1/3}\le G_6(\gamma)\le C\sqrt L.
\tag{25}
\]

The same lower bound holds already within the expanded M15 subclass.
The upper bound in (25) is an accepted old input, not re-proved or
strengthened in this round. The Theta statement in (23) concerns
this explicit family, not the worst-case rate of the expanded class.

## 8. Proof records and one next question

The candidate certificate is [family_fine.md](family_fine.md). The
earlier valid exchange lemmas are preserved in
[fine_pair_bridge.md](fine_pair_bridge.md),
[entropy_middle.md](entropy_middle.md), and
[opposite_bridge.md](opposite_bridge.md). They are auxiliary partial
results and are not needed for this counterexample. Failed implications
and the change of route are recorded in
[FAILED_ROUTES.md](FAILED_ROUTES.md). Bounded independent checks of
the actual denominators/adjacent price and of the fine classification/
all-chain lower bound are recorded separately; the integrated decision
is [final_check.md](final_check.md).

One next question: does the expanded matching-witness, inexpensive
cross-half subclass admit an O(L^(1/3)) normalized upper bound?
This question is proposed only; no later task has been started.

Numerical/training runs: zero; numerical runtime: zero seconds. Only
this round is written. No external originality or neural-network
benefit is claimed; accepted historical results and costs remain
unchanged.
