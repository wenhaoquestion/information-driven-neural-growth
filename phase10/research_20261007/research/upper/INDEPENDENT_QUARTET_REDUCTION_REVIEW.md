# Independent review of the deterministic quartet reduction

Reviewed 2026-10-07. This note checks the proposed reduction independently; it does not change the frozen earlier phases.

## Verdict

The proposed upper reduction is correct for arbitrary deterministic hierarchies, including noncontiguous cells, with capacity constraints interpreted as **at most** N−2 and N−1. Its conclusion is an inequality for an individual source, not an equality with the selected quartet.

For N≥4 distinct ordered scalar locations, positive masses, and a differentiable strictly convex generator, either compatible flat optima exist (price one), or a consecutive four-state restriction Q has the same two relevant flat costs before mass renormalization and

    rho_det(source; N−2,N−1) ≤ rho_det(Q; 2,3).

Consequently, for any family closed under restriction to four locations and normalization of their masses, the supremum over all N≥4 sources equals the supremum over four-state sources. This includes nonnegative nonzero polynomial curvature of degree at most r. The converse inequality for this supremum uses N=4 itself; it does not prove equality for every fixed N.

## Checked proof details

1. A flat optimum with at most k<N cells uses exactly k cells: any nonsingleton cell can be split, and strict convexity plus distinctness makes its cost decrease. A contiguous optimum exists by scalar Bregman nearest-center reassignment followed by updating centers to means. Tied assignments can be resolved in sorted order. This existence claim does not restrict the admissible hierarchy class.

2. Therefore a fine flat optimum at N−1 merges a cheapest adjacent pair e, of cost q>0. A contiguous coarse optimum at N−2, of cost F>0, consists either of one consecutive triple or of two disjoint adjacent pairs.

3. For ordered A<B<C with arbitrary positive masses,

       D(ABC) ≥ D(AB)+D(BC).

   To verify this without assuming equal weights or a twice differentiable generator, represent a convex generator on the finite hull as an affine function plus a nonnegative integral of hinges. For each hinge, Jensen decomposition gives K_ABC≥K_AB and K_ABC≥K_BC. The latter two kernels have disjoint interiors of their supports, so K_ABC≥K_AB+K_BC pointwise. Integrate against the nonnegative curvature measure. The shared point B contributes zero to both pair kernels. Differentiability is not needed for this inequality itself.

4. If the coarse optimum is a triple and e is contained in it, compatibility is immediate. If e touches only an endpoint of the triple, use e and the opposite adjacent pair in that triple: cheapest-pair minimality plus item 3 shows their combined cost is at most F. If e is disjoint from the triple, combine it with either adjacent pair in the triple, using the other adjacent-pair cost to upper-bound q. These give a compatible coarse optimum because F is the global minimum. This covers all possible intersections: an adjacent e cannot touch only the middle point of a consecutive triple.

5. If the coarse optimum is two pairs, and e equals one, compatibility is immediate. If e is disjoint from at least one coarse pair, combine those two disjoint pairs; q is no larger than the omitted coarse pair cost. The only remaining case is four consecutive points A<B<C<D, with e=BC and coarse pairs AB, CD.

6. In that remaining case, the unnormalized restriction Q has OPT_3(Q)=q and OPT_2(Q)=F. The displayed local partitions establish the upper bounds. Any better local partition, even a noncontiguous partition and even one with fewer than its capacity's allowed number of cells, lifts with singleton outsiders to a globally feasible partition, contradicting q or F. If the retained source mass is s, normalizing Q divides every cost and each optimum by s; its price is unchanged.

7. Any local hierarchy with at most 3 and 2 cells lifts with singleton outsiders to a global hierarchy with at most N−1 and N−2 cells. Its losses equal the local unnormalized losses. All local noncontiguous hierarchies are allowed, so no contiguity assertion for hierarchical optima is required.

8. If exact capacities are desired as an auxiliary representation, any feasible hierarchy can be refined without increasing either loss: first refine its fine partition to N−1 cells, then split coarse cells into unions of those fine cells until there are N−2 coarse cells. There are enough fine cells for this operation. This justifies exact-cardinality enumeration independently of the direct at-most lifting argument.

For N=3 the capacities are 1 and 2, and the constant coarse partition is compatible with a fine optimum, giving price one. Capacities N−2,N−1 are not a valid positive-capacity pair for N=2. Under the stated distinctness and strict convexity assumptions both relevant flat optima are positive; zero-denominator conventions never enter the N≥3 reduction.

## Strictness example: individual-source equality fails

Take phi(x)=x², six equally weighted states, and locations proportional to

    (0,25,42,67,250,281).

Divide all locations by 281 to put them in [0,1], and use masses 1/6. For simpler displayed costs, first use the integer locations and unnormalized masses one; restoring normalization multiplies every six-state cost below by 1/(6·281²), so ratios are unchanged.

The consecutive quartet Q=(0,25,42,67) has

    q = D(25,42) = 289/2,
    F = D(0,25)+D(42,67) = 625,
    rho_det(Q;2,3) = 2678/1875 > 1.

For a local fine pair other than (25,42), the fine ratio is at least 625/289, which exceeds 2678/1875. Keeping (25,42), the best compatible coarse partition is either adjacent triple, of cost 2678/3. The third coarsening, the two noncontiguous pairs (0,67) and (25,42), costs 2389. Thus the displayed local price is exact over all deterministic hierarchies.

The appended pair has

    D(250,281)=961/2=F−q.

The global fine partition merges (25,42), and its coarse partition additionally merges (250,281), so both flat optima are attained and the six-state price is one. Meanwhile AB|CD with singleton outsiders is also a global coarse optimum, so the reduction may validly select Q and yield a strict inequality. Contiguous flat enumeration shows the global optima are q and F; the enormous intervening gap rules out any cheaper triple or connecting pair.

An independent Python Fraction enumeration of all set partitions, with no contiguity restriction and explicitly allowing every partition of size at most its budget, confirmed:

| Source | Partitions enumerated | Fine optimum | Coarse optimum | Exact hierarchy price |
|---|---:|---:|---:|---:|
| Four-state Q | 15 | 289/2 | 625 | 2678/1875 |
| Six-state source | 203 | 289/2 | 625 | 1 |

This example only rules out an unwarranted per-source equality strengthening. It supports, and does not contradict, the proposed upper reduction.
