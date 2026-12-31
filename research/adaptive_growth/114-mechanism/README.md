# What to remember about a rounded pair

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Issue #114](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/114) · [Frozen protocol](PROTOCOL.md) · [Executable rule](policy.py) · [Bills and frequencies](bills.json)

**Keep three slots. The extra bit is worth between 0.0009467 and 0.0009555 per first pair.** At the optimal encoding, adding the option to buy a fourth slot saves exactly zero. Both conclusions use the fixed four-level output grid, the stated calibration law and a bit paid even when its content is constant.

The counterexample in [Section 8](paper.pdf#page=10) explains why the encoder matters. A bit set aside to flag exceptionally expensive conversions would make buying a fourth slot strictly useful with that encoding and first policy fixed. The better use of two messages is to select between two conversion plans. The learner can then give the next task a second weight more often while keeping three slots in total.

## What changes

Two independent tasks arrive in sequence. Each has a score, an optional paid clue and one calibration pair. Commit to one or two weights before seeing each calibration. Serve task one, task two and then task one again. Sum the three visit MSEs and all charges. An initial pair rounds each posterior output mean to −1, −1/3, 1/3 or 1. Both policies pay 0.600 to reserve three slots. Late can buy the fourth for 0.201 at arrival two. Each clue costs 0.020, each installation 0.002, each signed route 0.001 and each conversion another 0.001.

Commit the whole encoder before seeing either score. The bit changes no initial predictions. Only the mandatory fit, actual route and any paid bit survive. Under the optimum every first task gets a pair, and first scores 19 through 81 percent buy the clue. A bit contract pays once per episode throughout the price range relevant to adoption. Below 0.0009467 take the contract. Above 0.0009555 decline. The exact break-even ties the two choices.

| Policy in either class | Bill before bit fees | Conversion probability | Fourth-slot purchases |
|---|---:|---:|---:|
| No bit | [5.110659, 5.110684] | [0.95470, 0.95504] | 0 |
| Optimal bit | [5.109715, 5.109725] | [0.96499, 0.96510] | 0 |
| Cheaper replacement flag, same first decisions | [5.109723, 5.109733] | [0.96448, 0.96461] | 0 |

On equal stored magnitudes the bit can be constant. Convert without changing the prediction. Otherwise let **d** be the return damage from reducing the larger magnitude and **a** that from increasing the smaller. A local flag chooses the smaller damage. [Equation (2)](paper.pdf#page=5) chooses the cheaper *second plan* instead. In the implemented rule use D when

```text
0.00919946555 + (6873/13750) d <= (16807/24750) a
```

Use A otherwise. Each fraction is the probability that the corresponding new plan takes two weights and actually needs the conversion. Rounding the intercept contrast adds at most 0.0000000058 in expected cost. A first smoke test guessed the wrong branch for posterior means (0.700, 0.620). The checked rule chooses D there and A at (0.700, 0.625), though D hurts less on return in both cases. [The lookup](policy.py) tests both examples in all orientations. The diagnostic flag row holds first decisions fixed and optimizes later decisions within that flag. Its marginal bill interval overlaps the optimum. The comparison over all partitions uses separate bounds.

## What rules out a better bit

1. [Second decisions](menu.csv) are indexed from zero. P and S skip the clue. Two letters give allocations after positive and negative replies. Lines 0 through 79 release a slot by conversion when a new pair is chosen. Line 80 pays for the slot on those branches. Its slope in old damage is zero. Two fixed plans suffice because each history can be assigned to the plan cheaper in expectation over the independent next task.
2. [The global screen](screen.json) bounds all 13,041 unordered pairs including duplicates, per relative sign. D lowers, A raises and B buys. The signed differences compare each relaxed lower bound with a feasible reference upper bill. The smallest gap among menus including purchase exceeds 0.000150 per sign. Equation (3) allows different first policies in the two sign groups. The 376 surviving menus agree on the first decisions even under that relaxation. This already proves the expansion tie with the same optimal encoder available to both classes. It does not require ranking the near ties.
3. [Pooled checks](pool.json) require each line to remain optimal for the histories assigned to it. The last array follows the penultimate list of ten candidates, then the local flag. For each message it stores bounds on positive-sign integrals of mass, U, V, the second moment of the latent gain, d and a. Reflection supplies the other sign under the common first plan. [Independent reconstruction](reconstruction.csv) integrates absolute losses under both latent signs.
4. [The gap file](gaps.txt) reports grid size, competing D and A indices, maximum tile count and lower estimate of the excess over (36,20) per sign before a 0.000000001 allowance. At 8,192 the (35,21) comparison remained inconclusive. At 32,768 the lower estimate exceeds the allowance. The distinction is small. [Section 7.1](paper.pdf#page=9) gives the boundary calculation. Early quadrature that ignored bit boundaries switched winners. The two final quadratures split at those boundaries.
5. [Paired accounting](bill.py) recovers both earlier no-bit endpoints to 12 decimals before widening for reporting. It subtracts common service terms on the same histories to price the bit. The charge frequency is one through fee 0.0011. Monotonicity excludes any later return to profitability even if a different first policy reduces that frequency.

These are computer-assisted expected-cost results for a specified law. The analysis does not estimate the cost of a physical device or generalize to learned coding, other rounding scales or service feedback. Primary comparisons, including the distinction from optimizing an encoder for a fixed set of actions, are in [Section 9](paper.pdf#page=11).

## Reproduce

Start here with the [six pinned inputs](PROTOCOL.md#inputs) in their repository locations. Python 3.12 with the standard library is enough to check the stored decision records and accounting.

```sh
set -euo pipefail
python3 -B menu.py | cmp - menu.csv
python3 -B bill.py | cmp - bills.json
python3 -B policy.py
```

To regenerate every bound, the independent integration, figure and paper, use Python 3.12.3, NumPy 2.6.0, python-flint 0.9.0, g++ 13.3.0, Tectonic 0.17.0 and Poppler. Enable assertions. The script limits numerical libraries to one thread and writes only to an empty output folder. Last digits may vary across platforms.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```

A clean export matched all seven generated files byte for byte and the extracted PDF text. The replay took 163.95 seconds elapsed, 135.73 CPU seconds and about 521 MiB peak resident memory. All thirteen pages were inspected. The numerical allowances are in Appendices A and B of the paper.
