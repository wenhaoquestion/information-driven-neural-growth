# Can randomizing a measurement order replace adaptive selection?

[Issue #55](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/55) · [Earlier deterministic game](../42-formal/README.md)

## Timing, cost and falsifier

Both players know a finite support of binary rows, every column nonconstant and all columns distinct, and the same integer threshold T. Nature fixes one complete row before the player's private coins. Each exact disclosure of an unread entry costs 1. Each player may stop immediately or at any later history and randomize the terminal action. Keeping incurs max(S−T,0), editing max(T−S,0), where S counts every one in the row including unread entries. The bill is paid queries plus this regret on the same path. Minimize the maximum over rows of the expected bill.

The fixed player may mix arbitrarily over permutations before replies, then buy only the next listed entry or stop. The adaptive player may choose any unread entry. All random decisions may share a seed. No restriction on computation. Ties are reported. In deterministic value calculations prefer stopping, then keeping among terminal ties and earlier columns among query ties. Explicit mixtures may use either tied action.

Test whether the optimal fixed bill F divided by the optimal adaptive bill A diverges with A positive. An admissible mixture undercutting the claimed lower bound, a constant upper bound on this family's ratios, invalid columns or a faulty sum defeats the proposed certificate. A bad row chosen separately after seeing each permutation is insufficient. Preserve ties and failed checks. Use public mathematics, released results and fresh synthetic integers only.

## Candidate family

For d ≥ 3 put n = 2^d. The 2n rows are (i,b) for addresses 0 ≤ i < n and bits b. Include each address bit and its complement. For each target j, use tags t = 0,…,M−1 with M = 2n. Write the d+1 low-to-high bits of t at the first d+1 addresses other than j in increasing order. Fill all other off-target addresses with zeros. For each tag include two columns. At j both equal b. Elsewhere one reads the assigned bit and one its complement. Set T = d + nM. Check that the margin is M on every row and that all columns are distinct. Also test M = 1, 2 with unchanged code length as small-margin controls and with T adjusted by the same formula.

## Predictions and checks

- Try to prove F ≥ (n+1)/2 by charging the first opportunity to separate each pair under the same uniform average over rows, including the option to stop and risk an error. Target a Lean 4.34.1 kernel check of the lower bound with axiom reports. State the scope of the formalization and justify arbitrary private coins. Test the adaptive rule reading d address bits then one matching column. Compare a random cyclic order of representatives after the same address prefix, a deterministic order and a fair immediate guess. Seek a positive adaptive lower bound.
- Independently generate all columns and rows for d = 3, 4, 5, 6 and the two controls at d = 3. Check ranges, uniqueness, sums, pair differences, worst-row bills of the explicit policies and the claimed inequalities using exact arithmetic. For d = 3, M = 16 enumerate all 8! relative orders of the first target hits and compute a separate optimal adaptive average by exhaustive minimization on surviving row sets. Test immediate fair guessing for optimality on both controls. Use one independent arithmetic check of the public d = 3 main case if available.
- [Hellerstein et al., proof of Theorem 7](https://arxiv.org/pdf/2208.03810#page=11) motivates the address construction. Distinguish their exact evaluation setting from a sum decision that permits mistakes. No held data, prediction panel, training experiment or claim about future performance.
