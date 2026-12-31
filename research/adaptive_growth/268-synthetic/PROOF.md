# Why the shared limit changes the advance decision

[Protocol](PROTOCOL.md) · [Results](README.md) · [Replay](results.txt) · [Verification](verification.txt)

## Why waiting wins on conflict after reservation

For a task with probability $p$ of a positive service direction, the conditional mean's coefficients on the two rectified phases are $(p,1-p)$. Let $E$ sum the four squared errors in the two tasks' coefficients relative to their conditional means. In that round the excess above the conditional mean loss is $5E/32$. The input second moment is 5/4, each phase is active half the time, and the bill averages four predictions. Since actions do not affect pilots or reveal service outcomes, the expected conditional mean loss is common to all strategies at a fixed prefix.

The first vote agrees with a fresh vote with probability $(7/8)^2+(1/8)^2=25/32$. Two matching votes give posterior probability 49/50 for the indicated hidden sign and hence predictive probability 43/50. After a reversal the predictive probability is 1/2. The tasks are conditionally independent.

Consider a conflict with signs reserved and the shared limit. Flip the task whose vote is negative. This leaves the inherited positive feature and half weights in place. For `+-`, the targets in thirty-seconds are (25,7) and (7,25). Predictions are (16,0) and (0,16). Thus $1024E=260$ and the first excess including the flip is $357/8192$. The [public example](example.py) also checks skipping, the other flip and all legal writes. A free mask cannot improve the chosen action because the active half-weight points toward the larger target in each task. A write can already express any single-slot mask by setting the corresponding weight to zero.

Keep both signs fixed in round two. In the reflected coordinates every confirming task still favors the positive side. A reversing task is indifferent. Each row below requires at most one tuple write.

| Second votes | Shape | Weights | Excess before write |
| --- | --- | --- | ---: |
| Both confirm | (1,1/4) | (3/4,3/4) | 2297/512000 |
| One confirms | (1,1/2) | 3/4 confirming, 1/2 reversing | 5193/256000 |
| Both reverse | (1,1) | (1/2,1/2) | 0 |

Subtract the common loss floor, search, reservation and base occupancy. The largest possible remaining **conditional expected** cost of this plan is bounded by

$$
\frac{357}{8192}+\frac{5193}{256000}+\frac{1}{256}
=\frac{69397}{1024000}<\frac{5}{64}.
$$

Creation now costs at least $1/64+2/32=5/64$ even granting perfect conditional means and free writes. The other conflict is symmetric. Thus immediate creation loses strictly once signs are reserved. The last two terms alone are below $3/64$, the cost of creation in the final round, so the displayed path also has no reason to create then. The bound certifies a feasible comparison from the inherited state. The exhaustive check below covers other first actions.

## What fusion buys

For reserved One, the two fitted rules give identical service coefficients after first agreements and on every second pair. On conflict the fused action spends one flip **and** one write. It gives (24,6) and (6,24) in thirty-seconds on `+-` and their task reversal on `-+`. This changes $1024E$ from 260 to 4 in round one. Since conflict has probability 1/2, the mean loss reduction is

$$
\frac{1}{2}\cdot\frac{5}{32}\cdot\frac{260-4}{1024}=\frac{5}{256}.
$$

Shared always writes in round two following a conflict. Fused then skips if both tasks confirm, an event of conditional probability $(25/32)^2$. Thus the extra expected writes are $(1-625/1024)/2=399/2048$. The flip counts agree. The total reduction is $5/256-399/(2048\cdot256)=9841/524288$. Slot and sign prices are held fixed. The equality of the fused and independent optima follows also by inclusion. Every selected independent policy satisfies the fused constraints, and any fused policy is legal independently.

## Exact search and independent checks

A history string gives A then B, repeated in round two. The state includes occupied tuples in order, current signs, the original pilot history and the advance constraints. Past masks do not affect future options. The seal uses the [prior encoding](../256-synthetic/PROOF.md). Each action stores signs, creation flag, changed slot (0 for skip), resulting tuple indices, mask and coefficients in sixteenths ordered A positive, A negative, B positive, B negative. Tuple $25k+5u+v$ uses shape code $k$ and task weights $u/4,v/4$. Bit $2i+j$ selects zero-based slot $i$ for task $j$. A null second index means no allocation. Identical policies share a digest. The suffixes 0 and 1 on advance choices denote reservation prices 0 and 1/112 respectively.

