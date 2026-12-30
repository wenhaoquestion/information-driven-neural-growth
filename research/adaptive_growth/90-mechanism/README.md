# When rounding makes a fourth weight redundant

[Paper](paper.pdf) · [Source](paper.tex) · [Issue #90](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/90) · [Protocol](PROTOCOL.md) · [Bill bounds](bills.json) · [Optimal schedules](decisions.txt)

**At certain return, the option to buy a fourth scalar has exactly zero value on both tested grids.** The new task can still warrant two gains even at the purchase price. Whenever that happens, converting the previous fit is cheaper than buying. The comparison covers all first policies, including policies that change which histories produce a given stored pair.

Each policy fits two tasks in succession. The first returns for one more visit. Reuse reserves three slots. Late has those same slots and can buy a fourth for 0.201. Four reserves four before any scores. Reservations cost 0.200 per slot including idle capacity. Converting costs 0.002 including the signed route. The [released continuous model](../78-mechanism/README.md) used the same prices and yielded a small strict gain. Here every scalar is rounded to one of the specified levels, including those used on the first visit and the new task.

| Scalar alphabet | Optimal Reuse and Late bill | Late with flat fee | Four prepaid |
|---|---:|---:|---:|
| −1, 0, 1 | [5.229405, 5.229455] | [5.230405, 5.230455] | [5.418709, 5.418711] |
| −1, −1/3, 1/3, 1 | [5.110659, 5.110684] | [5.111659, 5.111684] | [5.304226, 5.304228] |

The tie follows from a policy construction in [Theorem 2](paper.pdf#page=4). It holds before the additional 0.001 access fee. With the fee, Reuse wins outright. Four achieves lower service loss but its extra reservation costs more than it saves. These are model bills per episode under fixed slot tariffs. Both clipping and precision change relative to the continuous comparison. Two grids cannot identify the separate effect of each, or predict hardware savings.

## Recycling rule

When the new decision calls for a pair and there is no free slot, inspect the surviving old pair.

1. Equal magnitudes already fit a single signed route. Preserve their values exactly.
2. With unequal magnitudes, reduce the larger to the smaller magnitude. On the ternary grid store zero. On the four-level grid keep both signs and use magnitude 1/3. Never restore the old fit from extra information.

The worst conditional damage before the edit fee is bounded above by 0.160 and 0.145 respectively. The same action works for every prior capable of producing each stored pair. This makes the bounds valid even after pooling unknown histories. Bounding each history after choosing a different replacement could give an invalid comparison.

For example, the continuous formula evaluated on a stored ternary (1, 0) gives 0.25, above the 0.199 threshold. The actual conditional loss from writing zero depends on which unrounded means led to (1, 0). Under the optimal first policy the damage lies between 0.1394 and 0.1410. A separate public arithmetic check agreed on the conditional formula in [Section 8](paper.pdf#page=9).

## Decisions and evidence

- Both three-slot policies always start with a pair. Buy the first clue for scores 18 through 82 percent on three levels and 19 through 81 on four levels. Four prepaid uses 19 through 81 for both grids. A clue costs 0.020 even if the answer only influences the fit. Each installation costs 0.002 for control and fitting. Initial and new single routes cost 0.001 each.
- [decisions.txt](decisions.txt) lists integer score ranges. P and S mean pair and single. One letter skips the clue, two give actions after positive and negative replies in order. Use the favored sign after any purchased information, positive on ties. Equal magnitudes leave only the conversion price. For unequal magnitudes use the mixed second schedule. The 0.201 schedules check what the new task would want at the purchase price. They are never needed at the optimum.
- [cells.csv](cells.csv) gives enclosures for 147 priors through 1/2 and two grids. Reflect larger priors by exchanging directions. The first three quantities are unconditional single risks for the two signs and pair risk. The remaining entries integrate over unequal stored magnitudes split by positive and negative unrounded relative signs. Combine both for ternary. In [Section 3 notation](paper.pdf#page=4), p is mass, u and v integrate U and V, q integrates the squared latent amplitude, d integrates B − k, and i and j integrate k − U and k − V. Each moment is unnormalized. Multiply d by the grid step and divide by p for conditional damage.
- [bills.json](bills.json) uses lower and upper endpoint models. The totals enclose the optimal bills. The accounting entries explain each endpoint calculation. Individual entries need not bound the corresponding true component. The mixed entries give mass and conditional damage for those endpoint models. [Section 5](paper.pdf#page=6) separately certifies the optimizing decisions and true conditional ranges.
- [reconstruction.csv](reconstruction.csv) checks the decisive cell probabilities and absolute return losses by independent numerical integration. Each mass combines the four equivalent orientations. The pooled rows mix the histories induced by the optimal first schedule. The code compares each of the 294 rows against the strip bounds at two quadrature orders.
- [failures.csv](failures.csv) retains an earlier check at prior 414/953. The initial 16-node integral exceeded the positive single risk upper bound by about 7 × 10⁻¹¹. The 12-node check also missed normalization. Splitting broad panels and making a quadratic substitution at the opening of a rounding cell resolved the discrepancy. [Section 7](paper.pdf#page=8) gives the strip arithmetic and tail allowances. The quadrature supplies a separate check. No draws, seeds, service records or held outcomes are used.

## Reproduce

From this directory the decisive checks require Python 3.12 and its standard library. Keep assertions enabled.

```sh
python3 -B audit.py
python3 -B bills.py | cmp - bills.json
python3 -B decisions.py | cmp - decisions.txt
```

The first command verifies the common optimal action and damage inequalities from all cell intervals using rational arithmetic. The next two optimize the bills and certify the schedules separately. To regenerate the intervals, independent check and paper use Python 3.12.3, NumPy 2.6.0, python-flint 0.9.0, Tectonic 0.17.0 and Poppler.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
out=$(mktemp -d)
python3 -B cells.py 16384 > "$out/cells.csv"
cmp "$out/cells.csv" cells.csv
python3 -B audit.py
python3 -B bills.py > "$out/bills.json"
cmp "$out/bills.json" bills.json
python3 -B decisions.py > "$out/decisions.txt"
cmp "$out/decisions.txt" decisions.txt
python3 -B reconstruct.py --initial > "$out/failures.csv"
cmp "$out/failures.csv" failures.csv
python3 -B reconstruct.py > "$out/reconstruction.csv"
cmp "$out/reconstruction.csv" reconstruction.csv
python3 -B exhibit.py > "$out/exhibit.tex"
cmp "$out/exhibit.tex" exhibit.tex
tectonic --keep-logs -o "$out" paper.tex
pdftotext paper.pdf "$out/committed.txt"
pdftotext "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/committed.txt" "$out/rebuilt.txt"
```

A clean export matched all six generated text files byte for byte and matched extracted PDF text. This single-thread replay took 33.36 seconds elapsed, 33.25 CPU seconds and about 186 MiB peak resident memory. Other numerical libraries may differ in the last digits. Inspect the checks and intervals if so.
