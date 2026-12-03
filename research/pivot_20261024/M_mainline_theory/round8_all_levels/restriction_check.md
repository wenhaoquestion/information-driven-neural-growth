# M8: independent check of the fixed-cheapest-merge obstruction

2026-10-25. Pure analytic verification of `three_bridge.md`, Section 5. No numerical computation, old-certificate rerun, or rederivation of the accepted four-state lower bound. All risks below are total Shannon risks, with natural logarithms and the original source masses.

## 1. Conclusions

The proposed five-aggregate counterexample is valid: CD is the unique cheapest pair, and every at-most-two coarsening that retains CD has risk asymptotic to at least wL. Since the original entropy is asymptotic to 4w sqrt(log L/L), an O(L)H continuation of this fixed first merge is impossible.

This restricted failure does not produce a larger-order lower bound for the unrestricted full hierarchy. In fact, this particular five-aggregate source has an explicit full 2/3/4 hierarchy whose optimal price is

\[
\boxed{
\tau^{(5)}_{234}
=\left(\frac{1}{1+\log 2}+o(1)\right)
\sqrt{\frac{L}{\log L}}.
} \tag{1}
\]

Thus its unrestricted price is o(sqrt L), even though retaining its unique cheapest pair forces a two-cell ratio of order sqrt(L log L). An explicit splitting and perturbation of A also yields a legal six-distinct-state source with a full 2/3/4/5 chain of price O(sqrt(L/log L)). This is an upper construction for that particular six-state extension, not an upper bound for arbitrary six-state sources.

## 2. Source and scale checks

Use the proposed parameters

\[
w=e^{-L},\quad s=\sqrt{L\log L},\quad
\rho=s/L=\sqrt{\log L/L},\quad
\eta=e^{-s},\quad\delta=2/s,
\]
\[
v=2we^s/L,\qquad a=(1-v-2w)/2,\qquad\varepsilon=w^2.
\]

The five ordered atoms A,E,C,D,B have masses (a,v,w,w,a) and posterior means (epsilon,eta,delta,1-delta,1-epsilon). For large L, v tends to zero, v/w tends to infinity, a tends to 1/2, and

\[
0<\varepsilon<\eta<\delta<1-\delta<1-\varepsilon<1.
\]

Consequently the actual minimum mass is exactly gamma=w. The identities

\[
v\eta=2w/L,\qquad w\delta=2w/s,
\qquad s\rho=\log L,\qquad L\rho=s
\tag{2}
\]

are useful throughout. For any cell with mass M and minority-label mass z=o(M),

\[
M h(z/M)=z\log(M/z)+z+O(z^2/M). \tag{3}
\]

The original entropy is

\[
\begin{aligned}
H&=2a h(\varepsilon)+v h(\eta)+2w h(\delta)\\
 &=o(w\rho)+(2+o(1))w\rho+(2+o(1))w\rho\\
 &=(4+o(1))w\rho=o(w).
\end{aligned} \tag{4}
\]

The last rare-pair contribution uses log s=(1/2+o(1))log L and s squared=L log L. All subsequent entropy subtractions from a pair cost are negligible on the displayed pair scales, because even the smallest pair risk is of order w.

## 3. Exhaustive pair verification

Write R(XY) for the merged cell's total entropy and J(X,Y)=R(XY)-R(X)-R(Y) for merge excess. The ten pairs are exhausted by the table. In each row, R and J have the same leading term because of (4).

| Pair | Minority mass z and total mass M | Leading merge excess |
|---|---|---|
| AE | z=a epsilon+2w/L, M=a+v | (2+o(1))w |
| EC | z=(2w/s)(1+rho), M=v+w | (2+o(1))w |
| CD | exactly balanced, M=2w | (2 log 2+o(1))w |
| AC | z=a epsilon+2w/s, M=a+w | (2+o(1))w/rho |
| DB | reflection of AC | (2+o(1))w/rho |
| AD | z=a epsilon+w(1-delta), M=a+w | (1+o(1))wL |
| CB | reflection of AD | (1+o(1))wL |
| ED | z=2w/L+w(1-delta), M=v+w | (1+o(1))ws |
| EB | z=v(1-eta)+a epsilon, M=a+v | (1+o(1))vL |
| AB | exactly balanced, M=2a | log 2+o(1) |

The only candidates close enough to challenge the central pair are AE and EC. For AE, z=(2+o(1))w/L, M tends to 1/2, and log(M/z)=L+O(log L), giving R(AE)=(2+o(1))w. For EC,

