# M6: cheapest-pair exchange and exact refinement compatibility

Analytical subtask, 2026-10-25. No numerical work. This note proves finite compatibility statements in the prescribed six-state binary Shannon model. It does not establish the desired three-level asymptotic upper bound. The coordinator's threshold-coarsening bound and exact fifth-level elimination remain separate accepted inputs.

Write the six distinct interior posteriors in increasing order as \(t_1<\cdots<t_6\), with positive masses \(p_i\). Let \(h(t)=-t\log t-(1-t)\log(1-t)\), and for a cell S put

\[
D(S)=p(S)h(\bar t_S)-\sum_{i\in S}p_i h(t_i).
\]

Write \(d_{ij}=D(\{i,j\})\), \(d_* =\min_{i<j}d_{ij}\), and \(H_0=\sum_i p_i h(t_i)\). Then the flat five-cell total optimum is exactly \(U_5=H_0+d_*\). All comparisons below use excess costs only for cancellation of the same fixed H0; every stated risk is H0 plus the indicated excess.

## 1. A global cheapest pair must be adjacent

For any three ordered posteriors \(x<y<z\), with respective positive masses a,b,c, let \(q=(ax+cz)/(a+c)\). Binary KL gives

\[
J(a,c;x,z)=a\,d(x\Vert q)+c\,d(z\Vert q).
\]

If \(y\le q\), then evaluating the x,y merge at the common report y gives

\[
J(a,b;x,y)\le a\,d(x\Vert y)
\le a\,d(x\Vert q)<J(a,c;x,z).
\]

The middle inequality uses that, for fixed x, KL \(d(x\Vert r)\) increases for \(r>x\); its derivative is \((r-x)/(r(1-r))\). The final inequality is strict because c>0 and z differs from q. If \(y\ge q\), reflection gives

\[
J(b,c;y,z)\le c\,d(z\Vert y)
\le c\,d(z\Vert q)<J(a,c;x,z).
\]

Thus a nonadjacent original pair is strictly more expensive than some pair using an intervening state. In particular, **every** globally cheapest pair is an edge of the original ordered six-state path, regardless of unequal masses.

## 2. A strict three-point chain inequality

For masses m,n and \(x<z\), write

\[
J(m,n;x,z)=(m+n)h(\mu)-mh(x)-nh(z),
\qquad \mu=(mx+nz)/(m+n).
\]

Two direct derivatives are

\[
\partial_m J=h(\mu)+(x-\mu)h'(\mu)-h(x)=d(x\Vert\mu)>0,
\]

\[
\partial_xJ=m\{h'(\mu)-h'(x)\}<0.
\]

Thus increasing the left mass or moving its posterior farther left strictly increases this merge gap. For three ordered distinct atoms x<y<z, merge x,y first. Their combined mass exceeds the mass at y, and their mean is smaller than y. Consequently

\[
\begin{aligned}
D(xyz)
&=J(x,y)+J(xy,z)\\
&>J(x,y)+J(y,z). \tag{1}
\end{aligned}
\]

In particular, if r is the minimum of the three original pair gaps in that triple, then \(D(xyz)>2r\). The non-strict version suffices for the later refinement lemma. This proof does not assume a Monge inequality.

## 3. Why flat optima may be treated as contiguous here

This is a direct Bernoulli-report proof, not an invocation of the unaccepted M4 overlap reduction.

A flat optimum at any capacity k<6 has exactly k nonempty cells: otherwise split off the smallest-posterior atom of a nonsingleton cell. Its mean differs from that of the remainder, so strict concavity of h decreases risk while remaining feasible.

The centroids of distinct cells in a flat optimum are different. If two coincided, merging them would preserve risk and reduce the cell count; the preceding strict split would then improve risk within the original capacity, a contradiction.

Fix the centroids of an optimal partition. Every atom must be assigned to a nearest centroid in weighted KL cost; a strict improvement by reassignment, followed if desired by refitting centroids, would contradict optimality. For two centroids \(q_1<q_2\),

\[
d(t\Vert q_1)-d(t\Vert q_2)
=t\log(q_2/q_1)+(1-t)\log((1-q_2)/(1-q_1))
\]

is strictly increasing in t. Hence a smaller t cannot be assigned to a higher centroid while a larger t is assigned to a lower centroid: their two nearest-report inequalities would contradict strict increase. This also handles ties at a single decision boundary because the original t values are distinct. Every flat-optimal cell is therefore an interval in posterior order, up to relabeling of cells.

This fact concerns the flat optima used in the argument. The allowed hierarchies remain arbitrary and may have noncontiguous cells.

## 4. Exact flat-four/flat-five compatibility reduction

Let Q be a flat four-cell optimum. Its nonsingleton structure is either one triple or two pairs.

### A triple cannot exclude a globally cheapest pair

Suppose the triple is the contiguous original triple \(a<b<c\). Let e be any globally cheapest pair not contained in it.

By Section 1, e is an original adjacent pair. Therefore it cannot meet only the middle state b of the triple: its other endpoint would have to be a or c. There are two remaining possibilities.

