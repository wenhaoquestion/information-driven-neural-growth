# Exact top-two-capacity reduction: proof notes

The strongest established statement is a factor-one, denominator-preserving restriction theorem. For any strictly convex scalar Jensen distortion on N ≥ 3 distinct ordered states with positive weights, the (N−2, N−1) deterministic hierarchy price is either 1 or is bounded by the unrestricted (2,3) price of four consecutive original states. The original masses are retained. Both flat distortion denominators of this restricted quartet equal the original flat denominators exactly.

The standalone candidate is `top_two_quartet_reduction.tex`. Its new reduction proof needs no polynomial assumption. Its polynomial section reproduces the inherited Phase9 weighted quartet upper argument and labels that provenance explicitly.

## Complete case table

Let e be any cheapest adjacent pair, q = OPT_(N−1), and let P be any contiguous OPT_(N−2), of cost F. Such a P has either one triple T = ABC, or two disjoint adjacent pairs f,h.

| Form of P | Position of e | Compatible coarse optimum or obstruction |
| --- | --- | --- |
| Triple ABC | e lies inside ABC | Keep P; its triple contains the fine pair. |
| Triple ABC | e is disjoint from ABC | Merge e and AB: q + D(AB) ≤ D(BC) + D(AB) ≤ F. |
| Triple ABC | e meets only A | Merge e and BC: q + D(BC) ≤ D(AB) + D(BC) ≤ F. |
| Triple ABC | e meets only C | Merge e and AB: q + D(AB) ≤ D(BC) + D(AB) ≤ F. |
| Two pairs f,h | e equals a coarse pair | Keep P. |
| Two pairs f,h | e is disjoint from f | Merge e and f: q + D(f) ≤ D(h) + D(f) = F. This includes disjointness from both. |
| Two pairs AB,CD | e meets both | Necessarily four consecutive states, e = BC. This is the only unrepaired case. |

Every new coarse partition in the table uses two disjoint pairs and hence exactly N−2 cells. Its cost is at most F, so global flat optimality forces equality. Its fine level consists of e and all other states as singletons and costs q. Thus all repaired cases have price exactly 1.

## Why the triple inequality is valid

The required inequality is D(ABC) ≥ D(AB) + D(BC), with the original masses used in all three costs. Cell-merge Jensen identities for each hinge give K_ABC ≥ K_AB and K_ABC ≥ K_BC pointwise. The two adjacent pair kernels have disjoint open supports, so K_ABC ≥ K_AB + K_BC. Integration against nonnegative curvature proves the inequality. It is not inferred from individual cost monotonicity alone, which would be insufficient to prove the sum bound.

## Flat denominators and noncontiguous hierarchies

In the bridge case S = {A,B,C,D}, the local partitions BC|A|D and AB|CD have costs q and F. Any cheaper local flat partition, even if noncontiguous, would extend by outsider singletons to a cheaper global flat partition at the corresponding capacity. Therefore local OPT3 = q and local OPT2 = F. Extend any local hierarchy by those same outsider singletons at both levels. Refinement, costs, and ratios are preserved. This proves rho_N ≤ rho_4(S) even when the optimal local or global hierarchy uses noncontiguous cells. No theorem asserting existence of contiguous optimal hierarchies is used.

## Normalization and boundaries

- All costs in the restriction proof use original masses; their restricted total is allowed to be less than one.
- To invoke a theorem stated for probabilities, one may divide all four weights by their single common total. This scales all costs and both denominators equally. Individual cells and selected triples must not be conditionally normalized.
- Strict convexity makes every nonsingleton cell positive. Distinct states and positive masses imply OPT_(N−2), OPT_(N−1) > 0. A nonnegative nonzero polynomial is positive somewhere in every nonempty interval, so its twice-antiderivative is strictly convex even with isolated curvature zeros.
- N = 3 has price 1 because the one-cell coarse partition coarsens any fine partition. N = 2 would ask for capacity zero and is excluded.
- Ties are harmless: choose any cheapest adjacent pair and any contiguous optimal coarse partition. If price > 1, every such choice must be a bridge configuration.
- Degrees r = 0 or 1 remain covered by the combinatorial reduction. The explicit expression 1936 r²/(log r)² is only stated for r ≥ 2, as in Phase9.

## Exact statements and statements deliberately not claimed

For each fixed generator, the supremum over all N ≥ 3 equals its weighted quartet supremum. The upper direction is the reduction and the lower direction is inclusion of N = 4. This remains true after taking a supremum over a degree class.

“Exact” refers to factor-one domination and exact denominator preservation. It does not by itself show equality of an individual global price with the chosen quartet price. It also does not prove equality of envelopes for each fixed N > 4; that needs a separate embedding or padding argument owned by the sibling research agent.

The independent review supplies a simple strictness example: phi(x) = x², equal unnormalized weights, locations (0,25,42,67,250,281). The first four states have q = 289/2, F = 625, and quartet price 2678/1875. Appending the last two states leaves the same global flat denominators but yields a global price of 1, since the appended pair costs 961/2 = F−q and can be merged after the middle fine pair. Divide locations by 281 and use masses 1/6 to meet the usual domain and probability normalization. The review gives the exact calculations; the root has independently found strictness with a global price greater than 1 as well.

The deterministic degree upper bound also upper-bounds stochastic hierarchy prices by feasibility inclusion. The deterministic restriction theorem does not identify the all-size stochastic envelope with the stochastic quartet envelope. The inherited stochastic lower witness at N = 4 and deterministic uniform upper nevertheless give sharp order for the supremum over all sizes.

## Inherited ingredients and novelty boundary

- Classical: scalar Bregman centroid identity; nearest-center contiguous flat optimum; Markov inequality; Chebyshev exterior growth; convex hinge representation.
- Already present in Phase9: positive-weight triple kernel comparison; middle-pair conflict in a quartet; mass-directed triple selection and weighted polynomial peak argument; constant 1936; matching lower witnesses.
- New candidate: deficit-two classification plus pair exchanges reduces all N at (N−2,N−1) to a consecutive original quartet with exactly the global flat denominators; no multiplicative loss.
- No claim about arbitrary capacity pairs, all-capacity hierarchies, algorithmic learning, best numerical constants, or historical priority.

## Review status

The root researcher and the adversarial sibling independently reported reaching the same factor-one reduction. A delegated mathematical reviewer independently checked the triple comparison, exact denominator argument, and lifting of arbitrary noncontiguous hierarchies. The reviewer also checked the strictness example by in-memory exact partition enumeration, recorded in `INDEPENDENT_QUARTET_REDUCTION_REVIEW.md`. These are internal proof checks, not external peer review or formal verification. No numerical experiment is needed by the theorem. No code files, training, package installation, or source-project changes were produced by this upper-bound subtask.

The standalone TeX was compiled with the installed pdfLaTeX. The final seven-page PDF builds successfully with resolved references and no LaTeX warnings or overfull boxes. Build products were kept in the same authorized `research/upper` directory.