\[
\frac{M}{z}
=(1+o(1))\frac{\rho e^s}{1+\rho},
\qquad
\log(M/z)=s+\log\rho-\log(1+\rho)+o(1)
=(1+o(1))s,
\]

so R(EC)=(2+o(1))w. For ED the logarithm is s-log L+O(1), asymptotic to s; for EB it is L-s+O(log L), asymptotic to L. These verify the two asymmetric larger entries without treating their mass ratios as constants.

The central excess is exactly

\[
J(C,D)=2w[\log 2-h(\delta)].
\]

Because 2 log 2<2, CD is the unique cheapest pair for every sufficiently large L. This assertion compares all ten pairs, including nonadjacent ones.

## 4. All two-cell coarsenings retaining CD

Retain the pair and write G=CD. Then G has mass 2w and mean 1/2. The four indivisible aggregates are A,E,G,B, with seven unordered exact-two partitions:

| Partition | Decisive cell or leading risk |
|---|---|
| A \| EGB | contains EB |
| E \| AGB | contains AB |
| G \| AEB | contains AB |
| B \| AEG | total risk (1+o(1))wL |
| AE \| GB | total risk (1+o(1))wL |
| AG \| EB | contains EB |
| AB \| EG | contains AB |

For positive-mass disjoint cells S,T, entropy concavity gives

\[
R(S\cup T)\ge R(S)+R(T)\ge R(S). \tag{5}
\]

Thus a cell containing AB or EB has risk at least R(AB) or R(EB). Both are omega(wL). For B|AEG, the AEG positive-label mass is

\[
a\varepsilon+v\eta+w=(1+o(1))w
\]

and its mass tends to 1/2, yielding risk (1+o(1))wL. For AE|GB, the GB minority mass is w+a epsilon=(1+o(1))w; R(AE) is only O(w). The one-cell partition contains AB and is also more expensive. Therefore

\[
\boxed{
\inf_{P_2\text{ coarsens }\{A,E,CD,B\}}R(P_2)
=(1+o(1))wL.
} \tag{6}
\]

In particular, by (4),

\[
\frac{\inf R(P_2)}{LH}
=\frac{1+o(1)}{4\rho}\to\infty. \tag{7}
\]

This check permits arbitrary noncontiguous cells. No restriction to threshold cuts was used in (6).

## 5. Actual flat denominators and a complete escape chain

For this five-atom source let V_k denote the true flat total-risk optimum at at-most capacity k. The accepted scalar Bernoulli report/ordered-cell fact permits a contiguous flat optimum. Positive masses and distinct means permit exact capacities; splitting a mixed cell strictly decreases risk. Thus it is sufficient to enumerate the four contiguous two-cell partitions and six contiguous three-cell partitions when computing V2,V3. This fact concerns existence of flat optima and does not restrict the allowed hierarchy.

The two-cell risks are

| Partition | Total risk |
|---|---|
| A \| ECDB | (1+o(1))vL |
| AE \| CDB | (1+o(1))wL |
| AEC \| DB | (4+o(1))w/rho |
| AECD \| B | (1+o(1))wL |

For AEC the positive-label mass is (2w/s)(1+rho)+a epsilon, its mass tends to 1/2, and its risk is (2+o(1))w/rho. DB has the same leading risk. Hence

\[
V_2=(4+o(1))w/\rho. \tag{8}
\]

The three-cell risks are

| Partition | Total risk |
|---|---|
| A \| E \| CDB | (1+o(1))wL |
| A \| EC \| DB | (2+o(1))w/rho |
| A \| ECD \| B | (1+o(1))ws |
| AE \| C \| DB | (2+o(1))w/rho |
| AE \| CD \| B | (2+2 log 2+o(1))w |
| AEC \| D \| B | (2+o(1))w/rho |

It follows that

\[
V_3=(2+2\log 2+o(1))w,
\qquad
V_4=H+J(C,D)=(2\log 2+o(1))w,
\qquad V_5=H. \tag{9}
\]

Consider the single nested chain

\[
\begin{aligned}
T_4&=AE\mid C\mid D\mid B,\\
T_3&=AEC\mid D\mid B,\\
T_2&=AEC\mid DB.
\end{aligned} \tag{10}
\]

The corresponding ratios are

\[
\frac{R(T_4)}{V_4}=\frac1{\log 2}+o(1),\qquad
\frac{R(T_3)}{V_3}
=\frac{1+o(1)}{(1+\log 2)\rho},\qquad
\frac{R(T_2)}{V_2}=1+o(1). \tag{11}
\]

