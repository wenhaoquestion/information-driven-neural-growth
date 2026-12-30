# How much memory does a second input need?

[Issue #56](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/56) · Writer `synthetic` · Independent checker `review` · Base `49654c275540ce9f1ad3cbac985fd06599cb8302`

## Decision and inputs

Use only the [released law](../43-synthetic/PROTOCOL.md), [planner results](../43-synthetic/results.txt), public literature and fresh offline mathematics. Input SHA-256 values are `a19082e6e6a617000af58b5c533246b783e1117f59573b8600bfab391d511a3a` and `25c67aa352ce0f2438f36cbfa3b6b3a8f68d979f8defab5ae25ff11335b9d295` respectively. The uninformative training log averages out as in #47.

One hidden source, X in world I or Z in S, persists through 64 requests with known fair prior. Each request draws fresh independent fair signs X and Z. Y copies the source with independent flip probability 1/8. Before seeing either sign, select X, Z or both (B). Predict from the state and selected signs. Only then observe Y and update using this audit. A skipped sign stays hidden. Pair on the entire underlying deployment. Integrate all requests and both worlds with no missing units or sampling.

Charge squared error plus 5/32 per use of B and 1/2 for the second port even if idle. Each port design gets a free first read and free source switching. **Strict test** for a two-port machine with K states, including the initial state, is a smaller expected installed bill than unrestricted One (30.545112331734 to 12 places). A tie or loss fails. Report the smallest verified upper bound and the largest proved exclusion, leaving any gap open. A smaller winning example defeats any proposed minimum. Compare also to a one-port learner at the same state budget and to the unrestricted two-port floor. Return the surplus available for the entire memory, and per allocated state and binary storage bit. Report the cost of unpriced work separately in operations or counts. No deployment clock, uncounted memory, random seed, private coins, stored past features or access to a rival.

## Stationary class

A fixed deterministic table has one read set, one prediction function into [−1,1] and one successor per observable event in each state. No parameter changes during service. The primary class uses the likelihood events from [#47](../43-synthetic/PROOF.md) for updates. A single produces match or mismatch to Y. B produces agreement of X and Z, or disagreement favoring X or Z. Predictions may still use all selected sign values. As a broader check, also bound controllers allowed to distinguish every raw own-audit tuple in their updates. Distinguish all class-specific bounds. Count allocated slots even when unused. Report any smaller reachable implementation. All controls can learn and change sources.

## Constructive test

Seal the following finite family, including the same-budget one-port controls. Use signed levels from −m to m, initially zero. Clip transitions to the endpoints. Positive levels favor X, negative levels Z, and zero favors X when taking one sign.

- For two ports use B at absolute levels at most r. Agreement holds the level. Disagreement adds s for Y = X or subtracts s for Y = Z. Otherwise read the favored sign. One-port controls always use the single rule.
- A single match moves u levels toward the favored end. A mismatch moves d in the opposite direction, except at an endpoint where it moves e. A zero e makes the endpoints absorbing.
- Take m in 1 through 12 and also 14, 16, 20, 24. For u = 1 use d in {2,3}, s in {2,3,4,5}, r in {0,1,2}. For u = 2 use d in {4,5,6}, s in {5,6,7,8}, r in {0,1,2,3}. Use every e from 0 to d. Require r < m and r < s ≤ m. The matched single-port grid uses all the same m, u, d and e, without r or s.
- For each table fit the exact stationary conditional mean by pooling model-implied state visits across the 64 pre-read times separately under each world. Weight each occurrence equally. This is offline policy design with the known law. No realized data or test losses enter it. Give unvisited rows the fair-prior predictor. Freeze the complete mapping, including coefficients, with a canonical digest bound to code and protocol. Push before scoring. Verify it before any replay. Compare by exact rational cost or certified intervals. Break exact ties by increasing (m, u, d, e, r, s) within each port budget. Prefer fewer ports on a purchase tie. Check the winning table separately using raw triples.

Include the fully specified three-state arithmetic example below as a separate sealed sanity check outside the grid.

## Exclusion test

Bound whole classes, independently of the signed counters. A strict winner must have a state for each single (otherwise one world alone pays at least 64 second-read charges or worse in excess of its noise floor) and a B state (otherwise One wins). For tighter bounds enumerate partially specified stationary graphs with one initial state and canonical new-state labels. On the first unspecified edge grant optimal unrestricted future decisions at the resulting belief. At a prefix cutoff grant the same relaxation. Lower-bound this continuation by concavity with downward-rounded interpolation on a posterior grid. Optimize prediction for assigned visits. Prune only by a proved cost bound or class feasibility. This is an exclusion argument over unknown prediction functions. No relaxed partial graph is a scored candidate.

Try grouped budgets 3 through 12 and raw budgets 3 through 5, in order within each class. Stop that class at the first unresolved budget. Use at most 100,000 partial graph visits per budget and at most 64 layers. A computation limit, overlapping intervals or unsuccessful search gives **no** exclusion. Give an analytic lower bound even if enumeration stops. Check the bound against a known planner and verify small cases directly. Preserve losses and failure modes. All computation, prediction table precision, transition tables, design search and routing are otherwise unpriced.

## Public starting points

Berg, Ordentlich and Shayevitz, [Binary Hypothesis Testing with Deterministic Finite-Memory Decision Rules](https://arxiv.org/pdf/2005.07445#page=2), §II, Theorem 1, study a long-run error exponent for exogenous observations. Meuleau et al., [Solving POMDPs by Searching the Space of Finite Policies](https://arxiv.org/pdf/1301.6720#page=5), branch-and-bound discussion on pp. 421–422, bound partially specified policy graphs. Here actions change both risk and the next observation, and the question concerns a priced finite deployment.

> Public arithmetic check. A hidden source is X or Z with equal probability. Each request uses fresh independent fair signs X and Z. Y copies the hidden source and flips independently with probability 1/8. A stationary three-state controller starts in state 0, reads both there, stays on equal signs and otherwise moves permanently to the state for the sign matching Y. In state 0 it predicts 3(X+Z)/8. Each absorbing state reads its named sign and predicts 21/32 times that sign. Over 64 requests, what are the expected number of double reads and total expected squared error plus 5/32 per double read and 1/2 once? Give exact formulas. No simulation.
