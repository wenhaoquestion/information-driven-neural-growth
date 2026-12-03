# Original minimality and robustness proposition

Target: `F01-main-prop-robust`, `phase4/publication/finite/manuscript/main.tex`, lines 573–596. Status: design and an uncompiled minimality draft only. This is not a completed source proposition.

## Exact required clauses

1. Four is the least source cardinality admitting deterministic hierarchy factor greater than one.
2. Two is the least nontrivial target cardinality.
3. For every finite real threshold M, a nonempty open set of full-support four-by-two joint laws has both actual deterministic and actual stochastic hierarchy prices greater than M.

The third clause is openness in the probability simplex, not in ambient eight-dimensional Euclidean space. The source's full-support laws form a relatively open subset of that simplex. The source-state masses are variable; no symmetry, fixed weights, or prescribed posterior shape may be imposed on the neighborhood.

## Minimality draft

`Project.SmallSourceHierarchy` proves at the finite partition level that every real-valued cost on at most three states admits one complete hierarchy attaining all flat optima. Only the three-state middle level can be nontrivial; top and discrete partitions are uniquely determined by cell count. This is stronger than the needed conditional-entropy assertion and then specialized to the actual cell entropy-mass sum. No optimal partition is supplied as a premise: it is selected by the attained finite minimum. The draft also shows that every entropy-mass vector on a one-state target has zero entropy, including zero mass.

This draft has not been compiled. Its generic refinement/count lemma must be checked, along with the extreme-level uniqueness and the exact real-risk specialization. The larger four-state example will be supplied by the previously frozen rare-source price limit, not by a new assumed divergent family.

## Open-neighborhood route

Use a joint table J : Fin 4 × Fin 2 → real, with each coordinate strictly positive and total sum one. Construct p(i)=sum_y J(i,y) and P_i(y)=J(i,y)/p(i); derive positivity and normalization. This gives an actual `SourceMassEnvelope.Source` with target size two, once positivity of its two relevant flat benchmarks is established. All relevant risk functions must be connected to this constructed joint table.

For a fixed finite partition Q, each output joint vector is the sum of J over a nonempty cell. Every coordinate and total mass is positive at the reference law. Thus its entropy contribution is continuous near that law. The finite sums give continuous actual partition risks. The actual flat benchmark is a finite minimum over the full level set, hence continuous. Reference positivity supplies a neighborhood where both benchmark denominators stay positive. It follows that every normalized hierarchy coordinate is continuous there.

There are finitely many complete four-state hierarchies and only two relevant coordinates. Intersect the finitely many neighborhoods on which each coordinate changes by less than one. Every hierarchy-distribution expectation then changes by at most one, since its nonnegative weights sum to one. This proves a bound uniform over all distributions, without assuming that a mixture minimizer varies continuously and without invoking an infinite-channel uniform-continuity claim.

Choose a rare-family parameter for which the existing exact mixed-hierarchy value exceeds M+2. Such a parameter follows from the positive normalized mixed-price limit and sqrt(L) tending to infinity. At every joint law in the constructed neighborhood and for every distribution on complete hierarchies, the maximum of the two expected ratios is at least the reference mixed value minus one, hence greater than M+1.

For arbitrary row-stochastic channels K : Fin4 to Fin3 and G : Fin3 to Fin2, use the already constructed independent random-function tables and `tableHierarchy`. Reapply `random_function_risk_bounds` and `tableHierarchy_risk` to the new joint law's derived p and P. Their pushforward is a legal distribution on complete hierarchies and its expected ratios do not exceed the two actual channel ratios. Consequently every channel pair has objective at least a common number greater than M+1; taking the actual nonempty infimum preserves this strict margin. The deterministic price is at least the stochastic price by the previously proved actual hierarchy-to-channel construction.

The retained margin is essential: a pointwise strict inequality greater than M alone would not justify a strict inequality for an infimum.

## Boundaries

No full original credit until the two minimum-cardinality clauses and the joint-law open-neighborhood result are composed. No assertion about neural parameter perturbations, stochastic optimizers at finite L, uniformity in an L-dependent channel parameter, or a globally fixed posterior lower bound is intended.
