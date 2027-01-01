# Can one slot rent a reflection after seeing the pilots?

[Issue #281](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/281) · Sole writer `synthetic` · Independent checker `review` · Base `df04b261c139fc503c4996659d95ff707809c18c`

## Frozen experiment

Use only [released inputs](inputs.sha256), public primary sources and new finite calculations. Start with the [shared update experiment](../268-synthetic/PROTOCOL.md) and the [round 021 comparison](../278-scheduler/README.md). No field observations or held inputs.

Two independent fair task directions persist through two rounds. Independently reverse the relevant direction with probability 1/8 on each example. For noisy direction $z$, label the **original** input $x$ by $\max(0,zx)$. All learners know this law. They see one pilot per task per round at +1 then −1, with the same inherited residuals giving the original votes. Replay is allowed. No latent directions, noise flags or service feedback. After each pilot pair, before either fresh input, choose creation, access, changes and masks. The two service inputs per round are independently uniform on $\{-3/2,-1/2,1/2,3/2\}$. Loss is the mean of the four squared errors.

A slot on signed input $y$ supplies $a\max(0,y)+b\max(0,-y)$ with outgoing weights $u,v$. Sum the active outputs. In quarter units the shape list is (4,0), (0,4), (4,1), (4,2), (4,3), (4,4), (1,4), (2,4), (3,4), with each weight 0 through 4. Start at (4,0,2,2). A tuple write may change all four entries in one slot. A task sign reflects **all** its slot inputs. Masks per slot and task are free each round.

## Contracts and costs

**One** holds one slot. **Resident** starts with two, freely choosing any second tuple before pilots. **Adaptive** may add a permanent zero-output clone of the current shape in either round. **Commit** fixes the creation date before pilots, choosing never (One), first (Early) or second (Late). Also fit **Wait**, which rules out first-round creation but may create in round two. All classes optimize every other eligible choice.

A clone costs 1/64, consumes no update and may be written immediately. Charge 1/32 per allocated slot at initialization and after each round's decisions, masked or active. Charge common search 12/8192 including replay. Policy computation and pilot memory are free. Each round allows at most one actual task flip **or** one changed tuple, at 1/256 per change even if masked. Skipping is allowed.

Before pilots any class may reserve both signs at identity for 1/112 per period including initialization (three payments). If unreserved, signs stay at identity unless enabled. Enabling installs the pair at identity once, costs 1/64 and starts persistent occupancy at 1/112 for the pair in the installation round and every subsequent round. There is no free flip, reset or cancellation. Creation and enabling may coincide.

| Rule | Unreserved access after either pilot pair |
| --- | --- |
| Advance only | No enabling. Recover the paid shared control in [#273](../268-synthetic/results.txt). |
| Outside | Enabling leaves the shared update available. |
| Consumes | Enabling takes the update. Neither a write nor a flip is then available this round. |

## Decision and checks

Use exact backward induction. Include the access state, both pilot pairs when available, prior signs and actual tuples. Minimize expected total cost then expected creations, writes and flips as in the control. Resolve remaining ties by unreserved first, date never then first then second, preload in tuple order, defer enabling before enabling now, signs ++, +−, −+, −−, no creation before creation, skip before slot 1 before slot 2, then tuple order and ascending mask integer. Use the shape order above, then weights lexicographically A then B. Mask bits from low to high select A then B within slot 1 then slot 2. Positive votes come first. Prefer fixed width on a tie.

Seal advance contracts and all prefix actions and predictions before scoring. Independently check legality and replay literal original examples paired on hidden directions, pilot reversals and fresh inputs and reversals. Sum exact marginal expectations for the four additive losses. Verify optima separately. Recover prior decisions and itemized bills. Report paired totals, charges and gaps overall, on both first conflicts and on agreements, retaining each policy's **same advance commitments** throughout. Compare enabling immediately with keeping the later option when unreserved. Distinguish the value of access from any residual value of creation. A fixed match defeats a strict gain. Adaptive must beat both optimized fixed widths. Compare Commit separately. Retain ties, reversals and null results. Limit conclusions to these laws and prices.

[Veniat, Denoyer and Ranzato, §4](https://arxiv.org/pdf/2012.12631) consider reusing modules or adding new ones across tasks. [Bolukbasi et al., pp. 527–536](https://proceedings.mlr.press/v70/bolukbasi17a.html) learn when to exit or select a network during inference. Here a persistent reflection and a second slot are alternative purchases after paired observations. Access can displace a change before service.

## Public arithmetic diagnostic

> A final round starts with one tuple (a,b,u,v)=(1,0,1/2,1/2), no signs installed and targets (43/50,7/50) and (7/50,43/50). The predicted pairs are u(a,b) and v(a,b). Either pair may be zeroed for free. A write may replace the tuple, with each entry in {0,1/4,1/2,3/4,1} and max(a,b)=1. A flip interchanges the two entries of exactly one predicted pair. At most one write or one flip, each costing 1/256. Installation costs 1/64 + 1/112 and is required for a flip. Compare installation leaving the update free to use with installation consuming it. What is the minimum of 5/32 times the sum of four squared coefficient errors plus fees in each case? Give the best cost without installation and the best with it separately.
