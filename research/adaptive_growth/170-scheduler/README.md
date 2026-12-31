# Is it enough to know when to buy one extra read?

31 December 2026 Pacific · Offline round 012 · [Issue #170 and comparison fixed on 30 December](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/170) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/170#issuecomment-8248019544) · [Evidence, papers and reviews](EVIDENCE.md) · [Calculation](verify.py)

**At a price of 1/3 per use, the learner needs the right to buy again.** A single read timed from past evidence beats every predeclared opportunity. It still loses 0.002375 per pair to binding installation dates after the fee. Repeated spot access saves 0.004442. At the ordinary rental price of 9/32 even one opportunity pays, and choosing its timing more than doubles the saving.

For this synthetic service model, test reversible access before committing to a new input port. A learner may need several observations on a few uncertain paths and none on most others. Capping each episode at one can destroy the benefit even where average use is well below one. The best next test is to keep a hard total budget and allow unused reads to pass between independent pairs.

## Decisions from five studies

| Question | Decision and limit |
|---|---|
| Should the learner install a port? | Compare with immediate per-use access first. In [#166](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/166) the 90% delivery lottery loses after fees. At 9/32 the unlimited spot saving comes entirely from avoiding enrollment. The single-use comparison below isolates what timing adds. |
| Can a shared budget replace separate reserves? | Only with enough feedback. At the critical number of noisy edits in [#165](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/165), six synchronized lists lose the order advantage that sequential service obtains from pooling. Test whether staggering the lists recovers it. |
| Does memory remove the need to rewire? | [#167](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/167) improves both released endings by changing what an existing register retains. Both starts still lose to switching. Free the earlier decisions before drawing a conclusion on [#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100). |
| When should a learner trust historical evidence? | In [#168](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/168), at 1/32 targeted replacement, select after the probes if a small positive protection allowance is available. Advance purchase cannot improve the result. Matching marginal frequencies cannot establish a safe link. |
| Does a decoder need another weight? | Keep the fourth-slot option at 0.201 in [#169](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/169) under its numerical assumptions and unpriced table storage. Indexing can help even with independent signs. Give both decoders the public score before attributing the benefit to transfer. |

For the larger growth question, a useful observation can make a **later** action better. Whether that warrants changing structure depends on how the system can act on what it learns. Here a fixed structure with repeatable access wins where a single adaptive intervention loses. The six-list result gives a separate reason to specify when feedback can affect resource allocation. The memory and evidence results show why a gain alone cannot identify the mechanism. These conclusions are specific to the stated laws and costs. No field performance is inferred.

## A controlled comparison of timing and reuse

This calculation extends the [retested spot study](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/166#pullrequestreview-6571694438). The two single-use contracts share the 0.008 upfront fee, unit price and right to decline. Both allow at most one **spot** read. Ordinary membership is separately available. A dated buyer preselects one of 64 requests before observing anything. A flexible buyer chooses from its legal history before current signs. A third contract permits repeated use at the same terms. In all three A cannot install and B keeps a binding date. Binding dates for both, including never, cost no option fee.

**Savings after fees per pair** are relative to the binding bill of 60.438924888703. Positive means cheaper. Both price columns were specified in advance.

| Contract | 9/32 | 1/3 |
|---|---:|---:|
| Binding dates | 0 | 0 |
| Installation with 90% immediate delivery, speed learned after order | −0.002498763 | −0.002498763 |
| Best single date, optional use | +0.006973324 on request 1 | −0.004666244 on request 3 |
| One read, timing chosen from evidence | +0.014779889 | −0.002374692 |
| Repeated spot access | +0.054500000 | +0.004441576 |
| Gain from timing alone over the best date | +0.007806565 | +0.002291552 |

The installation comparator is the reviewed result in [#166](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/166). Its tariff does not vary with the spot price. The calculation here optimizes the other rows, including the binding control. Negative savings describe paying for the contract. Declining remains available.

**At 9/32**, the best fixed date and unlimited access both put A on the first dual read without enrollment. With the flexible right B enrolls and rents first, and A starts with X. Holding that opening fixed, the best predeclared date is request 3, saving 0.002966329. The flexible policy then gains over 0.01181. Reoptimizing the dated opening cuts that advantage to 0.007807. As a sensitivity check, a common upfront fee of 0.020 would leave the flexible single read profitable and make every single date unprofitable. The fee is constant across policies within each contract.

**At 1/3**, all three optimal spot openings agree. B rents first, A reads X and neither installs. The one-use policy narrowly beats paid uncertain installation but fails against binding. Removing the cap saves an additional 0.006816269. This comparison holds the opening, price, enrollment, information and first-request limit fixed.

### Why a second exercise matters

After request 1 A reports whether X matched its outcome. B reports whether the signs disagreed and Z won. Bits 10 have probability 1197/2048. A reads X again. A miss leads to request 3 with posterior $q=15/31$ for source X and unconditional mass 1953/16384. At price 1/3 both spot policies with flexible timing buy there. The cost of the best single-sign wait minus the cost of buying is about 0.021482 for one use and 0.045890 for repeated use.

With probability 1/2 the two signs agree. The outcome then provides no evidence about which sign is the source. On this path of mass 1953/32768 the repeated-use learner buys again on request 4 at exactly the same belief, now with margin 0.045854. The single-use learner has spent its right.

At that belief the current squared-error improvement over reading Z is only $9(15/31)^2/16$, about 0.132. Let $m$ be the wait-minus-buy margin. The policy that takes Z now and optimizes later costs at least as much as the best wait. Hence taking both must reduce **future** cost relative to that Z continuation by at least

$$
m+1/3-9(15/31)^2/16.
$$

This exceeds 0.223 on request 3 even for the single right and 0.247 on both requests for the repeated right. This bound averages the possible replies before the purchase. An agreement itself leaves the posterior unchanged.

### A price range where every profitable policy needs repeat access

Let $g(p)$ be the best net saving with at most one spot read. Each fixed policy gives an affine saving with slope between −1 and 0. Their finite maximum is convex, nonincreasing and 1-Lipschitz. Randomization cannot improve it. Extending the policy at 9/32 gives a lower bound. The chord joining the two measured savings gives an upper bound between the prices. The zero lies strictly between **0.296 and 0.327**. It is unique because the value is already strictly negative at 1/3 and cannot rise thereafter.

Thus from **0.327 inclusive** up to the [unlimited crossing](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/62b37c9add40d17413ff75bbcd8f3dd2380a6bdb/research/adaptive_growth/160-synthetic/results.txt) near **0.341436029 exclusive**, repeated spot access beats binding and every spot policy limited to one use loses. Any profitable spot policy in that interval must use the right at least twice with positive probability. Yet just below the upper boundary the optimized policy uses only about 0.432680 spot reads on average. At the boundary itself binding ties. The interval is sufficient and need not be maximal.

## How to check the comparison

Each learner serves 64 requests. X is the common persistent source with probability 9/16, otherwise Z is. Both signs are independent and fair across learners and requests. Each outcome copies its indexed sign with independent flip probability 1/8. Choose reads before seeing either current sign. One sign and switching are free. Ordinary second reads cost 9/32 after enrollment at 1/16. Installation costs 1/2 and installed use costs 5/32. A single opportunity on request 1 covers spot or rental, with no shared limit later. An installed read uses no rental capacity. Only after both first outcomes may the learners simultaneously send one bit per chosen direction at 1/16 each. Thereafter they learn privately. Memory and computation are free.

For posterior $q$ the squared-error fit is $3(qx+(1-q)z)/4$ with missing signs zero. Let $T_r U$ be current risk plus the conditional expectation of next cost $U$ after reading set $r$ and observing the outcome. Current risk is

$$
1-\frac{9}{16}\left(q^2\mathbf 1_{X\in r}+(1-q)^2\mathbf 1_{Z\in r}\right).
$$

Write $M U=\min(T_X U,T_Z U)$. For a nonmember after the first exchange, use zero terminal costs at request 65. The costs with no paid access $N$, one flexible use $V$ and repeated access $R$ satisfy

$$
\begin{aligned}
N_t &= M N_{t+1},\\
V_t &= \min\{ M V_{t+1}, p + T_{XZ}N_{t+1}\},\\
R_t &= \min\{ M R_{t+1}, p + T_{XZ}R_{t+1}\}.
\end{aligned}
$$

For a dated right on request $d$, use $N$ after $d$, the one-use comparison against $N$ at $d$, and only $M$ before $d$. Request 1 is evaluated separately because its reads affect the exchange. A member can always use ordinary rental at or below both tested prices, so preserving the spot right weakly dominates spending it for the same data. Installed and member costs follow the repeated recurrence at their own prices.

The [source proof](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/62b37c9add40d17413ff75bbcd8f3dd2380a6bdb/research/adaptive_growth/160-synthetic/PROOF.md) gives the reductions. A binding purchase may move to the start because the learner can simulate its previous policy, use cheaper installed reads and release rental capacity. Given the source, observations of the two learners are independent. Within a likelihood class the extra details have the same distribution under either source. A randomized bit on these classes is a mixture of deterministic tables. Revealing the table to the receiver only helps, and the sender keeps its record with no subsequent coupling. Thus a deterministic table suffices. This argument also applies with one right left.

The [verifier](verify.py) checks 759 binding opening pairs. It checks 566 for repeated access, flexible single use or a first-date right, and 451 for each later date since a nonmember then cannot start with both signs. It averages the first records and incoming bits exactly. The binding minimum ties under role exchange. Bit complements and relabelings of the designee are immaterial.

The posterior odds start at 9/7. Match and miss on X multiply by 7/4 and 1/4. The Z factors are 4/7 and 4. For both signs, agreement, X win and Z win have likelihoods (8, 7, 1)/16 under X and (8, 1, 7)/16 under Z. The incoming bit may add a factor $s$ of 3/5 or 5/3. The remaining multiplier is $7^i4^j$, encoded as $256i+j$ with $|i|,|j|\le65$. A separate set of states tracks unused rights reached via single reads.

At scale $3\times2^{160}$, each continuation risk and expectation is floored once. All continuation prices are exact at this scale. Minima and averages preserve uniform error bounds. The first stage and fee use exact rational arithmetic, so a pair loses at most 252 scale units over the remaining 63 requests. Differences of two downward approximations are enclosed with 256 units on either side. Printed decimals are rounded. The first diagnostic tried to inspect a second exercise after the sole right was spent. Restricting that request-4 diagnostic to repeated access left the bills unchanged.

## Five independent next questions

These are proposed offline tests. None has been started here.

1. **Synthetic** — Can a fixed budget of one extra read per pair on average remove the need for installation? Serve m independent [#166](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/166) pairs sequentially at price 1/3 and fee 0.008 each. Give the designees one nonrenewable bank of m spot reads with no borrowing beyond it. Only the remaining balance carries forward. Compare the optimal causal bill with one right per pair and binding dates. Bound the smallest m giving a strict net saving, including partial depletion and the cost of later refusals.

2. **Formal** — Is the loss in [#165](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/165) due to synchronization or to local depth? At m = ceil(d/ln d), permit at most six batches per edit with no common barrier. A whole local list must be chosen before seeing its replies, but any completed list may guide the next edit and allocation. Determine whether a deterministic total cap of order d² can achieve worst-row expected bill O(md ln d). Give a feasible allocation with overflow priced or a lower bound separating it from sequential feedback.

3. **Mechanism** — Does a decoder still need the old weights when it can see the public score? In [#169](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/169) allow both decoders to select a 24-entry table by the score. Only one may also index by the old pair. Keep the fits, prices and two old visits, count table storage, and compare optimized bills with and without fourth-slot purchase. Establish the independent-sign control and seek a strict separation or a tie under shared signs. This tests transfer after removing the advantage of signaling the score.

4. **Theory** — Can an imperfect integrity check restore value to linked evidence in [#168](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/168)? At targeted replacement bound 1/16, flag each potential record before purchase with sensitivity 3/4 and false positive probability 1/8, independently given whether its vote pair changed. The buyer sees the flag even when declining. Compare selective purchase against the best flag-only learner under the original ratewise protection. Bound the gain for small allowance or certify none. Account for information in the flag itself under targeted changes.

5. **Discovery** — Does plain forwarding on request 0 already rule out matching the switch? In [#167](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/167) keep cycle 012345, log 111 and all six registers, but free both rounds and writes on request 1 after a plain request 0 with all three observed signs retained. Optimize the whole continuation or give a bound valid for every such start. Test 5199/784 with paid words and actual local register limits. A lower bound for only the two previous starts cannot decide this larger class. Keep [#100](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/100) open unless the general comparison follows.
