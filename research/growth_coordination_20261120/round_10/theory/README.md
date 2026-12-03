# Choosing a pair from forecast errors

On the twelve independent synthetic signs, with the parent held at its warm-law probability, the strong planted pair ranks first among all 66 exact scores after 128 changed labels with probability at least **97.72%**. Once nominated, it passes the next 64-label confirmation with probability **99.97%**. For the weak pair, the exact ranking is already correct with probability at least **99.94%** after 512 changed labels, yet a correct nomination passes its next confirmation only **44.68%** of the time. A weak pair can take several probes to enter the model even after the errors have identified it. The final synthesis reconciles the synthetic and historical results with the independently reproduced ledgers. [Round 10 synthesis](../SYNTHESIS.md) · [Controlled verification](../prototype/ledger_verification.json) · [Seattle reproduction](../evaluation/reproduction.json)

## What the proofs establish

| Question | Result | Derivation and executable evidence |
|---|---|---|
| What does the exact score measure? | It estimates the negative derivative of conditional expected log loss when a pair is added at coefficient zero. On independent fair signs it is the pair's Walsh coefficient in the probability residual. A stationary sixteen-cell example gives the largest derivative to a pair that loses likelihood at every nonzero confirmation offset, while the runner-up gains at +1. | [Population target, finite-sample bounds and counterexample](RESIDUAL.md) |
| When does the sketch keep the winner? | Only residual pairs sharing an endpoint can contaminate a score. A top gap exceeding the error bounds of the winner and each challenger, plus one unit of rounding, certifies the ranking on that arm’s own history. For a fixed matrix independent of the sketch, the estimate is unbiased. A nomination-dependent parent yields a mean decoded score of −0.0234375 for a pair with zero true residual moment. | [Projection identity, ranking condition and feedback example](SKETCH.md) |
| What does fresh confirmation buy? | If the logit used for evidence gives the true event probability conditional on the history and current inputs, a single adaptive nominee passes the fresh threshold with probability at most 4/49 in exact arithmetic. In an IID fair-label example with a frozen fair parent and 192 opportunities, at least one passes by chance with probability 50.82%. The production replay also shows an admitted term worsening the first forecast it changes. | [Conditional proof, selection bias and replay](CONFIRMATION.md) |
| Can the fixed factor model represent the change? | It can express either single interaction exactly. With both disjoint interactions present, its minimum mean squared logit error is 1.44 even with free main effects. Any pre-label factor fit incurs at least 0.01490194 nats of expected excess log loss per changed visit against the generating oracle. Optimization introduces a separate limitation even in a representable law. | [Representation proof, risk bounds and optimizer check](RANK_ONE.md) |

The lead’s independent enumeration found that the registered projection retains the ideal isolated edge in all 66 positions. With two opposite disjoint edges, 28 of 1,485 ideal matrices have a false pair tied for first, and lexicographic ordering selects a false pair in 14. Real residual matrices also include estimation noise, imperfect main effects and previous admissions. One can audit their projection error by reconstructing the full score on the compressed arm's issued probabilities. The separately trained exact arm answers the policy comparison and, after the policies diverge, has its own residual history. [Lead’s ideal-matrix counts](../checks/projection.json) · [Same-history reconstruction](REALIZED_RANKING.md)

For the actual route-zero four-column sketch, fix the anchor at coordinate 0 and the strong pair at coordinates (1,2). After 256 changed labels its probability of ranking this pair first exceeds **99.50%**, with all 2,048 quiet labels still in memory. In an experiment that always tests the full-dictionary winner at that fixed review and keeps the parent frozen, ranking the true pair first and passing the next block jointly have probability at least **99.46%**. The product of the two probabilities uses independent future rows. The deployed policy also has a changing parent, occupied slots and an exclusion for the last tested pair. [Finite compressed ranking proof](SKETCH.md) · [Fresh-block power calculation](CONFIRMATION.md)

## What changed in the registered synthetic streams

Across the 24 seeds under each of five laws, the full and compressed rankings chose different pairs in **18,386 of 22,304** ranked nominations on the compressed learner’s own history. Of 18,297 completed disagreements, only the compressed nominee passed on 104, only the full-matrix nominee passed on 144, both passed on three, and neither passed on 18,046. The other 89 disagreements had no subsequent observations. These are counts of decisions across the five laws, which share inputs and pre-onset paths. [Per-law rankings and paired fresh-block outcomes](REALIZED_RANKING.md)

