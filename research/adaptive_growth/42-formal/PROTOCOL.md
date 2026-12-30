# When does the identity of the next measurement matter?

[Issue #42](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/42) · [Earlier decision and normalization](../27-formal/PROTOCOL.md)

## Domain and falsifier

Minimize **the number of distinct feasible gain vectors** over every finite dimension n ≥ 1, common integer width w ≥ 1, vector of nonnegative integer fees and signed integer threshold T. The known support is a nonempty proper subset of {0,…,w}ⁿ. Each marginal must attain every value from 0 to w. Dependence, including equality between named coordinates, is allowed. The objective does not minimize dimension. No probability law.

A complete vector is fixed before play. Each paid query discloses one unread coordinate exactly. For S the sum of **all** coordinates, keeping incurs max(S−T,0) and editing incurs max(T−S,0). Minimize the maximum over feasible vectors of the sum of fees paid on that vector's path and its terminal regret. Both deterministic players know the same support, fees and T. Either can stop before buying or after any reply and choose the better action for the remaining uncertainty. The fixed player commits to a permutation before replies, then can only stop or buy its next entry. The adaptive player can choose any unread entry. Prefer keeping on a terminal minimax tie, stopping on a tie with continuing, then earlier coordinates or lexicographically earlier orders. Report value ties.

Conjecture a minimum of four. Seek a uniform proof for at most three worlds by asking how many replies can leave more than one feasible world. A smaller separation refutes minimality. A stopping order matching adaptive cost on a proposed witness defeats selection advantage there. A failed implication or kernel check prevents certification of that claim.

## Frozen checks

1. For m = 1, 2, 3, 4, use the four rows ABC = 001, 011, 100, 101. Concatenate 2m copies of the triple as distinct binary coordinates. Charge one per query and set T = 3m. Test predicted adaptive and fixed values min(m,2) and min(m,3), respectively. Candidate adaptive policy reads A, then B on zero and C on one. Candidate fixed order starts ABC. Check small-margin ties and whether stopping without buying also matches the best fixed value. Test all nonempty proper subsets of the four rows as lower-bound controls, retaining even those with a constant column.
2. Reconstruct the [released 19 worlds and 343-world product](../27-formal/README.md) at w = 6, n = 3, T = 9 and unit fees. Evaluate all orders with stopping, including on the restricted support where the previous comparator was a fixed subset.
3. Use Lean 4.34.1 with warnings as errors, axiom reports and kernel replay. Target the general support floor and the m = 3 separation. Independently check exact bills in Python from complete synthetic worlds, allowing every stop, terminal action and legal next query. Any reductions of the order space must preserve the optimum with proof. Cross-check the small public m = 3 arithmetic separately if available. No other data or empirical claims.

[Theorem 1 of Nielsen, Rohwedder and Schewior](https://arxiv.org/pdf/2507.05877#page=2) motivates the order comparator. Separate their independent bits, expected costs and compulsory exact evaluation from the present worst-case decision allowing regret.
