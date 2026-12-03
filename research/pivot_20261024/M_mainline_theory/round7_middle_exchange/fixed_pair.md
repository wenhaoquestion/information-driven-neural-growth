# M7: retaining the globally cheapest pair is too restrictive

Analytical counterexample, 2026-10-25. This is one fixed family chosen to test the fixed-pair interface. No numerical run, parameter sweep, padding argument, or re-audit of M6's earlier family is used.

The conclusion concerns a restriction of the three-level problem, not its unrestricted sharp order. In the family below the unique globally cheapest original pair forces price asymptotic to sqrt(L)/6 when retained at the five-cell level. Replacing it by a pair of only constant-factor larger total fine risk gives a full 3/4/5 hierarchy of price at most 3+o(1).

## 1. Model, notation, and frozen family

Use binary entropy h with natural logarithms. For a cell S of original atoms, let

\[
R(S)=m_Sh(x_S),\qquad
D(S)=R(S)-\sum_{i\in S}p_i h(t_i),\qquad
H_0=\sum_i p_i h(t_i).
\]

Let U_k be the flat optimal total risk at at-most capacity k. A hierarchy price is the maximum of its total-risk ratios at k=3,4,5. For original pairs write d_XY=D({X,Y}). If a cell contains a pair, its excess is at least that pair's gap: merge the pair first and then add the remaining members, with nonnegative Jensen increments. This fact covers arbitrary, including noncontiguous, cells.

For all sufficiently large real L, set

\[
w=e^{-L},\quad s=\sqrt L,\quad v=w e^s,\quad
\eta=e^{-s}/s,\quad \delta=2/s,\quad
\varepsilon=w^2,\quad a=(1-2v-2w)/2.
\tag{1}
\]

The ordered states are

| State | A | E | C | D | F | B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mass | a | v | w | w | v | a |
| Posterior | epsilon | eta | delta | 1-delta | 1-eta | 1-epsilon |

For large L, all masses are positive and sum to one, their minimum is exactly gamma=w, and
\(0<\varepsilon<\eta<\delta<1/2\). The posteriors are therefore distinct and interior. The useful exact identity is

\[
v\eta=w/s. \tag{2}
\]

The integer or constant parameter choices in (1) are fixed throughout; in particular delta=2/s is not optimized.

For actual mass M and label mass z, use the uniform expansion

\[
\Phi(M,z)=Mh(z/M)=z\log(M/z)+z+O(z^2/M)
\tag{3}
\]

when z/M tends to zero. The remainder has an absolute constant on z/M<=1/2, even when M tends to zero.

## 2. Baseline and complete original-pair certificate

The baseline is

\[
H_0=2a h(\varepsilon)+2v h(\eta)+2w h(\delta)\sim2w.
\tag{4}
\]

Indeed, the first term is O(w²L)=o(w), the buffer contribution satisfies

\[
v h(\eta)=\frac{w}{s}(s+\log s+1)+O(w e^{-s}/s^2)\sim w,
\]

and the two rare-atom entropies are O(w log(s)/s)=o(w).

Reflection exchanges A with B, E with F, and C with D. The following nine rows cover all fifteen original pairs. Each asymptotic entry means quotient tending to one.

| Pair | Reflected pair | Jensen gap asymptotic |
| --- | --- | --- |
| AE | FB | ws |
| AC | DB | 2ws |
| AD | CB | wL |
| AF | EB | vL |
| AB | itself | log 2 |
| EC | DF | 2w |
| ED | CF | ws |
| EF | itself | 2v log 2 |
| CD | itself | 2w log 2 |

The last entry has the exact formula
\(d_{CD}=2w[\log2-h(2/s)]\).

Here are derivations of every scale. For AE, its mass tends to 1/2 and its positive-label mass is \(a\varepsilon+w/s\sim w/s\). Equation (3) gives risk \((w/s)L=ws\); the subtracted entropies are O(w), and the error is O(w²/s²). For AC the label mass is \(a\varepsilon+2w/s\sim2w/s\), giving 2ws; AD has label mass asymptotic to w, giving wL. AF has label mass asymptotic to v and logarithm \(L-s+O(1)\sim L\), giving vL. Their singleton entropies are lower order. AB and EF are symmetric with mean exactly 1/2, so their entries follow from \(2a[\log2-h(\varepsilon)]\) and \(2v[\log2-h(\eta)]\).

For EC, the mass is \(M=v+w=w(e^s+1)\), the label mass is exactly

