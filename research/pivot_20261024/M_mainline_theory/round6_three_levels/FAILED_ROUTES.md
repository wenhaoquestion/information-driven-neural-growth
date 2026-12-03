# M6: failed and insufficient inference routes

All failures below are analytic. No numerical trials or parameter sweeps occurred.

## 1. Insisting on an exact flat-four middle partition

The proposed strengthening was: some flat4 optimum Q has best coarse merge increment Delta(Q)<=c C U5 for a universal constant c. That estimate would have closed the desired upper order using the available complete-chain strategies.

It is false. The single family in merge_increment_counterexample.md has a unique flat4 Q and Delta(Q)/(C U5)~logL/[4(2+2log2)] tending to infinity. Its full three-level price is nonetheless at most 8/3+o(1) by changing Q to a constant-factor middle approximation. Thus the precise failed assumption is the preservation of exact middle optimality; this is not evidence against a uniform sqrtC hierarchy upper bound.

## 2. Choosing an arbitrary cheap pair without coarse compatibility

M5 applied to the four original singleton atoms outside a cheapest pair finds another inexpensive disjoint pair. That pair need not lie in one cell of an independently chosen coarse partition, so the observation alone does not build a three-level chain. The proved baseline-sensitive lemma fixes this by selecting two of the four singleton atoms in one threshold group; the same grouping then supplies the coarse partition.

## 3. A central cheap pair as an immediate two-conflict lower mechanism

Exploratory symbolic reasoning placed the cheapest pair near the posterior midpoint and assigned its two members to opposite buffers in a candidate fine4 optimum. A lower argument based solely on those separate pairs missed admissible triple cells that retain the central pair and attach both central states to one buffer. Such a triple can serve as the middle level, with a compatible coarse merge. Buffer entropy also cannot be dropped when making buffer-to-anchor costs large. No complete source lower bound was claimed from this exploratory route.

## 4. A cheap cross-threshold merge

Five centroids can supply a cheap merge by a same-half entropy argument, but that merge may cross the three threshold groups. The original threshold partition then need not coarsen the chosen four-cell partition. The proved three-cells-in-one-group lemma deliberately chooses its first merge within the group. It does not cover the remaining 221/212/122 group patterns; those cases require an additional compatibility argument.

## 5. Unquantified exchange or padding

An exchange showing that flat4 and flat5 can be nested does not ensure that the resulting middle partition refines a selected flat3 partition. Likewise, best refinements of a fixed coarse partition need not approximate the global fine optima. Neither fact permits stitching two independent two-level hierarchies. Extra singleton states are not assumed harmless, and no padding inference from an old lower example is used.

## 6. What the partial bounds do not establish

The coordinator's K^(2/3) upper bound and this batch's conditional sqrtK bounds do not prove the uniform exponent 1/2. Conversely, failure of the exact-middle strengthening does not provide an exponent above 1/2. The only general lower input remains the accepted M4 3/4 lower, inherited by restriction of any three-level chain.
