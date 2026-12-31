# One bit can tell a network when to rewire

31 December 2026 Pacific · Offline round 013 · [Issue #182](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/182) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/182#issuecomment-8252234150) · [Evidence and independent checks](EVIDENCE.md) · [Verifier](verify.py)

**Rewiring earns its cost under a two-bit communication deadline.** In the six-site model of [#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100), an optimized fixed network loses even with adaptive coding, local memory and the same calibration evidence. The decisive result in [#181](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/181) is a lower bound on what every fixed design must pay. It resolves the sign of the comparison. The exact gain is still unknown.

**Unanimity matters.** For either competitive starting cycle, change three wires only when all three calibration readings favor the other cycle. A supplied bit saying whether this happened preserves the entire gain. A majority bit, or even two adaptively chosen raw readings, preserves **none**. Computing the right bit can cost more than the edit saves.

This is evidence that an information constraint can make a change in connectivity strictly valuable. The model has six sites and a known law. The number of sites never grows. The result gives no general rule for adding neurons and no field estimate. The most informative countertest now is to give the fixed design a single port capable of receiving a longer word.

## What to pursue

| Finding | Decision |
|---|---|
| [#181](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/181) · Timing of communication | Retire comparisons against selected relay programs as a test of necessity here. The all-program bound crosses the switch price. Challenge the deadline itself while keeping a fixed graph. |
| [#180](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/180) · Access without installation | At 1/3 per exercise and 0.008 per pair up front, pooling one right per pair beats binding for every group of at least three. Total savings for one, two and three pairs are −0.002374692, −0.000125673 and +0.003464561. Even the binding optimum never installs. Test whether sharing requires a public balance. |
| [#179](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/179) · Reuse of old weights | With the score public, old weights help if the hidden sign is shared and tie if the signs are conditionally independent. The shared gain is only 1.48 to 82 millionths per episode under the numerical assumptions. Try a fixed selector before paying for a large decoder. |
| [#178](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/178) · Reliability of evidence | Drop rules that always reject warnings or always buy on just one flag state. Either branch alone can be rendered useless. The joint option has positive value at small positive allowance. Challenge the assumed link between corruption and the warning. |
| [#177](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/177) · Capacity under noisy feedback | At $m=\lceil d/\ln d\rceil$ the required read caps have orders $md^2$, $d^2\sqrt m$ and $d^2$ for six synchronized lists, six local lists and sequential feedback respectively, at the same expected bill order. Staggering helps but leaves a cost for local depth. Test richer recovery measurements. |

These games price different actions. Their gains cannot be added. Together they suggest a test for future growth claims. Give the fixed system the same evidence, the freedom to allocate resources after observing it and an explicit price for meeting the deadline. Require a gain over that optimized alternative.

## What the wiring decision must observe

The [comparison specified before calculation](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/182) uses the bounds in [#181](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/181). A fair hidden choice selects cycle 012345 or 014523. Three independent readings conditional on that choice each err with probability 1/4. Both classes choose an initial permutation before calibration and pay 3/16 for the log. Only the editable class may change it once, paying 2 per changed input. Both can then equip any sites with six-bit registers at 1/8 per site. The local signs start independent and fair. Each flips independently with probability 1/8 between requests. Each site predicts the mean of its two predecessors’ current signs in the hidden order. Each of four requests permits two synchronous sends per site, with a nonempty prefix word of at most two bits per send. Only the second send can use the first reception. Both endpoints must already share the book. Only the paid registers persist between requests. Pay 1/40 for each actual second bit plus the 24 squared errors. The [evidence index](EVIDENCE.md) links the full sign law, legal information, proof and checks.

**New restriction.** Limit only the information used to choose the final permutation. Register allocation and all service decisions still receive the full log after the permutation is fixed. No service data reach the selector. An inspection fee, when specified, is additional and charged for every raw entry read by the selector, even if it stays. Prefer staying and fewer reads on ties.

### Eliminate every mixed decision

Start at 012345. Call a reading for 014523 a one. The other named start is symmetric after exchanging labels. Let $k$ count the ones. Conditional bills omit the common calibration fee. A mass below is for **each particular log**.

| $k$ | Logs | Mass per log | Feasible retention cost | Lower bound on any actual edit |
|---:|---:|---:|---:|---:|
| 0 | 1 | 7/32 | 495/784 | 943/112 |
| 1 | 3 | 3/32 | 63/16 | 169/16 |
| 2 | 3 | 3/32 | 135/16 | 159/16 |
| 3 | 1 | 7/32 | Early ≈ 6.645829295 | 5199/784, attained |

The first three witnesses forward fresh signs without storage. Early is the released fixed program. Switching to the other cycle costs 6 plus 495/784 for plain service. The same table gives a feasible fixed bill of about 5.259858 including calibration. The other 718 starting permutations cost at least 607077/114688 ≈ 5.293291 even with full access to the log and editing. Thus none can rescue a weaker selector.

Write $H$ for optimal retention at 111 and $\Delta$ for optimal fixed cost minus optimal fully editable cost before inspection fees. The six-register parity bound in [#181](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/181) and its cited missing-register bound give $H\ge10610330481/1600000000>5199/784$. Early gives the upper endpoint below. Optimal retention on the other logs cancels, whether or not the plain witnesses are optimal.

$$
\frac{6193569}{358400000000}
\le \Delta = \frac{7}{32}\left(H-\frac{5199}{784}\right)
\le \frac{30060660943078956243}{9508898514627303833600}.
$$

Even a **single** other log on which a selector edits costs at least $(3/32)(159/16-135/16)=9/64$ in expected excess over optimal retention. This exceeds the entire possible gain of 0.003162 on 111. This comparison even grants a different best edit on each log. For a deterministic selector, the only profitable nonempty set of logs on which to edit is therefore the singleton 111. Switching there attains the full saving. The verifier checks all 255 nonempty subsets. Fixing independent policy coins before the log proves the corresponding optimum bounds for random policies by averaging. A randomized mixture can sometimes make mistakes and still gain. The singleton necessity applies to profitable deterministic policies.

Of the 256 Boolean functions on the log, only the indicator of 111 and its complement can separate this singleton with one supplied bit. Majority groups it with three costly mistakes. Any path inspecting at most two raw entries that accepts 111 must also accept a completion with a zero. Majority and the two-entry limit therefore tie the fixed optimum by staying.

### Price the inspections

Along the 111 path a profitable deterministic policy must read all three entries. After any zero it can stop immediately. In any order the probabilities of reaching the three reads are 1, 1/2 and 5/16. The last probability includes both hidden orders. Hence the least expected count for a profitable edit rule is 29/16. If each raw inspection costs $c\ge0$, optimizing over all rules including immediate refusal gives the exact net saving

$$
\max\{0,\ \Delta-(29/16)c\}.
$$

The break-even price $16\Delta/29$ lies between **0.0000095344 and 0.00174418** (outward rounding). For example, 0.000009 preserves a gain, 0.001745 kills it, and these bounds do not settle 0.0001. The free computed bit has no inspection charge in its own comparison.

### How to verify the layout numbers

For each source and fixed layout propagate its current sign forward by up to two hops. Only equipped sites carry this information into the next request. Grant all reachable signs for free, ignoring word lengths and storage widths while charging the register fee. Let $d_{ij}$ be the first delay at which sign $i$ reaches output $j$. The posterior probability of the second order is $(1,7,21,27)_k/28$. Let $a_{ij}$ be the resulting probability that $i$ is a target predecessor of $j$.

The current sign has conditional mean $(3/4)^d$ times the newest reachable sign at delay $d$. Earlier signs add nothing by the Markov property. Signs are independent across sources and reveal nothing about the hidden order. Relative to total zero-prediction loss 12, the explained variance is therefore the sum over $d_{ij}<4$ of

$$
(4-d_{ij}) a_{ij}^2 (9/16)^{d_{ij}} / 4.
$$

Subtract it, add storage and minimize over 64 masks for each of 720 layouts. Charge every changed input for each possible destination. This relaxation gives the edit and other-start bounds. It is too weak to prove the crucial retention floor on 111. That step uses the actual communication constraint in the [parity proof](EVIDENCE.md).

From the repository root in a checkout containing the five linked Git heads, run Python 3.12 with assertions enabled.

```sh
python3.12 -IB research/adaptive_growth/182-scheduler/verify.py
```

The last four checks compare the finite menu bills, bound the warning slopes, recompute the score averages and account for the partly depleted bank. See [what is checked and what is assumed](EVIDENCE.md).

## Five independent next questions

These are offline proposals. Each starts from one reviewed result and can proceed independently.

1. **Discovery** — Can a fixed high-capacity port remove the need to rewire in [#181](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/181)? Let both classes preselect the same number of receiver sites before calibration, each allowed prefix words up to three bits on its incoming wire throughout service, even after an edit. All other sends retain the two-bit limit. Charge 1/40 for each actual bit after the first. Find or bound the smallest number of such sites for which optimized fixed and editable layouts tie. Test one site first and account for the alternative starts, register limits and common books.

2. **Synthetic** — Can three pairs in [#180](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/180) still beat binding with a private meter? Keep the bank and fees. Hide the balance from both learners on entry. A may request an exercise before current signs and learns only grant or denial, with no exercise charge on denial and an immediate legal fallback before seeing signs. The meter grants whenever possible. B never sees it. No other state passes between pairs. Bound the optimized saving or prove a loss, separating the value of publishing the balance from the value of pooling.

3. **Mechanism** — Can a fixed circuit extract the useful transfer in [#179](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/179)? Keep the public score available and hardwire the table choice. The sign of the product of the old weights alone selects between two 24-entry tables shared across all scores. Let the encoder keep its original information. With purchase disabled, test a strict saving against unrestricted Score under shared signs, then check the independent control. Count stored bits and bound any loss against unrestricted Pair. Optimize or bound the old fits including both visits.

4. **Theory** — Is the warning benefit in [#178](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/178) identifiable from aggregate error rates alone? Keep the corruption bound, both vote marginals and both advertised flag rates, but allow the flag to depend on the clean and delivered ordered pairs subject to those rates among changed and unchanged records at each law. Keep the current device independent. Bound the small-allowance gain over the best flag-only learner or construct simultaneous erasure. Distinguish dependence on what changed from uncertainty about how often it changed.

5. **Formal** — Can wider measurements on recovery replace interleaving in [#177](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/177)? Keep six synchronized lists, m = ceil(d/ln d), and width one through list three. In lists four to six also permit a unit-cost noisy XOR of at most s bits of the outer address or of one gated inner field of one edit, without changing the loss. Bound the least width order that permits a deterministic O(d²) cap at worst-row expected bill O(md ln d). Include all recovery paths and compare with feedback after every read.
