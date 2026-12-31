# When is a change in structure worth paying for?

31 December 2026 Pacific · Offline round 017 · [Issue #230](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/230) · [Comparison fixed before calculation](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/230#issuecomment-8259992652) · [Evidence, papers and independent checks](EVIDENCE.md) · [Verifier](verify.py)

**Retain the case for rewiring under a delivery deadline. Require a stronger fixed competitor before attributing other gains to growth.** A learner can sometimes exploit evidence it already has by changing where a bit is read or which learner acts first. The decisive test is to give the fixed competitor the same evidence, time to act and priced alternatives, then ask whether an edit still lowers total cost.

The new comparison here gives a concrete example. A fixed circuit can send the selector one bit saying whether a public score lies between 0.60 and 0.69. At a flat fee of **one millionth per three visits**, this pays against every common Boolean selector under the numerical assumptions of [#228](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/228). A bit marking **any single score** fails at the same fee. The decoder always knows the full score and still receives just one bit about the old weights.

## What survives the controls

| Decision | Decisive comparison | Limit |
|---|---|---|
| Keep the option to edit wiring | In [#229](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/229) both designs may lease after calibration. At 1/40 per lease and per move, editing saves at least 0.0000172811 per deployment including the cost of changing three inputs on log 111. | Every moving route on that log loses to stationary placement. Upfront purchase at 1/40 is unresolved. |
| Require that information can change the action | In [#226](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/226) a paid audit with 10% independent error can improve protected regret even with the predictors fixed. Locking input choices and installation probabilities and requiring both reads on installation eliminates the gain even with refitting. | The full cutoff is about 13.526% for positive allowance. Equality gives zero. At 25% some information remains but buying fails. |
| Test cheap access to existing state | In [#228](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/228) a score-dependent selector beats the best common one even with score-dependent decoder tables in both classes. The calculation below narrows the access required. | The strongest common selector could tie the product sign. An optimized saving gives no guarantee for a particular fitted example. |
| Control for the order of service | In [#225](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/225) an unequal order fixed in advance saves 61.961495 millionths over the best tested equal blocks at 42 billionths per extra change. Expected grants stay fixed under the common application rule. | The recipients change. Optimizing application and order jointly could change the ranking. |
| Retire one extra global list as a solution to the reserve problem | In [#227](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/227) waiting for feedback lowers finite bills against matched prepayment. Seven lists still need the same order of peak reads as six at the required expected cost. | The sixth purchase can know the marked edit while still missing its destination. The theorem allows any decision rule. The finite comparison covers selected menus. |

These synthetic objectives have different units. The wiring example establishes a reason to edit under a specific physical constraint. Whether a trained network should add a unit remains open. The first proposed test below takes that question directly to a small neural learner.

## Price a single score indicator

Keep the Gaussian experiment, information timing, storage, losses and prices of [#228](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/228). The public score $p=i/100$ is uniform over $i=1,\ldots,99$. The first task sign is positive with probability $p$. Nature fixes one hidden copy probability $r\in[1/2,1]$. With that probability the second sign copies the first. Otherwise it is independently redrawn at $p$. Both visits to the original task count in the visit sequence 1, 2, 1.

The old ordered weight pair $c$ has 36 possible values on the grid of signed magnitudes 0.2, 0.6 and 1. The new encoder retains its legal access to $p,c$ and new evidence. A third weight and two bits address 24 predictions in the selected table. At each score the decoder has two tables. The selector returns their one-bit index.

- **Bit** commits to a single Boolean function $b(c)$ for every score. **Gate** uses the product sign. **Score** duplicates a table.
- **Interval** commits to two arbitrary functions $b_0,b_1$ before play. Only the selector receives the extra indicator $1\{i\in I\}$, choosing $b_1$ inside $I$ and $b_0$ outside. Both may coincide. No extra observation, retained state or table at the decoder is available. The decoder tables still take 28,512 bits. Two arbitrary truth tables can take 72 bits instead of 36, plus interval logic. The prices below charge for this additional facility as a whole. They are break-even values in model units.

Let $W$ denote the optimized worst expected bill before the new fee and $D(I)=W_{\rm Bit}-W_I$. For a fixed interval of $k$ scores, a flat fee $f$ and a toll $t$ on each active episode leave a strict saving exactly when

$$
f+kt/99 < D(I).
$$

At equality replacement ties. If the interval is chosen in advance to suit the tariff, maximize the net saving over intervals. The two columns below optimize separate tariffs. All figures are **millionths**, with bounds rounded outward.

| Allowed indicator | Break-even flat fee per episode | Break-even toll per active episode |
|---|---:|---:|
| Fixed 0.60–0.69 inclusive, or its reflection 0.31–0.40 | 1.16279 to 2.27022 | 11.5116 to 22.4752 |
| Best single score | 0.12570 to 0.81906 | 12.4449 to 81.0864 |
| Best nonempty contiguous interval | 1.16279 to 5.05773 | 12.8369 to 81.0864 |

At a flat fee of one millionth, the band saves at least 0.16279 millionths net. Any single-score purchase costs at least 0.18094 millionths more than declining. Before fees the fixed band beats even the best single score by **more than 0.34374 millionths**, using the unrounded bounds. The singleton 0.63 supplies the displayed lower guarantee for a single score. The two scores 0.62 and 0.63 together give the interval toll guarantee. Those choices emerged from a scan of subintervals. The optimal endpoints and the comparison of actual break-even tolls remain open.

### Why optimization by score is legitimate

Every fixed program has affine expected cost in $r$. Even the full-pair decoder costs more than 5.047612 at independence, whereas every partition can duplicate a feasible Score table costing less than 5.043584 at half copying. Thus a minimizing sequence at half copying eventually has negative slope, so its worst law on the allowed range is half copying. Nature can always choose that endpoint. The fee for a given indicator is independent of $r$. Conditioning on any independent random seed at half copying cannot improve the infimum.

Write $V_b(i)$ for the infimum at that endpoint and score with partition $b$. All other choices can be made separately by score. For Bit, minimize the uniform average **after** fixing one partition across all scores. For the indicator, each of the two groups gets one partition. There are finitely many partitions and near minimizers for the remaining choices suffice.

### Compare with the unknown best common partition

Fix any optimal common partition $b^*$. In the high band let $H$ return positive if either magnitude is 0.2, otherwise the product sign. In the reflected band return negative on those weak pairs instead. This is the corresponding restriction of Hybrid in [#228](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/228). On any one high subinterval $I$ the positive rule is a *single* Boolean function of $c$.

Use $b^*$ outside $I$ and the positive rule inside it. This saves at least the sum of $V_{b^*}(i)-V_H(i)$ on $I$, divided by 99, after optimizing the proposed class. There is a second legal choice outside. Reflect $b^*$ by negating the second coordinate. Reversing both task signs, the second observations, affected predictions and sign reports sends $i$ to $100-i$, preserves copying, noise laws and bills, and exchanges the two weak-pair rules. The reflected partition is also optimal. The better of these two **advance** choices saves at least their mean. This handles asymmetric optima without asking the selector which side of the midpoint it is on. Reflection also proves equality of the two fixed-band values.

Use the conditional lower bounds from equations (4) and (5) of the [selector paper](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/cc5db6cc0bcfa24b82110d6d8d7d66a4e9238739/research/adaptive_growth/221-mechanism/paper.pdf). For each of 12 orbits under swapping and joint negation, $x_j$ counts the ordered pairs sent to address one. At low scores permute the same counts by reflecting the second coordinate. For comparator $X$ equal to Gate or Hybrid, let $U_{Xi}$ be its feasible upper bill, $S_i$ the Score floor and $A_i(x)$ the floor when table contents differ. Then

$$
V_b(i)-V_X(i)\ge C_{Xi}(x)
=\min\{\max(0,S_i-U_{Xi}), A_i(x)-U_{Xi}\}.
$$

Identical contents can be copied by either comparator. For different contents the proof prices both first-clue choices and the relaxed table allocations. A common pure signed winner must give up at least a quarter of its advantage on one side or pay the whole missing-core alternative. Negative contributions must stay. These bounds are minima of affine functions in the counts and therefore concave.

Define the following quantities in bill units, with $G$ denoting Gate.

$$
P(x)=\frac{1}{99}\sum_i C_{Gi}(x), \qquad
R_I(x)=\frac{1}{198}\sum_{i\in I}\left(C_{Hi}(x)+C_{H,100-i}(x)\right).
$$

For the unknown optimal counts $x^*$ we have $P(x^*)\le 0$ because Gate competes in Bit. The reflected construction gives $D(I)\ge R_I(x^*)$. Consequently $R_I+\lambda P$ remains a lower bound there for every $\lambda\ge 0$. Its minimum on a box occurs at a corner. **Discarding individual corners just because they fail the optimality condition would be unsafe.** Instead split the domain using two integer counts.

| Counts $u,v$ on the weak opposite-sign and like-sign pairs of magnitudes (0.2, 0.2) | Test on the whole region | Minimum for the fixed band, millionths |
|---|---|---:|
| Equal | $P$ | +0.015068729, excluding this case |
| Differ by one | $R_I+(k/100)P$ | 1.172034412 |
| Differ by two | $R_I$ | 1.162794825 |

Both orbits have size two. Here $k$ is the number of scores in the high subinterval, ten for the fixed band. Exchanging address labels sends $(u,v)$ to $(2-u,2-v)$ and complements all remaining counts. For equality, the diagonal has endpoints $(0,0)$ and $(2,2)$, equivalent under that exchange. For difference one test $(0,1)$ and $(1,2)$, and for difference two test $(0,2)$. Each representative needs all 1,024 corners of the remaining ten coordinates. This covers splits within orbits. It also shows that any optimal common selector must treat the two weakest sign groups differently in aggregate. The case split and multiplier sharpen the proof after the initial calculation. The three displayed minima round to nearest. Without the split or multiplier, minimizing the reflected bound directly gives only about 0.679 millionths for the band. That first bound alone leaves the comparison with a single score open.

### Bound what even the best indicator can save

1. A common selector can take the partition optimized outside $I$ and use it everywhere. On $I$ it can duplicate the feasible Score table. Thus an upper bound is the sum there of the Score upper bill less the unrestricted per-score floor $\min_x\min\{S_i,A_i(x)\}$, divided by 99. Extending the inside partition gives the complementary bound. The largest singleton bound occurs at 0.50. It need not be the best singleton.
2. Bit can use Gate everywhere. On each group $J$ bound the improvement over Gate by $-\min_x\sum_{i\in J}C_{Gi}(x)$, allowing an exact zero gap for Gate itself. Sum the two group bounds and divide by 99. As in the selector paper, remove the Gate corner and its complement by requiring distance at least one ordered code from each. Cutting off these corners adds just the one-code deviations along their edges. Up to complement, 2,047 other corners and 12 deviations suffice.
3. Take the smallest of these upper bounds for each of 4,950 intervals before maximizing. For a toll alone scale each bound by $99/k$ before maximizing. The full grid acts as a constant indicator and has zero gain.

The [replay](verify.py) uses the released lower charges, the feasible Gate and Hybrid columns with an extra $10^{-12}$ for printing, and the earlier Score program with its upper allowance. The Flag example in the panel implements Hybrid on the specified bands and agrees with the Gate example elsewhere. The arithmetic is exact on these decimal inputs up to display. The numerical integration and tail allowances are inherited assumptions. This is a comparison of optimized programs. It establishes neither an implementation price nor a field benefit.

## Five independent next tests

These are offline proposals. Each starts from the cited result and can proceed independently.

1. **Synthetic** — Does evidence about residuals justify adding a hidden unit once a fixed network can also change its update order? Take the ordering control from [#225](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/225) into a small synthetic regression problem with two tasks that share a feature or require distinct features. Freeze a finite ReLU dictionary and a paired test before simulation. Compare a paid split with refitting one unit and with two resident units allowed to mask, reorder and refit using identical information. Charge search, storage and updates separately. Find a price region where splitting wins both comparisons or give a matching fixed policy.

2. **Mechanism** — How many entries of a selector must the indicator change to be worth one millionth per episode? In [#228](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/228) use the fixed 0.60–0.69 signal from the round 017 synthesis. Limit the Hamming distance between the two Boolean tables after free address relabeling, keeping all asymmetric fits and both old losses. Bound the minimum distance at that fee with a construction and a converse. Test a single exception against unrestricted switching. Count the logic used for a sparse override.

3. **Theory** — Is audit reliability conditional on true status enough to protect installation? In [#226](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/226) keep the same known flip rate separately for changed and intact pairs but allow arbitrary dependence on the historical votes and warning within each status. Fix the law before current probes and coins. At 10% and both fees of 0.01, certify a protected gain for every positive allowance or exhibit a common obstruction. Bound the largest tolerable error and compare with the independent channel.

4. **Formal** — Can edits sharing a latent address share their hard reserve? In [#227](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/227) give a known grouping of the m edits into g balanced groups. Within each group the outer address is identical while inner addresses and action bits remain arbitrary. Keep seven global lists, singleton tariffs and the original expected bill target. Bound the cap as a function of g, starting with one group and checking the all-distinct-group limit. Account for simultaneous failures and decisions without decoding. Verify a decisive counting or transfer step in Lean.

5. **Discovery** — Does wiring still need to change when a learner can stop acquiring evidence? In [#229](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/229) replace the mandatory log by up to three sequential readings at 1/16 each, with the right to stop before each purchase. Offer both classes the same lease and movement terms at 1/40 after stopping. Compare optimal fixed and editable programs with common stopping rules and with separately optimized stopping. Price early stops at their actual posteriors and test whether either class ever reaches 111. Keep zero and three mandatory readings as controls.
