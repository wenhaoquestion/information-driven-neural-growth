# When should a learner wait to commit capacity?

**Offline round 002 · December 30, 2026 Pacific** · [Issue #50](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/50) · [Five studies and independent checks](EVIDENCE.md) · [Recheck the comparisons](EVIDENCE.md#recheck-the-decision)

**Decision.** Keep a fixed design that can choose what to measure and refit as the benchmark. Pursue the narrower hypothesis that information can change **how much capacity the learner must pay for**. The strongest evidence is a two-output model in which the learner can wait for a diagnostic before ordering a second weight. Its advantage disappears if both weights must be reserved at full price. In the routing model, a single permanent shortcut already beats rewiring at a low enough price.

A useful test is to let the fixed rival buy the same evidence, change its predictions and stop measuring. Then ask which decision it still has to make early. These five studies isolate different decisions. They use different losses and time horizons, so their savings cannot be added or ranked by magnitude.

| Decision | Comparison that matters | What survives |
|---|---|---|
| Order one or two gains · [#48](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/48) | Order after the clue versus order from the prior with the same diagnostic available | Waiting can save money and can **increase** average capacity. |
| Install routes · [#45](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/45) | Edit a permutation versus preinstall a priced shortcut | Winning on cost requires less connectivity than recovering full access. |
| Choose a measurement · [#46](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/46) | Adapt the next query versus commit to an order with early stopping | Four feasible worlds suffice for a strict worst-case gap. |
| Use a second port · [#47](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/47) | Plan for future feedback versus minimize the current bill | A read that loses now can pay later on a fixed device. |
| Select devices to audit · [#49](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/49) | Repeat on one device versus sample fresh devices for a new installation | The sampling unit and what the learner must estimate change the answer. |

## The strongest case for waiting

In [the gain study](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/617d0f6674f46f8549e1e8d0dad1f0245ccdd9c0/research/adaptive_growth/41-mechanism/paper.pdf), a pair of latent gains has equal magnitude and either equal or opposite signs. A shared gain needs a sign fixed before noisy calibration. Two gains can be fit separately. All competitors know the same public probability of equal signs, can pay 0.020 for a 72% accurate clue and use their own optimal posterior refit. **Early** chooses the count from the public probability but can use the clue to choose the sign. **Late** can also condition the count on the clue. Both commit before calibration. This comparison isolates the timing of the order.

At probability 0.28 and an all-in price of 0.200 per gain, a positive clue raises the probability to exactly 1/2. Install two gains. A negative clue lowers it to 49/373. Share a single gain with a negative sign. Neither fixed count would pay for this clue. The contingent plan costs 1.749984 against 1.765893 for Early **at that score**.

Averaging over the 99 equally likely scores from 0.01 to 0.99 gives a smaller saving. [The price comparison](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/617d0f6674f46f8549e1e8d0dad1f0245ccdd9c0/research/adaptive_growth/41-mechanism/results.json) separates three effects.

| Price per gain | Early minus Late | Meaning |
|---:|---:|---|
| 0.021 | 0 | Late skips the clue. It saves 0.001345 against always installing two despite higher prediction error. The public score alone explains that saving. |
| 0.100 | 0.008990 | Waiting lowers mean capacity from 1.556 to 1.392. |
| 0.200 | 0.003404 | Waiting raises mean capacity from 1 to 1.118. |
| 0.300 | 0 | Late ties the optimized one-gain policy. Buying a clue can still help set the sign. |

Late beats both fixed counts on approximately (0.00251427, 0.25837516). Requiring it to beat Early narrows the interval to **(0.03274233, 0.25837516)**. Endpoints are rounded and exact boundaries tie. The model prices installed gains, routing, lookup, refitting and the clue. It allows ordering on demand. At 0.200, even a flat premium of 0.004 per installation for access to the late-order option, charged before seeing the score, would exhaust the mean gain over Early. If the full second slot is compulsory, the two-gain refit can implement every tied prediction and optimize its own purchase. No strict advantage survives. The result also leaves open what happens if a shared gain can choose its sign during calibration.

## The cheapest challenge to rewiring

In [the six-site study](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/081a93390bb8edd7f69c4be162c46e2c37a27126/research/adaptive_growth/39-discovery/shortcuts.pdf), four requests each require six predictions. Only two synchronous hops are available. Both sides pay 3/16 for the same three noisy observations. Replacing an incoming connection costs 2. Editing can change a permutation after the observations, with no permanent extras. The fixed rival chooses a permutation and up to three extra directed wires beforehand. Each wire supplies an extra port at both ends. Local computation, message precision and search are free.

Editing costs **2355/448**. The best fixed permutation alone costs 1293/224. Adding just **1 → 4** to the cycle 0 → 1 → 2 → 3 → 4 → 5 → 0 makes three more source–receiver pairs reachable. Six relevant pairs are still missing. With free installation the bill falls to 519/112, beating editing by **279/448**.

The [census](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/081a93390bb8edd7f69c4be162c46e2c37a27126/research/adaptive_growth/39-discovery/layouts.json) yields a simple pricing rule. With exactly *s* spares at price *u* each over the horizon, the best fixed bill is 1293/224 + *s* × (*u* − 255/224). One, two and three spares respectively tie editing at 279/448, 789/896 and 433/448 **per wire**. Below the first threshold one spare suffices. When all three are available and *u* is below 255/224, three minimize fixed cost. All fixed counts tie at 255/224. Above it zero is cheapest among fixed designs.

Three spares are necessary to reach the full-information risk within this class. With up to three spares, editing wins strictly above 433/448. The conclusion depends on which extra ports are feasible and what they cost. Designs combining spares with edits and graphs without a permutation backbone were outside the comparison.

## Two ways to benefit without changing the machine

**Choose what to measure.** [The four-world proof](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/52bd3853c583fc668e53848726e655b3958ffa7d/research/adaptive_growth/42-formal/README.md) concerns one keep-or-edit decision. The learner knows a restricted set of possible integer gain vectors. It minimizes the worst sum of query fees and regret on the same path. Both deterministic competitors may stop at any time. A fixed order must buy the next entry on its list if it continues. An adaptive order may buy any unread entry. The minimum concerns the number of worlds, with full common integer ranges, nonnegative integer fees and an integer threshold. Repeated columns are allowed.

With at most three worlds, at most one reply to a query can leave two or more possibilities. The other replies can stop with no regret. Recursively commit to the one suffix that could still matter. A fixed order can therefore match every feasible adaptive budget.

At four worlds, repeat one of the triples 001, 011, 100 and 101 six times. All 18 positions count toward the sum. Each costs one to inspect. The threshold is 9 and the sums are 6 or 12. Read the first bit, then the second if it was zero or the third otherwise. The last reply gives the correct action for a bill of **2**. Any two fixed positions omit a bit type. For each omitted type there is a pair of worlds agreeing on the observed types but requiring opposite actions. Even with early stopping the best fixed bill is **3**, tied with stopping immediately. Reducing the wrong-action cost to 2 by using four copies and threshold 6 restores a tie. This is evidence for choosing measurements during a decision. The study does not compare trained architectures.

**Choose when to collect feedback.** In [the selective-read model](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/84cd7329a07ec8058ffb4de0910887a37a408a6d/research/adaptive_growth/43-synthetic/PROOF.md), one fixed hidden source generates the target from X or Z, two fresh fair signs, with a flip probability of 1/8. Both sources start equally likely. The learner chooses before seeing the signs. It receives the outcome and only the signs it read. A second read changes what will be known on later requests. A single read can teach the learner too.

At a read fee of 5/32, even the largest immediate reduction in squared error, 9/64, falls short. On the first of 64 requests, reading both loses **1/64** now and saves **0.222742** later against the better single read followed by optimal continuation. The net conditional saving is 0.207117. This compares choices after paying for the port. The [installed comparison](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/84cd7329a07ec8058ffb4de0910887a37a408a6d/research/adaptive_growth/43-synthetic/results.txt) is tighter.

- The best one-port learner can switch its input freely and plan ahead. It costs 30.545112. Buying a second port for 1/2 and planning selective reads costs 30.479394, saving **0.065718** on average. The break-even installation fee is about 0.565718. One port wins in the X-source world alone under the specified tie rule.
- With two requests the operating saving at the same read price is just 103/112640. Paying 1/2 defeats installation. With full audits regardless of the read, both choices induce the same learning opportunity and the motive to accept an immediate loss disappears.
- At 1/32 the first read of both signs already pays immediately. The informative counterexample moves to request two. A disagreement favoring Z leaves X probability 1/8. Paying 23/1024 extra now saves 0.073587 later. Across the full horizon the planner beats the nearest rival, an installed myopic reader, by 0.141563.

The device stays fixed throughout service. The unpriced costs of planning, routing and audit delivery could matter at these margins.

## Which uncertainty can the evidence resolve?

[The audit study](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/e9a97cb26e1dd996af0085e235bce28e463324a8/research/adaptive_growth/40-theory/paper.pdf) uses the same noisy source idea with a different target. The learner serves a **new independent device**. The population chooses X with probability 5/8 or 7/8. A device draws its source once. Audits reveal both signs and the outcome. The 64 service requests provide no feedback until the end. Installing and using both inputs costs 5/2 extra in total. Here the relevant uncertainty is the population mix. Perfectly identifying the source of one other device gives just one draw from that mix.

The first two comparisons minimize the worst expected regret over the two populations relative to an oracle that knows the mix. They allow randomized rules. The third asks whether a randomized transformation can reproduce the disclosed source’s distribution under both populations. The [risk intervals](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/e9a97cb26e1dd996af0085e235bce28e463324a8/research/adaptive_growth/40-theory/results.csv) and [simulation certificate](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/e9a97cb26e1dd996af0085e235bce28e463324a8/research/adaptive_growth/40-theory/disclosure.txt) give three different thresholds.

| Objective | First number of audits on fresh independent devices | Boundary |
|---|---:|---|
| Choose the purchase, crediting each action with ideal calibration | 2 | Regret moves from 0.999864 to 0.935676 across the one-device disclosure floor of 0.941203. |
| Choose and fit without knowing the mix | 4 | Regret moves from 1.690490 to 1.640165 across 1.675858. |
| Simulate disclosure for any population decision | 8 | At acceptance 5/8 under the lower mix, the maximum under the higher mix goes from 0.870909 to 0.880852 across 7/8. |

Fresh devices do not win every comparison. At two audits let λ weight the higher population’s cost of an erroneous purchase relative to the lower population’s cost of missing one, including prior odds. At λ = 1, normalized savings on one device minus fresh savings are −9/512. At λ = 3/2 they are **+81/8192**. In the [corrected calculation](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/e9a97cb26e1dd996af0085e235bce28e463324a8/research/adaptive_growth/40-theory/README.md#december-30-2026-correction-to-section-6), a negative vote means disagreement favoring Z and zero means agreement. Both designs buy on `--`, `0-` and `-0`. Each mixed history contributes 5/256. Dropping them would leave the difference unchanged while understating **both** totals by 5/128.

The two sampling designs match audit counts and charge nothing for recruitment. Serving the audited device itself removes the population floor. Thus learning a persistent source in #47 and estimating a population in #49 can favor different evidence even with the same noise law.

## Scope of the decision

These are mathematical, computational and synthetic results under specified laws. They warrant testing the timing of an irreversible order, the price of permanent alternatives and the feedback a choice reveals. They establish no general advantage for network growth, real hardware savings or field performance. The December 30 authorization covers offline research only. Trials, forecasts, settlement, field work, held inputs, scheduled checks and the unfinished controlled assessment remain outside this decision.
