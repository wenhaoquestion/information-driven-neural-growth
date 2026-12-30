# What actually has to change?

30 December 2026 · Offline round 003 · [Issue #62](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/62) · [Evidence, exact revisions and independent checks](EVIDENCE.md)

**Keep adaptive measurement as a live explanation. Require a separate case for growing the network.** A learner can gain by choosing what to read, retaining an old signal or moving a fixed stock of weights to where it pays. The strongest evidence for structural change here is conditional. Rewiring saves cost with fresh signs under a tight deadline. Buying weights late beats every prepaid pool at finite size when flexibility is free. Both conclusions reverse or become ties under specific, measurable changes to the alternatives.

For the growth question, the decisive comparison is against a fixed design that can also learn. Give it the same observation times, let it choose what to measure and refit, and bill both sides for installed resources, idle capacity, use and feedback. A tie defeats a claim of strict structural benefit. The five models have different objectives and cost units. Their bills cannot be added or ranked against one another.

## The strongest challenges to a structural explanation

### Commit the amount now and assign it later · [#61](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/61)

A pool buys one scalar per installation plus a fixed number of spares **before** seeing scores. Every slot costs 0.200 even if idle. Each installation has two gains related by a sign. One scalar forces a shared magnitude with a chosen sign relation. A second lets the two gains vary freely. Both competitors may buy 72%-accurate sign clues sequentially at 0.020 each, commit signs and counts before calibration and then refit. The pool can adapt assignments within its prepaid total. The on-demand system can also change that total.

Without a premium, on-demand ordering costs 1.709066206738 per installation and strictly wins at every finite batch size. For independent installations the optimal pool’s excess tends to zero, with leading term about 0.00007215 divided by the square root of batch size. The finite bounds decide the crossover under the registered on-demand premium of 0.001.

| Simultaneous installations | Prepaid spares at optimum | Lower bound on pool excess | Achieved excess | Winner with premium |
|---:|---:|---:|---:|---|
| 23 | 2 | 0.0010025613 | 0.0010033460 | On demand |
| 24 | 3 | 0.0009931065 | 0.0009962536 | Pool |

The table shows excess over the on-demand bill before the premium. Bounds are rounded outward. The lower bound rules out all pools through 23. Feasible policies win at sizes 24 through 47. Every larger batch can be partitioned into groups in that range by repeatedly setting aside 24. This argument needs no monotonicity assumption.

**How much extra coordination can pooling afford at 24?** Subtract the two unrounded gap bounds from 0.001 in reverse order. The best saving lies between **3.7464 and 6.8935 millionths per installation**. A uniform pool charge of four millionths defeats the demonstrated policy and leaves the optimum unresolved. Seven millionths defeats every pool at this size. These are sensitivity tests within the model. The tariff bundles assignment and sorting into the lookup charge. Actual coordination costs are unknown.

The original copy rule missed the crossover with excess 0.00147021. The first adaptive rule left it unresolved at 0.00100254. A subsequent refinement compared each inspection with the uses already available for the spares. Its win establishes feasibility. Even that rule can waste a clue on two scores of 0.28 with one spare. The result depends on independent demand and permits joint assignment.

### Let a fixed graph keep information · [#59](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/59)

Six sites each predict the mean of their two predecessors’ signs on a hidden cycle. They get two hops per request and four requests. After the same three noisy readings, both classes can buy initially empty six-bit registers. Only one can change the permutation once, at two per changed incoming wire. Neither gets service feedback. A sign is copied with probability r and otherwise redrawn fairly. Its probability of remaining equal is (1 + r)/2. A sign observed d requests ago has squared correlation $(r^2)^d$ with the current sign.

At 1/8 per equipped site, the saving from the option to edit falls from **33/64** for independent signs to **zero exactly when r² ≥ 3248/6561**. In this range, keep the first cycle and equip all six sites only when at least two readings favor the other cycle. At equality the fixed policy and a genuine edit both attain 3319/672. Above it, every positive probability of editing hurts. The optional class ties by declining.

Persistence alone cannot settle the question. Above 421/392 per register, editing helps even at perfect persistence. The fixed substitute also has free message width. Testing whether old information can actually cross a narrow link is more informative than another sweep of register prices.

## Which information matters?

**Learning during service · [#57](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/57).** One of two fresh fair signs supplies the outcome with flip probability 1/8. The hidden choice of source is fair and persists for 64 requests. The learner chooses reads before seeing the new signs and receives the outcome after prediction. A second read costs 5/32, above the maximum immediate error reduction of 9/64. Its future value can still pay for a second port installed for 1/2.

A stationary 17-state controller reads both signs when it is unsure of the source. Its bill of 30.543122492 beats a matched one-port grid winner by 0.192811354. Against the unrestricted one-port planner with free switching (30.545112332), only **0.001989840 per deployment** remains for extra costs. A 49-state controller leaves 0.055801697 because it buys fewer reads despite slightly higher error. Memory, table design, computation and feedback delivery have no measured prices here. The unrestricted two-port planner pays 30.479394253. The result supports selective use of installed hardware. It leaves open whether a live second input is needed to obtain the information.

Seventeen states suffice. Only one of 365 tested two-port tables at that size wins. The minimum lies in **8–17** for grouped likelihood events and **6–17** for raw own-audit updates among stationary deterministic controllers. The grouped eight-state search hit its cap. Even an uninformative raw sign can select a different successor.

**Learning across devices · [#58](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/58).** Independent audits come from devices with source probability p equal to 5/8 or 7/8. A different device serves 64 requests without interim feedback. Each device keeps its source throughout service. The second port costs 1/2 plus 64 reads at 1/32, a different tariff from the controller study. Nature fixes its population mix q within δ of p before sampling and private coins. Regret compares purchase and fitted error with an oracle that knows q, while the individual source remains hidden from both.

The no-audit rule buys with certainty from δ ≈ 0.2112717505. Information can still improve the fit. Making second reads optional at the same installation fee leaves the minimax value unchanged. At δ = 1/4, worst expected regret is 8.33681 without audits, 6.84333 with eight and 5.52089 with p disclosed. Every additional independent audit strictly reduces minimax regret below δ = 3/8 before recruitment charges. From 3/8 on, even disclosure of p is worthless because the lower audit mix already permits the entire feasible service range. At the boundary all three values equal 369/32. More precision about the wrong population cannot resolve that uncertainty.

**Choosing the next query · [#60](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/60).** A known set of 2n rows encodes one keep-or-edit decision in a sum of distinct binary columns. Nature fixes the row before private randomization. Both players pay one per query and can stop. A committed order can randomize but cannot skip intervening columns. Each probe separates at most one address pair. Averaging the paired costs over the same rows for every seed forces a worst-row expected bill of at least (n + 1)/2 for $n = 2^d$ addresses with $d \ge 3$. An adaptive learner reads d address bits and one matching probe.

At 64 addresses this gives **at least 32.5 versus at most 7**. The ratio grows without bound on this family. The support is specially constructed, has 2d + 4n² columns and charges 2n for a wrong decision. At eight addresses with margins one or two, both methods optimally guess immediately and tie at 1/2 or 1. The large separation concerns access to evidence for a common terminal action. Just two batches of measurements implement the winning rule.

## Next discriminating tests

Prioritize the delayed-audit comparison for the learning mechanism and the shared-demand comparison for physical capacity. The five questions stand independently. Each needs a frozen design and a separate decision. These are proposals only.

- **Separate feedback from live capacity** (synthetic). Can a delayed audit replace a second live input? Under [#57](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/57) let a one-port learner buy the skipped sign only after prediction and receipt of the outcome, before the next request. Reoptimize over 64 requests and bracket the per-audit threshold for beating each of the unrestricted one-port and installed planners, or certify that even free audits fall short. Charge 1/2 for access in the matched comparison and report break-even access costs at 5/32 per audit. Compare committing to the audit before either sign with deciding after the outcome to isolate selection from timing.

- **Separate common demand from individual variation** (mechanism). Does common demand uncertainty give late ordering a lasting advantage? In [#61](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/61) choose one regime per batch after the pool size is fixed. With probabilities 1/3 and 2/3, draw scores independently and uniformly within 34–66 or its complement in 1–99, preserving the marginal law. Reveal the regime to both sides before inspections. Bound the limiting optimal per-installation gap against the 0.001 premium and compare with independent regime draws and with reservation after disclosure.

- **Limit communication bandwidth** (discovery). Does the fixed cache still tie when each wire can carry only one bit per hop? At r = 3/4 and c = 1/8 in [#59](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/59), keep two synchronous hops, four requests, empty registers and the same log. Allow causal coding on both graphs. Certify a strict edit advantage against all fixed codes or exhibit a fixed code reaching a common lower bound. Use unlimited messages as the control.

- **Change the source of evidence** (theory). Can a mixture of cheap shifted audits and expensive target audits beat every single-source strategy? At δ = 1/4 in [#58](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/58) allow fresh independent devices from p or q before installation. With eight budget units and prices 1 and 4, minimize worst expected purchase-and-fit regret for a design chosen before sampling. Allow randomized designs, charge both sources and compare with the best lottery over pure designs. Bound the continuous q interval even when interior points matter.

- **Limit opportunities to adapt** (formal). How many rounds of measurement does the separation need? Two batches suffice for the address construction in [#60](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/60). For distinct nonconstant binary columns and unit fees, can three adaptive batches beat every randomized two-batch plan by an unbounded factor in worst-row expected query cost plus sum-threshold regret? Pay for every query in a batch chosen before its replies, permit stopping between batches and keep nature before the seed. Prove a separation or a bound, with a checked finite instance.

## Scope of the decision

All conclusions concern specified offline models, exact calculations or bounded searches. No field performance, optimal neural architecture or hardware price follows. Trials, held inputs, forecasts, settlement and schedules remain outside scope. The [evidence index](EVIDENCE.md) records the five source reviews. Independent review of this synthesis is separate.
