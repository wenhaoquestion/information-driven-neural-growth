# Static review of the M1 enumeration

Reviewer: `m1_overlay_classification`, 2026-10-25. Read `check.py` without
running it or any numerical process. This is a source-level coverage check;
it does not certify any floating-point outcome.

## All deterministic hierarchy candidates are covered

At coarse deficit three, the nonsingleton cell sizes must be exactly one
of `(4)`, `(3,2)`, `(2,2,2)`: each cell of size `s` contributes `s-1` to
the deficit. `coarse_parts` generates precisely these possibilities on
all subsets of the source indices. It does not impose contiguity.

For the three-pair case, choosing the smallest vertex's partner, then the
smallest remaining vertex's partner, then the forced last pair enumerates
each perfect matching on the chosen six vertices once. The triple-plus-pair
case has distinguished block sizes, so it has no ordering ambiguity.
The remaining states are implicit singletons with zero excess cost.

For a cell of size `s=2,3,4`, `splits[m]` enumerates every nonempty subset
of all vertices except the first. That subset is the left part, and its
complement includes the first vertex. Thus every unordered nontrivial
binary split appears exactly once; both children may be noncontiguous.

A refinement between exact coarse and fine capacities differing by one
must split exactly one coarse cell into two. For a fixed coarse partition,
the best fine cost is therefore its cost minus the greatest available
split gain. The calculation `f=c-max(gain)` implements exactly this
minimization. It does not assume that the best hierarchy is contiguous.

Minimizing `f` over all coarse candidates yields the unrestricted flat
fine optimum as well: every fine partition has at least two cells for
the tested `N>=4` and can be coarsened once. That coarsening has deficit
three and is among the enumerated coarse shapes. Every fine partition
therefore appears in at least one enumerated hierarchy. Minimizing `c`
similarly yields the unrestricted coarse flat optimum.

The separate contiguous-fine check is only a diagnostic of the known
flat contiguity theorem; it does not restrict the hierarchy optimization.
The Bell-partition comparison in smoke mode independently checks the
coarse shape enumeration for `N=4,5,6`.

## At-most capacities reduce to the exact enumeration

Start with any feasible hierarchy `Q` refining `P`, with
`|P|<=N-3` and `|Q|<=N-2`. First split cells of `Q` inside their existing
coarse cells until `|Q|=N-2`. Refinement cannot increase Jensen excess
distortion and keeps the relation to `P`. Then, if necessary, split cells
of `P` into unions of the fine cells until `|P|=N-3`. This is possible
because the fine partition has one more cell than the desired coarse
count. Again distortion cannot increase and refinement is retained.
Thus the exact-capacity search is sufficient for the at-most-capacity
minimax objective, with the same flat denominators.

## Subsets, costs, and execution boundaries

The subset rows use original global bit masks and the same cell-cost
table, so every subset retains the original individual masses. Omitted
points contribute no excess cost. Each subset's coarse/fine deficits
remain three/two, as required. `calc` minimizes each subset's own flat
denominators before forming its hierarchy price.

The cost formula is the Bernoulli KL expression for the Shannon Jensen
gap. Its use avoids subtracting two large entropy terms, but no floating
evaluation is a rigorous interval certificate. Strict comparisons between
the full-source and subset prices still require the separate exact or
controlled-error certificate.

The file sets thread environment variables before importing NumPy, checks
the three STOP locations and active task, and takes the shared nonblocking
lock before numerical work. Source and protocol hashes, failures, and
elapsed time are recorded. The time cutoff is checked between cases,
so the final wall time, rather than the cutoff parameter alone, must be
used to verify the budget. No execution or output verification was
performed by this reviewer.

## Static audit of `certify_sharpness.py`

I subsequently read the independent certificate source and the saved
certificate's summary fields. I did not rerun the program or independently
recompute all its saved rows.

The recursive `partitions` generator is complete by induction. Every
partition of the input is determined uniquely by its restriction after
removing the first element, together with whether the first element forms
a singleton or belongs to exactly one of the remaining blocks. The generator
enumerates these mutually exclusive possibilities. Arbitrary blocks are
allowed, so no contiguity restriction enters this certificate.

For each subset, the source forms every partition with the exact two cell
counts, then compares every pair using the literal set-containment refinement
predicate. This is an independent direct Bell-partition implementation of
the hierarchy search, rather than a reuse of the specialized deficit-shape
optimizer in `check.py`. The earlier at-most-to-exact argument applies.

Coordinates are constructed as `Fraction` objects. Means, squared deviations,
cell costs, flat minima, hierarchy scores, and all final comparisons remain
exact rational arithmetic. Decimal floating point is used for elapsed time,
not for the certificate's mathematics. The quadratic cost is exactly the
Jensen cost for `phi(z)=z^2` and unit masses.

The reported count of 945 compatible hierarchy pairs agrees with an
independent symbolic count: each four-state subset has 7 pairs; each
five-state subset has `5*7 + 10*4 = 75`; the full six-state source has
`15*7 + 60*4 + 15*3 = 390`. Across 15, 6, and 1 subsets respectively,
the total is `105+450+390=945`.

The translation to Shannon is also rigorous without evaluating logarithms.
All translated locations lie in `[953/2000,1047/2000]`, so

`4 <= phi''(t) <= 4 * (1000000/997791)`.

Thus every cell Jensen cost, every partition cost, and every flat optimum
lie between the same scaled quadratic quantity and `kappa` times that
quantity, with `kappa=1000000/997791`. The common affine coordinate scale
cancels in ratios. For every subset `S`,

`rho_quad(S)/kappa <= rho_Shannon(S) <= kappa*rho_quad(S)`.

Consequently the exact full quadratic price `400/289` and proper-subset
maximum `3538/2741` yield the stored full Shannon lower bound
`997791/722500` and proper-subset upper bound
`3538000000/2734945131`. Their stored positive rational difference certifies
that this six-state Shannon source has a strictly larger price than every
four- or five-state original-mass restriction. It establishes necessity of
six for the pointwise price-domination theorem, rather than merely necessity
for exact flat-denominator preservation.

**Audit conclusion:** no coverage, arithmetic, or curvature-transfer defect
found in this certificate source. The saved `certified` status and 945-row
coverage were read; execution was performed by the parent, not by this
reviewer. This remains an internal implementation and proof audit, not a
formal proof assistant certificate.
