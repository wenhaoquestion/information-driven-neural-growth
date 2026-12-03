# Six-state localization at deficits three and two

Analytical draft, P09-M1. No numerical computation. This proof uses the previously established Phase10 consecutive-quartet theorem after a one-pair contraction. All new overlay cases are proved below. No originality claim is made.

## Definitions and claimed theorem

Let `X={1,...,N}`, with distinct ordered real locations `t_1<...<t_N` in an interval `I`, positive masses `p_i`, and a `C^2` strictly convex generator `phi`. For a nonempty cell `A`, write

\[
 m_A=\sum_{i\in A}p_i,\quad \bar t_A=m_A^{-1}\sum_{i\in A}p_it_i,
 \quad D(A)=\sum_{i\in A}p_i\phi(t_i)-m_A\phi(\bar t_A).
\]

For a partition `P`, set `D(P)=sum_{A in P}D(A)`. Let `F_d(X)` be the minimum over **all**, potentially noncontiguous partitions with at most `N-d` cells. Distinct locations and positive weights imply `F_d>0` whenever `1<=d<N`. A partition with fewer than the allowed number of cells can be strictly improved by splitting one nontrivial cell, so a flat minimum uses exactly the allowed number. Standard scalar Bregman quantization supplies a contiguous minimizer. Only the chosen flat minima in this proof are taken contiguous; the hierarchy minimization is unrestricted.

For `N>=4`, define

\[
 \rho_{3,2}(X)=\min_{Q\succeq P,\ |P|\le N-3,\ |Q|\le N-2}
 \max\{D(P)/F_3(X),D(Q)/F_2(X)\},
\]

where `Q` refines `P`.

**Theorem (simultaneous flat support, and six-state domination).** One of the following holds:

1. There are nested flat minima at both capacities, so `rho_{3,2}(X)=1`.
2. There are contiguous flat minima `P,Q` at deficits three and two and a subset `S` of at most six original states, with `|S|>=4`, such that every state outside `S` is a singleton in both minima.

Consequently,

\[
 \rho_{3,2}(X)\le
 \max_{S\subseteq X,\ 4\le |S|\le6}\rho_{3,2}(S),
\]

where the subset source retains every original mass and has capacities `|S|-3, |S|-2`. The conclusion applies in particular to Shannon negative binary entropy on `(0,1)`.

The second alternative need not assert that an originally selected pair of flat optima has small support. The proof may replace either by another tied flat optimum.

## Lemma 1: binary gap monotonicity and chain inequality

For `x<y`, `a,b>0`, define

\[
 J(a,b;x,y)=a\phi(x)+b\phi(y)-(a+b)\phi((ax+by)/(a+b)).
\]

Writing `mu=(ax+by)/(a+b)`,

\[
 \partial_yJ=b[\phi'(y)-\phi'(\mu)]\ge0,
 \quad
 \partial_bJ=\phi(y)-\phi(\mu)-\phi'(\mu)(y-\mu)\ge0.
\]

Thus increasing the right location and/or its mass cannot reduce the gap. For an ordered consecutive block `A={i,...,j}`, `j>=i+1`, split off its left endpoint. Its cost drop is

\[
 D(A)-D(A\setminus\{i\})
 =J(p_i,m_{A\setminus\{i\}};t_i,\bar t_{A\setminus\{i\}})
 \ge D(\{i,i+1\}).                 \tag{1}
\]

The inequality holds because the right mass is at least `p_{i+1}` and the right mean is at least `t_{i+1}`. Inducting on the block length gives

\[
 D(\{i,...,j\})\ge\sum_{h=i}^{j-1}D(\{h,h+1\}).       \tag{2}
\]

In particular, a contiguous partition deleting `d` adjacent boundaries has cost at least the sum of the `d` corresponding pair costs.

## Lemma 2: one shared deleted edge reduces to Phase10

