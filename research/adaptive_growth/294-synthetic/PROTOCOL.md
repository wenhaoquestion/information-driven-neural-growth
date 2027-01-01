# When can another evaluation replace another slot?

[Issue #294](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/294) · Sole writer `synthetic` · Independent checker `review` · Base `af9ddd2aca314c7fe4ac019492a46666d425f5a9`

## Frozen experiment

Use [released inputs](inputs.sha256), public primary literature and new finite calculations. Preserve the [installation consumes the update rule](../281-synthetic/PROTOCOL.md). The [round 022 decision](../292-scheduler/README.md) motivates comparing access to computation with access to width. No field or held inputs.

A and B have independent fair hidden directions, constant over two rounds. Independently reverse each direction with probability 1/8 per example. For noisy direction $z$ and original input $x$, the label is $\max(0,zx)$. All policies know the law and see the same original pilot per task at +1 then −1, including the residual from the inherited predictor, giving the original vote. Allow replay. No hidden directions, reversal flags or service feedback. After each pilot pair decide creation, access, changes and computation **before either service input**. Each fresh input is independently uniform on $\{-3/2,-1/2,1/2,3/2\}$. Score the mean of four squared errors.

Each slot supplies $a\max(0,y)+b\max(0,-y)$ on a task's signed input $y$, weighted by $u$ for A or $v$ for B. Each task's persistent sign applies across all slots. In quarters, enumerate shapes (4,0), (0,4), (4,1), (4,2), (4,3), (4,4), (1,4), (2,4), (3,4), then weights 0 to 4 lexicographically A then B. Start at (4,0,2,2).

## Menus and charges

Apply each menu to every class. Choose separately per occupied slot and task. Add the retained contributions across slots.

| Menu | Allowed contribution |
| --- | --- |
| Control | Zero or ordinary response at $y$ |
| Substitute | Also allow the response at $-y$ alone |
| Sum | Also allow both responses added once each |

The opposite evaluation uses the same current shape and outgoing weight. It costs 1/64 each time, including substitution, with no averaging, stored state or update. It expires after that prediction. Free masks may suppress either contribution. Paying for a discarded evaluation is strictly dominated. Fit all three menus before scoring to distinguish substitution from summation even if the optimized width gap ties.

**One** has one slot. **Resident** starts with two and freely chooses the second tuple before pilots. **Adaptive** may create one permanent zero-output clone of the current shape before either update. Creation costs 1/64, leaves the update available and allows immediate use of the clone. **Commit** fixes the creation date before pilots, choosing never (One), first (Early) or second (Late). Also check **Wait**, which can create only in round two or decline. Optimize all other eligible choices separately for each class.

Any class can reserve both signs at identity before pilots, paying 1/112 for the pair at initialization and after each round. If unreserved, signs remain at identity unless installed once after either pilot pair. Installation at identity costs 1/64 plus 1/112 per remaining round including the current one. It consumes that round's entire update. Otherwise skip or flip one available task sign or change one whole slot tuple. Each actual flip or write costs 1/256 even if masked. No free initial flip or final reset. Creation can coincide with installation. Charge 1/32 per allocated slot including masked ones at initialization and after each round. Search costs 12/8192 including replay. Policy computation and pilot memory are free.

## Decision

Use exact backward induction. For a given state and change choose minimum immediate loss plus evaluation fees, then fewer extra evaluations, then ascending opposite mask and ordinary mask. Bits from low to high select A then B for each slot in order. Apply the prior policy ordering to optimized states. Minimize expected total cost, then expected creations, writes and flips. Remaining ties prefer unreserved, dates never then first then second, preload in tuple order, defer installation, signs ++, +−, −+, −−, no creation, skip, write slot 1 then slot 2, then tuple order. Positive votes come first. Prefer fixed width on a match.

Seal the advance contracts, all prefix actions and predictions before independent replay. Pair policies on hidden directions, pilots, service inputs and reversals. Marginalize fresh outcomes exactly for additive losses. Check legality, predictions, itemized charges, evaluation counts and differences overall and by first pair with the same advance commitments. Recover the [prior bills](../281-synthetic/results.txt) and independently verify the optima. Strict width gain requires beating both optimized fixed widths. Compare Commit separately. A fixed match defeats strict gain. Report ties and negative results. Limit inference to this experiment.

[Shang et al., ICML 2016](https://proceedings.mlr.press/v48/shang16.html) retain opposite phases by concatenating rectified activations. [Shanmugam et al.](https://arxiv.org/abs/2011.11156) study how to combine predictions from transformed test inputs. Here each task can buy a second evaluation of an individual slot before the input arrives. The two contributions share the outgoing weight.

## Public arithmetic diagnostic

> One fixed feature predicts coefficient pairs (3/4,0) for A and (1/2,0) for B. Targets are (7/50,43/50) for A and (1/2,1/2) for B. For each task choose zero or the ordinary pair for free. For 1/64 per task you may instead use the reversed pair, or, if summation is allowed, the ordinary pair plus the reversed pair. Independently minimize 5/32 times the sum of the four squared coefficient errors plus fees for three menus, ordinary only, substitution allowed, and summation also allowed. Give the exact minima and selected responses.
