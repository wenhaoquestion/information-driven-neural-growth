# What evidence justifies changing a learner’s structure?

December 31, 2026 Pacific · Offline round 021 · [Issue #278](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/278) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/278#issuecomment-8266090662) · [Evidence and independent checks](EVIDENCE.md) · [Recheck](verify.py)

**Owner decision.** Finish only round 021, including its required checks, repairs and separately assigned disposition. Then pause pending explicit owner resumption. No further round or follow-up tickets. The [scope record](../../growth_coordination_20261120/STATUS.md#offline-round-021-closeout) preserves the trial and evidence restrictions. See the linked PR for the synthesis review and integration record.

## Decision

**Adaptive width earns its cost in one controlled comparison. Its advantage comes from avoiding an advance fee that the one-slot learner pays even when the pilots agree.** The one-slot learner actually costs less on the cases that trigger creation. Allowing a flip and a write together removes the advantage even though both actions still cost money. A conflict between tasks is therefore insufficient evidence that the learner needs more units.

Keep an adaptive fixed-width learner as the benchmark. Give it the same information, charge it for its changes, and specify when it must pay for the ability to change. Across these studies, a learner can gain by asking a question selectively, delaying a purchase or refitting a predictor. Only a comparison that lets the fixed rival exploit its own options can isolate a structural gain.

| Decision | What changes the conclusion |
|---|---|
| Retain the conditional width result in [#273](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/273). | With a shared update and reservation priced at 1/112, choosing when to create beats both fixed widths and the best advance date. Free reservation restores the tie. A fused update also restores it at both tested prices. |
| Count reserve separately from usual use in [#274](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/274). | The same bound on expected cost permits a quadratic read budget with some rare overruns. Requiring exponentially stronger protection can force a larger reserve, even if the exceptional cell is disclosed. |
| Retain the two-batch installation result in [#275](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/275). | One chance to extend the audit suffices with refitting. Keeping the original predictors makes two batches insufficient through 21 replies. Whether another preselected pair would suffice is open. |
| Buy the reply in [#276](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/276). Leave rewiring undecided. | At either tested price the answer improves service even with immediate wiring. Delaying the wiring choice might add nothing once all retention strategies compete. |
| Retain selective purchase at fixed capacity in [#277](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/277). | At four millionths per query the optimized selective gate beats both the common rule and compulsory purchase under the stated numerical assumptions. At eight the sign of strict improvement over common is open. |

## Why the width result reverses

In [the two-task experiment](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/333581f474d027fb45aae54f5c58b80006b85d61/research/adaptive_growth/268-synthetic/README.md), a change can rewrite one tuple of shape and weights or reflect a task’s input. The learner must decide whether to reserve the two sign bits before seeing either pilot. Each change costs 1/256. A new slot is a separate purchase with an installation charge and continuing occupancy cost. Both classes may mask slots and refit. The following differences in expected cost include all charges at a reservation price of 1/112 per period.

| First pilot votes | Probability | One slot minus adaptive width |
|---|---:|---:|
| Agree | 1/2 | +3/112 |
| Conflict | 1/2 | −804301/58720256 |
| **Average** | **1** | **+768563/117440512** |

One slot reserves the signs. Adaptive width declines, creates only on a first conflict and pays nothing for signs on agreement. Agreement is frequent enough to outweigh the conflict loss. An analysis limited to conflicts would choose the wrong advance contract. Conversely, once a learner has declined the signs, **on conflict** it strictly prefers immediate creation to waiting. These comparisons hold different decisions fixed.

The [bills](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/333581f474d027fb45aae54f5c58b80006b85d61/research/adaptive_growth/268-synthetic/results.txt) show exactly where the conclusion changes. Let $A$ and $D$ be the adaptive and one-slot bills when both decline, and $B$ their common reserved bill before the three reservation payments. At price $r$ per period the optimized one-slot excess is

$$
\min(D,B+3r)-\min(A,B+3r)
=\max(0,\min(D-A,B+3r-A)).
$$

The first threshold is $(A-B)/3=339595/50331648$. At equality the advantage is zero. The second is $(D-B)/3=226051/25165824$. The tested 1/112 lies between them. Beyond the second threshold both decline and the advantage stops growing. Under fusion the reserved bill falls by 9841/524288 for One and the tested prices yield a tie. This is a finite synthetic result with a particular starting tuple, free masks and full occupancy charges.

## Why the wiring result remains open

In [the six-site experiment](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/888f6bdf5df395503a2b6b0d209c5399bcf9d27e/research/adaptive_growth/269-discovery/prefix.pdf) the sender sees only two of the three readings before bit one. Each reading votes for one of two possible cycles. From the first named cycle, a 1 favors the other. The reply alone saves more than 0.60038 at price 1/40. Editing after the reply requires isolating prefix 11 and paying to hold on both 110 and 111. The delay fee $d$ applies to 5/16 of cases, even though only 111 changes the wiring.

Let $G$ be the positive edit saving on that same tree before the delay charge, $L_3$ its retention excess over full count information before message fees, and $m$ the smallest retention excess across all legal trees. At either reply price the optimized editing gain is

$$
\max(0, G-(L_3-m)-5d/16).
$$

The term $L_3-m$ prices what is lost by giving up the best retention tree. The positive cutoff $16G/5$ compares actions on the same tree only. The optimized comparison uses $J=G-(L_3-m)$. If $J\le0$, even a free hold gives no strict gain. Otherwise the cutoff is $16J/5$ and equality gives zero. Paying on fewer histories than under full access cannot establish an advantage when the earlier message loses information.

## Dormant questions for an explicitly authorized restart

**Most decisive test.** Give the one-slot learner a way to acquire its switch after seeing the pilots, just as the growing learner can acquire a slot. A tie would show that timing of access can explain the width result. A strict residual advantage under matched timing would strengthen the case for additional capacity. These five independent proposals remain dormant.

**Synthetic** · Can a fixed-width learner replace creation by renting the reflection switch only when needed? In [#273](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/273) offer every class the same option to enable both sign bits once after either pilot pair. Charge 1/64 to enable and 1/112 per occupied period from then on. Preserve advance reservation, the shared update limit and both change fees. Compare enabling outside the update with enabling that consumes it. Reoptimize all classes and report both the average and the first-conflict gaps.

**Discovery** · Does either retention rival defeat the prefix-11 edit at zero delay in [#276](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/276)? Bound the two cost differences directly using compatible relay choices at posteriors 3/4, 27/32 and 9/10. For the agreement rival focus on unleased masks 47, 59 and 62. A feasible fixed bill below an edit floor refutes strict gain. A positive conclusion requires beating both rivals. Preserve the first-bit deadline.

**Theory** · Is refitting to each audit history essential in [#275](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/275)? Allow a buyer to choose one single-input and one dual-input predictor before observing any evidence, with the same sign symmetries and charges. At cap 16 allow two batches and history-dependent installation. Compare the best preselected pair with the original fits and unrestricted refitting under the same protection constraint. Include mixtures chosen before observation in any impossibility bound.

**Formal** · Where does the extra reserve become necessary between the two exponential tails in [#274](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/274)? At overrun probability exp(−d^(3/4)) on each legal input, determine the least budget order under the same seven lists and expected bill. Compare the hidden cell with disclosure of both indices. Charge every excess read. Check the decisive counting or clipping step in Lean.

**Mechanism** · Does the selective gain at four millionths in [#277](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/277) require changing how the old weights are fitted? Freeze the old decision and first clue rule to an optimized common policy, then optimize the query set, maps and new-task decisions at the same prices. Bound the best and worst outcomes over tied or vanishingly suboptimal common fits. Compare with joint optimization and compulsory purchase, including every negative answer.

The five comparisons use different losses, horizons and guarantees. Their savings cannot be pooled. They establish no field performance or general rule for autonomous growth.