Choose contiguous flat minima `P` at deficit three and `Q` at deficit two. Suppose the adjacent pair `e={i,i+1}` belongs to one cell of each partition. Contract these two states into a single atom of mass `p_i+p_{i+1}` and location their weighted mean. All locations remain distinct and ordered. Let `X'` have `N-1` atoms, and let `B=D(e)>0`.

For every partition `R'` of `X'`, lifting the contracted atom back to the pair gives an original partition `R` satisfying

\[
 D_X(R)=B+D_{X'}(R').                              \tag{3}
\]

This identity holds for noncontiguous partitions too. The contractions `P',Q'` have deficits two and one in `X'`. They are globally flat optimal there: a strictly better contracted partition, after lifting and adding the same `B`, would contradict the original flat optimum. Thus the Phase10 consecutive-quartet theorem applies to these actual contracted optima, at capacities `|X'|-2,|X'|-1`.

If Phase10 supplies a nested pair of contracted flat optima, lifting gives nested original flat optima and alternative 1.

Otherwise Phase10 supplies a quartet `T` of contracted atoms supporting both relevant contracted flat minima, with all outside atoms singleton. Lift them. If the contracted pair lies in `T`, their original nonsingleton support is contained in the five original states represented by `T`. If it lies outside `T`, retain its two original states in addition to the four states of `T`, for a support of six. The lifted optima retain their original optimal costs by (3). They are contiguous since contraction and ordered lifting preserve contiguity. This proves alternative 2.

For the small case `N=4`, the original coarse capacity is one and nesting is automatic; hence Phase10 need only be applied when its contracted source has at least four atoms. The cases `N=5,6` already satisfy alternative 2 by taking `S=X`, but the argument remains consistent.

## Proof of the theorem: complete edge-overlay classification

Take contiguous flat minima `P,Q`, and color their deleted adjacent boundaries red and blue, respectively. There are exactly three red edges and two blue edges. If an edge has both colors, apply Lemma 2. Otherwise the colors are disjoint. The union is a subgraph of the path on the ordered states. Its nonempty connected components have `r` red and `b` blue edges; every cell of either partition is contained in one component or is an isolated singleton. Thus component partition costs add, and replacing the local partition on a component does not affect cells outside it.

If some component has equal positive counts `r=b`, its local `P` and `Q` costs are equal. Indeed, replacing the local `P` partition by `Q` preserves the number of cells and cannot improve the global flat optimum, giving one inequality; replacing local `Q` by `P` gives the reverse inequality. Replace `P` on that component by `Q`. The resulting `P` remains flat optimal and now shares a deleted edge with `Q`, so Lemma 2 applies.

We may therefore assume every component is unbalanced. If the union is connected, it consists of five edges on six original states. Its vertex set supports both minima, giving alternative 2.

Suppose next that the union is disconnected. Every mixed component, if present, must have one of the count pairs

\[
 (r,b)=(2,1),\quad(3,1),\quad(1,2).
\]

To see exhaustion: positive coordinates satisfy `r<=3,b<=2`; equal coordinates were removed, and `(3,2)` would consume all five edges and make the union connected. We treat these three possibilities, then the case with no mixed component.

### Case A: a mixed component has `(r,b)=(2,1)`

The remaining total is one red and one blue edge. They cannot form a balanced component, so they are distinct monochromatic components. Let their respective pair costs be `c,d`. Replacing the red edge by the blue edge in the coarse partition is feasible and gives `c<=d`; replacing the blue edge by the red edge in the fine partition is feasible and gives `d<=c`. Hence `c=d`. Align either optimum on one of these pairs. This creates a shared deleted edge without changing either flat value. Lemma 2 applies.

### Case B: a mixed component has `(r,b)=(3,1)`

It contains four consecutive union edges on five vertices, and the sole remaining blue edge is a separate pair. Write the component vertices `A<B<C<D<E`; write `q` for its blue pair cost and `s` for the external blue pair cost. The global fine flat cost is `q+s`. Among the three red edges, there is a distinguished edge `h` disjoint from the blue edge such that the other two red edges are disjoint from each other. Explicitly:

| blue edge | `h` | other two red edges |
|---|---|---|
| AB | CD | BC, DE |
| BC | DE | AB, CD |
| CD | AB | BC, DE |
| DE | BC | AB, CD |

The other two red pairs form a feasible fine partition. Fine optimality therefore gives

\[
 q+s\le\text{sum of their two pair costs}.
\]

By (2), the original coarse cost is at least the sum of all three red pair costs. The partition consisting of the blue pair, its external blue pair, and the pair `h` is feasible at coarse deficit three, nests the fine optimum, and costs at most this red sum, hence at most the coarse optimum. It must itself be coarse flat optimal. Alternative 1 holds.

### Case C: a mixed component has `(r,b)=(1,2)`

Let its red local cost be `a` and blue local cost be `b_*`. Outside it the coarse optimum has exactly two red edges, and the fine optimum has none. Let the total exterior coarse cost be `C`, and let `c` be the smaller cost of those two adjacent red pairs. Whether those red edges form a triple or two separate pairs, (2) gives `C>=2c`.

The local red pair together with the exterior pair of cost `c` is feasible at fine deficit two; hence `b_*<=a+c`. The local blue partition together with that exterior pair is feasible at coarse deficit three; hence `a+C<=b_*+c`. Combining,

\[
 2c\le C\le b_*+c-a\le2c.
\]

Every inequality is equality. In particular, the local blue partition plus the exterior pair is a coarse flat optimum and is refined by the original fine optimum. Alternative 1 holds.

### Case D: every component is monochromatic

The nonsingleton supports of `P` and `Q` are disjoint. Put `A=D(P)`, `B=D(Q)`, and let `c` be the smallest pair cost among the three red edges. Adding that red pair to `Q` gives a feasible coarse partition of cost `B+c`, so `A<=B+c`.

Split off the left endpoint of any nontrivial cell of `P`. This yields a refinement `R` at fine deficit two. By (1), its cost satisfies `D(R)<=A-c`. Fine optimality gives

\[
 B\le D(R)\le A-c\le B.
\]

Thus `R` is fine flat optimal and refines the coarse flat optimum `P`. Alternative 1 holds.

These cases exhaust all overlays and prove the simultaneous-support dichotomy.

## From flat support to unrestricted hierarchy domination

Assume alternative 2 and let `s=|S|`. A coarse partition of deficit three necessarily involves at least four states, so `s>=4`. Restrict the selected flat optima to `S`; their numbers of cells are exactly `s-3,s-2`, and their costs are unchanged. Conversely, any partition of `S` at these capacities extends to an original feasible partition by making all outside states singleton. Since those singletons have zero **excess** cost, its distortion is unchanged. Therefore

\[
 F_3(S)=F_3(X),\qquad F_2(S)=F_2(X).
\]

Every unrestricted nested hierarchy on `S` lifts simultaneously by that singleton extension, with the same two numerators and the same two denominators. Hence `rho_{3,2}(X)<=rho_{3,2}(S)`. In alternative 1, `rho_{3,2}(X)=1` and every subset price is at least one. The stated maximum bound follows in either case.

For Shannon `phi(t)=t log t+(1-t)log(1-t)`, the cell cost is precisely the increase of conditional entropy caused by merging the cell. External singleton Bayes baselines cancel in `H(Y|P(X))-H(Y|X)`; they must not be inserted into any denominator above. Common rescaling of all masses rescales each distortion and flat value equally and leaves every price unchanged.

## Claims and checks still needed for integration

- Check the exact hypotheses of the existing scalar-contiguous-optimum lemma and Phase10 theorem in the final source; both are used as earlier results, not re-proved here.
- Independently scrutinize the shared-edge contraction: all original optima must retain the same baseline `B`, and contracted capacities are exactly the last two capacities.
- The overlay proof only manipulates contiguous *flat* optima. The final comparison quantifies over all deterministic hierarchy cells and imposes no contiguity restriction on them.
- This proves six-state domination, not necessity of six, equality for individual sources, or a sharp numerical Shannon price envelope.
