# Paying for two or three measurement batches

[Issue #67](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/67) · [Earlier address game](../55-formal/README.md)

## Comparison and falsifier

Nature fixes one complete binary row before private randomness. The known finite support must have pairwise distinct nonconstant columns. Each player selects a set of unread columns before seeing any of that batch's answers and pays one for every selected column. Stop before buying or between batches, including after the final replies. A player with at most two or at most three batches may randomize all choices, including the terminal action, with a shared seed.

For the full row sum S and known integer T, keeping costs max(S−T,0) in regret and editing max(T−S,0). Minimize the maximum over rows of the expectation of paid queries plus terminal regret on the same path. Both sides know the same support and threshold. Prefer stopping and then keeping on deterministic ties, then smaller sets and earlier column indices. Explicit mixtures may use either tied action. Report ties and failures. No tolerance.

Seek an unbounded ratio of optimal two-batch to three-batch bills with positive denominator. Any legal randomized two-batch policy below a claimed floor falsifies that floor. Invalid columns, incorrect margins, a lower bound choosing the row after the coins or any unpaid query invalidates the certificate. A uniform upper bound on this family's ratios defeats the proposed separation. Use fresh synthetic integers, public primary sources and released project results only. No prediction panel or empirical training claim.

## Frozen family

Let d ≥ 3, n = 2^d. Include every row (i,j,b) for two addresses in 0 through n−1 and one bit. Use M = 2n tags in the main family and M = 4n to make guessing more expensive.

1. Include each outer address bit of i and its complement.
2. For every outer block u, include each bit of j gated by i = u (zero outside the block), and its global complement.
3. For every target (u,v) and tag t from 0 through M−1 include two probes. Both equal b at the target. Otherwise use a pattern and its complement. The pattern is zero outside block u. Within u, place the d+2 low-to-high bits of t on the first d+2 inner addresses other than v in increasing order and fill remaining positions with zeros.

Set T = d + nd + n²M. Predict S−T = (2b−1)M. Also test M = 1, 2 as low-margin controls with the same encoding and adjusted T.

## Checks

- Seek a common uniform-row lower bound of n for two batches when M ≥ 2n. Count outer blocks touched by the first set, then distinct pairs its final set can separate inside an untouched block. Compare three batches of sizes d, d, 1 with a two-batch policy reading the outer address then all n unflipped tag-zero probes in that block and taking their OR. Include fair guessing initially. Target a Lean 4.34.1 kernel check of the decisive bound, with axiom reports and explicit formal scope.
- Independently expand the family at d = 3, 4 for M = 2n, 4n, and at d = 3 for both low margins. Verify binary ranges, distinct columns and rows, locality, sums and actual bills. At d = 3 exhaust all subsets in a relaxation giving away the outer address after the first batch, resolving touched blocks for free and giving away the inner address after the last batch. Check all terminal possibilities on remaining pairs. Report where the bounds leave uncertainty.
- Use one independent arithmetic check of the public d = 3, M = 16 case if available. Compare the round convention and loss to [Canonne and Gur, Definition 4.2, Claim 4.3 and Lemma 4.4](https://arxiv.org/pdf/1702.05678#page=10). Do not transfer a bounded-error query lower bound without accounting for stopping and regret.