\[
z=v\eta+w\delta=3w/s,
\]

and

\[
\log(M/z)=s+\log s-\log3+o(1).
\]

Thus \(R(EC)\sim3w\). Its remainder is
\(O(z^2/M)=O(w e^{-s}/s^2)=o(w)\), despite M tending to zero. Subtracting \(v h(\eta)\sim w\) and \(w h(\delta)=o(w)\) gives \(d_{EC}\sim2w\). Reflection handles DF. For ED, its label mass is
\(w/s+w(1-2/s)=w(1-1/s)\sim w\), with the same mass M and logarithm asymptotic to s. Thus its risk and gap are asymptotic to ws, with error O(w e^(-s)) and old entropy O(w). Reflection handles CF.

Since \(2\log2<2\), CD is eventually the unique cheapest original pair. Hence the unique flat-five optimum is

\[
S_5=A\mid E\mid CD\mid F\mid B,
\qquad U_5=H_0+d_{CD}\sim(2+2\log2)w.
\tag{5}
\]

An at-most-five optimum must have exactly five cells: from fewer cells, split off the smallest-posterior atom of any nonsingleton cell. Its mean differs from the mean of the remainder, and strict concavity decreases risk. The one-pair form of an exact-five partition and the strict gap between CD and every other pair then give uniqueness in (5).

## 3. The unique flat-four optimum and a coarse denominator lower bound

Define

\[
Q=A\mid EC\mid DF\mid B.
\]

Its total risk is

\[
R(Q)=2a h(\varepsilon)+2R(EC)\sim6w. \tag{6}
\]

Every original pair outside the three-edge path EC–CD–DF has cost at least \((1+o(1))ws\). These are eventually much larger than (6). Therefore any flat-four competitor containing such a pair is more expensive, by the pair-in-cell lower bound stated in Section 1.

If no forbidden pair occurs, cells can only be singletons or pairs EC,CD,DF: this allowed path has no triangle, so no three-atom cell is possible. A and B remain singletons. Reaching at most four cells requires two disjoint allowed edges, whose only choice is EC and DF. Thus Q is the unique optimum over all at-most-four partitions and

\[
U_4\sim6w. \tag{7}
\]

For at most three cells, even that allowed matching is insufficient. Every such partition must contain a forbidden pair, and therefore

\[
U_3\ge(1+o(1))ws. \tag{8}
\]

The explicit partition
\(P=AE\mid CD\mid FB\) has risk \(\sim2ws\), so also

\[
U_3\le(2+o(1))ws. \tag{9}
\]

No exact leading constant for U3 is needed. The argument proves all bounds for arbitrary cells; it assumes no interval restriction on the competing partitions.

## 4. All ten possible first merges when CD is retained

Fix the flat-five level S5 from (5). Its aggregate atoms are A,E,G=CD,F,B. The aggregate G has mass 2w and mean exactly 1/2. Their ten pair merge increments have the following complete table.

| Aggregate pair | Multiplicity | Merge gap asymptotic |
| --- | ---: | --- |
| A with E; F with B | 2 | ws |
| E with G; G with F | 2 | ws |
| A with G; G with B | 2 | wL |
| A with F; E with B | 2 | vL |
| E with F | 1 | 2v log 2 |
| A with B | 1 | log 2 |

The original-pair rows were already derived. For E with G, the combined mass is \(v+2w\sim v\), and label mass is \(w/s+w\sim w\). Formula (3) gives merged risk \(ws(1+o(1))\), while its old cell entropies sum to O(w). Its error is O(w e^(-s))=o(ws). Reflection gives G with F. For A with G, mass tends to 1/2 and label mass is \(a\varepsilon+w\sim w\), giving wL; the old risk is O(w). Reflection gives the final mate.

It follows that the cheapest reduction of S5 to at most four cells has total risk

