# Does a common shock make late capacity worth buying?

[Paper](paper.pdf) · [Issue #66](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/66) · [Frozen comparison](PROTOCOL.md) · [Limiting policies](limit.json) · [Finite bounds](batch.csv)

**The shared regime leaves a positive gap of about 0.00000184 per installation.** This covers less than 0.2% of the 0.001 premium for ordering gains on demand. In the limit the prepaid pool saves about 0.00099816 after that premium. Each score is still uniform on 1 through 99. The change from [study 54](../54-mechanism/README.md) is that all installations in the batch can now experience the same regime.

| Reservation condition | Limiting pool excess before premium | First batch size favoring the pool at the stated premium |
|---|---:|---:|
| Before one shared regime | 0.000001839738614 | 30 |
| After one shared regime, before scores | 0 | 30 |
| Before independent regimes per item | 0 | 24 |

The pool wins at every larger size in each row. At 24, the shared regime makes on-demand ordering worth paying for under either disclosure timing. Even early disclosure cannot remove the finite variation within each regime. The common advance gap is strictly positive. A premium exactly equal to that gap ties in the limit, and a smaller positive premium favors late ordering there.

## Why the gap is small

The hidden relation joins two output gains. Before calibration, an installation can use one scalar with a committed sign or two freely fitted scalars. Both designs see the same batch and can buy clues in any order, including conditioning on previous replies. Each scalar costs 0.200 even when reserved and unused. A 72% reliable clue costs 0.020. [Table 1](paper.pdf#page=6) separates prediction error, capacity, routing, acquisition and computation. The tariffs include free reassignment within the pool.

- On demand uses a second slot with probability 548/4125 in the central regime and 3057/27500 in the outer one. A separate public arithmetic replication of these probabilities and the limiting variance agreed with the local calculation.
- Reserve at the **outer rate**, about 11.1164 spares per hundred installations. Keep all purchase decisions in the limiting construction. In the central regime forgo 1789/2236 of the second slots that would have gone to positive answers at score 38 or negative answers at 62. These are almost indifferent between one and two slots. The limiting bill is 1.709068046476 against 1.709066206738 before premium on demand.
- [Section 2](paper.pdf#page=3) gives a general criterion. The limiting gap vanishes exactly when the sets of optimal spare rates in all positive-probability regimes overlap. This includes all mixtures at ties. A difference in the realized demands of two particular policies alone would not prove a strictly positive gap.
- [Section 3](paper.pdf#page=4) verifies the optimum using two accounting prices that average to 0.200. This bound covers all advance reservations and adaptive inspections. It matches a feasible limiting mixture. Conditional on a regime the remaining random deviation in slot use costs at most order 1/√n per installation to correct.

The mechanism depends on the commitment deadline, independent items conditional on regime, a known calibrated law and free coordination within the tariff. No field data or hardware measurements entered this result.

## Reproduce

From this folder, in a checkout containing the [released cells](../41-mechanism/variance.csv) and [earlier study](../54-mechanism/PROTOCOL.md), use Python 3.12 with assertions enabled. The two decisive checks require only the standard library.

```sh
python3 -B audit.py
python3 -B boundary.py
```

The first reconstructs the six plans for all 99 scores from joint sign counts. It checks the exact price ties, a symmetric mixture and matching lower bound. The second uses direct binomial expansion and the conditional ranking bounds from [study 54, Lemmas 1 and 2](../54-mechanism/paper.pdf#page=3). Through 29 the smallest lower gap **even with disclosure** exceeds 0.00102841. For 30 through 59 the largest feasible gap **without disclosure** is below 0.00099482. Any larger batch can reserve for groups of these sizes. Expectations add even when the groups share a regime.

For the full replay use Python 3.12.3 and Tectonic 0.17.0.

```sh
set -eu
out=$(mktemp -d)
python3 -B plans.py
python3 -B frontier.py > "$out/limit.json"
cmp "$out/limit.json" limit.json
python3 -B audit.py
python3 -B finite.py > "$out/batch.csv"
cmp "$out/batch.csv" batch.csv
python3 -B boundary.py
python3 -B exhibit.py > "$out/exhibit.tex"
cmp "$out/exhibit.tex" exhibit.tex
tectonic --keep-logs -o "$out" paper.tex
```

A fresh archive reproduced all three generated files byte for byte and matched the extracted text from the compiled [six-page source](paper.tex). Single-thread wall times were about 0.10 seconds for the convex hulls, 0.07 for the price check, 6.8 for the finite comparison and 0.67 for the direct boundary check. No simulated outcomes, tuning or prediction panels were used.

## Audit trail

- The [freeze](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/ca427a513627818c56ed8510b322a61fa8ee12e8) preceded the convex hull calculation at `782248c3`, price verification at `7a8df634`, finite bounds at `74a33a06` and direct certificate at `2890d37a`. The initial finite checkpoints include the five specified sizes. Scanning 1 through 64 and proving the full switch were additional checks.
- In [limit.json](limit.json), single digits are slot counts on skip. Two digits give counts after positive and negative replies respectively. Mixture fractions describe plans before the reply. The hull fills ties in index order, so it concentrates the reduction at score 62 before reducing assignments at 38. The symmetric check confirms the same expected cost. The left and right slopes straddle zero.
- In [batch.csv](batch.csv), lower and upper columns bound optimal excess before the premium. The accompanying K columns give the optimizing counts for each bound. They need not identify the exact optimum. A pair means central/outer in the disclosure control. The independent columns match all corresponding [original bounds](../54-mechanism/refined.csv) within 1e−14. Identical printed endpoints alone do not prove equality.
- Allow 1e−14 for numerical errors. Variance cells are 1e−20 wide. Taking minima and weighted means preserves a uniform intercept bound of 1e−20. The conditional high value divides a difference by a probability at least 0.28 and the low value by at least 0.5, keeping both errors below 2e−19. The largest K sum per installation changes by at most the largest individual error. [finite.py](finite.py) rounds levels to 1e−20, uses exact integer binomial powers and rounds each rank expectation down by less than 1e−20. It stops once remaining ranks cannot cover the price, verified by decreasing rank values and a strict margin. [boundary.py](boundary.py) uses exact rational midpoints, all ranks and no rounding before output.
- [Sections 4 and 5](paper.pdf#page=5) distinguish the new result from inventory pooling under correlation, average resource constraints and optional inspection. The conditional order-statistic bounds come from study 54. The contribution here is the comparison of disclosure times at identical marginal demand, with an explicit limiting cost and finite crossover.
