# When does information justify changing a connection?

30 December 2026 · Offline round 004 · [Issue #74](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/74) · [Evidence, exact revisions and checks](EVIDENCE.md)

**Pursue changes to connectivity when a fixed path cannot deliver enough information by the decision deadline.** The strongest result is a controlled reversal. A fixed graph with memory ties the best editable graph when messages have unlimited width. Limit each wire to one bit per hop and rewiring strictly improves the optimized bill, even with arbitrary causal coding. The edit changes where information travels while keeping the wire count constant.

The evidence for adding capacity is more conditional. A live second input can pay over a deployment by helping both the current prediction and subsequent learning. Cheaper delayed feedback can replace it. A pool of existing weights can beat ordering more as needed even under shared demand. The evidence supports a decision rule for these models. Price the best fixed alternative with the same information and deadlines, then require a strict saving after the cost of the change. The studies use different losses, horizons and tariffs. Their numerical gains cannot be ranked across tasks.

## The strongest test of structure · [#73](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/73)

Six sites predict the mean of two predecessors’ current signs on a hidden cycle. Each sign is copied with probability 3/4 and otherwise redrawn fairly. Each of four requests allows two synchronous hops. Choose any permutation before three independent readings of the hidden cycle, each wrong with probability 1/4. The readings cost 3/16 in total. After the readings both classes can buy initially empty six-bit registers for 1/8 per site. Only one class may change its permutation once at 2 per replaced incoming wire. There is no service feedback.

| What both classes can use | Saving from the option to rewire |
|---|---:|
| Unlimited messages and paid storage | 0, both pay 68445/14336 |
| One bit per hop and no storage | 33/64 |
| One bit per hop and paid storage | Between 0.00958 and 0.25502 |

**Why the sign is known despite overlapping cost intervals.** Start on either candidate cycle. On seven of eight ordered calibration logs, even a compulsory edit with unlimited messages costs more than plain retention. The two classes can use the same best retention policy on those logs. On the opposing unanimous log, of probability 7/32, changing three wires and forwarding plain bits costs 5199/784, about 6.63138, excluding the common calibration charge. Staying costs at least 6.67517.

A bound using only current outputs reaches about 6.53911 with every site equipped and cannot decide the comparison. The same transmitted bit may also be the only way to get a fresh sign four hops away by the next request. Charging both deadlines against the same code raises the lower bound for every register allocation. The other 718 starting permutations lose even with unlimited messages to a feasible one-bit editable policy. Exact one-bit optima and the best fixed layout remain open.

### How much more could a wire change cost?

**New sensitivity calculation from the released bounds.** Add a nonnegative charge $s$ per changed input to the original price of 2. Keep all other choices and fees unchanged. This prices the change only when made. The following sufficient conditions leave the exact crossover open.

- **At 2.014 per wire the edit still wins.** Write $L=3210218485399/480918896640$ for the conditional lower bound on staying and $C=5199/784$ for switching. From either named cycle copy the fixed policy on seven logs and switch on the eighth. The saving is at least $(7/32)(L-C-3s)$, strictly positive for $s < (L-C)/3$ ≈ 0.01459963. Against any other starting layout the editable alternating policy has baseline advantage at least $(607077-588705)/114688$ and pays the same expected surcharge $21s/32$. At $s=0.014$ the overall guaranteed saving exceeds 0.0003935.
- **By 2.583 per wire the classes tie.** Every genuine permutation change replaces at least two inputs. On the adverse log even the best unlimited-message edit at the original price costs $C$. Any one-bit edit at the new price therefore costs at least $C+2s$. A fixed alternating code costs $27945/3584$ on that log. For $s$ at least $29247/50176$ (about 0.582888), staying is at least as good on every log from a named cycle.
- **Other starts cannot restore a win at that price.** Fix the random seed. A deterministic plan that ever edits does so with probability at least 3/32, the smallest probability of an ordered log. From any other start its bill is at least $607077/114688 + 3s/16$ using the unlimited-message lower bound. This already reaches the fixed witness bill $19311/3584$ at $s=3625/7168$, below the previous cutoff. A plan that never edits is fixed. Averaging over seeds preserves the comparison, and optional editing can always decline.

The [arithmetic check](verify.py) reconstructs these inequalities. They assume the same six sites, deadlines, calibration law and free coding work. They give no hardware price estimate.

## Four ways to misattribute a gain

### Timely information or better selection · [#70](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/70)

A hidden fair choice between X and Z persists for 64 requests. The two signs are drawn independently and fairly on each request. The outcome copies the chosen source with flip probability 1/8. All learners observe the outcome after each prediction. **Live** may read both signs before predicting. **Commit** orders a delayed copy of the skipped sign before seeing either sign. **Select** decides after the first sign and the outcome. The delayed sign arrives before the next request. All three pay 1/2 for access. **One** switches freely between choices of a single live input.

At 5/32 per extra read, Live pays **30.479394**, One 30.545112, Select 30.800266 and Commit 30.837805. Delivering the sign immediately on Commit’s own orders accounts for 0.358380 of Live’s 0.358411 advantage over Commit. Selecting delayed orders after the outcome saves only 0.037539 over Commit.

Hold Live’s use price fixed. At **0.06 per audit** Select beats Live and Commit loses to Live. At **0.08** Select still beats One but loses to Live. The Select–Live tie lies between 0.06769284 and 0.06769285. Equality defeats strict superiority. These are fair-prior averages with unpriced retrieval infrastructure. The port was installed before service. The study leaves open whether learner evidence should trigger a later installation.

### Buying after calibration or simply refitting · [#72](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/72)

Here no service labels arrive during the 64 requests. Each device chooses X as its persistent source with the probability specified by its population mix and Z otherwise. An audit observes both signs and the noisy outcome. Nature fixes a shifted source mix $p$ of 5/8 or 7/8 and a target mix $q$ within 1/4 of it. Eight recruitment units buy shifted audits at one each or target audits at four each on fresh devices. Choose counts before sampling. The oracle knows $q$ and faces the same service menu but does not know the new device’s source.

Two target audits uniquely minimize worst expected purchase-and-fit regret at **6.194061699965–6.194061699966**. Four shifted plus one target give 6.535233 and eight shifted give 6.843328. A common adversarial distribution penalizes every allocation with fewer than two targets, even in lotteries. The best single-source lottery therefore ties the unrestricted design.

Waiting to install saves about **0.209151** against prepaying with optional reads and refitting. A disagreement favors the sign matching the outcome. With two target audits the late rule keeps X alone when at least one disagreement favors X and none favors Z. Otherwise it installs both. This isolates a value for conditioning a purchase on evidence, under a second-read price of 1/32 and a fixed recruitment budget.

### Demand uncertainty or inadequate total capacity · [#71](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/71)

Both designs observe scores and can buy clues before calibration. One scalar imposes signed sharing across two outputs. Two scalars allow separate fits. The pool commits the total before scores, pays 0.200 per reserved scalar including idle ones and can assign them after clues. Ordering late costs an extra 0.001 per installation. A common draw puts all scores in 34–66 with probability 1/3 or in the rest of 1–99 with probability 2/3. Uniform draws inside that range or its complement preserve each individual score law but move the first pool win from **24 to 30 installations**. At 24 the pool wins under independent draws and loses under shared demand. Even disclosing the shared regime before reservation leaves the crossover at 30. The disclosed lower gap at 29 exceeds 0.00102841 and the feasible advance gap at 30 is below 0.00099482. Grouping sizes 30–59 covers every larger batch even with a common regime.

Before the premium, reserving before the shared draw leaves a positive limiting disadvantage of about **0.00000184** per installation. Disclosing first or drawing independently removes it. The general test in this model is whether the sets of optimal spare rates across regimes intersect, including mixtures at ties. Here changing assignments near indifference at scores 38 and 62 keeps the loss below 0.2% of the premium. Free coordination within the tariff matters.

### Adaptation of queries or of the learner · [#69](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/69)

A single keep-or-enable decision is encoded in the sum of distinct binary columns. Nature fixes a row before private randomization. Each selected column costs one, and all queries in a batch must be paid for before its answers can guide the next batch. For $n=2^d$ addresses at each of two levels, $d ≥ 3$, a wrong decision costs $2n$ in the main construction.

Two batches cost exactly $n$ in worst-row expectation. Each paid first query can vary within at most one block. In each untouched block all first replies coincide, so the second batch must cover targets without seeing the inner address. A common row average gives the lower bound, and a fair guess attains it. Three batches can read the two addresses and one probe for $2d+1$. At 16 addresses that gives **16 versus at most 9**. The ratio grows without bound. At doubled margin even a two-batch scan beats guessing, and the separation persists. At margins one and two both players tie by guessing. This is a result about paid queries on a constructed support with a common terminal action.

## Next discriminating tests

Prioritize buying extra bits on fixed wires and testing when to install a port. They directly test whether a structural action survives a stronger alternative and whether evidence can trigger it during service. Each question is an independent proposal requiring its own design freeze.

- **Bandwidth as a substitute** (discovery). Can a fixed graph buy enough bandwidth to erase the one-bit edit gain? In [#73](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/73) let either class reserve extra binary transmissions on specified arcs, rounds and requests after the log and before service. Pay per reserved bit even when idle. Keep the original registers, codes and wire prices. Bound a positive price range of ties or certify a surviving advantage. Find which deadlines require extra bits and check both free and prohibitive prices.

- **An installation decision during service** (synthetic). Can a learner gain by installing a port during service? In [#70](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/70) allow one irreversible purchase before any request using only earlier own audits. Charge 1/2 once and 5/32 per second live read. Under the persistent source law vary the known prior from fair toward certainty. Compare with the best installation date fixed in advance, including never, and with Select at matched fees. Reoptimize all read policies. Find a strict gain from an evidence-dependent date or certify its absence, then test a one-request installation delay.

- **Reuse versus growth** (mechanism). Can recycling a trained weight replace adding one when tasks return? Use two successive installations from the independent law in [#71](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/71). Three prepaid slots allow one spare. After fitting the first task and seeing the second score, allow keeping the allocation, projecting the old pair onto a signed shared gain to free the spare, or paying for a fourth slot. Freeze permitted projections and the late purchase premium. Prohibit replay and side storage. Match information, clue and refit charges across policies. Vary the return probability of the first task. Bound the value of adding capacity against optimal reuse and four slots bought up front.

- **Evidence about the individual device** (theory). Should calibration target the actual device? In [#72](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/72) spend eight units before observing data on shifted devices at one unit, fresh target devices at four or repeated probes of the future service device at four. Its calibration source is retained for service with known probability ρ and otherwise redrawn from q. With no service feedback, compare minimax excess over a common oracle that knows the service device’s realized source. Locate where probing the device changes the optimal design or removes the value of buying a port. Include lotteries and both endpoints of ρ.

- **Number of stored measurement choices** (formal). How many stored query sets make the third batch valuable? In [#69](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/69) at margin 2n, limit the third batch to a menu of K subsets fixed before any replies, possibly randomized with the private seed. Keep the first two batches unrestricted and stopping free. Bound the least K that permits a worst-row expected bill of order d. Compare with unrestricted two and three batches, accounting for every purchased query. Check a small case.

These are offline model results and proposals only. No field performance or general prescription for network growth follows. Trials, held inputs, forecasts, settlement and schedules remain outside scope. See the [evidence index](EVIDENCE.md) for independent checks of the five sources and the limits of this synthesis.
