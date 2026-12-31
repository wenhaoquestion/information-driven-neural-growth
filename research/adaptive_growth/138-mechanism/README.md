# Buy a fourth slot when a clue cancels the prior

[Paper with the purchase profile](paper.pdf) · [Source](paper.tex) · [Issue #138](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/138) · [Frozen protocol](PROTOCOL.md) · [Executable rule](policy.py) · [Bills and margins](bills.json)

**Read-only sharing has exactly zero value here.** The learner can choose the source, sign and destination of a copy, but must do so before observing either new label. Even the best available magnitude loses to a fitted signed single by more than 0.02492 in conditional expected loss. The comparison holds at every sign probability between zero and one.

**The fourth slot helps only if the offer survives the clue.** Allowing that purchase saves 0.00194237 to 0.00194358 per episode. At score 0.50 the learner pays for evidence and always uses one new slot. At 0.28 a positive reply moves the sign probability to 0.50, where the learner buys a second new slot. The option has its greatest expected value at 0.30 and 0.70.

## What is protected?

In three frozen classes the learner must use a pair on task one. Either old weight may take any of four signed levels. The actual pair predicts on both visits and stays in two physical slots even if the values agree. Only that pair and its fixed arrangement survive. After seeing the new score and any paid reply, choose the new structure. Only then see the calibration labels and fit. All tasks and services follow the [released model](../126-mechanism/PROTOCOL.md).

| Available actions | Expected three-visit bill | Copy rate | Purchase rate |
|---|---:|---:|---:|
| Single in slot three | [5.19251780, 5.19251840] | unavailable | unavailable |
| Also allow a signed copy onto one output | [5.19251780, 5.19251840] | 0 | unavailable |
| Also allow a fourth slot on arrival two | [5.19057481, 5.19057543] | 0 | 347/3750 |
| [Released destructive recycler](../126-mechanism/README.md) | [5.11005261, 5.11005460] | unavailable | 0 |

The first two rows isolate sharing. The final row relaxes old-service protection. It may choose a first single, in fact takes a pair at every score, and converts the old pair roughly 96.73% of the time. Its [amended rule](../126-mechanism/policy.py) sacrifices some old accuracy and costs at least 0.08052 less than the frozen buyer. The interval includes the earlier 0.0000000187 implementation allowance. See [Section 5](paper.pdf#page=6) for visit losses and charges, including idle capacity, selection and conversion.

## Why a copy fails

The old weight is independent of the new centered gain. Write P for the fresh pair risk. If one output uses a fixed magnitude t, that output contributes 1 + t²/2 to the two-output average. Exchangeability lets the fitted output contribute P/2. A signed single uses both labels to fit a common scalar after committing its relative sign. Both actions pay 0.001 for one connection.

[Proposition 1](paper.pdf#page=3) bounds the largest squared magnitude at which a copy could break even on any branch by 0.06126580. Every available square is at least 1/9. This removes every copy before the first encoding is optimized. The future cost is then independent of both old weights, so first-visit distortion cannot buy an advantage. In particular, the zero-mean tie at (−17/25, 0) now selects (−1, +1/3).

A hypothetical zero could beat the single at equal sign probabilities on a single branch. This observation limits the result to the stated levels. The proof also depends on independent tasks and a pre-calibration route. The [literature discussion](paper.pdf#page=8) compares trainable lateral weights, learned masks and expansion triggered by distribution shift. This is a known-law result with fixed tariffs. It provides no evidence about field losses or device costs.

## Implement the frozen policy

- All three arms ask on task one at 19 through 81 percent, then round both posterior means to nearest. Smaller magnitude wins a rounding tie, followed by larger signed value.
- Single and Share ask on task two at 31 through 69 percent. Always fit the single with the posterior majority sign, positive on a tie.
- Late asks at 26 through 74 percent. Buy only at 26–36 with a positive reply or 64–74 with a negative reply. Otherwise fit the majority-sign single. All ranges include both endpoints.

[Section 4](paper.pdf#page=5) gives the branch costs. As a timing diagnostic, [Proposition 2](paper.pdf#page=4) moves the purchase before the clue while preserving the score and the right to ask afterward. A buyer then loses by over 0.012 at every score. This stronger statement about timing is an additional implication of the frozen model.

## Reproduce

Run in this directory with the [seven pinned inputs](PROTOCOL.md#inputs) in place. Use Python 3.12 with assertions enabled. The standard library suffices to recalculate all endpoint bounds, replay policy ties, enumerate complete plans using the stored independent risks, and check the figure and released recycler examples.

```sh
set -euo pipefail
python3 -B solve.py | cmp - bills.json
python3 -B policy.py
python3 -B audit.py
python3 -B figure.py | cmp - figure.tex
```

- [Solver](solve.py) checks input hashes and uses fractions of the published [four-level risk endpoints](../90-mechanism/cells.csv). It retains [study 90's arithmetic and tail assumptions](../90-mechanism/paper.pdf#page=8). Intervals in the JSON are outward decimals. Single entries for rates and fees are exact rationals. The public no-clue calculation at sign prior 1/2 independently gave a break-even fourth-slot price in [0.26448296531, 0.26448355377] against the positive single. This is a branch threshold before optimizing the clue decision.
- [Separate quadrature](quadrature.py) maximizes integrated gains on Gaussian segments. At prior 1674/1723 the 24 versus 48 node pair-risk discrepancy was about 1.0374 × 10⁻⁹, exceeding the 10⁻⁹ target. To reproduce it call `integrate(F(1674,1723), n)[2]` for both orders in that module. The [stored 48 and 96 node results](risks.csv) differ by at most 3.584 × 10⁻¹⁰. Both estimates for all 879 risks fall inside the released bounds. The quadrature is a numerical cross-check.
- [Action audit](audit.py) uses integer arithmetic on these independently rounded risks. At each order it tests 915,552 complete second-task plans across 16 old pairs, 99 scores and all three frozen classes. It includes all eight copy routes, both signs of the single, unused purchases and every combination of reply actions. Both orders give 5.1925182514 with three slots and 5.1905752854 with the purchase option.

To regenerate the integrals and rebuild the PDF use Python 3.12.3, NumPy 2.6.0, Tectonic 0.17.0 and Poppler. Use a fresh output directory. Last floating-point digits may depend on platform.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```

A one-thread clean export reproduced the three generated files byte for byte and matched the extracted paper text. All eight pages were inspected. The replay took 3.75 seconds elapsed and 3.69 CPU seconds, with about 183 MiB peak resident memory.
