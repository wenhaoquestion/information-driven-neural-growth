# Can an extra pilot replace delayed creation?

[Issue #306](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/306) · Sole writer `synthetic` · Independent checker `review` · Base `6ac405c64ee49ece83f59b979d7dd96a3b13a891`

## Frozen comparison

Use [released files](inputs.sha256), public primary literature and new finite calculations. Keep the [Substitute menu](../294-synthetic/PROTOCOL.md) at the [crossing price](../304-scheduler/EVIDENCE.md#when-creation-first-pays). No field or held inputs.

A and B have independent fair hidden directions, constant over two rounds. Independently reverse each direction with probability 1/8 per example. For noisy direction $z$ and original input $x$, the label is $\max(0,zx)$. All policies know the law and see the same original pilot per task at +1 then −1, including the residual from the inherited predictor, giving the original vote. Allow replay. No hidden directions, reversal flags or service feedback. After each regular pair and any purchased observation decide creation, access, changes and computation **before either service input**. Each fresh input is independently uniform on $\{-3/2,-1/2,1/2,3/2\}$. Score the mean of four squared errors.

Each slot supplies $a\max(0,y)+b\max(0,-y)$ on a task's signed input $y$, weighted by $u$ for A or $v$ for B. Each task's persistent sign applies across all slots. In quarters, enumerate shapes (4,0), (0,4), (4,1), (4,2), (4,3), (4,4), (1,4), (2,4), (3,4), then weights 0 to 4 lexicographically A then B. Start at (4,0,2,2).

## One optional observation

Before any pilots choose the sign contract, any resident preload, any committed date and, in the fixed regime, one sensing choice. Observe the regular +1 pilot pair. Before any first creation, installation, update or service input, the sensing choice is skip, buy A or buy B. Choose the task before its answer. Each purchase costs 1/64 and reveals one additional +1 pilot with fresh independent noise conditional on that task's unchanged direction. The pilot uses no update and stays available for replay. Keep both regular −1 pilots in round two. No second purchase.

| Regime | Sensing decision |
| --- | --- |
| None | Skip |
| Fixed | Commit to skip, A or B before all pilots |
| Selective | Choose skip, A or B after the first regular pair |

Reoptimize each class in each regime. Keep the advance commitments fixed when conditioning on any observed prefix. Score on common underlying directions and noise, including independent potential extra pilots on A and B. Only the chosen extra answer enters the policy. Integrate fresh service inputs and reversals marginally for paired mean differences.

## Width and prices

**One** has one slot. **Resident** starts with two and freely chooses the second tuple before pilots. **Adaptive** may create one permanent zero-output clone of the current shape before either update. Creation costs 1/64, leaves the update available and allows immediate use of the clone. **Commit** fixes the creation date before pilots, choosing never (One), first (Early) or second (Late). Also check **Wait**, which can create only in round two or decline. Optimize all other eligible choices separately for each class.

Any class can reserve both signs at identity before pilots, paying 1/112 for the pair at initialization and after each round. If unreserved, signs remain at identity unless installed once after either pilot pair. Installation at identity costs 1/64 plus 1/112 per remaining round including the current one. It consumes that round's entire update. Otherwise skip or flip one available task sign or change one whole slot tuple. Each actual flip or write costs 1/256 even if masked. No free initial flip or final reset. Creation can coincide with installation. Charge 1/32 per allocated slot including masked ones at initialization and after each round. Search costs 12/8192 including replay. Policy computation and pilot memory are free.

For each task and occupied slot either mask, use the ordinary response, or substitute the response on the opposite signed input with unchanged weights. Substitution expires after the prediction and costs **687275/13508608** each time. No sum, persistent sign change or update fee for this action.

## Decision and checks

Use exact backward induction. For a given state and change choose minimum immediate loss plus evaluation fees, then fewer extra evaluations, then ascending opposite mask and ordinary mask. Bits from low to high select A then B for each slot in order. Apply the prior policy ordering to optimized states. Minimize expected total cost, then expected creations, writes and flips. Remaining ties prefer unreserved, dates never then first then second, preload in tuple order, sensing order skip then A then B, defer installation, signs ++, +−, −+, −−, no creation, skip, write slot 1 then slot 2, then tuple order. Positive votes come first. Prefer fixed width on a match. Preserve all cost ties at the sensing choice. Compare early creation and waiting with optimal continuations after each answer, then compare creating and keeping at the last pair from the chosen state. Report ties separately from strict changes.

Seal all contract choices, observed-prefix decisions and predictions before scoring. Check legality, itemized charges, conditional bills and paired differences by independent replay. Independently verify the minima. Recover the two-policy crossing and the advantage of waiting without purchase. Report exact gaps to One, Resident and Commit separately. A fixed-width match defeats strict value of growth. A strict gain over both fixed widths under selective sensing defeats full replacement by evidence. Trace creation changes on the same regular histories. Limit conclusions to this experiment.

[Naghshvar and Javidi](https://arxiv.org/abs/1211.2291) separate choosing the number of observations from adapting the sensing action. [Wan et al.](https://arxiv.org/abs/2602.05340) design sequential experiments around downstream optimization loss. Here a paid pilot may alter the timing of a permanent capacity choice under one shared update.

## Public arithmetic diagnostic

> A hidden sign is fair. Each vote independently reverses that sign with probability 1/8. The first vote is positive. Before seeing the next vote, what is its probability of being positive? After each possible second vote, give the probability that a third vote is positive. After each of the four possible second and third vote pairs, give the probability that a fresh fourth vote is positive. Use exact fractions.