[fit.py](fit.py) reuses the pinned loss, tuple, write and encoding primitives from [the released fit](../256-synthetic/fit.py). For visible coefficients $a,b$ in sixteenths, a task's contribution multiplied by $C=25\cdot8192$ is $125(a^2+b^2+256)-4000pa-4000(1-p)b$. A reflection exchanges $p$ and $1-p$ for that loss. All transition weights still use the original votes.

1. For each prior sign pair, enumerate allowed final sign pairs. If a flip exhausts the shared allowance, evaluate only the unchanged tuple state after any legal creation. Otherwise compare skipping and replacing either slot by taking row and column minima with one change charge. Optimize the four possible mask subsets independently for each task. Compare last-round creation with keeping one slot using the actual clone of the current shape.
2. Conditional on each first vote pair, consider every allowed first sign setting. Again, a flip under the shared rule fixes the tuples. Otherwise enumerate the one-slot results or minimize over the two-slot rows and columns. A permanent second slot cannot be removed. Value each candidate by adding the four second-pair costs weighted by products of 25 and 7 over 1024 according to confirmations and reversals. Minimize only after this sum. Early enters with a zero-output clone. Wait takes the cheaper last decision separately for each continuation. Adaptive can choose Early or Wait after the first votes.
3. Sum over all four first pairs before minimizing over the resident preload, the advance date or the reservation choice. Reservation is a constant $3r$ on that branch. Randomizing cannot reduce a minimum since it mixes conditional bills. The search thus covers every policy allowed by the protocol.

The fit packs integer costs, writes and flips with count radices 4096 and 8192 inside each first pair. At most 2048 writes and 4096 flips occur over its 1024 tickets. Creation counts are compared separately after cost and before writes. Even bounding a task's scaled loss by 288000 for coefficients at most 32, four such losses plus charges over the 1024 tickets stay below $5\cdot10^{16}$ when packed, within signed 64-bit range.

[replay.py](replay.py) validates changes on every prefix. It invokes the pinned [literal scorer](../256-synthetic/replay.py) on the new seal. This scorer reconstructs tuple changes, flips, occupancy and predictions from the actual signed inputs and uses original inputs for labels. It enumerates four latent pairs and sixteen pilot reversal patterns. Each of the four fresh predictions is integrated over four input values and two reversal cases. These marginal sums suffice for paired mean differences by linearity. Both the decline and independent tables must match all six released policies each. The replay also checks 36 independent model rows across the two prices and three groups against the released bills.

[verify.py](verify.py) recomputes minima without fitting code. It sums literal squared errors over the original hidden directions. Each prefix has integer mass given by summing the product of 7 per agreement, 1 per disagreement and 8 per missing pilot over all hidden pairs. Total mass at either decision depth is 16384. For each selected sign it builds the actual coefficient pairs, takes the best subset per task and compares feasible changes. Slots are interchangeable for value, so a write retains either tuple and chooses its best partner. A zero-output clone's shape has no effect until first written. The check uses Python integers with cost scale $2^{24}$ and three lower digits of radix $2^{17}$ for creations, writes and flips. No count exceeds $4\cdot16384$. It verifies 24 branch optima, including their three counts, resident preloads and both first conflicts. The reported tie representatives follow the frozen enumeration.

## Advance reservation and date

For fixed action rules and a specified class, let $I$ be the decline bill and $S$ the reserved bill before reservation fees. The optimized bill is $\min(I,S+3r)$. The only possible reservation threshold is $(I-S)/3$. For each update rule the reserved optima of One, Wait and Adaptive are identical. Declining gives Adaptive a strict advantage over One. Resident has a larger bill than One on both branches. Commit selects One on each branch. Thus when the price exceeds Adaptive's threshold, it beats both fixed widths and Commit. At its threshold the fixed match defeats strict superiority.

Under the shared limit, the two relevant thresholds satisfy

$$
\frac{339595}{50331648}<\frac{1}{112}<\frac{226051}{25165824}.
$$

Consequently Adaptive declines while One reserves. The paired gap One minus Adaptive is $3/112$ on agreements. On conflicts it is $1477033/4194304+3/112-3293661/8388608=-804301/58720256$. Averaging gives $768563/117440512$. This comparison holds both commitments fixed across the four prefixes. It never grants access to a sign bit based on evidence that arrived after the reservation deadline.
