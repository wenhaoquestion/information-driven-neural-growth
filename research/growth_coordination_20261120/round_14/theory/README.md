# Growing a second interaction and retiring either term

A mutable two-term model can serve the exact sequence \(U\), \(U+V\), \(V\) by inserting \(V\) and then deleting \(U\). If \(V\) disappears instead, it can delete \(V\) and keep \(U\). On the registered independent signed cube, every one of the 34,585 possible states reaches the true state in at most two best-neighbor edits when the phase is stable and population risks are known. With four **observed** blocks, the learner often retires the right pair by replacing it with a weak nuisance pair. That distinction changes both its forecast and the time to exact recovery. [Design](../BRIEF.md) · [Proof for every legal edit](EDITS.md) · [Sampled four-block decisions](SELECTION.md)

All **24 delayed primary runs** served both true interactions and subsequently removed the old pair. Every removal replaced it with an unrelated pair. **Only one run ever served the exact final state** \(\{V\}\), 44 blocks into the final phase. Mutable two still saved **395.14 observed nats per seed** against protected two. Averaging over labels at the inputs actually issued gives a saving of **398.21 nats**. Integrating over fresh signed inputs at each of those same decision states gives **397.95 nats**. In the final phase, 196 of the 222 installed edits were exact ties in population risk, even though all passed the fresh comparison. [Audit of issued edits](CONTROLLED_EDITS.md) · [Paired results and recovery](../prototype/results/tables.md)

## When an edit helps

All 196 delayed final-phase installations with tied population gain retained the true term \(V\) and exchanged half-strength nuisance coefficients. Of 1,045 nominations exchanging distinct nuisance pairs, 194 served. Two of five nominations flipping the sign on the same nuisance pair served. For a fixed distinct-pair exchange of this kind, a fresh 64-row test passes about 17.19% of the time despite equal expected losses. The lead’s reconstruction also separates the deletion and addition in all 3,570 recorded primary replacements. [Installed-edit counts](CONTROLLED_EDITS.md) · [Fresh-block probability](SPARE_SLOT.md) · [Replacement components](../checks/replacement_parts.md) · [Final synthesis](../SYNTHESIS.md)

In a state with one retained term of magnitude \(c\), the expected gain from replacing entry \(e\) by \(f\) is \(F_c(f)-F_c(e)\). Here \(F_c(e)=d_e E[p_*W_e]-k_c(|d_e|)\), where \(d_eW_e\) is the signed offset, \(p_*\) the generating probability, and \(k_c\) the expected increase of the logistic normalizer. Empty has score zero; treating either side as empty gives insertion and deletion. This formula also covers changing the coefficient on the same pair. The ranking in a stable registered phase is strict between the following groups, from best to worst.

| Rank | Entry being inserted, removed or changed |
|---:|---|
| 1 | Correct unit coefficient on a currently true pair |
| 2 | Correct half coefficient on a currently true pair |
| 3 | Empty |
| 4 | Half coefficient on an inactive pair |
| 5 | Unit coefficient on an inactive pair |
| 6 | Wrong-sign half coefficient on a currently true pair |
| 7 | Wrong-sign unit coefficient on a currently true pair |

An edit improves population risk precisely when the incoming entry ranks higher than the outgoing one, given the shared term. All legal ties within a group have zero expected gain. For example, once \(U\) disappears from \(U+V\), deleting \(U\) while holding \(V\) saves **5.83 expected nats per 64-row block**. Replacing \(U\) with a half-strength unrelated pair also saves loss, but leaves an avoidable error. Keeping one true term throughout coexistence costs **5.63 expected nats per block** against serving both. [Numerical values and exhaustive check of all 17,985,000 directed edits per phase](EDITS.md)

On the primary law, with the correct warm \(U\) and immediate knowledge of the new phase, one slot loses **360.22 expected nats** over the 64 coexistence blocks. Protecting \(U\) costs **559.83 expected nats** over the 96 blocks after it retires. Mutable two has zero representation loss throughout. Even the best 50:50 probability mixture of a protected branch and a single-slot branch costs **224.74 nats** across the stream. The study's mixture must also learn its branches. If the warm anchor is empty, protected two has space only for its residual; mutable two can still grow twice. [All five laws, anchor restrictions and mixture minima](EDITS.md)

## What the four-block ranking and fresh gate change

The warm cut chooses the common anchor by EW scores. Every later decision uses **total** loss on the four latest released blocks, computed with their original bases. Empty blocks displace older data. An idle model proposes only a strict improvement after ten-decimal rounding. A pending review prevents a new one. The incumbent still serves the validation block and remains in service until the first release produces a qualifying decision. A terminal qualification cannot change a forecast. [Exact chronology and empty-block example](WINDOW.md)

| Starting state and change | Best neighbor on the **mean** four-block history after 1, 2, 3, 4 changed receipts | Direct full edit’s fresh power |
|---|---|---:|
| \(U\), then \(V\) appears alongside it | \(U,\ U+\frac12V,\ U+\frac12V,\ U+V\) | about 84.5% |
| \(U+V\), then \(U\) retires | \(\frac12U+V,\ \frac12U+V,\ V,\ V\) | about 84.6% |
| \(U+V\), then \(V\) retires | \(U+\frac12V,\ U+\frac12V,\ U,\ U\) | about 84.6% |

