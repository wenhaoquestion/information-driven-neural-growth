# Why the sign control changes the decision

[Protocol](PROTOCOL.md) · [Results](README.md) · [Exact bills](results.txt) · [Independent calculation](verification.txt)

## Why creation loses with reserved signs

For one task let $p$ denote the conditional probability of a positive noisy direction on the next example. The conditional mean has coefficients $(p,1-p)$ on the positive and negative rectified phases. The conditional loss of any predictor equals the loss of this mean plus its squared distance from the mean. For the two tasks together, the contribution of that distance in one round is $5E/32$, where $E$ is the sum of squared errors of the four coefficients. The factor is $E[x^2]/(2\cdot4)$ for two equally probable input signs and four predictions per episode.

Given the first vote the chance of seeing it again is $(7/8)^2+(1/8)^2=25/32$. Two matching votes give posterior probability 49/50 for the indicated hidden direction and hence 43/50 for the same service direction. Opposite votes give probability 1/2 either way. These statements use the original pilot inputs. Independent tasks give independent posteriors.

For a bound, reflect each task as necessary to favor the same half-line. The table gives feasible one-slot fits in this common orientation. The weights are listed in order of the tasks described.

| Information | Shape | Weights | Excess loss $5E/32$ |
| --- | --- | --- | ---: |
| First votes | (1,1/4) | (3/4,3/4) | 5/8192 |
| Both confirm | (1,1/4) | (3/4,3/4) | 2297/512000 |
| One confirms, one reverses | (1,1/2) | (3/4,1/2) | 5193/256000 |
| Both reverse | (1,1) | (1/2,1/2) | 0 |

For example, the mixed row compares (3/4,3/8) with (43/50,7/50) and (1/2,1/4) with (1/2,1/2). Each row costs less than 1/48 above the conditional minimum. From **any** incoming one-slot state with reserved bits, one write and at most two changes of sign suffice. Including those charges gives a strict upper bound of

$$
1/48+3/256=25/768
$$

per remaining round, after subtracting the common loss of the conditional mean, search, base occupancy and reservation. A new slot costs at least $1/64+1/32=3/64$ in the final round. Immediate creation in the first round costs at least $1/64+2/32=5/64$ over the two rounds. Even granting the wider network perfect conditional means and no update charges, $25/768<3/64$ and $2(25/768)<5/64$. The pilot law is unaffected by actions and no service feedback arrives. Thus on every pilot history, for either flip tariff, **creation is strictly dominated once the bits have been reserved**. This bound covers arbitrary incoming states. It does not assume the numerical optimizer's chosen trajectory.

## Resolving a first conflict

For `+-`, the two target pairs in thirty-seconds are (25,7) and (7,25). Each fitted coefficient is a multiple of 1/16, so $E\ge4/32^2$. A reflection of B gives (24,6) and (6,24) in thirty-seconds, attaining the bound. With no reflection both pairs have the same weak ordering. In at least one task the two absolute errors sum to at least 18/32, implying $E\ge18^2/(2\cdot32^2)$. This alone costs more than the one-flip solution, whose excess loss plus flip fee is $5/8192+1/256=37/8192$. [Direct enumeration](example.py) checks all 900 choices. This calculation alone does not optimize a two-round trajectory.

After aligning the first votes there is no new strict preference for the opposite orientation on round two. A task either confirms the first vote or becomes indifferent. The sealed One rule never changes signs again. It always writes once and writes again unless both votes confirm. The probability of two confirmations is $(25/32)^2$. Thus expected writes are $2-625/1024=1423/1024$. Given a shared hidden direction, the two pilots disagree with probability $2(7/8)(1/8)=7/32$. For distinct directions that probability is 25/32. These are the expected sign changes in each regime. Agreement and conflict each have mass 1/2 overall. The rule uses the same number of flips when they are free under the frozen tie rules.

A **fixed** sign pair sends each pilot column and hidden direction to a permuted copy of the identity problem for risk evaluation. The prior and noise law are invariant under independently reversing a column and its latent sign. The service distribution is symmetric in input sign, so the same tuples and masks achieve identical expected loss on the permuted histories. The map is invertible and preserves all writes, slots and creations. Consequently before reservation the only extra cost of a prespecified pair is $g$ times its number of minus signs. This is an ex ante equality. It need not hold conditional on a specific conflict or hidden regime.

## Exact optimization

