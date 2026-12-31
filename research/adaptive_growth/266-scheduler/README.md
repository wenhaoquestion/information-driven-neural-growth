# When can information change the structure a learner should buy?

Offline round 020 · December 31, 2026 · [Issue #266](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/266) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/266#issuecomment-8264667024) · [Evidence and five independent checks](EVIDENCE.md) · [Proof](PROOF.md) · [Verifier](verify.py)

**Make the deadline for a structural decision an experimental variable.** The strongest evidence comes from two cases in which the learner can change when it commits. In one, a buyer can stop auditing and choose an installation as replies arrive. In the other, two public bits can still suffice to justify rewiring if the learner pays to keep the choice open. Neither result says that conflicting tasks need a second unit. A paid input reflection removes that advantage in the tested network.

## Decision

| What to do | Evidence that changes the decision |
|---|---|
| Drop first-pilot conflict as a sufficient reason to grow. | In [#261](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/261) the opposing target slopes can be read in reverse. After reserving two sign bits, one slot ties the adaptive optimum at both tested prices and creation strictly loses on every pilot history. The best advance choice is never to create. This depends on the switch having its own update budget. |
| Pursue delayed wiring under a priced deadline. | In [#262](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/262) the second bit improves service but arrives too late for an edit. Even a free second bit gives zero editing gain. The [new comparison](PROOF.md) recovers a positive gain at a sufficiently low fee charged on every reserved delay. |
| Separate the expected evidence bill from the reserve required on a bad path. | In [#263](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/263) knowing either index of the exceptional cell still leaves a seven-list cap of order $d^2\sqrt m$ at expected cost of order $d^2$. The winning proposal and verification rule changes with the cap in the finite menus. Testing a proposed edit has its own resource cost. |
| Prioritize the number of opportunities to stop. | In [#264](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/264) the best policy allowed to skip or commit to one batch of any size ties skipping, even if it can choose the size after delivery. Sequential purchase with at most 16 replies and fixed predictors improves maximum regret for every positive allowance by changing installation. Keeping the original inputs and reads while only refitting ties. The guarantee is small and permits losses at intermediate populations. |
| Leave the noisy override undecided at 1% error. | In [#265](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/265) a perfect indicator helps and a fair coin loses the fee. The optimized interval at 1% still contains zero. A frozen-fit improvement cannot establish that a paid router beats the optimized common rule. Both have the same capacity. |

## The experiment that separates information from timing

Three noisy readings favor one of two six-site cycles. Start at cycle A and count votes for B. At refinement prices 0 and 1/40 the original fixed and editable learners can both convey the full count using two bits. Wiring must bind after the first bit. To switch only on three votes for B the first bit must isolate that case, leaving too few messages for the other counts. The service loss exceeds the edit saving.

Now offer both learners the right to pay $d$ after bit one to defer wiring through a purchased second bit. Keep the original service, edit prices and log. Write $G>0$ for the expected gain from editing only on three votes with all counts available, net of the edit itself. At either refinement price the optimized savings over retaining the wiring are

| First message | Fraction paying for delay when using the edit | Saving with the option to retain |
|---|---:|---:|
| Original deadline, any first bit | 0 | 0 |
| Which cycle has a majority? | 1/2 | $\max(0,G-d/2)$ |
| Are all three votes the same? | 7/16 | $\max(0,G-7d/16)$ |

The last row is optimal over all first messages. When editing pays, it holds both unanimous cases open, then changes only on three votes for B. The other branch distinguishes one vote from two without waiting to bind the wires. **Exactly the same four counts reach service.** Rearranging the first message raises the break-even delay fee by one seventh. Equality gives zero saving. The [all-price proof](PROOF.md) also covers selective purchase, ordered logs and randomized choices.

The service bounds guarantee a strict gain at $d=1/32768$ and a tie at $d=1/128$. The interval where only the better message wins depends on the unknown $G$. Real latency that displaces service, or a last reading unavailable at the first message, could remove the advantage. This is an offline model comparison. The five studies use different losses and information laws, so their gains cannot be added or ranked by raw magnitude.

## Five independent tests

The most decisive test for the installation result is to allow just one more purchase decision. A two-batch win would show that continuous access to feedback is unnecessary. A certified tie at the same cap would isolate a benefit of more frequent decisions. In parallel, a compact fixed network with a constrained update budget is the strongest direct challenge to the growth interpretation.

**Synthetic** · Does one slot still suffice when a switch competes with a write? In [#261](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/261) permit one change per round, either one task sign flip or one whole tuple write. Keep creation of a zero-output clone separate, flips at 1/256, and reservation at 0 or 1/112. Reoptimize every width and advance date with identical pilots and free masks. Compare independent updates and a fused write that may also change one sign for both fees. Report conditional conflict decisions as well as the total bill.

**Discovery** · Does a wiring delay help if the first message must precede the last reading? In [#262](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/262) show the sender only the first two readings for bit one. The mandatory third reading arrives before bit two, which can use the entire log. Give both classes the same option to hold wiring through a purchased reply. Test free refinement and free holding first, then refinement at 1/40. Compare immediate commitment and full access at bit one. Bound the delay fee permitting strict gain. Logs of the same final count can now have different prefixes.

**Theory** · Can a single opportunity to buy more audits capture the sequential gain in [#264](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/264)? After delivery choose a first batch length, see its replies, then either stop or commit to one last batch. Use the same fees, unknown law and protection criterion. Test a total cap of 16, then 21, against one batch and fully sequential choices. Cover randomized lengths and rare branches. Separate changing installation with fixed predictors from unrestricted refitting.

**Formal** · How often must the learner exceed an ordinary read budget? In [#263](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/263) keep seven lists, the single hidden exceptional cell and the same worst expected bill. Replace the pathwise cap by a bound on the probability of exceeding K on each legal input, charging all excess reads and errors. Determine the least order of K at tail probabilities 1/d³, exp(−√d) and 1/2^d. Compare a hard cap and a revealed exceptional cell. Check the decisive truncation or transfer in Lean.

**Mechanism** · Can a fixed gate that sees the old weights decide when to ask for an accurate band bit? In [#265](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/265) replace the noisy indicator by an optional exact query after fitting. Commit the query subset of the 36 old pairs and the two aligned maps before play. The decision to ask may use only that pair. Use the off map if skipped. Replace the flat fee by a per-query fee, keep the realized override toll and six exceptions. Bound the break-even query price against the optimized common map and compulsory purchase. Reoptimize the shared old fit, charge both old visits and charge queries even outside the band.

## Handoff

The scheduler wrote this decision against [the reviewed base](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/b4dadaab28d9b277d663129d884df8109a066fd1). Each question uses only its own linked study and the stated change. The independent checker should challenge the late-binding lower bound, reprice all held branches and verify the five links to reviewed revisions on the submitted head. See the synthesis PR for that review record. No field trial, held outcome, schedule or integration is part of this work.
