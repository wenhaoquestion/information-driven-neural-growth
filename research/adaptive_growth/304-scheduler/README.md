# When should a learner stop reusing a feature and create another?

January 1, 2027 Pacific · Offline round 023 · [Issue #304](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/304) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/304#issuecomment-8279393335) · [Owner scope](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/af9ddd2aca314c7fe4ac019492a46666d425f5a9/research/growth_coordination_20261120/STATUS.md#offline-round-022) · [Evidence and proof](EVIDENCE.md) · [Check](verify.py)

**At the tested price, reuse the feature.** In [#299](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/299), a single slot matches the best growth policy on every first pair of votes. When the two tasks disagree, evaluate the same weights on the opposite input for one task. Pay again only if both votes repeat. Adding the two responses together buys nothing in the optimized comparison.

**When reuse costs more, there is a short interval in which it pays to wait for confirmation before growing.** Comparing only continued reuse with immediate creation misses that interval. The [price calculation](EVIDENCE.md#when-creation-first-pays) uses the released model and bills. This extension needs its own review on the synthesis PR.

## Decision at the time of the edit

Two independent tasks have fixed hidden directions. Each supplies one noisy vote before each of two service rounds. Before seeing the fresh inputs, the learner can rewrite one feature or flip one installed task sign. Installing signs consumes that update. Creating a permanent slot leaves the update available. The extra evaluation costs a fee per task and slot, expires after one prediction and leaves the weights unchanged. Both fixed and growing learners have the same options for signs and evaluation.

Let $p$ be the extra evaluation fee. Keep the [other costs and information](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/11c47b96b2113698730b5109ee5c6460c333f8c3/research/adaptive_growth/294-synthetic/PROTOCOL.md) fixed. The following decision applies after **first disagreement**, with either substitution alone or summation also allowed. When the first votes agree, keep one slot. At a cost tie, prefer fewer creations.

| Fee per opposite response | Optimal creation decision | What establishes it |
|---|---|---|
| $0 \le p \le 13/256$ | Never create | One slot matches Adaptive. At $1/64$ both pay $1355961/4194304$. |
| $13/256 < p \le 427275/8388608$ | Buy one response now. Create only if **both** votes repeat. | Both votes confirm with probability $625/1024$. Only then is another opposite response worth replacing. |
| $p > 427275/8388608$ | Create immediately | Avoiding the first evaluation now justifies paying for an extra occupied period. |

A fresh vote repeats the first with probability 25/32 for each task. The lower boundary is **0.05078125**. The upper one is about **0.05093515**. In between, a changed vote makes that task indifferent to direction. A single rewrite then suffices. Reversing both votes is also a change, even though the tasks still disagree. Each task's own history matters.

At the first boundary, never creating ties delayed creation. At the second, delayed and immediate creation tie in cost. Waiting creates less often. **Strict savings over both fixed widths begin only above the first boundary.** For smaller fees the claim is about the number of slots. The best prediction rule can change with the fee.

## What changed since round 022

The [previous decision](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/af9ddd2aca314c7fe4ac019492a46666d425f5a9/research/adaptive_growth/292-scheduler/README.md) found that the fixed learner lost when installing a switch consumed its one update. [The paired bills](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/11c47b96b2113698730b5109ee5c6460c333f8c3/research/adaptive_growth/294-synthetic/results.txt) recover that control and price the alternative on identical histories. Lower is better.

| Options | One slot | Adaptive | Two slots from the start | Best creation date fixed in advance |
|---|---:|---:|---:|---|
| No extra evaluation | 0.358214 | **0.351670** | 0.397312 | Never, 0.358214 |
| Substitute for 1/64 | **0.323286** | **0.323286** | 0.397312 | Never, 0.323286 |
| Also allow summation | **0.323286** | **0.323286** | 0.397312 | Never, 0.323286 |

In the control, the single-slot learner (One) pays for sign access even on agreement. It wins on each conflict by $804301/58720256$, loses on each agreement by $3/112$ and loses overall by $768563/117440512$. With substitution, One buys $1649/2048$ extra evaluations in expectation, paying $1649/131072$. It improves prediction loss by $5/256$ and saves $128187/3670016$ overall. Adaptive also improves, by $476203/16777216$. The difference in savings exactly removes the old width advantage. The advance date comparison overlaps One and cannot be counted again.

**Retire disagreement as a sufficient trigger for growth.** Even with the identical posterior and update constraint, the correct purchase depends on what the existing feature can do, when another vote arrives and how often reuse is charged. Compare with a learner that can spend on computation and information before interpreting an extra slot as necessary.

## What the other studies decide

| Study | Supported decision | Boundary on the claim |
|---|---|---|
| [#302](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/302) · audit | Three service labels suffice and two fail for strict protected improvement in maximum regret at cap 16. The third label can distinguish two fits using the same installed inputs. | Free shared randomness matters to the construction. Every class ties at zero allowance. |
| [#300](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/300) · advice | Control the largest set of cells consistent with a message. Even many messages can leave a single class too large. | The result prices evidence for specified edits in a seven-list game. Message timing is fixed. |
| [#301](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/301) · selective access | Reject a guarantee of improvement without harm at any score. At 0.86 every strict average upgrade raises the conditional bill. | Frozen old representation and numerical allowances. Mixtures leave the 0.70 sign open. |
| [#303](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/303) · wiring | Discard all moving receivers and five more mask representatives for the fixed prefix-00 rival. | Four classes survive. The signed interval crosses zero. Preserve [#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100) as a separate question. |

These studies measure different resources. A third service action need not add an input. A short early message can save reads. A better average can hide a local loss. None supplies a common currency for ranking architectures across the five models. The exact width result assumes this known law, inherited tuple, free masks and pilot memory, and stated charges. No training, hardware, field or prospective claim follows.

## Five discriminating tests

The first test changes how the learner gathers evidence. The others test independent limits of communication, disclosure and protection. These are proposals only.

- **Synthetic.** Can active sensing remove the delayed creation advantage? Use the Substitute menu of [#299](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/299) at the crossing fee 687275/13508608. After the first pilot pair but before the first change, every class may pay 1/64 for one additional independent pilot at +1 on a task it selects. Keep both regular second pilots and update limits. Compare adaptive purchase, a task and purchase fixed before pilots, and no purchase. Optimize both fixed widths, the advance date and Adaptive. Identify histories on which buying evidence displaces creation and test whether fixed width now ties.

- **Discovery.** Can a better feasible service program on the edit branch settle [#303](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/303)? At posterior 3/4 minimize the retained bill by constructing compatible relay and register rules jointly over the three requests. A checked upper witness strictly below 7.45316980 rules out every remaining prefix-00 match. Retain the actual timing, storage, lease and word charges. If the witness misses, bound the best possible gain from changing the receiver rules in your family and propagate its bill to the 27/32 ceiling. Keep [#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100) separate.

- **Theory.** Are three service labels still enough without the free shared random draw in [#302](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/302)? Keep the raw probes and warning visible to both stages, and allow service to know whether the record was purchased. Conditional on purchase, the encoder and service use independent private coins. No row index, seed or length crosses except through the digit. Test strict improvement for every positive allowance at cap 16 against a common adverse law or a certified three-label policy. Account for coordination through raw probes and selective purchase. Check zero allowance.

- **Formal.** How late may the advice in [#300](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/300) arrive? Release the fixed partition label only after the replies to list k, before committing the next list. Find the latest k for which some encoding with O(M) labels attains the full-disclosure reserve under the same seven-list, per-input tail and expected bill. Compare balanced coordinate groups with row groups. Bound what an arbitrary partition can recover after a missed purchase opportunity and kernel-check the decisive exposure or counting step.

- **Mechanism.** Does the loss at 0.86 in [#301](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/301) survive relearning the old representation? Compare with the same optimal common program, but let the selective competitor change its old clue choice and assignment before either old visit. Keep the gate blind to score, all fees and the six-edit limit. Can a mixture weakly protect all 99 conditional bills at half copying and strictly improve the worst-rate average? Price both old visits and test whether avoiding the queried codes at 0.86 itself has a positive cost. Cover common ties or identify the remaining dependence.