The deployed policies show how the ranking and confirmation differences accumulated. Both residual policies learned all planted pairs in all 24 seeds of each pair law. Relative to lex64, compression saved a mean of 560.5 nats for the strong pair, 305.2 for the weak pair and 762.6 for the two pairs over each 12,288-visit stream. The separately trained exact policy saved a further 11.2, 8.9 and 12.3 nats respectively. The linear-change and stationary controls showed no clear mean saving for compression against lex64. [Paired losses, intervals and discovery counts](../prototype/results/tables.md)

## What happened on the historical Seattle replay

On the compressed arm’s own history, its choice differed from the full residual-matrix choice in **252 of 279 nominations** including mandatory openings. Of 241 completed blocks with different nominees, both fresh tests failed on 237, only the compressed nominee passed on two, and only the full-matrix nominee passed on two. The other 11 disagreements ended with incomplete blocks. Both tests used the same issued probabilities and next 64 route labels. After a hypothetical alternative admission, later fits could change. These one-block comparisons establish what each candidate would have scored up to that first admission decision. [Paired fresh-block checks](../checks/paired_probes.json) · [Reconstruction protocol](../checks/paired_probes_protocol.md)

Across 17,516 forecast hours, compressed, inherited lex64 and separately trained exact incurred **2,441.007**, **2,443.967** and **2,439.527** nats respectively. The replay assumes that the preceding-hour features and labels were available in time for the next forecast. The public releases have a monthly publication schedule. [Issued forecast results](../evaluation/results.json) · [Availability audit](../checks/availability.md)

## Cost of forming and reading the statistic

For one route write \(J\) for the number of signs, \(P\) for the size of its fixed allowed dictionary and \(E\) for the eligible pool at a ranked nomination. The implementation retains the sketch signs as float64. Both methods also store the allowed IDs, unserved mask, forecast model, optimizer and confirmation state. [Frozen arithmetic and counters](../prototype/nomination_head.py)

| Search work per route | Four-column sketch | Exact residual scores |
|---|---|---|
| Persistent numerical bytes for sign matrix and statistic | \(64J\) across two \(J\times4\) arrays | \(8P\) |
| Each live label, including the closing one | \(4J\) projection dot terms, \(4J\) outer products and \(4J\) statistic updates | \(P\) signed products and \(P\) statistic updates |
| Each ranked nomination | Scan the \(P\)-entry mask, decode \(E\) pairs with \(8E\) dot terms, rank \(E\) magnitudes | Scan the \(P\)-entry mask, select \(E\) stored scores, rank \(E\) magnitudes |

At \(J=12,P=66\) the two sketch arrays occupy **768 bytes**, compared with **528 bytes** for the exact scores. The Seattle replay had \(J=45\), eleven routes and 1,886 allowed pair entries across routes. The same array counts were **31,680** and **15,088** bytes. It recorded 3,152,880 sketch-coordinate updates and 390,760 decode dot terms, versus 3,209,464 exact-score updates. These counters have different arithmetic costs. End-to-end totals include training, confirmation, feature work and temporary allocations. [Per-policy counters](../evaluation/results.json) · [Measured timing](../evaluation/timing.json) · [Allocation accounting](../evaluation/allocations.json)

## Reproduce the proofs and examples

Run from the project root with the project's Python environment. The confirmation and factor checks also replay the frozen production heads. The residual calculation enumerates the signed input cube and optimizes a one-dimensional Chernoff bound. The projection check uses an independent implementation of the rolling update and exhaustive small sign matrices.

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_10/theory/check_residual.py
.venv/bin/python -B research/growth_coordination_20261120/round_10/theory/check_sketch_identity.py
.venv/bin/python -B research/growth_coordination_20261120/round_10/theory/check_compressed_ranking.py
.venv/bin/python -B research/growth_coordination_20261120/round_10/theory/check_confirmation.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_10/theory/check_frozen_power.py
.venv/bin/python -B research/growth_coordination_20261120/round_10/theory/check_rank_one.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_10/theory/check_realized_ranking.py
~~~

Adding `--registered` to the last command replays all 22,304 ranked choices from the five published synthetic ledgers and checks the hashes before reading the issued forecasts.