* If e is disjoint from the triple, choose the cheaper of the adjacent triple pairs ab,bc, with cost r. By (1), \(D(abc)>d_{ab}+d_{bc}\ge r+d_*\). Replacing the triple by e and that triple pair gives four cells of strictly smaller excess, a contradiction.
* If e meets one triple endpoint, say a, replace the triple by e and bc. Again \(D(abc)>d_{ab}+d_{bc}\ge d_*+d_{bc}\), a strict improvement. The case at c is symmetric.

Thus every globally cheapest pair is contained in the triple. Keeping it and splitting everything else yields a flat five-cell optimum refining Q. In particular, this shape has no flat-four/five compatibility obstruction.

### Two-pair exchange

Suppose Q consists of two disjoint pairs f,g and two singleton cells. Fix a globally cheapest pair e. If e equals f or g, the flat five-cell optimum retaining e already refines Q.

If e is disjoint from g, replace f by e and retain g; the new four-cell partition has excess \(d_*+d_g\le d_f+d_g\), so it is also flat optimal and contains e. The analogous statement holds if e is disjoint from f.

The only unrepaired arrangement is that e meets both f and g. Since e is adjacent in the original posterior order and f,g are contiguous pairs, the four states must be consecutive, and the pattern must be

\[
Q:\quad (i,i+1)\mid(i+2,i+3),
\qquad e=(i+1,i+2), \tag{2}
\]

with the other two original states singleton.

### Consequence when no pair of flat optima is nested

If no flat five-cell optimum refines any flat four-cell optimum, then:

1. the global cheapest original pair is unique;
2. every flat four-cell optimum has pattern (2), with that same pair as the middle bridge;
3. the flat four-cell optimum is therefore unique, up to cell labels.

Indeed, for a fixed Q the only excluded minimum pair that avoids an optimal exchange is its single middle bridge. Two different global minimizers cannot both be that bridge. Once this unique bridge is fixed, (2) determines both flanking pairs and all remaining singleton cells. Section 3 covers every flat optimum, so this is not merely uniqueness among interval partitions.

This is a **necessary obstruction classification**, not a sufficient test for a large three-level price. In particular, it does not claim that fixing this four/five incompatibility preserves a chosen coarse three-cell partition.

## 5. Best refinements of a fixed three-cell partition

Here P may be any exact three-cell partition, not necessarily flat optimal or contiguous. Its possible size shapes are 2+2+2, 3+2+1, and 4+1+1.

**Proposition.** If P has shape 2+2+2 or 3+2+1, there exist a four-cell refinement Q and a five-cell refinement S, with \(S\preceq Q\preceq P\), such that Q and S individually minimize total risk among all four-cell and five-cell refinements of P.

For shape 2+2+2, order the three pair gaps as \(a\le b\le c\). The best four-cell refinement retains the two cheaper pairs, with total risk \(H_0+a+b\); the best five-cell refinement retains only the cheapest pair, with risk \(H_0+a\). These are nested.

For shape 3+2+1, let T be the triple, let g be the separate pair, and define

\[
r=\min_{i,j\in T}d_{ij},\qquad d=D(T),\qquad e=D(g).
\]

The best four-cell refinement of P has total risk

\[
H_0+\min\{d,r+e\}, \tag{3}
\]

because one either splits g into singletons and retains T, or splits T into its cheapest pair and a singleton while retaining g. The best five-cell refinement has total risk

\[
H_0+\min\{r,e\}. \tag{4}
\]

If \(e\le r\), the chain inequality in Section 2 gives \(d\ge2r\ge r+e\). Thus a best Q retains g, and a best S retains g alone. If \(r<e\), either minimizing choice in (3) contains a cheapest pair of T, so S can retain it. Ties allow the same choice. This proves the proposition.

For shape 4+1+1, the two singleton states remain fixed under refinements. The refinement problem is exactly the internal quartet's two-cell/three-cell hierarchy problem, with the original baseline and original masses retained. A best two-cell partition of that quartet need not contain its cheapest pair, so the preceding proof does not apply. This is an exact remaining compatibility interface, not a claim that the quartet obstruction necessarily dominates the full source's three global denominators.

## 6. What remains missing for the M6 upper bound

The first result identifies the only way globally flat four and five levels can fail to nest. The second identifies the only size shape of a fixed coarse partition whose individually best fourth and fifth refinements can fail to nest. They are valid structural/compatibility statements with explicit proofs.

They do not yet control the three-level objective. A cheapest-pair exchange at Q may cross the cells of a selected P, and replacing Q can destroy \(Q\preceq P\). Likewise, a best refinement of P need not be globally competitive with U4 or U5. Any use of these lemmas must retain those quantitative comparisons; neither lemma permits stitching independent adjacent hierarchies.

No claim of a new asymptotic bound is made in this note. The globally flat-four/five reduction may overlap established last-two-capacity structure; its role here is to provide a self-contained, limited interface without relying on M4's unaccepted overlay argument. The fixed-coarse-refinement proposition is directly about the present three-level compatibility problem. No external originality claim, numerical experiment, parameter tuning, or old-proof audit was performed.
