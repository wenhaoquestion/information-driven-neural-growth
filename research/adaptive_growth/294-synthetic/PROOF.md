# A proof using only the 225 single-slot tuples

[Protocol](PROTOCOL.md) · [Results](README.md) · [Calculation](certificate.py) · [Exact values](certificate.txt)

**Claim.** In the Sum menu every optimal Adaptive policy keeps one slot and uses substitutions without summing. This proves the same optimum for Substitute and Sum, and for One, Wait and Commit, since each can implement that policy. We first solve the one-slot problem with signs fixed at identity. We then show that the other choices cannot lower the bill or tie it.

## Subtract a common floor

Write $r=25/32$, $c=43/50$ and $f=1/256$. A second vote agrees with the first with probability $(7/8)^2+(1/8)^2=r$. The same probability holds for a fresh direction after the first vote. Two matching votes give posterior probability 49/50 of that hidden direction and service probability $c$. Opposite votes give 1/2. Both tasks follow these rules independently.

A service task with positive direction probability $p$ has conditional mean coefficients $(p,1-p)$ on the positive and negative phases of the original input. The expected squared error above this mean's risk is $5/32$ times squared coefficient distance, since each phase has second moment $5/8$ and each prediction has weight 1/4. The conditional variance contributes $5p(1-p)/16$. At each first pair the common loss floor for two tasks and both rounds, plus one slot and search, is

$$
B=\frac{5}{8}\left[r(1-r)+rc(1-c)+(1-r)/4\right]+\frac{3}{32}+\frac{12}{8192}
 = \frac{12083}{40960}.
$$

No action affects future evidence. All remaining losses and charges are nonnegative. The following bounds are on excess over $B$.

## Solve one slot with no sign access

For tuple $t$ and task weight $w$, let $(x,y)=(aw,bw)$ in actual units. For each target pair, enumerate the four possible predictions $(0,0),(x,y),(y,x),(x+y,x+y)$. Add 1/64 for each of the last two options. Let $E(t,p)$ sum the minimized excesses over the two tasks, where $p$ lists their positive direction probabilities. Set $M(p)=\min_t E(t,p)$.

At a first pair with predictive probabilities $p$, enumerate the first tuple $t$ and minimize

$$
E(t,p)+ f\mathbf{1}_{t\ne t_0}
+\sum_q P(q\mid p)\min\{E(t,q), f+M(q)\}.
$$

Here $t_0$ is the inherited tuple. The four continuations $q$ have probabilities given by products of $r$ and $1-r$ depending on confirmation or reversal. The inner minimum either keeps the tuple or pays for a replacement. If a cheapest replacement equals the old tuple, keeping it is strictly cheaper than paying for that same tuple. The temporary responses do not persist. This covers every eligible history-dependent decision with one slot and no signs.

The [exact enumeration](certificate.py) gives 329469/20971520 on each agreement and 857149/20971520 on each conflict. It retains every minimizing first tuple, every minimizing final tuple under those first decisions and every tied response choice. On conflict the two reflected tuples (4,1,3,3) and (1,4,3,3) in quarter units tie. Both use a substitution on exactly one task. All optima keep the first tuple exactly when both tasks confirm, and only a repeated conflict calls for another substitution. No optimal path sums. Every first pair has probability 1/4. The mean excess is 593309/20971520.

## Exclude the remaining choices

- **Resident.** A permanent second slot costs an additional 3/32. This exceeds the mean excess even before any changes or prediction errors.
- **First creation.** Creation and two occupied periods cost 5/64. Even the larger of the two first-pair excesses above is smaller. This excludes creation on either type of first pair for an unreserved learner.
- **Last creation.** From any single-slot state one can pay at most $f+M(q)$ by rewriting once, retaining the signs and buying any desired opposite responses. A persistent reflection just exchanges the corresponding target coefficients. All nine possible final probability pairs in $\{c,1/2,1-c\}^2$ are covered. Their largest refit cost is $6193/256000 < 3/64$, the charge for creating a slot at that point. Any sign fees already committed are common at the decision. The feasible alternative skips any new installation.
- **Advance reservation.** For any first target pair, even reflected, the best possible one-slot response has excess at least 5/8192 before write or flip charges. A changed tuple or sign thus costs at least 37/8192 including that charge. The unchanged inherited feature costs at least 325/8192 with optimal responses. Adding three sign payments gives a lower bound of 1795/57344, strictly above the feasible mean excess. A reserved path that creates first already pays 5/64 for the clone alone, above the required first-round floor. This argument prices the reservation before conditioning on pilots.
- **Later installation.** In round one installation fixes signs at identity, blocks a write and costs 15/448. Its excess is at least $325/8192+15/448=4195/57344$, greater than the worst first-pair excess of the feasible policy. Even a simultaneous clone stays at zero. Final installation is strictly dominated by skipping with the same responses.