The first merge AE costs only a constant factor more than the unique cheapest merge CD. It preserves the option to use the globally good coarse separation AEC|DB. Equations (10)–(11) already establish a full-chain price O(1/rho)=o(sqrt L).

### Matching price for this five-atom example, allowing noncontiguous hierarchies

For completeness the same pair table gives a matching lower bound for (11), without assuming a contiguous hierarchy. Let a candidate three-cell partition be given.

If it has at most two nonempty cells, its risk is at least V2, which is larger than the target three-cell risk scale (2+o(1))w/rho. Suppose it has exactly three cells. Unless it is AE|CD|B, it contains together a pair other than AE, EC, or CD. Indeed, if only these three allowed pairs may be co-clustered, no triple is possible: every potential triple contains a forbidden pair. To reduce five singleton cells to three using two disjoint allowed pairs, the only possible choice is AE and CD.

Every forbidden pair has merged risk at least (2+o(1))w/rho: AC and DB attain that leading scale, while all other forbidden pairs are asymptotically larger. By (5), any partition containing such a pair has at least that much total risk. Therefore every three-cell partition other than AE|CD|B gives

\[
\frac{R(P_3)}{V_3}
\ge \frac{1+o(1)}{(1+\log 2)\rho}. \tag{12}
\]

If instead P3=AE|CD|B, every coarsening to capacity two retains CD. Equations (6) and (8) give

\[
\frac{R(P_2)}{V_2}\ge(1+o(1))\frac{s}{4}.
\]

This is larger than the bound in (12), since s rho=log L tends to infinity. The lower bound applies to every deterministic hierarchy; combined with (11), it proves (1). This is a new check of this five-aggregate auxiliary example, not an invocation of the old four-point lower certificate.

## 6. A legal six-state extension still admits the escape chain

Split A into two atoms A-minus and A-plus of masses a/2, leaving E,C,D,B unchanged. First give both copies the common posterior epsilon. This six-label source has exactly the old joint experiment plus a fair conditional copy choice independent of Y given the old atom.

For every k=2,3,4,5, its deterministic flat total-risk benchmark equals V_k. One direction follows by lifting an old deterministic partition while keeping both copies together. Conversely, each partition of copies induces a stochastic old-source encoder, which cannot beat the old deterministic flat total-risk benchmark by the accepted stochastic-flat equivalence (`phase4/publication/finite/manuscript/main.tex`, `lem:flat`). This only compares flat optima; no stochastic hierarchy lower theorem is needed here.

At capacity five merge the two A copies; then follow the three partitions (10). This is one exact 2/3/4/5 chain. Its risk at capacity five is V5=H and its remaining ratios are (11).

To meet the six-distinct-interior requirement, give the two A copies posterior values

\[
\varepsilon-\zeta,\qquad\varepsilon+\zeta,
\qquad \zeta=w^4.
\]

All six posterior values are then distinct and interior for large L, and the actual minimum mass remains exactly w. Every partition risk changes by at most

\[
E_L=(2L+\log 2)w^4,
\]

because all posterior means during this perturbation lie in [epsilon/2,1-epsilon/2], where the absolute entropy derivative is at most 2L+log 2. The same uniform bound applies to every flat optimum. Moreover,

\[
E_L/H=O(Lw^3/\rho)\to0. \tag{13}
\]

For the displayed chain the numerators are exactly unchanged: every cell containing either copy contains both equal-mass copies, whose average posterior stays epsilon. Its denominators are V_k+O(E_L), and V_k>=H for k<=5. Thus this explicit legal six-state family admits

\[
\tau_{2345}\le
\left(\frac1{1+\log 2}+o(1)\right)
\sqrt{\frac{L}{\log L}}=o(\sqrt L). \tag{14}
\]

No six-state lower bound is claimed from (1): splitting a source atom enlarges the available deterministic hierarchy actions through induced randomization. For the present purpose (14), the explicit lifted chain and flat-denominator identity suffice.

## 7. Consequence for the M8 proof search

The obstruction rules out a continuation lemma that fixes the exact globally cheapest first merge and requires a uniform O(L)H coarse continuation. It identifies no obstruction to choosing a first merge within a constant factor of the cheapest one: AE is exactly such an alternative in this example. A useful replacement bridge would need permission to choose among near-minimal first merges using their coarse compatibility.

The five-source price calculation and the six-source escape construction show why this counterexample supplies no evidence for an order larger than sqrt L in the unrestricted target. They do not prove that larger order is impossible in other six-state configurations. The unrestricted upper problem remains separate.

Numerical/training runs and runtime: zero. Only this new note was written in this subtask.
