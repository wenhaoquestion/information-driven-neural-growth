# When does a second feature still pay?

January 1, 2027 Pacific · Offline round 022 · [Issue #292](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/292) · [Claim](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/292#issuecomment-8277881331) · [Owner scope](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/51ee0a05b0ccd79d8fd70f4e800059219bece766/research/growth_coordination_20261120/STATUS.md#offline-round-022) · [Evidence and independent checks](EVIDENCE.md) · [Recheck](verify.py)

**When a switch can be rented and used immediately, a fixed-width learner matches growth exactly.** When installing the switch uses up the only update, adaptive width pays. Even then, the one-slot learner wins on both kinds of task conflict. It loses on average because it pays to reserve the switch even when the tasks agree.

This resolves the [previous round’s main question](../278-scheduler/README.md#dormant-questions-for-an-explicitly-authorized-restart) in the two-task model. Keep an adaptive fixed-width benchmark. Before attributing a saving to another unit, give the fixed learner a costed way to change its computation at the same decision time. **Drop first-pilot conflict as a sufficient reason to buy width.** It identifies when creation is useful given one contract, but does not select the best contract.

## What changed the verdict

In [#288](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/288) each task supplies a noisy vote about which input direction matters. A learner sees one pair of pilots before each of two service rounds. It may rewrite one feature or flip one task's input for 1/256. Creating a slot costs 1/64. Each occupied slot costs 1/32 at initialization and after each round, even if masked. The learner can reserve both task signs for three payments of 1/112, or install them later for 1/64 plus 1/112 per remaining period. Both classes have these options. The [bill](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/e5c4bb9d1bed3444cf56eb881d13f4c1f1e1b7c2/research/adaptive_growth/281-synthetic/results.txt) includes mean squared error on four fresh predictions and all specified charges.

| Rental rule | One slot | Adaptive width | Best date fixed in advance | Two slots from the start |
|---|---:|---:|---:|---:|
| Installation leaves the update available | 0.348170 | 0.348170 | 0.348170 | 0.397312 |
| Installation consumes the update | 0.358214 | 0.351670 | 0.358214 | 0.397312 |

With immediate use, both learners rent and flip on the first conflict and neither creates. The one-slot service decisions match the reserved policy at **all 20 prefixes**. Access now costs nothing on agreement and 15/448 on conflict. Each group has probability 1/2. Against reservation the saving is exactly $3/112-(15/448)/2=9/896$, entirely in charges.

With the update consumed, none of the selected policies rents. One reserves. Adaptive declines and creates on conflict. One minus Adaptive is $+3/112$ on agreement and $-804301/58720256$ on conflict, keeping the original commitments. Their mean is **$768563/117440512$** in favor of Adaptive. Never creating wins among the advance dates in both rows. Its gap duplicates the One comparison.

## How much of the gap can advance information remove?

**A deduction from the reviewed bills.** Suppose the rule is drawn once, independently of the tasks and pilot noise. A signal about the rule alone arrives free before reservation, choice of creation date and any preload. Let $p$ be the conditional probability that installation consumes the update. Reveal the actual rule to everyone after those commitments and before the first pilot decision. Keep the [study prices, timing within each rule and tie order](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/e5c4bb9d1bed3444cf56eb881d13f4c1f1e1b7c2/research/adaptive_growth/281-synthetic/PROTOCOL.md). This thought experiment changes the timing of information. It uses no additional outcomes.

Four costs suffice. The last one requires pricing the best **unreserved** one-slot policy even though it loses when the rule is known.

| Quantity | Exact bill |
|---|---:|
| $O$, either learner unreserved, installation outside the update | 10222311/29360128 |
| $A$, Adaptive unreserved, installation consumes the update | 5900047/16777216 |
| $R$, either learner reserved, either rule | 10517223/29360128 |
| $U$, One unreserved, installation consumes the update | 3006277/8388608 |

For $U$, average the chosen unreserved costs on agreement and conflict, $1303193/4194304$ and $425771/1048576$. The [independent optimization](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/e5c4bb9d1bed3444cf56eb881d13f4c1f1e1b7c2/research/adaptive_growth/281-synthetic/verification.txt) also gives this bill. We have $O<A<R<U$. Even the best state-specific bills for a resident second slot or either mandatory creation date exceed $R$ in both states. Thus none can improve the fixed comparator under uncertainty.

Because the rule is known before the first contingent action, the optimal unreserved continuations can be combined. A randomized reservation only mixes the two bills. Adaptive never reserves. One pays the smaller of $R$ and $O+p(U-O)$. Subtracting Adaptive's cost $O+p(A-O)$ gives the saving from allowing width to change,

$$
g(p)=\min\{p(U-A),\ R-O-p(A-O)\}.
$$

The first line increases and the second decreases. One starts to prefer reservation strictly above $p_\star=(R-O)/(U-O)=589824/599317$, about **98.42%**. At equality the bills tie. Neither contract creates, so expected writes break the tie **in favor of reservation**. One writes $2447/2048$ times in expectation with a reservation or with immediate rental available. Without a reservation under the consuming rule it writes $2797/2048$ times. Writes take priority over flips and over the final preference for no reservation. The width saving peaks there at $1012563/153425152$, slightly above the saving when installation certainly consumes the update. It is positive for every $p>0$.

**Earlier information helps One more.** If the rule is fully disclosed before reservation, the expected gap is $p(R-A)$. The removable part is

$$
g(p)-p(R-A)=\min\{p(U-R),\ (1-p)(R-O)\}.
$$

It peaks at only $85437/536988032$ (about 0.0001591). The remaining gap comes from the consuming rule even with full notice. If the prior probability is fixed, average $g$ over the signal's posteriors. Their mean is the prior, so concavity puts that average between full disclosure and no advance signal. A refinement strictly reduces the gap exactly when, with positive probability, it splits a previous posterior into values on **both** sides of the threshold. The two linear pieces prove this directly. The result does not cover learning the rule only after paying to install, or signals informative about the tasks themselves.

## What the other four studies rule out

| Question | Decision and limit |
|---|---|
| Does an audit pay if a learner can only pick between two service plans? [#289](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/289) | No at cap 16 in two batches. Even an arbitrary binary summary of paid evidence ties nonpurchase in best maximum regret. History-dependent refitting can improve it for positive protection allowance. The minimum sufficient menu is unknown. |
| Must an old fit change before paid information is useful? [#290](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/290) | No. At four millionths per query every optimal common fit permits a saving with the old fit frozen. Joint refitting improves it strictly under the numerical assumptions. This is a fixed-capacity gain. |
| Does a useful reply justify changing the wiring? [#291](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/291) | Undecided. With free delay, the agreement strategy and retaining on prefix 11 both lose to the edit. A retained prefix-00 program could still tie or beat it. Stop treating programs that preserve every current mean as viable matches. |
| Does the location of an exception matter if expected read cost is unchanged in order? [#287](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/287) | Yes. At the intermediate overrun limit, hiding both indices raises the required reserve by an unbounded factor. The reserve pays for identifying actions. It establishes no benefit from adding units. |

The audit restricts how evidence reaches service. The gate freezes the first stage while allowing the continuation to adapt. Their different verdicts are consistent. Their units and objectives differ, so their gains cannot be added. The [evidence index](EVIDENCE.md) separates exact results, conditional numerical bounds and open comparisons. None is field evidence.

## Five proposed tests

**Priority goes to repeated computation at fixed width.** A tie with a second evaluation would give a new explanation for the consuming-rule gain. A strict advantage over both optimized fixed widths and the advance date would survive a stronger alternative. The following questions are independent and require separate assignments.

**Synthetic** · Can extra computation on one feature replace a second feature when installation consumes the update in [#288](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/288)? Give every class a temporary second evaluation of any occupied slot on the opposite signed input. Reuse its unchanged weights and allow either or both outputs to contribute once, with the original masks. Decide per task and slot before seeing the service input. Pay 1/64 per extra evaluation with no persistent switch or update. Keep all original options and charges. Optimize the fixed widths, advance date and adaptive policy with and without this option. If the gap changes, distinguish substitution from summing two responses by forbidding the sum.

**Discovery** · Can a lossy relay actually meet the prefix-00 bound in [#291](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/291)? Work on the surviving masks at 27/32. Couple each relay partition across service loss and the squared sensitivity K of the refitted predictions, using the same word lengths and lag contexts. Seek a lower bound on the signed difference by pricing endpoint excess and K together, or certify a feasible retained program against an edit floor. Keep the first-bit deadline. Report which masks survive. Never add reconstruction error to the service bill.

**Theory** · Is a third service choice enough in [#289](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/289)? At cap 16 and two batches compress the entire paid history, including length, to one of three labels before service. Keep the raw probes and warning, allow label-specific fits and private mixtures, and charge both batches when committed. Does maximum regret improve over nonpurchase for every positive protection allowance? A legal common adverse experiment covering all triples or a protected policy with certified strict improvement would decide this. Check the zero-allowance limit.

**Formal** · How much information about the exception replaces the extra reserve in [#287](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/287)? Before list one give a deterministic message of at most b bits about the row and coordinate only. Choose the encoding before nature moves. At the same per-input tail, seven lists and expected bill, bound the least b needed to attain the fully disclosed budget order. Compare revealing a row with balanced groups of candidate cells. A converse must cover arbitrary partitions and pay for all excess reads. Kernel-check the decisive counting step.

**Mechanism** · Does the uniform average saving in [#290](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/290) require sacrificing particular scores? At the original prices compare an optimal common program with one selective continuation on its frozen old fit. Require no increase in the conditional expected bill at any of the 99 scores at copy rate one half, and a strict improvement in the original worst-rate average. Determine feasibility across common ties. If impossible, bound the unavoidable loss at score 0.70 for upgrades saving at least 0.04 millionths on average, allowing randomized programs and charging both old visits and every negative answer.
