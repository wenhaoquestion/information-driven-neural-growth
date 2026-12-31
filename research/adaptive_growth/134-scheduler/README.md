# What is the option to install later worth?

30 December 2026 Pacific · Offline round 009 · [Issue #134](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/134) · [Evidence, papers and independent checks](EVIDENCE.md) · [Arithmetic replay](verify.py)

**Keep the option to install after seeing evidence in the one-exchange model. Test how little flexibility suffices.** Even when both learners can choose their best communication contract, a binding installation date costs at least **0.00639254650335** more in expectation over the pair's 64 requests each. This holds for every common menu of upfront message prices in [#131](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/131), including asymmetric prices and bundle discounts. The option itself is free in that comparison. Under the common source and the original bit prices it is worth about **0.00972628**.

One exchange cuts expected rentals from 2.633 to 1.892 at the original common-source prices and still leaves a reason to install. Information arriving **after** the exchange can change which action pays. By contrast, the repeated common disclosure control described in [#131](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/131) gave a timing tie. Changing who sees what and when is a different intervention from changing the price of the first exchange.

This is a result about buying access to an input under a known law. It gives no estimate of the cost of implementing a controller or evidence of a general advantage for adding neural units. The other four studies identify ways that refitting, fixed memory and feedback can account for apparent gains from growth. Their objectives and units differ, so the numbers below should be compared within each study.

## What changes the decision?

A persistent index picks X with probability 9/16 and Z otherwise. Each learner sees fresh fair signs through its chosen reads and an outcome copying the indexed sign with flip probability 1/8. One sign and switching are free. A second sign costs 9/32 per rental after enrollment for 1/16, or 5/32 per use after installing for 1/2. Only one learner can rent on request one. The bill adds both learners' squared errors and charges.

Both classes can adapt reads. One commits to binding installation dates or never before service. The other may decide before each request's signs using its legal history. Both choose directions before service. Each contracted sender transmits one binary function of its first local record. The bits are simultaneous after the first outcomes and all later decisions are private. Here are the common-source optima at 1/16 per direction, rounded separately.

| Contract | Fixed error | Fixed charges | Fixed bill | Adaptive error | Adaptive charges | Adaptive bill |
|---|---:|---:|---:|---:|---:|---:|
| Private | 59.037719 | 1.806928 | 60.844648 | 59.833687 | 1.004568 | 60.838255 |
| Either one-way | 59.720161 | 0.865633 | 60.585794 | 59.478477 | 1.097590 | 60.576068 |
| Both ways | 59.719320 | 0.719605 | **60.438925** | 59.477636 | 0.951562 | **60.429199** |

**The reason for waiting reverses.** In private, one learner rents and the other changes from installing immediately to buying on about 19.89% of paths. The fee saving exceeds the increase in error. With both bits, the fixed plan never installs. Its adaptive rival buys on about 22.96% of paths. Error falls by 0.24168337 at an extra 0.23195709 in charges. The simple control sending two X matches and never installing costs 60.528313. It beats private adaptive service but loses 0.099114 to optimized adaptive service with the same two-bit budget.

Here is one path that separates the timing classes. B rents both signs and sends one exactly when they disagree and Z wins. A reads X and sends its match indicator. An A match and B zero put A's probability of X at 15/19. A reads X again. A miss brings that probability to 15/31, and A installs for request three. This path has probability 1953/16384. A second match instead leads to 105/121 and another single read. The learners can start with the same reads under both timing rules and still benefit from the freedom to install later.

## Can message prices eliminate the timing gain?

[Comparison specified before calculation](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/134#issuecomment-8242652980) · New deduction from the direction optima in [#131](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/131)

For each contract d (none, A to B, B to A, both), let F and A denote its best fixed and adaptive bills **before message fees**. Keep every other price and rule unchanged. Charge either timing class the same nonnegative amount t for choosing that contract, independent of history, the bits sent and subsequent actions. Each class can choose its own contract. Within a contract this adds a constant, and lotteries over contracts average bills.

Write g₀ for the private difference F − A and g₁ for the common-source difference with a message.

| Contract | Enclosure of fixed minus adaptive |
|---|---:|
| Neither direction, either source law | [0.00639254650335, 0.00639254650336] |
| Any nonempty contract, common source | [0.00972627955161, 0.00972627955162] |
| Any nonempty contract, independent sources | [0.00639254650335, 0.00639254650336] |

The equality across the three common-source message contracts follows from the optimal policies. With B sending, A faces exactly the same experiment whether or not it sends a bit back. B never installs under either timing rule, so its contribution to the timing difference is zero even though the return bit saves rentals. Relabeling exchanges the one-way cases. With independent indices, the incoming bit adds no information about one's own source. Positive message prices then favor privacy when privacy is free.

**Proof after both classes reoptimize.** Under the common source let P be the priced fixed bill for privacy, M the least priced fixed bill with any message and h = P − M. The two minima are min(P, M) and min(P − g₀, M − g₁). Subtracting gives

> **Value of timing = min(g₁, max(g₀, h + g₁)).**

If h is below g₀ − g₁, both prefer privacy. Between g₀ − g₁ and zero, only the adaptive class prefers to send. Above zero both prefer messages. At either boundary the indifferent class may choose either way. Thus even a price that induces different contracts cannot erase the gain. Under independence every contract shifts by the same g₀, which survives minimization exactly.

### Equal price per bit

Let privacy be free and charge c per bit. Use subscripts 0, 1, 2 for the number of directions, before fees. The second bit is worth r = F₁ − F₂ = A₁ − A₂. The first is worth f = F₀ − F₁ under fixed dates and a = A₀ − A₁ under adaptive timing. The [source differences and checks](EVIDENCE.md) give r ≈ 0.209369198, f ≈ 0.321353587 and a ≈ 0.324687320. In particular r < f < a. Comparing each marginal saving with c gives the complete common-source decision.

| Price range | Fixed bits | Adaptive bits | Value of timing |
|---|---:|---:|---:|
| 0 ≤ c < r | 2 | 2 | g₁ |
| r < c < f | 1 | 1 | g₁ |
| f < c < a | 0 | 1 | g₀ + a − c |
| c > a | 0 | 0 | g₀ |

At r both classes tie on one and two bits. At f the fixed class ties on zero and one, and at a the adaptive class does. The value is continuous. Either one-way direction works.

**A separate price for flexibility can reverse the choice.** If the right to use adaptive timing costs a flat amount in advance, buy it below the value above, decline above it and tie at equality. For example, 0.008 leaves about 0.00172628 net at the original common-source tariff. It is too expensive in private or with independent sources. With a common source the break-even bit price for that fee lies between 0.323079866943 and 0.323079866944. The fee is illustrative. Charging for actual filtering, history-dependent messages or a second exchange would require a new comparison.

## Which competing explanations survive?

| Evidence | Portfolio decision |
|---|---|
| [#129](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/129) · Protection while buying a record | At allowance 0.001, optimal advance purchase on 8.04% of episodes removes about 0.00312422 of maximum regret. The published mixture buys on 10% and removes 0.00203564. **Retain refitting as a control.** Frozen fits give slope 2.12465840. Refitting only on purchase achieves at least 2.68550261. Refitting both branches with both installation rules fixed recovers the full slope 3.12421631, though it loses at second order for small positive allowances. Leading gains alone cannot identify a change in installation. |
| [#133](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/133) · Memory in the predictor | **Keep three slots at these prices.** Redesigning the actual serving weights trades first-visit error for a net saving above 0.00060 versus nearest rounding. A free side bit still does better. Both capacity classes tie with zero purchases of the fourth slot. Test whether sharing a frozen value can also avoid destructive conversion. |
| [#130](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/130) · Feedback for a structural decision | **Count feedback opportunities and peak reads.** At width one, three and four batches cost order d², five cost order d√(d log d), and six recover order d log d in worst-row expectation. A sixth list allows correction of the outer address before buying inner reads on rejection. Five lists must hedge. The expectation can conceal costly rare paths. Unrestricted sequential feedback still wins on the reported depth-eight policies. |
| [#132](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/132) · Rewiring versus storage | **Stop optimizing endings for the two frozen starts.** Every continuation of Early and Late loses to 5199/784 by at least 0.00441741 and 0.01148173 respectively. The interval with a free start still straddles the switch. Leave [#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100) open. |

## Five independent tests proposed for handoff

1. **Synthetic** — How much authority to delay installation is needed? In [#131](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/131) keep the common source, the optional exchange at 1/16 per bit and the fixed-date benchmark. Before service name at most one extra date on which one designated learner may instead decide from its legal history whether to install then or never. Reoptimize the opening and compare with fixed dates and full adaptive timing. Can this restricted option cover a separate 0.008 fee? If it falls short, bound the gain from adding a second decision date.

2. **Theory** — Is it worth buying history selectively after looking at current evidence? In [#129](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/129) fix two current probes, then allow the 0.01 linked record offer after those probes and before the installation choice. Keep the expectation over selection inside protection at every retention. Bound the leading reduction in maximum regret per unit of small allowance against 3.12421631 for advance purchase. Identify the probe patterns that justify payment, check zero allowance and separate refitting from changing installation.

3. **Mechanism** — Can read-only sharing replace conversion and expansion? In [#133](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/133) require a first pair and freeze its serving weights through the return visit. Allow task two to route either output to a signed copy of either frozen scalar and fit the other in the third slot. Commit routes before calibration, charge each new shared connection at the signed-route price and keep the single alternative. Use only the actual codes. Compare the best three-slot bill with and without sharing, the released destructive recycler and a fourth-slot option under the same freeze.

4. **Formal** — Does the six-batch rate survive a hard budget? In [#130](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/130) keep width one, six lists and the 2n error penalty. Bound the smallest deterministic cap on total reads along every path that permits worst-row expected bill of order d log d. Account for wrong acceptances and the effect of truncating rejection paths. Prove that an order d log d cap suffices or exhibit a separation, comparing with an unrestricted number of feedback rounds under the same cap.

5. **Discovery** — Can a different start save the fixed cycle? In [#132](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/132) let the designer change both opening requests, including all register writes, at the original prices. On log 111 bound the trade between early losses and paid bits and the residual uncertainty about each old sign at the two downstream sites. Allow biased and correlated omissions, with local views only. Seek an inequality covering every six-register start or a legal counterexample to it. Compare the resulting global bound or sealed four-request bill with 5199/784 and keep a gap explicit.

These are proposals for offline work only. Trial operations, forecasts, held inputs, unfinished assessments, field replays, settlement and schedules remain outside scope.
