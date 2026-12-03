# Independent lower-embedding review

The far-anchor candidate was proposed by the adversarial parent and independently derived and checked by `lower_embedding_check`. The parent then re-read the complete written proof against the Phase 9 endpoint construction. No blocking issue was found.

The decisive feature is global, not local: the Phase 9 squared-Chebyshev curvature satisfies `g_n≥b=d_n²` on the entire real line. The source is first constructed in an auxiliary real coordinate and only then converted to legal posterior coordinates. Its masses already sum to one.

With half the mass on the original quartet and half equally on `m=N−4` anchors, set `μ=min(b/2,1/(2m))` and `L=2/sqrt(bμ)`. Anchors at `−L,…,−mL` have positive masses and every pair touching an anchor has gap at least `L`. Subtracting `b x²/2` from the generator proves the pair bound `D≥bμL²/4=1`. This works simultaneously for every finite `N`, without an `N`-dependent degree threshold.

The exact top-capacity enumeration covers noncontiguous hierarchies. A hierarchy can be refined first at its fine level and then at its coarse level, keeping nesting. The fine level then merges one pair. A pair other than the core middle pair costs at least the inherited outer-pair cost. If the fine pair is the middle pair, the next merge either induces one of the three original quartet coarsenings or touches an anchor. Cell cost dominates any contained pair cost by Jensen decomposition with the original weights.

The affine map sends the entire auxiliary hull into `[1/4,3/4]`. Its inverse on the full report interval is larger than the source hull, so the maximum curvature is explicitly taken on that larger interval. Dividing by the square slope times that maximum makes curvature lie in `(0,1]`, preserves degree, and scales all deterministic and stochastic distortions by one common factor. The displayed integral losses prove global `[0,1/2]` boundedness without a symmetry assumption.

The final statement has absolute constants and an absolute large-degree threshold, uniformly in every `N≥4`. Witness coordinates, weights, and normalization are allowed to depend on `N` and degree; there is no uniform minimum gap or mass. The normalized fine and coarse optimum upper bounds are explicitly recorded and vanish, even uniformly in `N`. The raw anchor penalty does not survive as a positive absolute-risk penalty.

The weaker fixed-location anchor proof remains a valid alternate derivation, but its degree threshold depends on `N`. It should not be confused with the stronger far-anchor theorem or used as the final main construction.
