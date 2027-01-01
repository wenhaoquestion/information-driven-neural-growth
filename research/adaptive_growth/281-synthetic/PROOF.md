# Why access before the first service decision matters

[Experiment](PROTOCOL.md) · [Results](README.md) · [Direct calculation](bounds.py) · [Exact search](fit.py) · [Second optimizer](verify.py)

## Common terms and a one-slot policy

For a task whose positive service direction has probability $p$, the conditional mean has coefficients $(p,1-p)$ on the two rectified phases of the original input. The excess expected squared error in a round, with the experiment's averaging, is $5/32$ times the sum of the four squared coefficient errors. Each phase contributes second moment $5/8$ and each prediction has weight $1/4$. Decisions do not change future observations.

Write $r=25/32$, the probability a fresh vote confirms a first vote, obtained from $(7/8)^2+(1/8)^2$. Given two confirmations of the same direction, its posterior probability is $49/50$ and the predictive probability is $c=43/50$. A split gives $1/2$. Thus for every first pair, the common conditional mean loss plus search and base occupancy is

$$
B=\frac{5}{8}\left[r(1-r)+rc(1-c)+(1-r)/4\right]+\frac{12}{8192}+\frac{3}{32}
 =\frac{12083}{40960}.
$$

Here $5/8$ includes two tasks and the two variances $p(1-p)$ per task with weight $5/32$. All bounds below subtract $B$. Resident pays at least $3/32$ more, already making its total floor $15923/40960$ greater than either optimized One bill.

Suppose the first votes are `+-`. The reverse case exchanges tasks. Let $f=1/256$, $L_1=1/64+2/112=15/448$ and $L_2=1/64+1/112=11/448$. With installation outside the update, pay $L_1$, flip task B, and keep the inherited half weights. The first excess including the flip is $357/8192$ by [the prior calculation](../268-synthetic/PROOF.md). Both tasks now favor the same input phase. Retain signs and make one second-round write.

| Second pilots | Probability | Tuple in quarters | Excess before fee |
| --- | ---: | --- | ---: |
| Both confirm | $r^2$ | (4,1,3,3) | 2297/512000 |
| One confirms | $2r(1-r)$ | (4,2,3,2), weight 3 on confirming task | 5193/256000 |
| Both reverse | $(1-r)^2$ | (4,4,2,2) | 0 |

Adding $L_1+357/8192+f$ to the weighted final excess gives $W=13305883/146800640$. This is the [reserved optimum](../268-synthetic/results.txt) on conflict with its advance charge replaced by $L_1$. Conditional on enabling immediately, all later choices available to either One or Adaptive are exactly those of a reserved learner from the inherited state. The independent optimization below verifies the common minimum.

## Why a late rental cannot catch up

If the learner delays enabling, the last installation must be used for a flip to justify its price. In the consuming case that is impossible. In the outside case a flip precludes writing. Unless **both tasks confirm a first conflict**, second-round targets favor the same phase or at least one is indifferent. The three fits above, reflected as necessary, are available by writing one slot and masking any other. Even the most expensive costs at most $6193/256000 < L_2$ above conditional mean loss, including a write. Required creation charges apply equally on both sides. Thus a late rental can help only if the initial conflict repeats.

Discard installations without a flip in the last round, which add cost without benefit. For a policy that did not enable on first conflict, split by what it does on that repeat, which has probability $r^2$. Ignore any nonnegative excesses that are unnecessary for a lower bound.

| Case | Lower bound on excess | Value |
| --- | --- | ---: |
| No rental on repeat | Unreserved Adaptive optimum with no switch | 4095313/41943040 |
| Rent on repeat, created in round one | $5/64+r^2 L_2$ | 42715/458752 |
| Rent and create on repeat | $437/8192+r^2(3/64+L_2+f)$ | 182263/1835008 |
| Rent on repeat, one slot on that path | Minimum over 225 first tuples below | 1492019/14680064 |

**All four lower bounds strictly exceed $W$.** In the first row remove any purchase on the other second histories by the cheaper refit, then apply the advance-only decline optimum. For the last two rows let $e(t)$ be the first excess of tuple $t$ on `+-`, including $f$ for a change from the inherited tuple and minimizing over masks. Its minimum is $437/8192$. Let $g(t)$ be the repeat excess at targets $(c,1-c)$ and $(1-c,c)$, minimized over masks and either single flip without writing. The last row minimizes

$$
e(t)+r^2\left(L_2+f+g(t)\right)
$$