These rankings hold the starting state fixed and include every eligible neighbor. Validation depends on the state actually reached. Halving an obsolete full coefficient passes about **88.2%** of fresh tests. Removing the remaining half then passes only **31.6%**. On the primary 192-block law, a timing benchmark using exact **mean** historical losses but real stochastic validation incurs **71.31–71.37 expected excess nats** at lag two and **41.91–41.95** at lag one. It includes rejections, half steps, the pending slot and changes of law before a result returns. [Finite convolution and horizon recursion](WINDOW.md)

In 8,192 independent eligible episodes with four full new-regime blocks and an independent fresh test, the exact additive state was nominated **95.15%** of the time and approved **79.72%**. After old \(U\) retired, the exact deletion was nominated only **0.38%**. An edit that removed the old pair was approved **68.62%** of the time, usually leaving another pair beside \(V\). These frequencies condition on a prescribed state before sampling the four blocks. They do not give a deployed policy's probability of reaching it. [Observed, expected and subsequent gains](SELECTION.md) · [Spare-slot comparisons](SPARE_SLOT.md)

A threshold of \(\log 10\) limits the false-qualification probability to 10% **for one nominated edit** when the incumbent is the conditional joint Bernoulli product law on the scored rows. The guarantee survives historical selection because validation is fresh. Marginal calibration or equal expected loss alone is insufficient. Repeated openings have their own cumulative risk. A constructive run under the registered stationary law eventually forces a false departure with probability one over an infinite horizon. [Assumptions, finite bounds and repeated-review witness](GUARANTEES.md)

The larger search also costs work before any nominee serves. With one occupied slot and 256 valid historical rows, mutable two compares 525 states (134,400 state–row contributions), versus 261 (66,816) for a protected nonempty anchor. The native kernel shares the 16,896 pair products across candidates. Mutable two evaluates two groups of candidates, one retaining the old term and one allowing its removal. That requires 2,048 offset log-loss evaluations and 512 baseline evaluations. Protected two uses one such group. The 50:50 mixture runs both of its constituent search and validation paths. [Native ranking and counters](../prototype/edit_head.py) · [Accounting conventions](../prototype/API.md)

## A harmful edit under the native rule

On a finite path with positive probability under the stationary law, both models commission the correct full-strength \(U\). Five misleading blocks cause mutable two to halve it. Its fresh test wins by **2.531 nats**. Later blocks individually favor restoring \(U\) by **1.469 nats**, below the 2.303-nat threshold, so the accumulated evidence never installs the repair. The two-block-delay path loses **227.72 more observed nats** than protected two over 192 blocks. This is an explicit finite witness; population loss and the chance of drawing that path are different quantities. [Proof, full-dictionary path and runnable check](ADVERSE.md)

On restricted feature support, even an exact four-block total can give a strict local minimum. A second native fixture first grows two distinct interactions. When their feature columns later coincide, the two active offsets cancel. Every one-edit alternative worsens the repeated panel by at least **0.02939 nat per row**, although changing both terms saves **0.15811 nat per row**. No review opens on either clock. [Construction and proof](SELECTION.md) · [Native replay](check_local_minimum.py)

## Spokane reviews and missing labels

On the registered 2025 Spokane holdout, mutable and protected two had identical loss on all 8,061 settled hours under delayed release. On prompt release mutable two cost **102.430 more nats**. Both full-period contrasts are unchanged under every completion of the 697 missing labels, since the issued policy forecasts agreed on those missing hours. The quarter-smoothed calendar had the lowest measured loss on both clocks. [Public results, controls and completion bounds](../evaluation/RESULTS.md)

The fresh challenger is a different comparison from the two policies' served forecasts. Of 49 public reviews across three gated policies and two clocks, **43** would keep their valid-row decision under every allowed label completion. Five installations and one rejection could cross the threshold in the opposite direction. For example, the two delayed two-slot policies both installed their July nominee on a gain of **7.575 nats**; over all intended July hours the same sealed pair admits gains from **−298.184 to +153.316**. These are sharp sensitivity bounds on the original forecasts. Actual training and installations used the registered valid rows. [Per-review audit and assumptions](REVIEW_MASKS.md)

## Previous receipts and reproduction

Round 13's final controlled reproduction matched every archive byte and every nontiming value. The public reproduction verified the supplemental run. Its original primary outcome remains unavailable. [Final synthesis](../../round_13/SYNTHESIS.md) · [Controlled reproduction](../../round_13/prototype/reproduction.json) · [Public reproduction](../../round_13/evaluation/reproduction.json)

All nine Round 14 checkers passed. The 15 native model-lock file digests and 24 controlled-study freeze digests matched. The public audit reproduced all 49 settled reviews. Run from the project root. [Native model lock](../prototype/model_lock.json) · [Study freeze](../prototype/freeze.json) · [Public execution receipt](../evaluation/execution_receipt.json)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_edits.py
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_selection.py --native
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_guarantees.py
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_window.py --native
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_adverse.py --prototype
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_spare_slot.py
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_local_minimum.py
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_controlled_edits.py
.venv/bin/python -B research/growth_coordination_20261120/round_14/theory/check_review_masks.py
~~~