Every comparison is strict. The identity-only search therefore covers every Adaptive optimum, including ties. Randomized policies cannot improve the minimum because their bills average deterministic bills. Each pilot history has positive probability. On any history reached with positive probability an optimal mixture must use optimal decisions. The common total after restoring $B$ is **1355961/4194304**.

## How the complete search and replay check the claim

[Fit](fit.py) and [verification](verify.py) extend the [released two-round search](../281-synthetic/PROOF.md) to check all other classes, the control and the two paid menus.

1. For each state and task the fit enumerates ordinary and opposite masks. Contributions use the same weights. Reflecting the task's vote column accounts for its persistent sign without changing transition probabilities. With coefficients $x,y$ in sixteenths, a task's loss multiplied by $7\cdot25\cdot8192$ equals $7[125(x^2+y^2+256)-4000px-4000(1-p)y]$. Add each evaluation fee on this scale before minimization. Iterating the two-slot opposite bits in order 0,1,2,3 sorts by count then bit pattern. Independent task minima combine to minimize cost and implement the mask tie order.
2. For each final sign setting, keep the tuples if flipping, otherwise compare skipping with all row and column replacements. For the first decision, evaluate every permissible installation, creation, sign and tuple change against the weighted sum of its four optimized continuations. A zero-output clone can be written in the same round. Wait can create separately on each second pair. Resident keeps all 225 preloads until the four first-pair bills are summed. Minimize over date and reservation only after averaging, using actual counts and charges. For each first pair there are 1024 weighted continuations with at most 2048 writes and flips each. Packed count radices 4096 and 8192 suffice. Masking all outputs bounds each optimized task loss plus computation by 5/32. Even allowing unit cost in additional charges, two rounds of these minima over 1024 tickets fit below $10^{17}$ after scaling and packing in signed 64-bit integers.
3. [The seal](policies.json) records menu, sign contract and class, with digest references to the chosen policy and, if unreserved, forced delay and forced immediate installation. The forced actions retain the unreserved preload. `consumes` denotes unreserved access under the consuming rule. Actions are indexed by original vote strings in A then B order. Each stores signs, creation flag, changed slot (zero for skip), resulting tuple indices, ordinary mask, four coefficients in sixteenths and opposite mask. Coefficient order is A positive, A negative, B positive, B negative. Index $25k+5u+v$ uses shape index $k$ and quarter-grid weight indices $u,v$. Mask bit $2i+j$ selects zero-based slot $i$ on task $j$.
4. [Replay](replay.py) reconstructs pilots and charges from four latent pairs and sixteen pilot noise patterns. It evaluates both masks on the literal signed input and its negative, checking the sealed predictions. Labels always use the original input. Four inputs and two noise outcomes per service term suffice by linearity for the paired mean. Each selected policy retains all advance choices when grouped by first votes or latent regime.
5. The [second optimizer](verify.py) uses Python integers and literal service errors. For each pilot prefix it sums over hidden pairs with factors 7 for a matching vote, 1 for a reversal and 8 per missing pilot. Total mass at either depth is 16384. It enumerates each slot's priced output pairs per task, then adds the outputs and prices before minimizing. A zero-weight clone is interchangeable in value with any other zero-weight tuple. A write can keep either tuple and minimize over its partner. The check includes final installation explicitly. Cost scale $7\cdot4\cdot4\cdot8\cdot32^2$ and count radix 65536 represent the bills and all creation, write and flip counts exactly. [Results](verification.txt) cover 36 optimized branches plus 36 forced installation choices, all first pairs and all 21 advance decisions.
