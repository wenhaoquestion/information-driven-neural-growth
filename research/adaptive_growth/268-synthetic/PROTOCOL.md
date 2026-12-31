# One change after evidence

[Issue #268](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/268) · Writer `synthetic` · Independent checker `review` · Base `5890461db6c913833a77faac57ba379d10296fca`

## Frozen design

Use [released files](inputs.sha256), primary literature and a new finite calculation. Keep the [experiment](../256-synthetic/PROTOCOL.md) and change only the simultaneous update constraints. The [round decision](../266-scheduler/README.md) motivates testing which actions must be available together. No held or field inputs.

A and B have independent fair hidden directions. Independently reverse the relevant direction on each example with probability 1/8. The label is $\max(0,zx)$ for that noisy direction $z$ and the original input $x$. Each round reveals one pilot per task, at +1 then −1. All learners know the law and see the same input and residual from the inherited predictor, giving the original vote. Replay is allowed. No latent regime, direction, reversal flag or service feedback is supplied.

Before any pilots choose whether to reserve two persistent task signs together, initialized to identity. Declining fixes both at identity. After each pilot pair choose creation, updates and masks before either service input. Each task sends its signed input to **all** its slots. Signs never alter pilots or labels. Test on independent fresh inputs uniform over $\{-3/2,-1/2,1/2,3/2\}$ per task and round. Average the four squared errors. Pair all policies on latent directions, pilots, service inputs and reversals. Use exact expectations, marginalizing fresh examples for additive losses. Optimize from the conditional law and **seal all decisions and predictions before scoring**.

## Menu and prices

Each slot supplies $a\max(0,x)+b\max(0,-x)$ on the signed input with separate outgoing weights. Use the nine shapes (4,0), (0,4), (4,1), (4,2), (4,3), (4,4), (1,4), (2,4), (3,4) and task weights 0 through 4, all in quarters. Start at (4,0,2,2). Outputs add. Masks per slot and task are free each round, fixed before service. Either slot may be revisited or written first.

**One** retains one slot. **Resident** freely preloads any second tuple before pilots. **Adaptive** can add one permanent zero-output clone of the current shape before updating in either round. This costs 1/64 and consumes no change. **Commit** selects never (One), first (Early) or second (Late) before pilots. Each model optimizes all subsequent eligible actions. **Wait** forbids first-round creation and optimizes the later decision. It is a diagnostic for Adaptive.

Let $F$ count task signs changed from the previous setting and $W$ count actual changed tuples, excluding creation. Test three rules each round.

| Rule | Legal updates |
| --- | --- |
| Shared | $F+W\le 1$ |
| Fused | $F\le 1$, $W\le 1$ |
| Independent | $F\le 2$, $W\le 1$ |

Skipping and either single change are legal under all three when reserved. A fused action pays both fees. Charge $(F+W)/256$, even when masked. No final reset. Charge 1/32 per allocated slot including masked slots and $r$ for the reserved pair, at initialization and after each round's decision. Test $r=0$ and $1/112$. Charge common search 12/8192 including replay. Further shape and search surcharges are zero. Pilot memory and policy computation are free.

## Decision and checks

Use exact backward induction. Minimize expected cost then expected creations, writes and flips. For remaining ties use decline first, date order never then early then late, preload in tuple order, sign pairs ++, +−, −+, −−, no creation before creation, skip before slot 1 before slot 2, then tuple order and ascending mask integer. Enumerate shapes as above and weights lexicographically A then B. Mask bits from low to high are A then B within slot 1 then slot 2. Positive votes come first. Prefer a fixed width on a contract tie.

A fixed match defeats strict gain. Adaptive must beat both reoptimized fixed widths. Compare separately with Commit. Report unconditional and regime-conditional bills without selecting on regime. For each conflicting first vote compare Early, Wait and One under the same prior reservation, retaining both reserve and decline even if unselected. Check which combinations of changes are actually used, reservation break-even prices and whether any gain comes from earlier access to a second slot. Compare independent decisions and itemized bills with [the prior release](../256-synthetic/results.txt). Independently replay legality, predictions, charges and paired totals, and cross-check the optimum. Preserve ties and reversals. Limit conclusions to this finite experiment.

[Lin et al., Sparse Update](https://arxiv.org/pdf/2206.15472#page=4) restrict the parameters updated during training under a memory budget. [Hu et al., TaskEdge](https://arxiv.org/pdf/2504.03718) allocate parameters to tasks for efficient fine-tuning. Here a task-specific reflection can consume the only opportunity to refit a shared feature.

## Public arithmetic diagnostic

> The target coefficient pairs are (25/32,7/32) and (7/32,25/32). Predictions start at (1/2,0) for both tasks. Either keep them, reverse exactly one pair, or write new pairs u(a,b) and v(a,b) without reversal, with a,b,u,v in {0,1/4,1/2,3/4,1} and max(a,b)=1. If E is the sum of four squared coefficient errors, minimize 5E/32 plus 1/256 for any change. What is the exact minimum and which action wins? This is a single-round calculation.
