# Joint interval witnesses for each adjacent problem, within factor two

P09-M9-ADJACENT-COMPOSITION, 2026-10-25. This is a new reduction for the
current composition question. It does not assert that an optimal complete
four-level hierarchy is contiguous. All masses remain on their original
scale and all risks are Shannon TOTAL risks.

## 1. Statement

Order the six distinct posterior means as t1<...<t6. For k=2,3,4 and
positive numbers lambda,mu, consider the adjacent objective

\[
\min_{Q\preceq P,\ |P|\le k,\ |Q|\le k+1}
\{\lambda R(P)+\mu R(Q)\}.
\tag{1}
\]

**Lemma.** A minimizer of (1) can be selected with both P and Q contiguous
in the original posterior order. Both can have their exact capacities.

Consequently, writing tau_adj_int for the adjacent minimax price when BOTH
levels must be contiguous,

\[
\boxed{\tau_{k,k+1}\le\tau_{k,k+1}^{\rm int}
\le 2\tau_{k,k+1}.}\tag{2}
\]

In particular the three adjacent witnesses in M9 can each be chosen
jointly contiguous at threshold 2T, where T is defined using unrestricted
noncontiguous hierarchies. They may still be different witnesses at their
shared capacities. Equation (2) alone does not connect them.

## 2. Exact capacities and a best coarse merge

There are finitely many partitions, so (1) attains a minimum. An at-most
adjacent chain can be converted to exact capacities without increasing
either risk: first refine Q to k+1 cells; then group its whole cells within
the original P-cells to obtain k coarse cells. Every new partition refines
its old counterpart. The construction in threshold_sets.md gives the
same statement for a full chain.

Start with an exact minimizer of (1). Its coarse partition is obtained
from its k+1 fine cells by merging exactly one pair. Since lambda>0,
replace that merge by a globally cheapest pair merge among the fixed fine
aggregate cells. This cannot increase the objective and therefore gives
another minimizer.

Use the accepted scalar Bernoulli pair-merge interface from M7: among
aggregate cells ordered by their posterior means, a cheapest pair can be
selected adjacent, even with unequal masses. If two means coincide, their
zero-gap pair can be placed adjacent by ordering ties. Thus choose an order
of the fine cells with nondecreasing means q_j such that the selected
coarse merge joins j0,j0+1. The coarse groups are consecutive in this
fine-cell order. Their means a_parent(j) are nondecreasing across j;
the merged pair has a mean between its two constituent means.

This ordering is currently an ordering of fine aggregate reports, not yet
a claim that their original atom sets are contiguous.

## 3. Reassignment to ordered affine report costs

Freeze every fine report q_j and coarse report a_parent(j). For an original
atom with posterior t, assigning it to leaf j incurs weighted expected
log loss

\[
\ell_j(t)=\lambda\,\mathrm{CE}(t,a_{\mathrm{parent}(j)})
+\mu\,\mathrm{CE}(t,q_j),
\]

where CE(t,q)=-t log q-(1-t)log(1-q). Write this affine function as

\[
\ell_j(t)=c_j-\beta_j t,
\qquad
\beta_j=\lambda\operatorname{logit}(a_{\mathrm{parent}(j)})
+\mu\operatorname{logit}(q_j).
\tag{3}
\]

Both report sequences in (3) are nondecreasing. Since logit is increasing
and both weights are positive, beta_j is nondecreasing.

For fixed reports, assign each original atom to a leaf attaining the
smallest value of ell_j(t). The positive atom mass multiplies every
candidate cost for that atom, so it does not affect the minimizer. If
beta_i<beta_j, the difference ell_i(t)-ell_j(t) is increasing in t. Thus
the minimizing leaf indices can be selected nondecreasing as t increases:
the lower envelope of the ordered affine functions gives consecutive
intervals, possibly empty, for its leaves.

Ties cause no obstruction. If beta_i=beta_j with i<j, the two nonnegative
report increments in (3) must both be zero; the corresponding coarse and
fine reports agree and the affine functions are identical. Use a fixed
one of identical lines, leaving the other leaves empty if necessary.
For distinct slopes an equality at one t can be resolved consistently
with the order. The six original t values are distinct.

Every nonempty fine cell after this reassignment is therefore contiguous
in the original atom order. Each parent is a consecutive collection of
the ordered leaves, so its union is also contiguous, with empty leaves
ignored. Counts may decrease but remain at most k+1 and k.

The frozen-report objective has not increased: every atom chose a minimum
from a set that included its original assignment. Now optimize each
nonempty report to the actual mean of its newly assigned cell. The mean
minimizes expected log loss separately at each level. The resulting
Shannon-risk objective is no larger than the frozen-report objective.
It is an admissible at-most hierarchy, so global minimality of the starting
value implies that this jointly contiguous hierarchy also attains (1).

## 4. Restore exact capacities while retaining intervals

If fewer than k+1 fine cells remain, split contiguous fine cells along
original atom boundaries until there are exactly k+1. Six atoms suffice
because k+1<=5. Keep the parent assignments of each split cell; the fine
risk decreases and the parent risk is unchanged.

If fewer than k parent cells remain, split parents along whole consecutive
fine cells until there are exactly k. At each step some parent contains
at least two fine cells because the current parent count is below k and
the fine count is k+1. The new parent cells remain contiguous and the
parent risk decreases. The fine partition is unchanged.

The resulting hierarchy is jointly contiguous and exact, with no larger
objective. This proves the lemma, including empty-cell and equal-report
cases. No stochastic reassignment or atom splitting is used.

## 5. Minimax consequence and its precise limitation

Take lambda=1/U_k and mu=1/U_{k+1}, which are positive because the original
posterior means are interior. An unrestricted adjacent minimax optimizer
has each ratio at most tau_{k,k+1}, hence its normalized sum is at most
2 tau_{k,k+1}. The lemma supplies a jointly contiguous hierarchy with
normalized sum no larger. Each of its two nonnegative ratios is bounded
by that sum, proving (2).

This argument deliberately uses a positive weighted SUM. It does not
assume that an arbitrary minimax Pareto point is supported by a weighted
sum, and it does not claim exact minimax intervalization. The factor two
is sufficient for any source-independent-constant composition theorem.

Nor can the same proof be applied to the complete 2/3/4/5 objective without
another argument. For an adjacent pair, the parent operation is exactly
ONE merge, which can be made adjacent in the order of fine reports.
Several successive parent operations are coupled; their jointly optimal
order is not furnished by the cheapest-pair fact. Thus the final full-chain
search and any full-chain lower bound must still permit noncontiguous
partitions. What is now lawful is to take all three separate adjacent
witnesses contiguous, each at threshold 2T.

Independent finite analytic check: the coarse-refinement subtask checked
the ordered reports, identical slopes, empty leaves, interval-preserving
exactification, and normalized-sum implication. No blocker was found.
No numerical computation, old-certificate rerun, or external originality
claim is used in this note.
