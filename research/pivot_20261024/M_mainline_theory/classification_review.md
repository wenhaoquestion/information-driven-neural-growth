# Independent overlay classification review

Reviewer: `m1_overlay_classification`; analytical review, 2026-10-25.
No numerical computations were run. This note checks a proposed proof, not
external originality or the whole historical project.

## Claim reviewed

For positive weights and distinct ordered locations, with a one-dimensional
strictly convex differentiable Jensen generator, select contiguous flat
optima at deficits 3 and 2. There is either a simultaneous flat hierarchy,
or another pair of flat optima whose combined nonsingleton support has at
most six states. The latter gives the proposed six-state domination by
restriction and singleton extension, with *excess* distortion denominators.

I found no uncovered component pattern in the following classification.
It does not assume discrete convexity of the optimal clustering cost.

## Two supporting facts

Let `P` be a contiguous deficit-3 optimum and `Q` a contiguous deficit-2
optimum. Mark the three deleted boundaries of `P` red and the two of `Q`
blue. Connected components of their union are intervals. A component has
counts `(r,b)` and at most `r+b+1` states (fewer if an edge has both colors).

1. If a component has `r=b`, its two local partition costs are equal:
   otherwise substituting the cheaper one contradicts one of the two global
   flat optima. It may therefore be aligned without changing either value.

2. If the nonsingleton supports of `P,Q` are disjoint, the two levels can be
   simultaneously optimal. Write their costs as `A,B`. Let `c` be the least
   adjacent-pair cost inside the nonsingleton cells of `P`. Splitting an
   endpoint from any such cell reduces its cost by at least `c`, so
   `B <= A-c`. Conversely, adding an attaining pair from `P` to `Q` is a
   feasible deficit-3 partition of cost `B+c`, hence `A <= B+c`. Equality
   yields the compatible optimal pair.

For completeness, the endpoint-split fact follows from Jensen aggregation.
For an endpoint location `x`, neighboring location `y>x`, remaining mass
`M >= p_y`, and remaining mean `u >= y`, the split gain is

`J(p_x,M;x,u) = p_x phi(x)+M phi(u)-(p_x+M)phi((p_x*x+M*u)/(p_x+M))`.

For fixed locations, its derivative with respect to `M` is
`B_phi(u,mean) >= 0`; for fixed masses, its derivative with respect to `u`
is `M[phi'(u)-phi'(mean)] >= 0`. Thus this gain is at least the original
endpoint-pair cost. Reflection handles a right endpoint.

## Exhaustive count classification

### Both blue edges belong to one component

Its red count is `r=0,1,2,3`.

- `r=3`: all colored edges lie in one component, whose support is at most
  six. Nothing else needs to be changed.
- `r=2`: align the balanced component. The remaining red edge is outside,
  and the resulting pair is nested and simultaneously flat optimal.
- `r=1`: denote the costs inside the component by `a` for `P` and `b` for
  `Q`. The outside part of `P` has deficit 2 and cost `C`. Let `c` be its
  cheapest adjacent-pair cost. A deficit-2 partition is either a triple or
  two pairs, and adjacent-triple superadditivity gives `C >= 2c`. Flat
  optimality gives `b <= a+c` and `a+C <= b+c`. Consequently
  `a+C <= b+c <= a+2c <= a+C`, so equality holds throughout. The fine
  optimum `Q`, supplemented by the outside pair of cost `c` at the coarse
  level, is simultaneously flat optimal.
- `r=0`: the nonsingleton supports are disjoint; use supporting fact 2.

### The blue edges belong to two separate components

Each component has blue count 1. If either has red count 1, align that
component to a common pair and remove this pair temporarily. The remaining
problem has deficits 2 and 1, and its restrictions of `P,Q` are flat optimal
because any cheaper replacement would lift to the original source. The
Phase10 quartet theorem supplies either simultaneous optimality or a
four-state supporting restriction. Restoring the common pair gives support
at most six and exactly preserves both original flat values.

It remains to consider red counts neither of which is 1. Up to exchanging
the two components the possibilities are exactly `(0,0)`, `(2,0)`, `(3,0)`.

