# When is a trained weight too costly to reclaim?

[Paper](paper.pdf) · [Source](paper.tex) · [Issue #78](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/78) · [Protocol](PROTOCOL.md) · [Bill bounds](initial.csv) · [First decisions](resolved.csv) · [Tail check](tail.csv)

**Buy a fourth slot only when two tests pass.** Giving up the cheaper direction in the old fit must cost more than buying, including the chance of a return visit. The incoming task must also warrant a pair at that price after optimizing its clue purchase. With a certain return, both tests pass about 181 times per million episodes. The saving over optimal recycling is between 3.622 and 4.351 millionths of a bill unit per episode.

Three slots cost 0.600 in advance. Both three-slot policies may inspect the old weights, buy a clue about the new task and compress the old pair irreversibly. Late can also buy a fourth for 0.201 when needed. Four prepays 0.800. The decisions and all prices apply to a whole two-task episode with an optional extra visit to task one. Each visit has equal weight. Old data and service feedback are unavailable.

- At zero chance of return, Late and Reuse tie. Both always reclaim the spare. Four costs 0.198 more.
- For **every positive return probability** Late wins strictly under this transaction price. In this Gaussian law rare old fits can have two large directions, even when the learner keeps the better one. [Section 5](paper.pdf#page=5) derives the decay of the gain as returns become rare.
- Charging Late an extra flat 0.001 for access makes Reuse cheaper throughout. Even the uniform upper bound on the saving is below 0.000741. Four costs over 0.106 more than Reuse throughout.
- For all five tested probabilities the two three-slot policies make identical first decisions. They always start with a pair. At probability 0.5 both buy a first clue on scores 25 through 75 percent inclusive. Four does so on 26 through 74. At certain return the three designs agree on this first inspection range, 18 through 82.

These are known-law expectations and proofs. A bound on the loss of discarded weights can turn the strict comparison into a tie. The argument needs the specified signed routes, projection, continuous weights and control costs. It supplies no estimate of actual device savings.

## Applying the rule

For a stored pair (b, f), compute u = (b + f)/2 and v = (b − f)/2. Project to (u, u) if |u| ≥ |v| and to (v, −v) otherwise. The conditional cost of freeing the slot is 0.002 plus the return probability times min(u², v²). The surviving representation stores just its route and one scalar.

Use that cost as the second slot price in Reuse. Cap it at 0.201 in Late. Use zero with Four or a free spare. [Section 3](paper.pdf#page=3) gives the rule before and after each possible paid clue. With a positive price, edit or buy only if the second task takes a pair. Keep the old fit on a single-slot decision for task two. At equal conversion and purchase costs, convert. For example a fitted (1, 0) loses 1/4 on return with either projection. At half return the conversion costs 0.127. At certain return the price rises to 0.252, above the purchase price.

## How to read the evidence

- [Section 4](paper.pdf#page=4) bounds the optimized difference by pairing both options under the same first plan, once for each optimum. The individual total bill intervals overlap. Subtracting their endpoints cannot certify the small gain.
- [coarse.csv](coarse.csv) and [initial.csv](initial.csv) use 256 and 1,024 cells per axis. Each row gives a total bill interval. The Reuse row gives the paired saving bounds and the Late row bounds its purchase frequency. At zero return the exact tie supersedes numerical padding. The ambiguous column lists first scores where the grid could not identify a unique optimal plan.
- [resolve.py](resolve.py) revisits those remaining in the finer grid, integrating directly in strips. [resolved.csv](resolved.csv) reports optimal first inspection ranges, whether all first fits use pairs, and bounds on skip minus inspection at the lower ambiguous score. Its reflection has the same bounds. Empty inspection ranges mean skip everywhere.
- Columns from bill onward in the two grid files are **point diagnostics**. Initial and new losses each cover one visit. Return loss already includes its probability. Add the reservation, 0.004 for two fits, 0.020 per clue, 0.001 per initial or new single, 0.002 per conversion including its route and 0.201 per late purchase. At certain return Late spends about 36.32 millionths buying weights and 2.32 millionths extra on second clues. It saves about 15.09 millionths on old service and 27.29 on new service, plus smaller routing and conversion savings.
- [tail.py](tail.py) changes variables to the sum and difference of squared calibration coordinates and checks both quantities by quadrature. It also checks the asymptotic coefficient. These are numerical comparisons. The box bounds use the [released risk enclosures](../41-mechanism/variance.csv) and the arithmetic allowances in [Section 7](paper.pdf#page=7). [Study 41](../41-mechanism/README.md#reproduce) provides separate risk reconstruction. [Section 8](paper.pdf#page=8) locates the result relative to pruning, compaction and recycling with protected weights.

## Reproduce

From this folder, keep assertions enabled. The short standard-library check independently enumerates twelve signed plans per second score at four prices and recomputes the projected return losses 11/6 and 25/12. A separate public arithmetic check agreed. For the all-probability comparison combine these checks with [Theorem 2](paper.pdf#page=4).

```sh
python3 -B audit.py
python3 -B menus.py
```

For the numerical bounds, checks and paper use Python 3.12.3, NumPy 2.6.0, python-flint 0.9.0, Tectonic 0.17.0 and Poppler. Include the released variance file at its repository path. No draws, seeds or held inputs are involved.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
out=$(mktemp -d)
python3 -B integrate.py 256 > "$out/coarse.csv"
cmp "$out/coarse.csv" coarse.csv
python3 -B integrate.py 1024 > "$out/initial.csv"
cmp "$out/initial.csv" initial.csv
python3 -B resolve.py > "$out/resolved.csv"
cmp "$out/resolved.csv" resolved.csv
python3 -B tail.py > "$out/tail.csv"
cmp "$out/tail.csv" tail.csv
python3 -B exhibit.py > "$out/exhibit.tex"
cmp "$out/exhibit.tex" exhibit.tex
tectonic --keep-logs -o "$out" paper.tex
pdftotext paper.pdf "$out/committed.txt"
pdftotext "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/committed.txt" "$out/rebuilt.txt"
```

A clean single-thread replay including both short checks rebuilt all four CSV files and the vector exhibit byte for byte and matched extracted PDF text. It took 20.71 seconds elapsed, 20.68 CPU seconds and about 184 MiB peak resident memory. Timing is specific to this run. Last-digit differences are possible with other numerical libraries.
