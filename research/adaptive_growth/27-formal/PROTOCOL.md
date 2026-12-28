# Protocol for [#27](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/27)

Round 001, formal. Fresh finite mathematics and synthetic integers only. No previous experiment, task history, label archive or provider output is an input.

## Decision and cost

Choose once between keeping the current readout and enabling one specified residual unit. For a fixed finite population split into named disjoint blocks, suppose the known lower endpoints of each block's loss saving have been absorbed into the edit price T. The remaining unknown contributions are integers x[i] from 0 through w[i]. Every combination is possible. This is a feasible set with no distribution. All widths, nonnegative integer query fees p[i], and the signed integer threshold T are known initially.

One realization uses a constant zero readout and a candidate unit outputting one on this population. With half squared loss on binary labels, the saving on a block of w examples is the number of ones minus w/2. A paid query reveals its exact count. T includes half the population size plus the structural fee in these units. The theorem concerns the abstract normalized decision, including other integer thresholds.

Nature fixes one complete vector. Before committing, a deterministic policy may stop or buy the exact value of any remaining coordinate and then condition subsequent choices on the answers. No repeated queries. With S the full sum, regret to an informed oracle is max(S−T,0) for keeping and max(T−S,0) for editing. The single bill is all query fees on this path plus that regret. Minimize the maximum bill over complete feasible vectors. At a decision tie keep. No acquisition during service, future prediction, stochastic sample inference, training charge or randomized policy.

## Prediction and strongest alternative

Let W = sum w[i], R = sum min(w[i], 2p[i]), and H = min(max(T,0), max(W−T,0)). Conjecture that the optimal adaptive bill equals

    min(H, floor(R/2)).

The proposed fixed rule buys nothing if H ≤ floor(R/2). Otherwise buy exactly the blocks with w[i] > 2p[i], in original order. On the resulting information choose the action with the lower worst-case regret. Compete with every fixed query subset followed by optimal response, every deterministic adaptive policy, and stopping without queries. A strict adaptive improvement, a lower bound violated by any allowed policy, a fixed rule exceeding the bound, or an unproved implication defeats certification. Formalize the game and check the universal implication with the Lean 4.34.1 kernel, warnings as errors, no added axioms, placeholders or native evaluation as proof.

## Independent checks and boundary

1. Use Python to enumerate full worlds, fixed subsets, and a recursive minimax search over all first queries and both terminal actions. Compare against the formula and chosen rule on all ordered lists of 0 through 3 blocks, w in 0..3, p in 0..2 and T in −1..W+1 inclusive. Count strict savings versus stopping, ties and any disagreement. Include zeros, odd widths, half-price ties and decisions outside the possible sums.
2. Break only the Cartesian premise. Three blocks A,B,C each have values 0..6, each costs 1, and T=9. Compare all 343 vectors with the restricted union of (0,b,6), (6,0,c) for b,c in 0..6 and (a,0,0) for a in 1..5. Check all marginal supports. Test if adaptive pays 2 and the best fixed subset pays 3 on the restricted set. Report a tie or reversal if found. On the restricted set terminal actions may use every known constraint.
3. For a separate public arithmetic check, use the same game with widths (4,3,2), fees (1,2,1), T=4. Also consider T=1. Compare all possible first actions locally. An optional isolated external answer can check only this published arithmetic. Record failure or uncertainty separately.

## Prior anchors

[Chen and Waggoner, Corollary 2.3.1 and Fact 2.3.2](https://arxiv.org/pdf/1703.08636#page=16) address free Bayesian signals. [Boutilier et al., §3.1 and Propositions 1–2](https://cs.uwaterloo.ca/~ppoupart/publications/elicitationIJCAI05/elicitationIJCAI05.pdf) study bound queries and minimax regret. [Vayanos et al., §§5.1–5.2](https://arxiv.org/pdf/2003.01899) study offline and online comparison queries. [Novak and Woźniakowski, §4.2, Theorems 4.4–4.5](https://users.fmi.uni-jena.de/~novak/2008NW-Vol1.pdf) discuss nonadaptive recovery for linear problems. Compare their assumptions with exact coordinate disclosure, charged stopping and the binary terminal decision before assessing novelty.
