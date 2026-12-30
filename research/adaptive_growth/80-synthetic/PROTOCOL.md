# When should a learner install its second input?

[Issue #80](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/80) · Writer `synthetic` · Independent checker `review` · Base `5c3d6a077363bfa3df57028995ca9d580d1a17aa`

## Frozen law and payment clock

Use the released [#70 law](../68-synthetic/PROTOCOL.md) and [bills](../68-synthetic/results.txt), public primary sources and new finite calculations only. Their SHA-256 digests are `e97d9eee6d6d067830fe41733b79c9656b9eb5ef912686cccf0ea7f0a6fee95a` and `a40c5c29139645a60583c4d5e8d771354f232cba2741a7995623037cf72641e4`. No sampled or held data. The known prior p for world I varies from 1/2 to 1. The hidden world stays fixed through **64 requests**. Each request draws fresh independent fair signs X and Z. Y copies X in I or Z in S with an independent flip of probability 1/8.

1. Before seeing either current sign, an uninstalled learner may pay F = 1/2 once, irreversibly, based only on its own earlier observations. Under delay zero access starts now. Under delay one it starts at the next request. Payment time is unchanged, including if ordered at the last opportunity. No discount, rebate or compulsory purchase.
2. Choose the live read set before seeing the current signs. A first read is included with free switching. An active second port permits both signs for c = 5/32 on each use. Predict the conditional mean given the actual live information. Commit before receiving Y. Installation never unlocks a skipped sign.
3. Only the separate Select policy can buy the skipped sign after seeing Y and its own live sign. Delivery is before the next request. The current prediction cannot change. No cross-policy history, clock differences or free later disclosures.

Price all requests, paired on the same world, starts and flips. Minimize expected summed squared error plus actual use charges and installation fees. Computation, memory, routing, outcome delivery and any extra retrieval infrastructure are unpriced. No finite memory limit. Use only the known history law and remaining horizon.

## Comparisons and falsifiers

- **Fixed dates** include paying just before request 1 through 64, and never. Installation is binding at the chosen date but every input choice is optimized. Prove any dominance used to reduce the envelope. A randomized choice before service must also be covered.
- **Adaptive** optimizes the stopping decision and every read for each delay. Reoptimize the one-read choices even when waiting, including their effects on future learning.
- **Select** pays the same 1/2 *before service*, even if it buys no audits. It has only one live input and optimizes the conditional audit choice at 5/32 per use. Keep it outside the live-installation menu under both delays.
- Exact ties favor waiting, fewer paid reads, then X. Prefer never on a fixed-date tie with never and the earliest date among tied finite dates. Strict gain requires a certified lower bill than the whole fixed-date envelope at the same p and delay. A matching fixed date defeats strict gain even if the adaptive decisions vary across paths. Compare Select separately with never, the best date and Adaptive.

## Evidence plan

1. Seal policy maps at p = 1/2, 33/64, 9/16, 5/8, 11/16, 3/4, 13/16, 7/8, 15/16, 63/64 and 1 before forward replay. Cover the needed time, belief and access states, including both post-outcome audit branches, live coefficients and transitions. Bind the digest to protocol and code. Push, regenerate and compare before scoring. Integrate the law using exact integer probabilities, rational arithmetic or explicit directed bounds. Check mass, posterior calibration, action eligibility, payment dates, use counts, risks and the optimized values. Report both fixed alternatives and Adaptive for each delay plus Select. Check fair immediate, never and Select bills against #70 within 0.000000000001 and derive certainty directly.
2. Bound all intermediate priors separately by a Bellman enclosure. Use concavity and downward-rounded interpolation for lower bounds. Use feasible continuations with separate world costs for upper bounds. Start with 65,536 uniform subintervals on [0,1]. Prove equality by a common branch or dominance, never by rounding. A strictly profitable reachable continuation may also prove strict savings. Report every unresolved range and bound the largest timing saving for each delay. Do not infer a single threshold or a zero interval from a finite panel. If bounds overlap, refine, prove the comparison separately or leave it unresolved.
3. The following public two-request diagnostic is a fully specified prediction map frozen here. It checks payment and eligibility when the order depends on evidence. Its forced use is deliberately separate from optimization. Verify by local raw enumeration.

> The persistent source is X with probability 4/5, otherwise Z. On each of two requests X and Z are fresh independent fair signs. Y copies the source and flips independently with probability 1/8. Read X only on request one. Before request two pay 1/2 for a port exactly if the first Y differed from X. Read both on request two if the port is active, paying 5/32, otherwise read X alone. Always predict the conditional mean from live signs and past observations, before seeing Y. What is the probability of paying the installation fee, and the total expected squared error plus fees with immediate activation and with activation one request later? Give exact fractions and brief arithmetic.

## Prior work

Bellinger et al., [Active Measure Reinforcement Learning for Observation Cost Minimization](https://arxiv.org/pdf/2005.12697#page=3), §3, pair a control action with a measurement choice. Tolonen-Weckström, [Learning from the past in an irreversible investment problem](https://arxiv.org/pdf/2508.21731#page=14), Theorem 5.1, characterizes stopping boundaries for investments that reveal earlier information. Here the irreversible order opens future read choices and leaves all earlier observations unchanged.
