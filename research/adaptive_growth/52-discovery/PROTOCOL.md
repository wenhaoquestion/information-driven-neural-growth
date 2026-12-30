# Can local storage replace rewiring? · #52

Round 003, writer discovery, sole checker review. This is an offline
mathematical study and exact finite test. The released law and independent
endpoint are known. No new comparison has been run.

## Inputs and timing

* Use public mathematics, primary papers and the released
  [six-site law](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/49654c275540ce9f1ad3cbac985fd06599cb8302/research/adaptive_growth/39-discovery/PROTOCOL.md)
  and [scores](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/49654c275540ce9f1ad3cbac985fd06599cb8302/research/adaptive_growth/39-discovery/scores.json)
  (score SHA-256 b233d324b5edb2a28756dec2b7e83cc2b21403e458cecddb7ad260a9eeec87e4).
  No other data or held outcomes. No spares.
* Six named processors. Hidden fair S selects oriented order (0,1,2,3,4,5)
  or (0,1,4,5,2,3) with wraparound. The response averages the two
  preceding signs. Four requests, six outputs each. Independent fair signs
  initially. Independently across sites and steps copy the preceding sign
  with known probability r, otherwise draw a new fair sign. Thus probability
  of equality is (1+r)/2, r=0 is the independent limit, r=1 is frozen.
  Sign histories are independent of S and the log.
* Choose a single initial permutation before the log. Include loops and
  short cycles. Observe three equally available independent measurements
  of S at error 1/4, paying 3/16 in total. No service feedback. Before
  request one the editable class may change the permutation once at 2
  per replaced incoming wire. The fixed class must retain it.
* At that same time, allow BOTH to choose any subset of sites to equip
  with a six-bit persistent register each. Each equipped site costs c
  once even if unused. A register can store arbitrary six bits, starts
  empty, and is overwritten locally after the second round of each request.
  No later installation or removal. The graph, log, chosen subset, prescribed
  program and clock are known throughout and cannot carry service data.
  Only the paid registers can carry information about requests across a
  boundary. No persistent messages in flight or other hidden state.
* Each request begins with the new local sign and the site's own register
  if equipped. Exactly two synchronous rounds along directed wires, one
  arc per round. Unrestricted messages, within-request storage, offline
  design search and local computation are free for both classes. Randomness
  independent of the problem is allowed. No side channels or remote reads.
* Minimize expected total squared error on the same 24 predictions plus
  measurement, edit and storage charges. Use exact arithmetic. Prefer no
  edit, then fewer changed wires, fewer registers, lexicographic successor
  tuple and lower register mask for a conditional tie. Choose the
  lexicographically first optimal initial successor tuple. Retain class
  ties explicitly. Each log can have its own design after initial choice.

## Claim and falsifiers

Primary c=1/8 per equipped site per deployment. Predict that for sufficiently
persistent signs a fixed permutation with paid memory ties the optimized
editable class. An admissible strictly cheaper editing policy defeats a tie
claim. A strictly cheaper fixed policy than the unrestricted editable optimum
is an implementation or proof error, since staying put is allowed. Compare
with the best policy that changes a wire on at least one positive-probability
log to distinguish staying optimal from an edit tie. Test whether memory
alone is responsible by retaining the cache-free optimum. At r=0 require
1293/224 fixed and 2355/448 editable, including the 3/16 fee. Querying
previous signs without a paid causal path invalidates the experiment.

## Checks and custody

1. Optimize over all 720 initial permutations, final permutations and 64
   masks, with the same posterior law. Derive a causal information bound
   and matching finite register implementation. Use exact profile grouping
   or other lossless reductions. Establish a positive-width tie interval or
   a bound on surviving advantage. Seek a continuous certificate, not a
   sampling claim. Secondary prices 0, 1/2 and 12 test free, pricier and
   prohibitive storage. Include r in {0, 1/4, 1/2, 3/4, 1} at every price.
   A conditional edit may be worthwhile even when a forced edit loses
   on average. Keep the option to decline.
2. Seal the complete winning rules for both classes on that grid before
   scoring. For each log count and target, store the latest accessible
   source times or equivalent coefficients, graph and mask. These linear
   rules determine every prediction on every trajectory, so no sampled
   panel or random seed is needed. Checkpoint input and code hashes.
3. Reimplement two rounds of local forwarding and register updates. Check
   every rule against the implementation, including cold start. Score
   independently via the 16 possible four-step histories for each single
   source, both states and all logs with exact weights. Source contributions
   can be summed by independence and zero means. Require identical totals,
   show charges separately and preserve negative results. No tuning.
4. One CPU thread. Compare the known Markov estimation and multihop
   freshness results, particularly [Luo and Pappas, Theorem 2 and
   Corollary 1](https://arxiv.org/pdf/2507.18514#page=5). No inference
   about arbitrary storage technologies, service feedback or real hardware.