\[
\min_{Q'\succeq S_5,\ |Q'|\le4}R(Q')
=U_5+\min J\sim ws.
\tag{10}
\]

Indeed any such coarsening merges at least two aggregate atoms; a larger merged block costs at least one pair gap. A single minimizing pair merge attains the minimum. Thus (10) covers every four-cell or smaller middle partition compatible with CD, not just a particular merge order.

Let tau_CD be the optimal three-level price under the restriction that CD be retained at the finest level. Replacing any feasible at-most-five level containing CD by S5 only refines it and decreases its fine risk, so this restriction is equivalent to fixing S5 exactly. Equations (7) and (10) give

\[
\tau_{CD}\ge(1+o(1))\frac{s}{6}. \tag{11}
\]

For a matching upper construction use the complete chain

\[
A\mid E\mid CD\mid F\mid B
\ \preceq\ AE\mid CD\mid F\mid B
\ \preceq\ AE\mid CD\mid FB.
\tag{12}
\]

The fine ratio is one, the middle risk is \((1+o(1))ws\), and the coarse risk is \((2+o(1))ws\). By (8), its coarse ratio is at most 2+o(1), while its middle ratio is asymptotic to s/6 and diverges. Consequently

\[
\boxed{\tau_{CD}\sim\frac{\sqrt L}{6}.} \tag{13}
\]

The cheapest pair is unique, so an existential choice of another globally cheapest pair cannot avoid (13). With \(K=1+(L+1)/\log(L+1)\),

\[
\frac{\tau_{CD}}{\sqrt K}\sim\frac{\sqrt{\log L}}6\longrightarrow\infty.
\tag{14}
\]

Thus retaining a globally exact five-cell optimum cannot satisfy a uniform O(sqrt K) upper theorem, even after optimizing all compatible middle and coarse partitions.

## 5. Replacing the fifth-level pair repairs this source at bounded cost

The unrestricted objective permits a near-optimal finest level. Consider

\[
S'_5=A\mid EC\mid D\mid F\mid B
\ \preceq\ Q=A\mid EC\mid DF\mid B
\ \preceq\ P'=AEC\mid DF\mid B.
\tag{15}
\]

This is one deterministic chain with exact capacities 5,4,3. Its fine total risk is

\[
R(S'_5)=H_0+d_{EC}\sim4w,
\qquad
\frac{R(S'_5)}{U_5}\longrightarrow
\frac4{2+2\log2}.
\tag{16}
\]

The middle ratio is one by (7). For AEC the total mass is exactly 1/2 and the label mass is
\(a\varepsilon+3w/s\sim3w/s\). Formula (3) gives \(R(AEC)\sim3ws\). The other coarse cell risks are O(w), hence

\[
R(P')\sim3ws.
\]

By (8), the coarse ratio is at most 3+o(1). Since \(4/(2+2\log2)<3\),

\[
\boxed{\tau_{345}\le3+o(1)\quad\text{for this same family}.}
\tag{17}
\]

There is no claim that the constant three is sharp. Equation (17) is enough to show that (13) is a restriction artifact, not a larger-order lower example for the original three-level objective.

## 6. Membership in the previously uncovered cases

Use the M6/M7 threshold t=1/(L+1). In S5, A and E have means at most t for sufficiently large L: epsilon=w² is exponentially smaller, and eta=e^(-sqrt L)/sqrt L is also smaller. The middle aggregate CD has mean exactly 1/2. The remaining means are the reflected F and B values. Therefore the five-cell threshold counts are exactly

\[
(2,1,2). \tag{18}
\]

The original entropy outside the unique cheapest pair CD is

\[
B_{CD}=2a h(\varepsilon)+2v h(\eta)\sim2w,
\qquad
\frac{B_{CD}}{U_5}\longrightarrow\frac1{1+\log2}>0.
\tag{19}
\]

Thus this family lies in both parts of the intended M7 residual scope: every flat-five optimum has 2/1/2 counts because S5 is unique, and the outside-pair baseline is not small. The two accepted M6 sufficient conditions do not cover it.

## 7. Exact conclusion and next interface

The fixed-cheapest-pair attempt is now rigorously closed as a route to a uniform O(sqrt K) theorem: the unique choice can force a sqrt(L) middle-level ratio. The same source demonstrates that replacing that pair by a controlled near-optimal choice can repair all three levels simultaneously. In this example the fine total-risk loss tends only to 4/(2+2log2), while the restricted price diverges.

This does not disprove, or prove, the desired unrestricted O(sqrt K) bound. It identifies the necessary flexibility for subsequent work: control the replacement pair's total fine risk H0+d_f relative to U5 jointly with a middle partition containing f and a compatible coarse partition. Neither preserving a globally exact five-cell optimum nor simply selecting an independently good middle/coarse hierarchy is justified in general.

All costs and optimality certificates above are analytic; numerical/training usage is zero. The source family is frozen as (1). No old counterexample was rerun, no parameter search was performed, and no external originality or trainable-network benefit is claimed.
