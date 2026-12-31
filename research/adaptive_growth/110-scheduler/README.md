# Who should pay for a private input?

30 December 2026 Pacific · Offline round 007 · [Issue #110](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/110) · [Evidence and independent reviews](EVIDENCE.md) · [Arithmetic check](verify.py)

**Price an extra shared channel before recommending private growth.** In [#105](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/105), competition on just the first request makes the option to install later using past observations worth more than any pair of dates fixed in advance. The decisive action happens before anyone learns the source. One learner enrolls for rental and the other declines. Only the nonmember benefits from waiting to install. Requiring both to enroll would hide nearly the entire effect.

The strongest evidence for **using information to choose structure** comes from [#107](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/107). Two observations from one earlier device help decide whether to buy a port, even against a policy allowed to refit from the same evidence. The two devices share a probability of retaining their source from calibration to service. Two unrelated observations have zero value under the study’s criterion. This suggests a competing strategy for the rental problem. When sources are related, let learners share observations and measure how much private capacity they still need.

## What changes the recommendation?

| Test | Result | Decision |
|---|---|---|
| Competing for a rental · [#105](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/105) | With no contention, both rent and never install. With one rental available per request for the first h requests (1 ≤ h ≤ 8), adaptive timing saves 0.006392546503 per pair of learners. | Keep the option for a learner without rental access. Price extra shared access as a competing investment. |
| Learning from a previous device · [#107](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/107) | Linked calibration and service observations reduce the worst increase over the informed benchmark by 0.07256822 before fees. At a fair population mix and half retention the linked minimax policy loses about 0.04133187 to the unaided policy. | Test a guarantee at each retention rate before recommending broad use. |
| Choosing coordinates · [#108](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/108) | On the four-level grid, fixed output axes tie free basis selection and beat every positive flag price. Adding a fourth scalar never helps in these classes. | Drop the paid basis choice here. Test storing information about rounding error instead. |
| Choosing measurements · [#106](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/106) | At address depth d, limiting each noisy parity read to s address bits gives optimal cost of order d²/s in three batches. Fixed groups attain this order. | Test whether more feedback rounds can substitute for wider measurements. |
| Rewiring under a deadline · [#109](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/109) | At 1/40 per extra bit the two-bit cap reduces the possible saving from editing below the one-bit guarantee. The two-bit saving could still be zero. | Keep the sign open. A search restricted to uniform early lengths or injective forwarding would miss any fixed tie. |

These are separate models. The numbers do not share a scale. No result here establishes autonomous neuron growth, measured hardware savings or performance on field data.

## What the shared limit actually changes

Each learner faces 64 requests. Its hidden source stays fixed, X with prior probability 9/16 and Z otherwise. The outcome copies its source sign with flip probability 1/8. The two learners’ sources are independent. The signs are fresh, fair and independent. Flips are independent across learners and requests. One read is included with free switching. A learner can pay 1/16 before service to rent second reads at 9/32. Installing a private port before the current signs costs 1/2 once and 5/32 per second read. Activation is immediate. Private reads use no rental capacity.

Both classes can coordinate using the joint past and adapt all read decisions. Read sets are chosen before current signs. Predictions come before outcomes. Fixed dates bind at enrollment and include never buying. Adaptive dates can depend on earlier observations. Charges add to squared errors over the deployment.

| First h requests share one rental | Best fixed bill | Best adaptive bill | Optimal memberships | Timing saving if both must enroll |
|---|---:|---:|---:|---:|
| h = 0 | 60.767000 | 60.767000 | 2 | 0 |
| h = 1 through 7 | 60.844648 | 60.838255 | 1 | 0 |
| h = 8 | 60.844648 | 60.838255 | 1 | 0.000000768676 |

For h = 1 through 8 the renter never installs. The fixed nonmember buys on request one. The adaptive nonmember buys on about 19.89% of histories, first possibly on request four. Its plan raises the pair’s expected squared error from 59.037719 to 59.833687. Avoided fees more than cover the increase. This is a saving on the priced objective despite lower predictive accuracy.

## New deduction from the first request

I extend the first-request comparison in [#105](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/105) to a pool of independent learners and then price a competing investment. These are analytic deductions for this synthesis. The reviewed joint replay covered two learners and h from zero to eight.

### A pool of N learners

Keep the same law and fees for N independent copies. The simultaneous rental limit on request one is K, with 0 ≤ K ≤ N. It may vary on later requests but must always be at least K. Assume a common pool, no eligibility restrictions beyond enrollment, free coordination, and total expected cost as the objective. The limits are set before service. Each learner can enroll separately.

Use the exact single-learner values denoted below by letters. The displayed bills are rounded.

| Symbol | Best feasible single-learner rule | Bill |
|---|---|---:|
| m | Enroll, unrestricted rental, no purchase | 30.383499897039 |
| a | No enrollment, adaptive installation | 30.454755230417 |
| f | No enrollment, fixed installation date | 30.461147776920 |
| d | Enroll but no rental on request one, unrestricted continuation | 30.465343570018 |

The decisive inequalities are **m < a < f < d**. The last comparison includes the sunk entry fee. Starting with X gives d. Starting with Z costs 30.537992149993. A member who installs immediately pays f + 1/16, also higher. Without competition, the member never needs to buy even with adaptive dates.

**Claim.** In either class, write b for the optimal nonmember bill, f or a. The optimal pool bill is

$$
K m + (N-K)b.
$$

**Proof.** Condition on the initial private coins, enrollment and first allocation before any current sign. Let E learners enroll and R actually rent on request one. Then R ≤ min(E, K). Remove all future competition for a lower bound. Each learner’s source remains independent of the others given the full observed history and randomization. Indeed, at a fixed history the read sets are determined and the likelihood of the newly observed data factors by learner. Induction from the independent prior preserves the product posterior. After relaxing the limit, the feasible actions form a product. Carry any binding dates in the local states. Starting from zero terminal costs, the minimum of the sum of local costs and expected continuation values is the sum of local minima at each step. The other learners’ histories therefore cannot lower an individual optimum.

The R renters therefore cost at least m each. Every enrolled learner who does not rent on that request costs at least d, even allowing an immediate order. Every nonmember costs at least b. Subtract the claimed bill from this lower bound. The difference is

$$
R m+(E-R)d+(N-E)b-[K m+(N-K)b]
=(K-R)(b-m)+(E-R)(d-b).
$$

Both terms are nonnegative. Equality requires E = R = K. Enroll any K learners, give each its unrestricted rental policy and use the optimal nonmember policy for everyone else. Since d > m, the unrestricted rental policy rents on request one. These plans fit every later limit and attain the bound. Averaging over coins preserves the result. This proves a timing saving of **(N−K)(f−a)** for the pool. It also explains why extending the initial shortage alone cannot change the winning bills.

### Buy another shared channel or keep the private option?

Now offer both classes an additional choice before enrollment. For c ≥ 0 per channel per deployment, each extra channel increases the limit on **every** request by one, capped at N. All enrollment and use fees still apply. This competing investment is a new assumption. No price for hardware was observed.

Buying x channels, 0 ≤ x ≤ N−K, costs xc and replaces K with K+x in the formula. Optimizing x gives

$$
K m+(N-K)\min\{b,m+c\}.
$$

Each additional channel is worth **a−m ≈ 0.07125533** to the adaptive class and **f−m ≈ 0.07764788** to the fixed class. Use the exact differences at equality.

| Channel price | Choice for the remaining N−K places | Timing saving per initially uncovered learner |
|---|---|---:|
| c ≤ a−m | Both can cover everyone | 0 |
| a−m < c < f−m | Fixed buys all extra channels. Adaptive buys none. | m+c−a |
| c ≥ f−m | Both can retain the initial limit | f−a |

At a class’s threshold any number of extra channels ties for that class. At the illustrative price **0.075** the remaining saving is about **0.00374467** per uncovered learner. Thus a strict advantage against fixed purchase dates can disappear when that same fixed learner can expand a shared resource cheaply.

The proof needs independent sources and the first limit to be a minimum. A common source could make another learner’s outcome informative. A later, tighter bottleneck could prevent the construction from attaining the lower bound. Neither case is covered.

## Five independent next tests

These are offline proposals. Each uses only its own study and released inputs. The first directly tests the independence assumption above.

1. **Synthetic.** Can two learners share evidence instead of adding private inputs? At h = 1 in [#105](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/105) give them the same hidden source with independent signs and flips. Offer both classes access to a common history after each pair of predictions and outcomes, at one fee before service. Compare optimal enrollment and installation timing with and without disclosure. Without it, preassign the first rental and keep all later observations and decisions private. Bound the fee worth paying for shared history, and test whether the timing gain survives. Use independent sources as the control.
2. **Theory.** Can linked evidence improve the worst case without hurting any retention rate? In [#107](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/107) use the free linked record and minimize the same maximum increase subject to matching or beating the unaided rule’s worst-population bill at each ρ. Use the displayed unaided rule as the fixed baseline. Allow randomized installation and refitting. Give a strict improvement or a bound ruling it out, checking the entire continuum and whether equality with the informed rule at the unaided rule’s working retention λ (about 0.49266) constrains every safe policy.
3. **Mechanism.** Would a stored residual bit make expansion useful? In [#108](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/108) keep the output basis and four levels. When the first fit uses a pair, allow one paid bit computed from its calibration evidence. Keep the initial prediction unchanged and use the bit only for later decisions. Commit to the bit contract before either score. Optimize or bound the partition of histories within each stored code, with no other side state. Compare optimal recycling and optional fourth-slot purchase under the same bit contract and find how much the bit can earn.
4. **Formal.** Can sequential feedback substitute for wide measurements? In [#106](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/106) restrict width to one and allow a fresh decision after every paid noisy reply. Keep the probes, noise, penalty, adverse row before private coins and free stopping. Can a learner validate an estimated address with noisy probe pairs and retry for a subquadratic worst-row expected bill? Bound the order against arbitrary sequential strategies. Charge failed attempts and wrong acceptances. Check a finite case against the three-batch controls.
5. **Discovery.** Can a fixed code meet the two-bit deadline once adjacent decisions must agree? In [#109](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/109) at 1/40 on log 111, strengthen the lower bound by requiring the same prefix book and encoder on histories indistinguishable to the deciding site across neighboring paths. Preserve variable lengths and noninjective relays. Compare the new bound with 5199/784 and audit it against both sealed schedules. Alternatively certify a legal fixed code at or below the switch. Report the remaining interval if neither side separates.

Freeze the available information, charges, controls and falsifier before new calculations. Trial operations, forecasts, settlements, held inputs, new field work and schedules remain outside scope.