- `(0,0)`: supports are disjoint; use supporting fact 2.
- `(2,0)`: there is precisely one additional red-only edge outside these
  components. Let its pair cost be `c`, and let the blue-only pair cost be
  `b`. Replacing the outside red pair by the blue-only pair in `P` proves
  `c <= b`; doing the reverse substitution in `Q` proves `b <= c`. Replace
  the red-only pair by the blue-only pair. The new flat optima are supported
  on the `(2,1)` component (at most four states) and the common pair (two).
- `(3,0)`: there are no red edges outside the `(3,1)` component. If its
  blue edge is also red, that component has four states and adding the
  isolated blue pair gives support six. Otherwise its union is a path of
  four edges on five states. Up to reversal there are only two forms:
  `P=ABC|DE, Q` merges `CD`, or `P=ABCD|E, Q` merges `DE`.

  In the first form, let the isolated blue-pair cost be `s`. Fine
  optimality gives `D(CD)+s <= D(BC)+D(DE)`. Therefore the coarse
  partition with the three disjoint pairs `AB`, `CD`, and the isolated
  pair has cost at most
  `D(AB)+D(BC)+D(DE) <= D(ABC)+D(DE)`, using triple superadditivity.
  It is consequently flat optimal and is compatible with `Q`.

  In the second form, fine optimality gives
  `D(DE)+s <= D(AB)+D(CD)`. Hence the coarse partition with `BC`, `DE`,
  and the isolated pair has cost at most
  `D(AB)+D(BC)+D(CD) <= D(ABCD)`. The last inequality is adjacent-chain
  superadditivity; it can be proved by repeatedly using the endpoint-split
  inequality above. Again the hierarchy is simultaneously flat optimal.

These cases include common edges; no implicit matching-only assumption is
needed. The comparison partitions are allowed to be any deterministic
partitions. Only the selected flat optima need be contiguous.

## Review of the integrated draft

I subsequently read `localization_draft.md` in full. It streamlines the
classification above by contracting any shared deleted edge before the
case split. I checked the following potential failure points:

1. Contracting adjacent states into their original weighted mean leaves
   every other location distinct and preserves their order. For every
   contracted partition, including a noncontiguous one, lifting adds exactly
   the same constant `D(e)` to the total Jensen excess distortion. This is
   a Jensen aggregation identity, not a common-normalization assumption.
2. The contracted selected optima have deficits 2 and 1 on `N-1` atoms.
   They are globally optimal on the contracted source: every contracted
   competitor lifts to a feasible original competitor. One does not need
   every original partition to admit contraction.
3. The Phase10 quartet theorem applies with the selected contracted fine
   optimum, which merges a globally cheapest adjacent pair, and the selected
   coarse optimum. If its quartet contains the contracted atom, lifting
   needs five original states. If it does not, the original contracted pair
   must be counted separately, giving six rather than four states.
4. Aligning an equal-count component creates a shared edge with no change
   to either flat value. The partition remains contiguous.
5. Once shared edges and balanced components have been handled, every
   disconnected overlay having a mixed component has counts `(2,1)`,
   `(3,1)`, or `(1,2)`. A `(3,2)` component uses all edges and is the
   connected case. The remaining case has only monochromatic components.
   Thus the draft's Cases A–D exhaust all possibilities.
6. Every entry in the Case B table has `h` disjoint from the blue pair,
   and the other two red edges are disjoint from one another. These are
   exactly the two feasibility conditions required by the two comparisons.
7. In Case D, the minimum red pair need not be at a block endpoint.
   Splitting any left endpoint still saves at least its own endpoint-pair
   cost and hence at least the minimum `c`. The proof is valid as written.
8. After obtaining the small supporting set, both restricted flat values
   equal their original values: restriction gives one inequality and
   arbitrary-partition singleton extension gives the other. This establishes
   domination over all hierarchies without assuming hierarchy contiguity.

**Review conclusion:** no mathematical gap found in the six-state theorem
as stated in this draft. This is an internal analytical cross-check, not
formal verification or external priority certification. Any proposed
extension to general adjacent deficits must have its additional Monge or
discrete-convexity lemmas proved separately; the present proof does not use
or certify those claims.

## Separate review of the general adjacent-deficit extension

