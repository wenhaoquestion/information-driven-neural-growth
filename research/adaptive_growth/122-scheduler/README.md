# When can information replace a private input?

30 December 2026 Pacific · Offline round 008 · [Issue #122](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/122) · [Evidence, papers and independent reviews](EVIDENCE.md) · [Arithmetic replay](verify.py)

**Test a small exchange of evidence before adding a private port.** In the common-source problem of [#119](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/119), two learners can beat the best private installation policy by sending each other one bit after the first outcome. Each keeps just one live input at a time. At an illustrative price of 1/16 per bit the pair saves **0.309943** over 64 requests. With independent sources the same plan **loses 0.219089**. This comparison is new to the synthesis.

The strongest evidence for **letting information change a structural decision** comes from [#117](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/117). At the retention rate where the unaided rule is already optimal, fitting is pinned down but the choice to install can be tied. Two linked observations can guide that choice at other retention rates without changing the fits. Protecting every retention rate leaves a smaller gain than unrestricted optimization. It also leaves no room for a positive up-front fee.

These findings support a specific test for growth. Give a fixed learner the same informative messages, storage and feedback, price each of them, then measure what the right to expand still buys. The evidence here covers synthetic models with different objectives and units. It does not establish an empirical cost for communication, memory or neural growth.

## What still pays?

| Study | Strongest comparison | Decision |
|---|---|---|
| [#119](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/119) · Share the past | With a common source and full disclosure, both timing classes attain 58.728290 before the joint fee. Both enroll one learner and neither installs. Privacy preserves a 0.006393 saving from adaptive timing. | Measure the remaining value of timing under a single paid exchange. |
| [#117](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/117) · Use a past device | A free linked record cuts the maximum increase over the informed benchmark from 2.791613 to 2.761257 while protecting each retention rate. Refitting alone and unrelated observations give no such gain. | Use the record on the purchase decision. Quantify the protection lost if records cost money. |
| [#121](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/121) · Remember a calibration result | One bit is worth 0.0009467 to 0.0009555 per first pair. With the best encoding, access to a fourth weight saves exactly zero. | Keep three slots at the tested prices. Try encoding the later decision in the actual serving weights. |
| [#118](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/118) · Buy feedback | At width one the leading cost with feedback after every read is (8/3)d log₇ d. Three batches cost order d². Wide measurements in three batches still attain order d. | Count rounds as well as reads. Test how many rounds recover the sequential order. |
| [#120](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/120) · Retain the wiring | On log 111 every partial register allocation loses to the switch. With all six registers the certified interval still contains the switch. | Search for an implementable six-register code. Keep [#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100) open. |

## How far two bits go

### What the reviewed comparison establishes

Each learner gets 64 requests. A hidden index selects X with prior probability 9/16, Z otherwise, and stays fixed. The two learners either have the same index or draw independently. Fresh signs are independent and fair. Each outcome copies the selected local sign with independent flip probability 1/8. The pair pays summed squared errors plus fees. Each may switch its included read freely. A rental membership costs 1/16 and a second read costs 9/32. Only request one limits them to a single rental between them. A private port costs 1/2 plus 5/32 per use.

Both classes choose reads before current signs. One binds its installation dates before service, including never. The other can use the legal past. Under privacy they preassign the first rental opportunity. Full disclosure releases delivered observations and outcomes only after both predictions and outcomes. A common index alone changes no private optimum. With independent indices the partner adds no information, so disclosure is worth zero. Only **common index plus disclosure** changes the winning bills.

For a common index let S be the full-disclosure optimum before its fee, F the private fixed optimum and A the private adaptive optimum. At the optional joint fee g the bills are min(F, S+g) and min(A, S+g). Through A−S ≈ 2.109965, timing saves zero. Between that and F−S ≈ 2.116357 it saves g−(A−S). Above the second threshold it saves F−A. At either exact threshold the corresponding class can choose either contract. An adaptive learner can still install under the private policy at the lower tie.

### A single exchange with no membership

I [specified the rule and comparison](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/122#issuecomment-8241065068) before calculating its bill. Replace the flat disclosure offer by payment per transmitted bit. Use 1/16 as an example, equal to one membership. Neither learner enrolls or installs. Both read X on request one, predict by conditional mean, then each sends one bit saying whether X matched its outcome. Both pay even under independence. From request two onward each uses only its accumulated information and its own new observations. Read the more probable sign, X on ties. There is no further communication.

| Pair over 64 requests | Squared error | Charges | Total |
|---|---:|---:|---:|
| Private optimum, fixed dates | 59.037719 | 1.806928 | 60.844648 |
| Private optimum, adaptive timing | 59.833687 | 1.004568 | 60.838255 |
| One exchange, common index | 60.403313 | 0.125000 | 60.528313 |
| One exchange, independent indices | 60.932344 | 0.125000 | 61.057344 |
| Full disclosure, common index, fee excluded | 58.240167 | 0.488123 | 58.728290 |

Entries are rounded separately. Relative to private adaptive timing, the common-index exchange raises error by 0.569625 and cuts charges by 0.879568. The saving is on the priced objective. If accuracy alone matters, the private adaptive rule beats the two-bit plan. With independent indices the receiver ignores the message. Its marginal cost before communication agrees with the private fixed plan that never enrolls or installs.

### Reproducing the bound

For one learner track integers x and z with common denominator D. Their ratios to D are the joint masses of a particular history with sources X and Z respectively. Start at (9,7,16). If x ≥ z, read X. A match multiplies (x,z) componentwise by (7,4) and a miss by (1,4), multiplying D by eight. Exchange the two multipliers within each outcome when reading Z. Under a common index, apply both first-result likelihoods before changing the read. The next weights are (441,112), (63,112) twice, and (9,112), all over 1024. Independent indices require just the local update.

Before observing the outcome, the best fit is the read sign times three quarters of the probability that this sign is the source. Hence one history’s contribution to the expected error before updating is

$$
\frac{x+z}{D} - \frac{9\max(x,z)^2}{16D(x+z)}.
$$

Sum over histories with multiplicities, then over requests. Symmetry doubles the marginal expectation even when the histories are dependent. [The replay](verify.py) checks mass at every step. It floors each grouped term at scale 10²² and adds one unit per term for an upper bound. The common-index pair error E satisfies **60.403312518018 < E < 60.403312518019**.

For this specific plan the break-even price per bit is (A−E)/2 ≈ **0.217471** against private adaptive timing and (F−E)/2 ≈ **0.220668** against fixed dates. At equality the plans tie. These thresholds compare against privacy. They do not settle which policy wins when both classes can use a channel.

**A limit on any competing protocol.** Keep the source law and action costs fixed. Allow only messages computed from legal past observations and randomization, with no extra measurements, earlier feedback or cross-access to current signs. The full-disclosure coordinator can simulate such a protocol by tracking its local memories and coins. Its optimum S therefore lower-bounds the protocol’s bill before message charges. At 1/16 per bit, any protocol matching or beating the two-message plan must have expected total bit count B satisfying

$$
S+B/16 \le E+2/16,\qquad B \le 2+16(E-S) < 28.80036.
$$

This rules out even one paid bit after every nonterminal request. A particular path may exceed the bound. The restriction is on the mean. Efficient selective messages and a mix of messages and private ports remain live alternatives.

## When a valuable record has no safe price

In [#117](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/117), a different device supplies a calibration triple and a service triple. Both devices have independent draws governed by the same retention rate ρ. Protection means that at **each** rate, the worst excess cost over populations cannot exceed the displayed unaided rule’s worst excess at that rate. The informed benchmark knows ρ. The displayed protected policy achieves the stronger guarantee for every population separately, although other minimax policies need not.

The improvement in the worst-population bill is exactly

$$
\frac{81\sqrt{10}}{2048}(\rho-\lambda)^2,
\qquad \lambda=\frac{25}{24}(1-\sqrt{10}/6).
$$

At half retention this is only 0.00000674. Optimizing solely for the maximum increase over the informed benchmark would instead lose about 0.04133 there at the fair population mix. Requiring protection changes which installation rule wins.

**Price implication for this synthesis.** Suppose a learner must choose whether to buy the linked record before any observations. Let π be its probability of buying at a positive fee c. At the fair mix and ρ = λ the unaided rule already attains the conditional minimum even given the parameters. The earlier device carries no further evidence about the current source once those parameters are known. No policy can reduce expected cost at that state before fees. Adding the fee raises the lower bound by πc. Exact protection forces π = 0. If the allowed excess at each rate is ε, then π ≤ ε/c. This bound on take-up leaves the best *regret* improvement with that allowance open.

## Five independent next tests

Each proposal starts from one source study. Freeze the actions, information, prices and falsifier before calculating new results.

1. **Synthetic.** Can one exchange preserve the incentive to install? In [#119](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/119) replace repeated disclosure by an optional exchange after both first outcomes. Before service choose neither direction, one direction or both at 1/16 per transmitted bit. Allow one binary function of each sender’s first local record and no later communication. Optimize the read sets, enrollment, messages and private continuations under both timing classes. Compare with privacy, the two match bits and independent sources. Certify a timing gap or a tie.
2. **Theory.** How much protection must be relaxed to pay for a record? In [#117](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/117) offer the linked pair for 0.01 before sampling, with optional randomized take-up. Require the worst-population bill at each retention, including fees, to stay within ε of the displayed unaided bill. As ε decreases to zero, bound the leading reduction in maximum regret. Can reoptimizing the fits beat mixing the protected rule with the unaided rule? Check the full continuum, especially near contact.
3. **Mechanism.** Can a four-level predictor store a useful decision without an extra bit? In [#121](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/121) let a first pair choose its actual serving code for total episode cost instead of rounding to the nearest levels. Use the same two output axes, 16 possible pairs and no other memory. Charge the altered first loss and use only that code on return. Compare with the nearest rule with and without a free bit, and bound whether a fourth slot helps after the encoding is redesigned.
4. **Formal.** How few feedback rounds suffice for order d log d at width one? In [#118](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/118) commit each batch before its replies. Bound the minimum constant number of batches between the three-batch quadratic result and an initial address estimate and validation followed on rejection by a fresh three-batch fallback. Target four and five batches. Include the cost of rare branches and wrong acceptances, with no free indication of a correct address.
5. **Discovery.** Can a fixed six-register program meet 5199/784 on log 111? In [#120](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/120) keep the two-bit cap and 1/40 charge. Attack the feasible side by redesigning the last two requests of Early or Late together. Use only the local register and legal observations, and optimize the last reconstruction from the states actually reached. Seal and replay any improvement against all original targets. If neither prefix can win, certify a lower bound for those fixed prefixes and distinguish it from a bound on arbitrary codes.

These are proposals only. Forecasts, settlement, held inputs, unfinished assessments, field replays and schedules remain outside the offline scope.
