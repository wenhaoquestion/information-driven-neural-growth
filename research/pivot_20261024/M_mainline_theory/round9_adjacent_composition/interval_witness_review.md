# Independent check of the adjacent interval-witness reduction

M9, 2026-10-25. Reviewed interval_witness.md as a new argument, using the accepted M7 cheapest-aggregate-pair adjacency interface without re-auditing that older proof. No numerical computation was used. No mathematical blocker was found.

The following points were checked independently.

1. **The preliminary coarse replacement is valid.** At exact capacities k and k+1, the coarse partition differs from the fixed fine partition by exactly one merge. Since its coefficient lambda is positive, choosing a cheapest aggregate merge cannot increase the weighted objective. An adjacent cheapest merge therefore orders the parent reports along the sorted fine reports. This is the particular place where the adjacent-capacity hypothesis is essential.

2. **The frozen assignment slopes have the right order and sign.** With ell_j(t)=c_j−beta_j t and beta_j=lambda logit(a_parent(j))+mu logit(q_j), both component report sequences are nondecreasing, so beta_j is nondecreasing. For i<j with different slopes, ell_i−ell_j is increasing. A larger leaf index cannot be strictly preferred at a smaller original posterior and a smaller leaf index strictly preferred at a larger posterior. Thus minimum-cost assignments can be chosen in nondecreasing leaf order. The original masses are positive scalar multipliers of each atom's candidate losses and do not affect this conclusion.

3. **Equal slopes and empty cells are harmless.** Equal beta values force both report increments to vanish, because both coefficients are positive and both increments nonnegative. The corresponding affine losses are identical. Choosing a consistent representative may empty cells, but the result is still an admissible at-most hierarchy. Ordered parent leaf ranges remain consecutive after empty leaves and empty parents are discarded.

4. **Reassignment and refitting control the actual objective.** The original leaf was available for every reassigned atom, so the frozen loss cannot increase. Refitting each fine report and each parent report independently to its actual new mean reduces its weighted expected log loss. The union of the assigned leaves defines that parent's original-atom set, so these two report optimizations are compatible and recover exactly the two Shannon total risks. No excess-risk substitution or randomized atom splitting occurs.

5. **Interval-preserving exactification is available.** Once both levels are intervals, split fine intervals along original atom boundaries, retaining their parents, until there are k+1 fine cells. Then split parent intervals along entire fine cells until there are k parents. If the parent count is below k, at least one parent contains two fine cells because the fine count is k+1. Every step is feasible for six atoms and k<=4, preserves intervals and ancestry, and cannot increase risk. Starting from a global weighted-sum minimum therefore produces another global minimum.

6. **The minimax factor is exactly the justified consequence.** Choosing lambda=1/U_k and mu=1/U_{k+1}, an unrestricted adjacent minimax witness has normalized sum at most 2 tau_{k,k+1}. A jointly contiguous minimizer of that sum has each nonnegative normalized component at most the same sum. This proves tau_int<=2 tau without assuming that a minimax Pareto point is supported by a weighted sum.

The review does not establish exact minimax intervalization, does not intervalize a full four-level hierarchy, and does not join different adjacent witnesses at their shared middle layers. Those limitations are stated correctly in the reviewed note. The M9 sourcewise constant-versus-divergence question remains open after this reduction.