The [fit](fit.py) indexes a tuple by $25k+5u+v$, where $k$ is the shape code and $u,v$ are quarter units. Slot 1 starts at 12. Every sealed action stores the pair of signs, creation flag, changed slot (0 for skip), resulting tuple indices, mask and four coefficients in sixteenths on the **original** input. The coefficient order is A positive, A negative, B positive, B negative. Multiply by $|x|/16$. Tuple 0 is an invisible second contribution when evaluating one slot. A null in the seal denotes an unallocated slot. Mask bit $2i+j$ selects zero-based slot $i$ for task $j$.

For visible coefficients $a,b$ in sixteenths, multiply the task's conditional loss contribution by $C=25\cdot8192$. Expanding the square gives

$$
125(a^2+b^2+256)-4000pa-4000(1-p)b.
$$

The current sign swaps $p$ and $1-p$ for this calculation alone. Historical votes are always retained in their original orientation. Neither the fitted sign nor the mask affects the probability of the next pilot pair.

1. For each history and current sign pair, minimize over the four subsets of visible slots per task. The masks have no continuation effect. For the last round, compare a skip with changing one row or column of the two-slot loss array. A paid self-write is dominated by skipping. Include the sign change charge from the previous pair and minimize over all allowed new signs. At width one evaluate both the single-state option and the zero-output clone before deciding whether to create.
2. For each possible first sign and resulting tuple state, add the optimal final values over the four second pairs with conditional weights given by products of 25 or 7 over 1024 according to agreement. Compare skips and all first writes. Wait can create only at the last step. Early must create immediately. Adaptive chooses between them separately at each prefix. Both branches optimize all signs and writes.
3. Average each candidate resident preload over all four equally likely first pairs before minimizing. Choose reservation and any precommitted date before pilots using unconditional bills. Prespecified signs use the same pair on both rounds. Their initial flip count is constant, so the same plans apply at either flip price. The sealed `choices` entries use suffix 0 for free reservation and 1 for $r=1/112$.

The tuple state, previous signs and original vote prefix suffice. Every continuation is covered by these minima. Mixtures over actions cannot improve the minimum. Within a first pair the fit packs integer cost, write and flip counts using radices 4096 and 8192. At most 2048 writes and 4096 flips contribute over its 1024 tickets. Creation counts are compared separately right after cost. Even two rounds of two-task losses with coefficients at most 32 in sixteenths use less than $2^{63}$ in the packed arrays. For example, each task's scaled loss is at most $125(32^2+32^2+256)=288000$. Four such terms plus charges, multiplied by 1024 and both radices, stay below $5\cdot10^{16}$.

## Reconstructing and checking the seal

[Replay](replay.py) enumerates the four latent direction pairs and sixteen pilot reversal patterns with exact probabilities. For each service prediction it sums over the four fresh inputs and both reversal cases. Only the model sees the reflected input. Actual changed tuples and signs are counted from consecutive states. Linearity permits the four service marginals to be summed separately for paired expected differences. The replay checks all 120 original actions including the Wait diagnostic and checks the five original model bills overall and by regime. A development check caught floating-point division of integer path charges when comparing paired differences at $r=1/112$. The published replay uses fractions for those terms and passes exact equality with the original seal unchanged.

The [second optimizer](verify.py) uses the original directions explicitly. Each prefix has mass equal to the sum over hidden pairs of the product of 7 for each agreeing vote, 1 per disagreement and 8 per missing pilot. The total mass at either decision depth is 16384. It evaluates literal test errors on a lookup table of phase sums, minimizes over the sign of each task's entire sum at the last step and prices either surviving slot with its cheapest possible partner. Any empty clone is equivalent until written. Unlike the fit, this computation needs no predictive probability formula or row of reflected votes. Python integers pack cost scaled by $2^{24}$ followed by creations, writes and flips in radix $2^{17}$. No count exceeds $4\cdot16384$. It verifies costs, all three secondary quantities, the resident preload and the two conditional differences for identity, paid and free changes.

## Thresholds

For each model let $I$ be its identity bill and $S$ its reserved bill before the reservation charge, including any paid flips. At price $r$ the optimized total is $\min(I,S+3r)$. The reservation threshold is $(I-S)/3$. Commit chooses never on each branch, so has exactly One's threshold. Adaptive has the same reserved optimum as One and a strictly lower identity bill. It therefore reaches its threshold first. Resident costs more than One across all nonnegative prices because both its identity and reserved intercepts are higher. Below and at the adaptive threshold the one-slot model matches the best adaptive bill. Above it the identity adaptive plan is strictly cheaper than both fixed alternatives. All threshold comparisons use the prespecified cost and resource tie rules.