over the nine shapes and 25 weight pairs. The [enumeration](bounds.py) grants zero excess on all other continuations, even if the learner creates then. The chosen first tuple must be the same across these continuations.

For One and Adaptive on agreement the no-switch optimum costs $329469/20971520$ above $B$, below $L_1$. No repeated conflict can arise, so there is no later saving. Under the consuming rule, installation on first conflict leaves the original half weights and identity. Even with free optimal masks and zero future excess it costs at least $1005/8192+L_1=8955/57344$ above $B$. The first term is obtained by keeping the positive task and masking the negative one. A clone without a write contributes zero. This lower bound exceeds both One's and Adaptive's decline costs on conflict. Thus these learners keep their advance-only policies when enabling consumes the update.

Finally optimize the reservation before observing any votes. When installation leaves the update available, One and Adaptive save $3/112$ on agreements and lose $3/448$ on conflicts relative to their common reserved optimum. Each event has probability one half. Both decline advance reservation and match exactly. The other rule recovers the [advance comparison](../268-synthetic/README.md). The finite search checks the other classes and dates as well.

## Exhaustive optimization and replay

The [seal](policies.json) uses the [released action encoding](../268-synthetic/PROOF.md#exact-search-and-independent-checks). Each history lists A then B in round order. A policy records the resident preload, histories where the pair is first enabled, and each action's current signs, creation flag, changed slot, tuple indices, mask and service coefficients in sixteenths. Zero denotes no changed slot. Menu entries reference policy digests in order of optimized action, forced deferral, forced installation. The last two are diagnostics only for the unreserved rental branches. `reserved` pays three periods. `advance` inside the menu means decline without rental. Each rule's `choices` compares its unreserved menu with `reserved` before the pilots.

1. [Fit](fit.py) uses the released [dictionary and loss functions](../256-synthetic/fit.py) and [shared update routines](../268-synthetic/fit.py). At each final pair compare all reachable signs and legal tuple changes, with installation now, no purchase or existing access as applicable. For each task minimize over subsets of allocated slots. Under a flip or blocking installation, tuples stay fixed. Otherwise a row and column minimum compares all replacements of one tuple. Include the unchanged state separately. A zero-output clone is eligible for the update at once.
2. For each first pair enumerate each legal installation, sign change, creation and tuple choice. Add first cost to the weighted sum of all four optimized continuations using products of 25 and 7 over 1024. Wait can create separately on each continuation. Adaptive can choose Early or Wait at this first pair. Resident retains a table per preload. Only after summing over the four equally likely first pairs minimize over preload, reservation and advance date. The state contains everything affecting future actions and transitions. Randomization mixes feasible bills and cannot lower a minimum.
3. Cost units are $1/(7\cdot25\cdot8192)$, so both access charges and all original losses are integral. Two packed counts use radices 4096 and 8192 for writes and flips, with at most 2048 of either per first pair over 1024 tickets. Creation counts are compared separately after cost. Each task's coefficients are at most 2 on each phase, so a task's scaled expected loss per round is at most $7\cdot288000$ using the quadratic in [#273](../268-synthetic/PROOF.md). Four such terms plus charges, weighted by 1024 then packed, remain below $4\cdot10^{17}$, within signed 64-bit range.
4. [Replay](replay.py) checks the seal and installation timing, then uses the pinned [literal scorer](../256-synthetic/replay.py) to reconstruct changes, masks, predictions and losses. The scorer integrates the four latent pairs and sixteen pilot noise patterns. Each service error sums four original inputs and two reversal outcomes. Linearity suffices for paired means. Charges follow actual changes and occupied periods. The control reproduces 240 actions and 18 itemized rows. The [ledger](results.txt) includes both conflicts, both agreements, their pooled groups, the two latent regimes and the overall population.
5. [Verification](verify.py) uses no fitting code. It builds unconditional prefix masses by summing over hidden directions with factors 7 for each agreement, 1 for each reversal and 8 per pending pilot. The total mass is 16384. For each visible pair of coefficients, sum literal service losses and optimize masks independently. Compare both ways of retaining one tuple and choosing its partner, or keeping both. A clone with zero weights has identical value for any initial shape. The verifier explicitly prices even a last installation that consumes the update. It packs Python integer costs with scale $7\cdot4\cdot4\cdot8\cdot32^2$ and three count digits of radix 65536. Each count is at most twice the total mass. The [checks](verification.txt) cover six classes across four access states, both forced choices under each rental rule, all 225 preloads, and the selected contracts and dates. Each forced comparison retains the preload chosen for the optional contract.
