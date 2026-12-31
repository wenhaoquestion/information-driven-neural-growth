# A shared read reserve for multiple edits

[Issue #151](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/151) · [Released columns](../67-formal/PROTOCOL.md) · [Single-instance cap](../139-formal/README.md) · [Sequential control](../115-formal/README.md)

## Question and tests

Keep the original width-one fields, complements and tagged probes at depth d ≥ 3 with n = 2^d. Nature fixes all m ≥ 1 rows before private coins. Each purchase targets one instance, costs one and flips independently with probability 1/8. Permit interleaving, shared randomization, feedback after every read and free stopping. Require every keep/edit decision. Bound total reads Q by K on every path and separately bound the maximum over row vectors of the expected sum Q + 2n H, where H counts all incorrect decisions. Compare with equal individual caps at the same total capacity.

Test whether the threshold for both quantities to be O(m d log d) is m of order d/log d or larger. Seek a reserve bound valid away from the threshold too. Test fixed-order service with fresh validated attempts and a global deadline. Consider changing confidence after repeated failures. Charge incomplete work, every wrong agreement, simultaneous hard cases and all unfinished decisions. A single overlong path defeats feasibility. A vector exceeding an advertised bill defeats an upper bound. A cheaper legal policy refutes a proposed threshold. Lower bounds must cover strategies that skip address recovery.

Use released project results, public primary literature and new offline proofs and exact synthetic checks only. No prediction panel or field data. Kernel-check a decisive bound in Lean 4.34.1 and report actual replay logs, axioms and scope. Keep paper arguments separate.

## Finite comparisons

Use depths 4 and 8 with m in {1,2,4,8}. Use individual caps k in {22,30} at depth 4 and {42,126} at depth 8. The shared cap is m k. Reproduce the single-edit controls and compare the following policies at every setting.

* Use the released sequential walk at lead two with three copies per validation orientation and the released best finite restart settings (1,1) at four and (2,5) at eight. Each attempt estimates outer bits then gated inner bits by their signed leads. Accept the common bit on agreement of separate tag-zero majorities and restart on disagreement. Run the same walk for every instance in a comparison.
* For pooling, work in index order until all decisions are made or the cap is reached. Preserve completed decisions. For separate caps start each instance with k reads available, losing any unused balance. In both rules count agreement on the final allowed read, pay for all partial work and guess fairly for every unresolved instance. Include immediate independent fair guessing as a control. Retain ties exactly.
* Compare exact total fees, exhaustion with unfinished decisions, expected unfinished count, wrong agreements and total bills. Cross-check the stopping-time calculation with an independent recursion and include a small adaptive interleaving check. No claim of finite global optimality.

## Public calculation for independent checking

Public arithmetic question. Two independent noisy edits each have two four-bit addresses i,j and a bit b. Each read costs one, flips independently with probability 1/8 and a wrong final decision costs 32 per edit. Estimate each bit of i by repeated reads until ones minus zeros reaches +2 or -2, taking the leader. Do likewise for j in that estimated block (zero before noise on a wrong block). At the estimated pair read three copies each of two probes. These are (b,b) before noise at the true pair and (0,1) otherwise. Take separate majorities. On agreement use their common bit. On disagreement restart that edit from scratch. Compare separate 30-read caps with serving the first edit until agreement then the second under one 60-read cap. Count agreement on the last read, pay for all reads including partial attempts, and guess fairly for each unfinished edit. Find expected total read fees, expected number unfinished and total expected bill for both rules. Give a formula and decimals.
