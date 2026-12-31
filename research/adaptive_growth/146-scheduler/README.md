# Can a better-timed routing decision replace a fourth weight?

30 December 2026 Pacific · Offline round 010 · [Issue #146](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/146) · [Evidence, papers and independent reviews](EVIDENCE.md) · [Arithmetic replay](verify.py)

**Yes, on the four-level grid.** Keep both old weights frozen and occupied. Let the learner choose a signed route after seeing the same two calibration labels used for fitting. Three scalar slots can then produce every prediction of a fresh pair. At the stated prices the fourth slot saves **exactly zero** when both classes have this right. With routes committed before calibration, the independently reviewed result in [#141](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/141) instead gives the fourth slot a saving of about 0.001943 per episode.

**Decision.** Compare growth against a fixed number of weights with equally informed routing. Charge for the route and for any extra information or delay needed to select it. In this example the apparent shortage of weights depends on a commitment deadline. The new construction still changes a connection. It establishes a limit on the need for more scalar storage, with no claim that a static circuit or a trained neural network already implements the rule.

## One change to the experiment

[Comparison recorded after reading the five studies](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/146#issuecomment-8244173789) · This deduction and its checks belong to the synthesis.

Use the independent two-task law in [#141](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/141). The first task returns after the second. Its two actual serving weights stay in their original slots on both visits. No conversion, extra memory of task one, replay or service feedback is available. For each new task the two gains are G and HG. G is standard normal. The score is uniform on the interior hundredths and gives the probability of a positive sign H, independent of G. A clue costing 0.020 reports H correctly with probability 0.72. Calibration observes both gains with independent standard normal errors. Keep the clue decision before the labels. Each visit charges mean squared error across the two outputs. Conditional on calibration, the part of this loss affected by the weights is half the sum of their squared distances from the two posterior means. Keep the original prices.

Move the **task-two route choice** to just after calibration for both classes. The learner may now choose the type of connection, its sign and, for a copy, its source and destination using the labels it already has. A fourth-slot offer can retain its original timing. Even allowing it to wait through calibration cannot improve the comparison. As in the source, charge 0.001 for the one signed connection, including positive copies. Assume no extra charge for the later selection itself, then test that assumption below.

### Why the same pair fits in three slots

Let x and y be the two new posterior means. Round them separately to the nearest levels in {−1, −1/3, 1/3, 1}, preferring smaller magnitude and then larger signed value on ties. Call the results a and b. This pair minimizes conditional squared loss among **all** outputs on the grid. Let w be the first frozen weight.

| New pair | Three-slot implementation | Example with w = −1/3 |
|---|---|---|
| Equal magnitudes | Fit a single scalar z in slot three with relative sign s = b/a. Serve (z, sz). | (1, −1) uses z = 1 and s = −1. |
| Different magnitudes | Exactly one coordinate has magnitude equal to that of w. Copy w there with the required sign and fit the other coordinate in slot three. | (1/3, 1) uses −w and a fitted 1. |

**The prescribed fit works even at ties.** The single rounds (x + sy)/2. For s = 1, x and y occupy the same rounding interval, so their average stays in it. For s = −1, x and −y round to a except possibly when y = 0, since zero rounds positive. In that exception a = −1/3 and x is strictly negative with magnitude at most 2/3. Halving x still rounds to −1/3. The copy case leaves the free coordinate's ordinary fit unchanged. The rule needs no information about the first task beyond a physical weight it can read.

The construction works for all 16 old codes and 16 new codes. The desired rounded pair is a calculation during fitting. The serving model retains only the original pair, one new scalar and the chosen connection. It also explains the difference from [#141](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/141). A copy chosen **before** calibration forces a fixed value onto an independent centered target. A copy chosen **after** calibration goes to a coordinate that already wants exactly that value up to sign. The old value need not predict anything about the new task.

**How much route choice is hidden in this result?** Count a route as a single with a chosen sign, or a copy with fixed source, sign and destination. For each fixed old code, consider menus that can serve all 16 new pairs.

- If the old magnitudes differ, four routes suffice. Copy onto the first output from either old weight with either sign. Fit the second normally. Each route can serve at most four codes, so four are necessary.
- If the old magnitudes agree, six routes are necessary and sufficient. When both new magnitudes equal the absent magnitude, the two relative signs require both singles. Mixed pairs require four distinct copy choices because either output can match and either sign can be needed. The construction uses just these six routes, with one fixed source for copying.

These are counts of available choices. Only one connection serves the new task. The proof does not price the selector's implementation or claim that every system stores a route for free.

### What the freedom to wait is worth

A fresh pair on a purchased slot costs 0.201 with no route fee. The three-slot rule attains its minimum conditional loss for 0.001. This comparison holds after any score, clue and calibration pair, for any old code. A learner with a purchase option can always skip it. Conversely, replace each purchase by the construction, holding the clue policy fixed. Thus the two reoptimized classes tie, even under randomized policies. A purchase to fit a fresh pair would cost an extra 0.200 on each such branch. If the only varying price is the fourth slot, its break-even price in this new model is exactly 0.001.

| Policy | Expected bill for all three visits | What is fixed |
|---|---:|---|
| [#141](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/141) Single or Share | [5.19251780, 5.19251840] | Old pair frozen, route before labels |
| [#141](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/141) Late | [5.19057481, 5.19057543] | Old pair frozen, fourth slot available after clue, route before labels |
| Destructive recycler reported in [#141](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/141) | [5.11005261, 5.11005460] | May change old predictions |
| New feasible policy with deferred routing | **[5.10844243, 5.10844319]** | Old pair frozen, repeat the first clue rule on task two |

**Derivation.** Let L be the study's expected first visit loss, in [1.49266262970, 1.49266288113]. Ask at scores 0.19 through 0.81 inclusive, at expected cost C = 0.020 × 7/11 per task. Repeat that rule on the independent second task. The rounded pair is attainable on every visit. The return uses the original fit and incurs no new clue fee. With three reserved slots, two installations and one signed route the bill is

> 3L + 2C + 0.600 + 0.004 + 0.001.

This feasible policy beats the original frozen buyer by **more than 0.08213162** and the released recycler by **more than 0.00160942**. Those are conservative amounts of extra cost the policy can absorb per episode in the respective comparisons. They apply to the published rivals with their original decision rules. Giving the recycler later routing as well would require a separate comparison.

**Bound versus estimate.** The first task minimizes twice the visit loss plus its clue fee, giving 2L + C. Its continuation is independent of the code because every old code works. For any one-visit rule with loss l and nonnegative clue cost c, repeating the fit on a return gives 2l + c ≥ 2L + C by first-task optimality. Hence l + c ≥ L + C/2. The optimized deferred bill is therefore between **5.10207879 and 5.10844319** under the source's arithmetic assumptions. Both stored quadrature orders suggest skipping the second clue at every score and give about 5.10522731. That last value is a numerical check. Neither the dominance proof nor the feasible bound depends on it.

**A falsifier for generalization.** With magnitudes 1/5, 3/5 and 1, old code (1, 1) and target (1/5, 3/5), a signed single cannot supply unequal magnitudes and a signed copy supplies the wrong magnitude. Universal coverage fails immediately. Whether this matters in expectation depends on how often the missing predictions arise, how close the alternatives are and what expansion costs.

## What else can timing explain?

The other four studies change different constraints. Compare costs within a row only. The [evidence index](EVIDENCE.md) gives the exact inputs, checks and open limits.

| Evidence | Decision |
|---|---|
| [#144](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/144) · Choosing what to learn | At a record fee of 0.01, selecting purchases after two probes increases the small-allowance regret reduction per unit from 3.12421631 to 15.39330938. The probes identify when evidence can change installation. Freezing fits retains 14.95399156, while imposing the same unaided installation rule on both branches leaves 1.32735912. Keep the selective rule under shared retention. Zero allowance still forbids purchase. |
| [#143](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/143) · Choosing when to install | One discretionary date at request 3 saves 0.005910 before the fee. The best pair at 3 and 7 saves 0.006907. Both fail to pay 0.008. Full discretion saves 0.009726 before the fee. Decline both restricted contracts. Test whether a delivery delay destroys the gain from choosing when to order. |
| [#142](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/142) · Being able to finish a rare recovery | Even read-by-read feedback needs a quadratic worst-path reserve for expected cost of order d log d. Six batches also suffice with a quadratic cap. Budget for the rare recovery separately from average usage. Test whether many independent decisions can share a smaller reserve per decision. |
| [#145](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/145) · Delivering information through fixed wires | The new lower bound of 6.6246313 and best feasible bill of 6.646347 still bracket the switch at 6.631378. Neither strict value nor a tie is established. Keep [#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100) open and check whether the local minima can coexist. |

## Five independent next tests

1. **Mechanism** — Does a third magnitude restore demand for a fourth slot? In [#141](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/141) use levels ±1/5, ±3/5 and ±1, both old slots occupied and frozen. Let both classes choose signed singles or copies after the same calibration labels. Allow the fourth-slot decision after those labels too. Optimize the first codes for both visits and charge their distortion. Bound the fourth slot’s break-even price against the best three-slot policy, including the original 0.201 price. A missing code alone cannot establish a positive saving.

2. **Synthetic** — Can a single conditional installation order with delivery delay replace the full option in [#143](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/143)? Let a designated learner place one irrevocable order at a stopping time before current signs. Installation becomes usable one request later. Keep the common source, optional exchange, service prices and 0.008 fee. Reoptimize openings and private reads against binding dates, the best two predeclared opportunities and immediate full discretion. Determine if the delayed option still covers its fee and identify which histories change the decision.

3. **Theory** — Does [#144](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/144) still justify buying linked history when retention can drift between devices? Give the historical device a retention within δ of the current rate, keeping the shared population and two probes. Require protection at each current rate against every admissible historical rate. Find a positive drift radius with a selective advantage over advance purchase or prove immediate collapse. Include a completely unrelated rate and distinguish refitting from changing the installation rule.

4. **Formal** — Can a shared reserve amortize the quadratic cap in [#142](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/142)? Serve m independent noisy edit instances under one deterministic total read cap. Nature fixes all rows before coins, each query addresses one instance and the bill sums reads and 2n per mistake. With unrestricted feedback, bound the growth of m needed for both cap and worst-row expected bill to be of order m d log d. Compare pooling with separate equal caps and price simultaneous hard cases, timeouts and all errors.

5. **Discovery** — In [#145](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/145) how much does the bound lose by allowing incompatible local relay tables? On log 111 require a single second-word rule wherever the sender has the same legal view across two disclosed contexts. Charge the original bits and six registers. Bound the resulting compatibility penalty against the remaining gap to 5199/784. Give a checkable dual bound or compatible minimizing tables for the relaxation, distinguishing either from a feasible full program.

Proposals for offline work only. No follow-up has been dispatched. Forecasts, trial operations, settlement, held inputs, unfinished assessments, field replays and schedules remain outside scope.