After the preceding review, I read `GENERAL_LOCALIZATION_PROOF.md` in full.
The additional lemmas are explicitly proved there; I checked their steps
independently instead of importing a presumed discrete-convexity theorem.

**Monge inequality.** For the weighted binary Jensen merge gap, increasing
the left mass increases the gap by derivative `B_phi(x,z) >= 0`, while
moving the left location farther left also increases it because
`a[phi'(x)-phi'(z)] <= 0`. Appending a nonempty left interval to a middle
interval does both. Jensen aggregation gives exactly the stated Monge
inequality with the stated orientation. This works for arbitrary positive
weights; it is not restricted to equally spaced or equal-weight sources.

**Convexity in the cell count.** In the path swap proof, the index exists
because at `i=k-2`, `q_k < N=p_(k-1)`. At the first such index, the previous
failure gives `p_i < q_(i+1)` (and the case `i=0` is immediate). Thus the
two old edges are nested with four endpoints in the required order. Both
replacement edges are nonempty, including if their right endpoints tie.
Counting each prefix, new edge, and exchanged suffix gives exactly `k`
edges for both new paths. All other old edge costs are redistributed once;
Monge bounds the sum of the two changed costs. The inequality
`2 V_k <= V_(k-1)+V_(k+1)` follows. Reversing the index gives nondecreasing
deficit increments. I found no missing convexity assumption.

**Allocation exchanges and ties.** The two deficit transfers are feasible:
`a_I>b_I` ensures the source component has a removable coarse deficit and
room for a fine deficit; `a_J<b_J` gives the complementary conditions.
The two global optimality inequalities and two local convexity inequalities
indeed form a cycle, so all are equalities. After the coarse exchange,
each new removed edge lies inside an old connected path component, hence
inside the old union `U`. If `U` strictly shrinks, the first selection
criterion improves, regardless of whether components split. If `U` is
unchanged, its components remain fixed and the second criterion drops by
exactly two. This resolves the main potential lexicographic ambiguity.

**Support count.** There is exactly one component with deficit-count
difference one; all others have difference zero. A balanced component with
different local edge sets can be aligned at equal cost and strictly shrink
`U`, contradicting the first selection criterion. On a balanced component
the common edges therefore form a whole connected interval. Its vertex
count is `a_C+1 <= 2 a_C`. The active component has at most `2 a_*-1`
union edges and `2 a_*` vertices. Summing yields the claimed `2r` bound.

**Conclusion of the separate check:** the general theorem is supported by
the written proof, not just by the special `r=3` classification. It gives
small-support flat optima and unrestricted hierarchy domination for adjacent
deficits `r,r-1`. It does not establish support-size sharpness, equality of
individual prices, or any result for nonadjacent deficits. The historical
flat scalar-Bregman contiguity fact is the only imported lemma and should
be stated or briefly reproved in the integrated theorem.

A short self-contained contiguity argument is available: keep the optimal
cell centroids fixed, assign every state to a centroid minimizing its
Bregman divergence, and then refit. Differences between two such divergences
are affine functions of the ordered scalar state. Thus nearest-centroid
regions may be chosen as intervals, with cost no larger than the optimum.
If this construction used fewer than the allowed number of nonempty cells,
strict splitting of distinct locations would contradict global optimality.
Weights multiply each state cost and do not alter its nearest-centroid
choice. Any tied or coincident centroids can be handled by this same
at-most-capacity argument.

## Boundaries and cautions

- The theorem supplies domination, not equality of the original price with
  the selected restriction's price.
- An external singleton contributes zero Jensen excess cost, but generally
  nonzero total Bayes log loss. The extension argument uses excess risk.
- This classification establishes a six-state upper reduction. It does not
  prove that six states are necessary or that five-state domination fails.
- In the queried deficit-3/2 notation, a four-state restriction has
  capacities 1 and 2 and its price is always 1.
- The equal-weight quadratic points `(0, 1.5, 2.5, 4, 5, 6.5)` are not an
  evident sharp-six witness. Their full price is bounded by `88/81` using
  `ABC|DE|F` and `A|BC|DE|F`. Deleting the second point creates a strong
  five-state conflict; this deletion must be checked before claiming that
  all proper restrictions have smaller price. This is an analytical warning,
  not a numerical certificate or completed sharpness classification.
