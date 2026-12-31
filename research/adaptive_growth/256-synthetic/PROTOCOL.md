# Can a paid input reflection replace a second hidden unit?

[Issue #256](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/256) · Writer `synthetic` · Independent checker `review` · Base `b4dadaab28d9b277d663129d884df8109a066fd1`

## Frozen experiment

Use the [released inputs](inputs.sha256), public primary research and fresh finite calculations. Retain the [nine-shape protocol](../244-synthetic/PROTOCOL.md) at its primary full occupancy prices. Test the [proposed sign control](../254-scheduler/README.md). No held or field inputs.

Two tasks A and B have independent fair hidden directions ±1. Every pilot and service example independently reverses its direction with probability 1/8. The target is $\max(0,zx)$ for the resulting direction $z$ and **original** input $x$. Each round reveals a pilot per task at +1 then −1. The inherited prediction and its residual give the original noisy direction vote. All models know the law, receive identical pilots and may replay them. They never observe latent signs, regime, reversal flags or service feedback.

Each round, after receiving the pilots and before either service input, select the signs, any creation, the write and masks. Issue one prediction per task on fresh inputs uniform over $\{-3/2,-1/2,1/2,3/2\}$ independently across tasks and rounds. Charge the mean of the four squared errors. Pair all comparisons on directions, pilots, service inputs and reversals. Use exact expectations with no sampling threshold. Optimize using the public conditional law and **seal all decisions and predictions before scoring**. When scoring, marginalize independent test examples if sufficient for paired means.

## Common menu and charges

Each slot supplies $a\max(0,x)+b\max(0,-x)$ with one outgoing weight per task. Enumerate shape codes as (4,0), (0,4), (4,1), (4,2), (4,3), (4,4), (1,4), (2,4), (3,4) in quarters. Enumerate weights in quarters from 0 through 4 lexicographically, A then B. The first tuple starts at (4,0,2,2) in quarters. Outputs add. Each task can mask either slot for free each round. Masks cannot change within a round.

- **One** retains one slot. **Resident** also preloads any second tuple before pilots for free. **Adaptive** starts at width one and may create one permanent zero-output clone of its current shape before either write. **Commit** chooses never (One), early or late before pilots. Optimize all subsequent legal decisions with evidence.
- Each round skip or replace one entire occupied tuple in either order, including revisits. Pay 1/256 per changed tuple, 1/64 per creation, 1/32 per occupied slot at initialization and after each decision, masked or visible. Charge 12/8192 common search including replay even after a skip. Extra shape and search surcharges are zero. Computation and pilot memory are free.
- Every class may decline or reserve two persistent task sign bits before pilots. Declining keeps identity. If reserved, pay $r$ for both together at initialization and in each round. Start at identity. After each pair of pilots choose one sign per task, shared across **all** its slots. Reflect only the input of that task for prediction. Each actual sign change from the previous setting costs $g$ even when masked. Sign changes are outside the tuple budget. There is no final reset.
- Test $r=0$ and $r=1/112$ with $g=1/256$, then both prices with free flips. Retain the original identity bills and forced reservation separately. Also check **fixed signs** by preselecting one of all four pairs before pilots and holding it in both rounds. Charge any initial changes from identity in round one and the same reservation. Include decline as its outside option.

## Decision and checks

Minimize expected total bill by finite backward induction, then expected creations, tuple writes and actual sign flips in that order. Break remaining ties by declining first, never then early then late, preload in tuple order, sign pairs ++, +−, −+, −−, no creation before creation, skip before slot 1 before slot 2, tuple order and ascending mask integer (low bits A then B for slot 1, then slot 2). Resolve per-history ties in this order, with positive votes first. Prefer fixed width on a contract tie.

A strict adaptive advantage requires beating both optimized fixed widths. A legal fixed match defeats it. Report the best precommitted date separately and itemize paired losses and charges overall and by hidden regime without choosing on regime. For each conflicting first pair compare immediate creation with optimal waiting, including later creation, under the **same** advance reservation. Retain both reservation branches even when only one is selected. Report reservation thresholds from the two advance bills. Check the identity strategies against [the prior release](../244-synthetic/results.txt), independently replay predictions and charges and cross-check the optimum. Preserve ties and losses. Limit conclusions to this finite menu.

[Cheung et al., Binary Superposition](https://arxiv.org/pdf/1902.05522#page=4) use task-specific sign vectors. [Wen, Tran and Ba, BatchEnsemble](https://arxiv.org/pdf/2002.06715#page=4) use rank-one factors to modulate shared weights. Here the learner can change signs after noisy evidence, paying for their persistence and each change.

## Public arithmetic diagnostic

> Take a,b,u,v from {0,1/4,1/2,3/4,1} with max(a,b)=1. Predict coefficient pairs u(a,b) and v(a,b). Either pair may be reversed independently at cost 1/256 each. Let E be the sum of squared errors of the four resulting coefficients against (25/32,7/32) and (7/32,25/32), respectively. What is the exact minimum of 5E/32 plus reversal costs, and one minimizing choice? Ignore all other charges.
