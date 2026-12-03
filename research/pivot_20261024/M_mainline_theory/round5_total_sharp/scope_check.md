# M5 independent adversarial scope check

Verdict: no blocking issue found in the four-cell merge lemma or its proposed total-risk application. This is a symbolic scope check of SEED_PROOF.md, not a re-audit of M4. No numerical run was performed.

## Edge cases in the entropy lemma

1. **Tiny, unnormalized aggregate masses.** The proof requires only each selected mass to be at least gamma and their combined mass to be at most one. In the left-tail case it correctly uses z>=gamma*x2, not z>=gamma. Thus log(M/z)<=L+s remains valid even when z is much smaller than gamma or M tends to zero. No renormalization is needed or silently performed.

2. **Subtraction direction.** From merged risk <=z(L+s+1) and old entropy H12>=zs, the Jensen gap is at most z(L+s+1)-H12<=z(L+1). Since z<=H12/s, this is at most (L+1)H12/s. Both substitutions have the correct direction; the entropy baseline is essential to the cancellation of s.

3. **Extreme polarized centroids.** If both left means approach zero, x2<=t selects the first pair and s can be arbitrarily large without weakening the result. If only the right means approach one, the reflected last pair applies. If neither test holds, ordering forces both middle means into [t,1-t]; hence a pair with a genuine entropy floor is available. A polarized four-cell configuration is included, rather than omitted.

4. **Tied centroids and thresholds.** Equal adjacent means have zero merge gap and are harmless. The proof itself permits non-strict order. Boundary values x2=t or 1-x3=t are assigned to a tail case. Interior centroids ensure s is finite and positive. Endpoint zero/one values, although outside the source model, could be handled by a zero-gap case or continuity; no such extension is needed for the theorem.

5. **Largest admissible gamma.** Six positive masses summing to one force gamma<=1/6. Thus L>=log 6>1, t<1/2, and log(L+1)>0 throughout the entire six-state domain, including gamma=1/6. There is no large-L restriction in the upper proof. Large L is needed only for the asymptotic conclusion and the accepted lower-family interface.

6. **Middle case.** On [t,1-t], binary entropy is at least h(t), so H2+H3>=(m2+m3)h(t). Bounding the gap by the merged risk and then by (m2+m3)log2 is safe because the removed entropies are nonnegative. Finally h(t)>=log(L+1)/(L+1), and log2<1, give the stated constant C. This step does not assume equal masses.

## Model and hierarchy checks

An arbitrary fine flat partition can have noncontiguous original cells. Their aggregate masses still obey the same floor gamma, and the sum of their aggregate entropies is exactly its **total** risk V=H0+F4. Ordering aggregate means does not change the cells or impose contiguity on the original source. Merging two whole fine cells therefore constructs an admissible coarse partition with risk V+J.

For six distinct original posterior values, a capacity-four flat optimum has four cells. To justify strict improvement from fewer cells, split the smallest posterior in a nonsingleton cell from the rest: the two resulting means differ, so strict concavity of h strictly lowers the risk. This makes the strictness argument explicit without assuming every possible split has unequal means.

The two candidate hierarchies are legitimate simultaneously at their two levels. Refining a coarse optimum decreases total risk; coarsening the selected fine optimum increases it by precisely the aggregate Jensen gap. With U>=V>0 and K=1+C, the comparison

    min{u, max(1,K/u)} <= sqrt(K),       u=U/V,

holds by splitting into u<=sqrt(K) and u>sqrt(K). Neither candidate requires an optimal partition at its other level. At-most capacities do not obstruct either construction, and exact capacities can also be attained in the fixed six-distinct-state model.

The accepted M4 lower input has minimum mass exactly gamma=e^-L and the same total-risk and deterministic hierarchy definition. It therefore supplies the needed lower bound for every sufficiently small gamma, without a subsequence or renormalization change. No M4 pair table or structural reduction is needed here. In particular, the unaccepted auxiliary overlap classification is not a dependency.

## Why three fine cells are different: a direct symbolic obstruction

The analogous cheap-merge statement with the same C=O(L/log L) is false for three cells. This fact can be checked independently of any prior hierarchy result.

Set w=e^-L, epsilon=w^2, a=(1-w)/2, and take three masses (a,w,a) with posterior means (epsilon,1/2,1-epsilon). Their total within-cell entropy is

    H=2a h(epsilon)+w log2 ~ w log2.

For either adjacent pair, its mass is a+w~1/2 and its small-label mass, after reflection if necessary, is a epsilon+w/2~w/2. The elementary small-centroid expansion gives merged risk ~(w/2)L. Its old entropy is O(w), so each adjacent merge gap is asymptotic to wL/2. Merging the two endpoints has gap tending to log2, which is larger. Consequently

    min pair gap / H ~ L/(2 log2),

which exceeds every fixed multiple of L/log L. The middle branch of the four-cell proof needs **two** internal means; three cells provide only one. Thus applying the four-cell theorem to a capacity-two/three hierarchy would be invalid. No contradiction with the previously accepted Phase4 order arises.

This three-cell example is only an obstruction to a generic merge lemma. Its three singleton cells trivially refine a two-cell optimum, so it is not itself a hierarchy-price lower example.

## One justified next question

In the same six-state binary Shannon model, require a single deterministic hierarchy to approximate the three flat total optima at capacities 3, 4, and 5 simultaneously. Determine whether its worst-source price remains of order sqrt(L/log L), or whether enforcing the third level introduces a larger order. The current two-level argument does not settle the compatibility of all three selected levels, while the accepted 3/4 lower bound still applies. This is a new multi-level compatibility question, not constant optimization or a rerun of the closed two-level proof. It was not investigated in this batch.

The coordinator's seed supplies the upper-proof idea; the present note checks its scope. Internal agreement does not establish external novelty or the optimal leading constant.
