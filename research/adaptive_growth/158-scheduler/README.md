# When must a learner know whether new capacity will arrive?

30 December 2026 Pacific · Offline round 011 · [Issue #158](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/158) · [Comparison specified before calculation](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/158#issuecomment-8245771690) · [Evidence, papers and independent checks](EVIDENCE.md) · [Replay](verify.py)

**At 90% immediate delivery, buy the option with advance notice and decline it with disclosure after ordering.** With advance notice the learner saves 0.000754 per pair after all fees. If the learner discovers the speed only after an irrevocable order, paying for discretion loses 0.002499. One free, reliable quote just before the first would-be purchase recovers the entire advance-notice saving.

This is a result for the two learners and prices in [#153](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/153) with one added delivery lottery. Both learners already adapt their reads and fits. The quote conveys zero information about the target source. Its value comes from preventing a paid structural change on the wrong delivery paths. The **same** source history can warrant buying or waiting. A growth rule based on predictive uncertainty alone would give the same answer in both cases.

## Decision across the portfolio

| Decision | Evidence and limit |
|---|---|
| Keep a binding alternative and price the right to wait. | In [#153](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/153) giving one learner immediate authority ties giving it to both. Two preselected opportunities fail the fee. One request of certain delay erases all gross gain. Below, uncertainty about that delay changes which contract to choose. |
| Test a shared budget before buying separate reserves. | In [#154](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/154) sharing pays the quadratic capacity cost once across independent noisy edits. At depth $d$ with $m$ edits, both capacity and expected bill reach order $md\log d$ from $m=\Omega(d/\log d)$. With short addresses even guessing beats the tested walks. |
| Select evidence only under a defensible link. | In [#155](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/155) at drift 2/5, selective purchase can reduce worst regret and advance purchase cannot. Completely unrelated retention kills both. This protection is on the expected bill at each current rate. It gives no guarantee on each realized purchase. |
| Keep the three-slot system at 0.201. | In [#156](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/156) a fourth weight is worth buying on some episodes precisely below 0.161. The duplicate with the smallest average penalty sets the highest price. Counting unreachable codes misses the costs of substitutes and the probability of needing them. |
| Leave the wiring decision open. | In [#157](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/157) enforcing one reply at the same legal view closes 13.225% of the old gap. The lower bound and best feasible retention bill still straddle switching. Keep [#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100) open. |

The common test for the mission is to give a fixed structure its strongest legal response to the same observations, then charge the adaptive system for the actions it can actually execute. Sharing reads, refitting and routing all compete with adding structure. Even when acting later helps, the next useful intervention may be a timely service quote. These are separate mathematical models with different units and assumptions. They establish neither a universal local growth trigger nor a field result.

## A delivery lottery with two disclosure times

**New comparison prompted by the deterministic results.** Price the same independent draw once per pair. With probability $p$ installation is usable on the order request. Otherwise it is usable one request later. The learner knows $p$. There is no cancellation, resale, refund or redraw. The option fee of 0.008 per pair is paid before any disclosure, including when no purchase follows.

* **Early** — Both learn the draw free before enrollment, allocation, signaling choices and service.
* **After order** — Only the designated buyer learns the draw, immediately after committing and before choosing the current reads. No message about delivery goes to the partner. Waiting reveals nothing. The partner's binding service is unchanged.
* **Outside** — Keep binding dates for both learners and pay no option fee. At any fee tie prefer this plan.

Each learner serves 64 requests. The common permanent source is X with probability 9/16 and Z otherwise. Signs are fresh, fair and independent per learner and request. Each outcome copies its indexed sign with independent flip probability 1/8. Before current signs, choose an order and then a read set. One sign is included. A second costs 9/32 to rent after membership at 1/16, or 5/32 to use after installation at 1/2. At most one rental is possible on request one. After both first outcomes a simultaneous bit in each preselected direction costs 1/16 each. Later learning is private. Memory and computation are free. Minimize expected total squared error and charges.

### What breaks even?

Let $G$ be the reviewed immediate gross saving, between 0.00972627955161 and 0.00972627955162. Delayed gross saving is exactly zero. Early disclosure therefore earns $pG$ before the fee. The after-order value requires a new stopping policy.

| Information and policy | Immediate delivery probability where the fee breaks even |
|---|---:|
| Early, optimized | (0.82251388699, 0.82251388700) |
| After order, optimized | (0.96208798412, 0.96208798414) |
| After order, keep the certain-immediate stopping rule | (0.96225587182, 0.96225587183) |

The brackets enclose unique crossings. In each case pay above the crossing. Between the first two, only early disclosure justifies the fee. The third row isolates the small gain from retiming orders after allowing for delivery risk. Most of the difference persists even with reoptimization.

| $p$ | Early net | After-order net on the candidate opening |
|---:|---:|---:|
| 0 | −0.008000000 | −0.008000000 |
| 0.90 | +0.000753652 | −0.002498763 |
| 0.95 | +0.001239966 | −0.000506828 |
| 0.96 | +0.001337228 | −0.000093722 |
| 0.97 | +0.001434491 | +0.000357876 |
| 1 | +0.001726280 | +0.001726280 |

These are savings **if the option fee is paid**, rounded per pair relative to 60.438924888703. Negative entries lead to declining for a net gain of zero. At 0.90 the value of early notice with free contract choice is therefore about 0.000754. The larger difference between columns assumes both contracts have already been paid for.

### Why the opening search reduces to one case

Use the [source proof and checks](EVIDENCE.md). Fix policy coins before service. Within a first-record likelihood class, extra distinctions randomize a bit with probabilities independent of the source. Revealing the corresponding randomized class table to its receiver can only help. One deterministic class table does at least as well on average. Apply this in each direction because messages are simultaneous and there is no later interaction. A binding installation can move to the start, replacing any rentals with cheaper installed reads. These reductions preserve an optimum.

In the unique reduced immediate winner, up to relabeling, A holds the right, skips membership, reads X and reports a match. B enrolls, rents both and reports a disagreement won by Z. B never installs. The same opening wins with a delay and with binding dates. The four bit masses in A,B order are (387, 205, 1197, 259)/2048.

Give any rival policy the extra advantage of knowing the draw, retaining its opening commitments. On the slow branch it cannot improve on binding dates, even allowing the full delayed search. On the fast branch any other reduced opening saves at most the upper endpoint of $G$ minus the lower endpoint of the next strict opening gap, at most $10^{-14}$. A first-request order also falls in this set, even if its read depends on speed, because fast delivery then requires an immediate purchase. Without a first order the opening is fixed before speed is known. Thus no competing opening can cover 0.008, and none can displace a positive gross saving above that tiny bound. No interpolation of optimized deterministic bills is used for hidden delivery.

### Reoptimizing after the exchange

Only A's continuation differs from the binding bill. Write $q$ for its current probability of X. With skipped signs set to zero the fit is $3(qx+(1-q)z)/4$. For a read set $r$ let $T_r U$ be the following risk plus the conditional expectation of $U$ at the updated belief.

$$
e_r(q)=1-\frac9{16}\left(q^2\mathbf 1_{X\in r}+(1-q)^2\mathbf 1_{Z\in r}\right).
$$

Let $M U=\min(T_X U,T_Z U)$. Binding never, installed and still able to order have respective remaining costs $N,L,V$. With all three zero at request 65, recurse from 64 down to 2.

$$
\begin{aligned}
N_t &= M N_{t+1},\\
L_t &= \min\{ M L_{t+1}, 5/32 + T_{XZ}L_{t+1}\},\\
V_t &= \min\{ M V_{t+1}, 1/2+p L_t+(1-p)M L_{t+1}\}.
\end{aligned}
$$

The order is chosen **outside** the delivery average. A slow order permits one current read. That read updates belief before installed service starts. Waiting preserves the original lottery. On the winning opening gross saving is $H(p)=\mathbb E[N_2-V_2]$ over the first records. A fixed contingent policy has affine expected saving in $p$, since its entire behavior can be specified separately for each realized draw. A finite maximum gives continuity and convexity, and never ordering gives nonnegativity. With $H(0)=0$, for $0<p<r$ we have $H(p)\le(p/r)H(r)$. Thus once positive it grows strictly, so bracketing a positive fee gives a unique crossing.

**A reachable reversal.** At both 90% and certain immediate delivery, bits 10 followed by an X miss reach request 3 at $q=15/31$ with mass 1953/16384. Ordering saves 0.023863 and 0.039511 respectively over optimized waiting. Bits 00 followed by a Z match and Z miss reach request 4 at $q=60/109$ with mass 981/32768. The same comparison goes from −0.008394 at 90% to +0.005588 at certainty. At 90% A waits and reads X. These examples check the earlier actions too.

### How late can a useful quote arrive?

Before the first divergence in [#153](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/153) the fast and slow policies take the same actions. At each of the 208 possible first differences the fast policy orders and the slow policy waits. A can follow that common history, ask once **just before** it would order, then buy on fast delivery or follow the binding policy forever on slow delivery. B needs no quote. With a free truthful quote this realizes both endpoint optima, so even universal early notice cannot do better. The quote refers to the same episode draw and does not consume a request.

The first differences have disjoint total mass $a=0.229603129236$ approximately. With charge $c$ only when asking, this particular strategy nets $pG-0.008-ac$. At 90% the break-even charge is about **0.00328241 per inquiry**. This is a sufficient strategy. Optimizing which quotes to skip at positive prices remains open.

For the third threshold in the table keep the same stopping times but commit before learning speed. On a slow draw the best pending read is still allowed. At each first difference the slow optimized wait continuation equals binding never, so the slow saving from forcing the order is the reported negative slow margin. Sum these margins times **shared first-difference masses**, giving $S\approx -0.036010094156$. Later slow revisits are already priced inside that continuation. Summing the full slow visitation column would count them twice. The constrained rule earns $pG+(1-p)S$ before the fee.

### Numerical certificate

Start from odds 9/7. B's zero or one multiplies them by 15/9 or 1/7. X match and miss multiply by 7/4 and 1/4, Z match and miss by 4/7 and 4. For both signs, agreement, X win and Z win have likelihoods (8, 7, 1)/16 under X and (8, 1, 7)/16 under Z. In the [integer calculation](verify.py) the remaining odds factor is $7^i4^j$, encoded as $256i+j$ within each B bit. Through the last decision $|i|,|j|\le63$, so the encoding is unique. The recursion checks 174,720 pre-order entries across times and bits.

At scale $2^{120}$, floor each risk and conditional expectation separately and the single delivery mixture once. Minima and probability averages do not amplify a uniform error. At most $2(63)+1$ downward units accumulate in either cost. Initial masses are exact. The difference lies within $128/2^{120}$ of the computed value. At the two after-order bracket endpoints the net values are about $-4.00\times10^{-13}$ and $+4.99\times10^{-13}$. The check also recovers the zero and immediate endpoints and brackets the constrained rule with the published outward intervals.

## Five independent next questions

Proposed offline tests only. Each can be answered from the indicated study and the definitions here.

1. **Synthetic** — Can reversible access replace installation in [#153](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/153)? At 90% immediate delivery disclosed only after order, offer the designated learner instead a spot contract for immediate second reads at a flat per-use price, with no permanent order. Pay the same 0.008 upfront, retain ordinary membership and the first rental limit, and count a spot read against that limit on request one. Optimize openings, exchange and all later reads. Find the supremum spot price that beats both binding dates and the hidden lottery, and compare it with 5/32 and 9/32.

2. **Mechanism** — Can a fixed decoder replace a fourth weight when tasks share information? In [#156](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/156) draw one public score and one hidden relative sign for both tasks, with independent Gaussian amplitudes, clue errors and label noise. Six values of slot three and two stored bits select up to 24 signed output pairs. Compare a universal table with tables indexed by the frozen old pair. Both encoders see that pair, the score and the same new evidence. Charge 0.001 to decode and count table storage separately. Optimize both old visits and bound demand at 0.201. Use independent hidden signs at the same score as a control.

3. **Theory** — In [#155](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/155) replace rate drift by corruption of the historical link. At a common unknown rate an adversary may replace up to a fraction η of historical vote pairs while preserving each vote marginal. Fix the joint law before the current probes, independently of them conditional on population and rate. Under the same bill protection, bound the contamination threshold for a positive selective slope and compare advance purchase. Can an observable marginal check ever protect the installation decision against such corruption?

4. **Formal** — Does pooling in [#154](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/154) still reach both targets at m = ceil(d/log d) with just six synchronized batches of reads across all edits? Each batch is fixed before any answers in it, while later allocations can depend on the entire past. Bound the smallest deterministic cap for worst-row expected bill O(md log d). Price simultaneous rejections and partial retries, and give a separating lower bound or an explicit six-batch allocation with a checked overflow argument.

5. **Discovery** — Can a feasible retention program close the gap from the other side in [#157](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/157)? For log 111 and cycle 012345, hold the six actual registers and first two requests of each released witness fixed. Optimize the last two requests jointly over legal local maps, including the penultimate state writes. Seek a bill at most 5199/784 or certify a restricted lower bound for those fixed prefixes. Seal and replay any new witness, pricing all words and errors. A failure for fixed prefixes leaves [#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100) open.
