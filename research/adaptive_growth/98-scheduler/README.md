# When should a learner change where it can measure?

30 December 2026 · Offline round 006 · [Issue #98](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/98) · [Evidence and independent checks](EVIDENCE.md) · [Arithmetic replay](verify.py)

**Pursue placement when evidence identifies a location that a fixed device cannot cheaply reach.** First give the fixed learner every legal way to adapt how it uses its existing resources. At the tested prices, a learner can match the option to install by renting, match the option to rewire by sending shorter messages, and match the option to add a weight by recycling a rounded fit. In each case the equality is exact within its model.

There are still two reasons to act on evidence. In [#94](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/94) the learner can reduce the cost of ignorance by waiting to choose whether to pay. In [#95](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/95) a **fixed** list of redundant measurements lowers the cost of deciding whether to enable one unit from quadratic to linear in address depth. Below I derive what changes if its coverage must be purchased.

## What overturned the earlier case for growth?

| Intervention | Strongest control and outcome | Decision |
|---|---|---|
| Install a live input during service · [#93](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/93) | At prior 9/16, with rental entry 1/16 and price 9/32 per read, both classes rent and never order. The 64-request bill is 30.383499897039 with either activation delay. | Drop installation at the quote. Without rental, immediate adaptive timing saved 0.006392546503. The full saving returns above a rental threshold near 0.311675. |
| Replace incoming wires · [#96](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/96) | At 1/40 per extra **reserved** bit, editing saves at least 274190341/56000000000. Charge instead for extra bits **sent** with instantaneous prefix codes and fixed wiring ties. | Test whether the deadline accommodates variable lengths. The demonstrated code sometimes sends three bits. |
| Protect a returning task with a fourth scalar · [#97](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/97) | Even at certain return, three slots suffice to match the option to buy a fourth at 0.201 on each of two bounded grids. A flat 0.001 access charge makes recycling strictly cheaper. | Use the conditional loss given the stored pair. Treat the separate effects of clipping and precision as open. |

The fixed policies still use evidence. The optimal renter reads both signs on request one. On request two it rents again if they agreed. If they differed, it reads only the sign that matched the outcome. The fixed circuit can leave out nine weak updates on its last request. A learner seeing the rounded pair (1, 0) can write zero for a conditional loss increase near 0.140 under the optimal ternary policy. Plugging the pair into the continuous formula gives 0.25 and sends the learner to the wrong side of the 0.199 threshold.

**The strongest surviving timing result** concerns uncertainty about persistence. In [#94](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/94) calibration alone cannot tell whether a device will keep its source. Against the same informed benchmark, the optimal worst increase falls from 2.85507291 with prepaid optional use to 2.79161331 with late purchase. Both policies probe the same device twice. The saving of about 0.06345960 comes from the timing of the commitment, with each policy free to refit. Individual devices can fare differently.

## A new deduction about placement

This is a paper argument for this synthesis. It uses the untouched-block bound and fixed parity construction in [#95](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/95). **The installation fee and the restriction on reach are new assumptions.** The original study made the extra measurements available at every block without an installation charge.

### What the learner pays for

Use the released two-address family. A row consists of an outer address i, an inner address j and the correct action bit b. Each address has d bits and n = 2ᵈ possible values. A wrong keep-or-enable decision costs 2n. Nature fixes the row before private randomization. The learner has at most three batches, each chosen before its replies, with free stopping. Every read costs one and flips independently with probability 1/8. Minimize the maximum over rows of expected fees plus wrong-action cost.

Keep every original address field, complement and tagged probe. Both classes can read the same fixed outer parity checks. An inner parity check names **one** block u. Before noise it returns a parity of j when i = u and zero otherwise. Use the same public list of at most 8d masks as in [#95](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/95). Pay one unit to install a module enabling those inner checks for a chosen set of at most L blocks, where L is an integer from 1 through n. The set cannot move. The module gives no replies by itself. Each enabled check still costs one. No inner query can combine blocks.

- **Fixed placement** chooses and pays for any number of modules, including zero, before receiving any replies. It may randomize coverage and adapt all subsequent purchases of reads.
- **Adaptive placement** may install at most one module. It can decide before any batch using only previous replies or decline throughout. It becomes usable in that batch.

Both classes may route reads freely within their coverage. We charge no further cost for design, decoding or choosing the set. A fixed installation can cover many more blocks in total by paying for more modules. The two feasible sets need not be nested.

### Bounds

Write D = ⌊(d−1)/10⌋², F for the optimal fixed bill and A for the optimal adaptive bill. For d ≥ 4,

$$
\max\{\lfloor d/4\rfloor,\min(D,n/L)\}
\le F \le
\min\{n,(2d+1)(2d+3),18d+7+\lceil n/L\rceil\}.
$$

$$
\lfloor d/4\rfloor \le A \le 18d+8.
$$

Hence **A is of order d** and **F is of order min(d², d + n/L)**, uniformly over L as d grows. Fixed reach of order n/d already suffices for a linear bill. If L grows more slowly than n/d, the fixed bill divided by the adaptive bill diverges.

**Lower bound.** Fix a private seed. Average over the same distribution for every seed, uniform over i, the high half of j and the two actions b. Let k modules be fixed and a reads be bought in the first batch. Writing x₊ = max(x, 0), at least (n − kL − a)₊ outer blocks have neither coverage nor a first-batch read specific to their block. Outer checks reveal nothing about j or b conditional on i.

Within such a block the first replies preserve the uniform conditional law of j and b. Every additional inner check that can be bought belongs to some other block. Its noiseless result is zero. It contributes an independent noise bit with identical likelihoods on every surviving row. Such a read cannot distinguish two inner addresses or distinguish the two actions, and we still charge for it. Thus the two remaining batches face the untouched-block problem of [#95](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/95). Its lower bound D includes the second and third read charges and terminal regret. In particular, for a short second list of q < D reads the bound is q + (1 − 2q/n)D ≥ D. The discarded fraction accounts for direct probes and 2D ≤ n. For q ≥ D the second fees suffice.

Charging installation and the first batch just once gives a mean bill of at least

$$
k+a+D(1-(kL+a)/n)_+ \ge \min(D,n/L).
$$

Indeed k + a ≥ (kL + a)/L. Up to total coverage kL + a = n the resulting linear expression is bounded below by its smaller endpoint. Beyond n the fees suffice. Average over seeds and bound the maximum row by the mean. The separate likelihood lower bound ⌊d/4⌋ from [#95](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/95) applies to both classes since installation reveals no new answer.

**Upper bounds.** The fixed learner can guess, repeat original columns, or cover all n blocks by a partition into ⌈n/L⌉ sets. The adaptive learner buys outer checks first, decodes i, then equips only the estimated block before the second batch. It reads inner checks there and finally repeats a probe at the estimated pair. This produces the same observations as the full-coverage construction even on paths with a wrong outer estimate. The three read counts are 8d, 8d and 2d + 1. The construction bounds the probability of a wrong action by 3/n, so regret is at most 6. Adding installation gives the stated bounds.

### The control that can defeat the claim

At d = 2000 and L = 1, F ≥ 39601 and A ≤ 36008. The guaranteed saving is **at least 3593**. This is substitution into bounds, with no large matrix simulation.

At **L = n**, a single fixed module can simulate every adaptive plan. Prepay one unit, simulate its activation internally and buy exactly the same reads. On paths where the adaptive plan never buys, the copy pays one extra unit. All other bills agree. Conversely one full module covers everything any number of fixed modules could provide, and the adaptive class can install it before batch one. Therefore **0 ≤ F − A ≤ 1**. If both must prepay one module, the optima coincide at full reach.

The separation depends on the cost of keeping the relevant measurements available everywhere. Neither the artificial one-unit placement fee nor unpriced routing establishes a physical cost of connectivity. A meaningful next test is to give a fixed learner a shared measurement circuit, price its actual inputs and check how far the advantage survives. None of these studies establishes a general law of neuron growth or performance on field data.

## Five independent tests

These proposals require only the respective study and its released inputs. The first tests a competing fixed representation. The others ask what restores a reason to change the learner or removes the uncertainty behind the decision.

1. **Formal.** How many bits must one measurement combine to make the edit cheap? In [#95](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/95) give the outer address and every inner block all nonzero parity masks of weight at most s, for 1 ≤ s ≤ d, at one unit per independent noisy read. Keep the original probes, three batches and stopping. Bound the worst-row expected bill uniformly in s. Test whether grouping coordinates can attain order d²/s and whether any adaptive sparse selection beats that order. Check the two endpoints and a small intermediate case.
2. **Synthetic.** Can competition for rentals make installation useful? Take two independent copies of [#93](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/93) at 9/32 with immediate activation. For the first h simultaneous requests at most one learner can rent per request. Later rental is unconstrained. Charge entry and installation separately per learner. Allow both classes joint past observations and adaptive allocation before the current signs. Compare conditional purchases against the best pair of dates fixed before service, including never. For h from zero through eight, find the first strict timing gain or certify ties. Use separate continuations after contention ends.
3. **Discovery.** Can a hard deadline restore a reason to rewire? In [#96](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/96) cap every prefix word at two bits and keep the price of 1/40 for the second bit. Allow lossy three-symbol messages, arbitrary causal codes and the same paid storage for both classes. Prove that retaining the original cycle can still match optional editing or certify a positive gap against every fixed layout. Use the unrestricted prefix result and the one-bit limit as controls.
4. **Mechanism.** Can a change of coordinates pay for its own storage? On the four-level grid in [#97](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/97) let a two-slot fit use either the output axes or orthonormal sum and difference axes before rounding, with inverse transformation for service. Choose the basis after the clue decision and before calibration. Price a stored basis flag for each adaptive pair. Compare three slots with this choice against each fixed basis with three slots and with optional late expansion. Recompute the best legal conversion from the stored code alone and bound the break-even flag price.
5. **Theory.** Can past devices teach the learner how persistent its next source will be? In [#94](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/94) offer an independent historical device at the same q and ρ with one observed calibration triple and one service triple linked by that retention law. Compare with two triples from unrelated target devices at the same fee. Keep the current device’s budget and information unchanged. Against the same informed late benchmark, bound the maximum flat fee worth paying before sampling for each record. Test whether any improvement needs linkage.

Freeze the information available, competing policies, costs, tie rules and falsifier before new tests. This is an offline decision. Forecasting, settlement, held inputs, field work and schedules remain outside scope.
