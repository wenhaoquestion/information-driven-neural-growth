# Can one bit carry the value of a route? · #64

Offline mathematical test, discovery writing and review checking.
Freeze before the new computation. Only public mathematics, primary papers
and released results. The baseline is
[the six-site protocol](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/12a37eed1cc6fff0fa0bd1453e17028bc5b352e1/research/adaptive_growth/52-discovery/PROTOCOL.md)
and [its scores](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/12a37eed1cc6fff0fa0bd1453e17028bc5b352e1/research/adaptive_growth/52-discovery/scores.json)
(SHA-256 a8f1a609b34785c0c541280f484e3191d9eed3d04d84ab4141c18f9ebaee1913).
No held data, trials, predictions on real data or prospective claims.

## Timing and prices

* A fair hidden bit S chooses traversal order 012345 or 014523 cyclically.
  Each of the six named sites predicts the mean of the two preceding
  current signs on that hidden cycle. Four requests. Independent fair
  initial signs. At each site and subsequent step independently copy with
  probability 3/4, otherwise redraw fairly. Equality probability 7/8.
  Independent of S and of the evidence.
* Choose any six-site permutation before calibration, including loops and
  short cycles. Observe the same three readings of S, independently wrong
  with probability 1/4, paying 3/16 total. Each log may use its own policy.
  Only the editable class may now change permutation once at 2 per replaced
  incoming wire. Both may now buy any subset of initially empty six-bit
  persistent local registers at 1/8 per equipped site for the deployment.
  No spare wires or later changes.
* On each request start with the new local sign, own paid register if any,
  and known program, graph, mask, clock and log. Random coins independent of
  the problem may be shared. No service feedback. Round one sends exactly
  one bit per outgoing arc from this information. Round two may also use
  the first received bit and local work. Sends in a round are simultaneous.
  After round two use all local information including both received bits
  for the real prediction and any paid six-bit local update. Arbitrary
  causal coding, temporary local work, design search and computation are
  free for both. No hidden persistence, timing/silence signal, remote
  reads or messages in flight at the boundary.
* Minimize expected total squared loss on all 24 predictions plus calibration,
  storage and changes. Optional editing includes staying. Preserve ties.
  For reported witnesses prefer fewer changes, fewer registers, lexicographic
  successor tuple and lower integer mask in conditional ties, then first
  listed code. Prefer lexicographically first initial tuple at equal cost.
  Give favorable choices to competitors in bounds.

## Decision and checks

Prediction to challenge: the unlimited-message tie breaks at one bit.
A feasible editable policy below a lower bound for every fixed policy
suffices, as does a uniform strict improvement transformation for all
potentially optimal fixed policies. A fixed code attaining a common lower
bound disproves strict value. If neither proof works, report certified
intervals and the remaining possible gap. Do not infer optimality from a
routing failure. Test arbitrary nonlinear and randomized codes in the
converse. Consider the trade between current information and forwarding
the previous request across the same edge. Compare the cut in
[Xu and Raginsky, Theorem 1](https://arxiv.org/pdf/1509.00514#page=8).

Recover unrestricted messages as control (both 68445/14336) and the
no-register policy. Check all permutations and masks or prove a lossless
reduction. Work with exact probabilities or outward bounds. Seal concrete
prediction rules before any direct history scoring. There is no sampled
panel. Keep any check of explicit examples separate from the proof over
all codes. Record the reproducer, negative results and any unresolved
optima. One CPU thread.
