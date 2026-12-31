# When does a third magnitude justify buying a fourth slot?

[Paper](paper.pdf) · [Source](paper.tex) · [Issue #150](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/150) · [Frozen protocol](PROTOCOL.md) · [Exact fits](policy.py) · [Bounds](bills.json) · [Independent estimates](audit.csv)

**The fourth slot lowers expected cost precisely when its price is below 0.161.** The optimal three-slot learner and the buyer tie at 0.161 and at the original 0.201. Both optimize the two old weights for their actual first and return losses. Both see the two new calibration labels before committing the route. The [four-level control](../146-scheduler/README.md) had a break-even price of 0.001.

## Why an expensive case survives

Two old weights stay occupied and frozen. For task two, fit a single shared scalar with either relative sign, or copy either old weight with either sign onto either new output while fitting the other output. Each route costs 0.001. The buyer may instead pay for a fourth slot and fit a fresh pair.

If the old magnitudes differ, any desired pair on the six levels is attainable. Equal new magnitudes use a single. Unequal new magnitudes must intersect the old pair. A repeated old magnitude can leave two desired levels out of reach.

| Old magnitudes | Missing new magnitudes | Largest extra loss of routing | Average extra bill with three slots |
|---|---|---:|---:|
| Different | None | 0 | 0 |
| Both 0.2 | 0.6 and 1 | 0.08 | ≈ 0.000952 |
| Both 0.6 | 0.2 and 1 | 0.16 | ≈ 0.000472 |
| Both 1 | 0.2 and 0.6 | 0.08 | ≈ 0.004507 |

**The smallest average penalty among repeated magnitudes creates the largest possible loss.** Near old posterior means (0.6, 0.6), making the magnitudes different costs nearly 0.16 over two visits. Keeping both values costs much less in expectation. The optimal three-slot policy must therefore preserve this case on a set of positive probability.

Near new posterior means (2, 0), the best substitute copies 0.6 onto the smaller output. Its extra loss approaches (0.6² − 0.2²)/2 = 0.16, plus the route fee. These neighborhoods have positive probability under every legal clue branch. For every cheaper price, buying selectively improves even an optimized three-slot policy. The [proof](paper.pdf#page=4) establishes both directions independently of the numerical integration.

## Reoptimized bills

The tables use the known two-task Gaussian law, return with certainty, 0.600 reserved capacity including idle slots, 0.004 total installation charges, and 0.020 per clue. The intervals below are rounded outward. Purchase rates are separate numerical estimates.

| Price | Expected three-visit bill | Purchases per 100 episodes |
|---:|---:|---:|
| 0 | [5.04554800, 5.04554870] | 100 |
| 0.001 | [5.04654800, 5.04654870] | 5.92917 |
| 0.041 | [5.04784769, 5.04784867] | 1.48945 |
| 0.081 | [5.04810120, 5.04810219] | 0.02666 |
| 0.121 | [5.04810688, 5.04810786] | 0.00575 |
| 0.161 or 0.201 | [5.04810776, 5.04810874] | 0 |
| Three slots only | [5.04810776, 5.04810874] | 0 |

At 0.121 the total intervals overlap. [Canceling the common decisions](paper.pdf#page=8) bounds the saving between 0.0000008706 and 0.0000008885. In [bills.json](bills.json), `kept` gives unconditional probabilities of retaining equal magnitudes in ascending order, `premium` gives their second-task penalties and `old_visit` is charged twice. The new task pays a route fee unless buying. At 0.001 a tie favors routing.

**The second clue is always skipped.** The first clue is bought at scores 19–81 percent for low prices and 20–80 percent from a unique switch in (0.030, 0.036) onward. Only the two boundary scores have an unresolved price interval. The [all-price argument](paper.pdf#page=6) uses monotone clipping, bounds on slopes and the score-specific query costs. The two decisions share a known law and timing. The result does not estimate device cost or value under other return probabilities.

## Reproduce

From here, with [five pinned inputs](PROTOCOL.md#inputs) available at their repository locations, use Python 3.12 with assertions enabled.

```sh
set -euo pipefail
python3 -B checks.py
python3 -B quote.py three
python3 -B quote.py .121
```

[Exact checks](checks.py) recover the four-level construction and compare the six-level rule with feasible output pairs on 19,044 cases. An initial pair-identity test failed at means (0, −1/3). Positive relative sign priority changes 560 of the 3,600 four-level boundary cases at exactly equal loss. Both constructions attain the desired minimum. A separate public arithmetic replication confirmed the four-level feasible bill in [5.10844243, 5.10844319].

For a clean rebuild use Python 3.12.3 with NumPy 2.6.0 and python-flint 0.9.0, g++ 13.3.0 with extended precision for long double, Tectonic 0.17.0 and Poppler. Last floating-point digits may differ across platforms.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
python3 -B quote.py .050 "$out/boxes.so"
```

- [Adaptive rectangles](boxes.cpp) use [Arb-checked normal primitives](integrate.py) and [two passes](enclose.py) to bound the optimal policy. The 8192 grid initially left the first clue at price 0.041 unresolved. The 32768 calculation separates all registered actions. [Sections 8–9](paper.pdf#page=9) state the arithmetic assumptions, boundary and tail bounds.
- [Independent quadrature](slices.cpp) scores nine magnitude pairs on conditional Gaussian segments. [The audit](audit.py) recomputes the premiums and first policies. Both 128 and 256 panels meet the bounds. The largest stored difference in total bill is 2.43 × 10⁻⁹.
- [Price lookup](quote.py) returns the clue window and three premium intervals. Pass the midpoint rule to `first` and the actual old code, new posterior means and price to `fit`. Use fractions for exact ties. At the registered prices midpoint choice adds at most 0.00000012 in expectation. Other prices can use the compiled integrator. At 0.034 it explicitly leaves scores 19 and 81 unresolved.

A clean export with the five inputs matched both generated data files byte for byte and reproduced the extracted PDF text. All 11 pages were inspected. The one-thread replay took 80.66 seconds elapsed and 80.62 CPU seconds with about 184 MiB peak resident memory.
