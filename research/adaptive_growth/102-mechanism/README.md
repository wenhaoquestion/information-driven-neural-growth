# Can a choice of coordinates pay for its own storage?

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Issue #102](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/102) · [Protocol](PROTOCOL.md) · [Bill bounds](optima.json) · [Optimal schedules and charges](policy.json)

**The best policy uses the original output axes for every pair.** Adaptive choice ties that fixed basis when recording the choice is free. Any positive charge per adaptive pair makes the fixed basis strictly cheaper. The set of nonnegative prices giving a strict advantage is empty. A policy that can opt out of adaptive encoding before seeing either score should always do so here.

Expansion also has zero value in every class. With output axes the old pair is always cheap enough to compress. With sum and difference axes a few old pairs are costly to compress, but even after a favorable clue the new task would pay less than 0.198 for a second rotated scalar. Buying a fourth slot costs 0.201.

## What gets paid

Two tasks arrive successively, each with a public score and optional paid clue about the relation between its two gains. Choose the count and any basis after the clue decision and before calibration. The first task returns with certainty after service of the second. Only fitted codes, actual routes and any paid basis identity survive. Each visit contributes MSE averaged across both outputs and 16 requests.

All designs reserve three slots at 0.200 each and pay 0.004 in total for control and fitting, 0.020 per clue and 0.001 per signed route created. Converting an old pair also costs 0.001 for the edit. Fixed O rounds the two output gains on the grid −1, −1/3, 1/3, 1. Fixed H rounds their orthonormal sum and difference on that same grid and inverts the transform for service. Adaptive uses either and pays one flag per installed pair, including O and pairs later converted. Fixed designs use no flags.

| Basis contract or flag price | Episode bill | Expected flags installed |
|---|---:|---:|
| Fixed O | [5.110659, 5.110684] | 0 |
| Fixed H | [5.238703, 5.238758] | 0 |
| Adaptive, free | [5.110659, 5.110684] | [1.9547, 1.9551] |
| Adaptive, 0.001 | [5.112601, 5.112626] | [1.9353, 1.9355] |
| Adaptive, 0.010 | [5.129489, 5.129512] | [1.8378, 1.8381] |
| Adaptive, 0.100 | [5.246337, 5.246344] | [0.9012, 0.9014] |

The [accounting file](policy.json) separates the three service losses, conversion frequency, fees and flag counts. Its second-stage price is the effective extra price of a new pair, before any flag. For fixed H, the HH row uses the purchase price as a cap even in the reuse calculation because the new task already chooses a single throughout. On codes with one high entry conversion is compulsory at the optimum, so the extra price is zero. P means pair and S means single. One letter skips the clue. Two letters give decisions after positive and negative replies in order. Score ranges are inclusive percentages. At a single choose the sign favored by the updated prior, positive on equality.

## Why conditional loss matters

The tempting shortcut is to decode the old pair and use that point as the posterior mean. For rotated code (1, 1/3) this predicts a loss increase of 14/9 − √2, about 0.14134, on converting to (1, 1). The best replacement really is (1, 1), but its loss **decreases** by about 0.092 before fees under the displayed fixed H policy. The old code clips the larger directional magnitude and forces the smaller away from zero. Converting pays even when the spare will stay idle. One independent public arithmetic check agreed with the shortcut calculation.

- [Theorem 1](paper.pdf#page=5) bounds the cost of moving first fits into the output basis. This changes which histories share a code. Equation (3) prices the resulting change in the continuation without retaining the discarded history. The saving per redirected first pair is at least 0.07651 even after crediting possible improvements on return.
- The [rotated cell file](rotated.csv) stores lower and upper bounds at 147 priors through one half. Reflect larger priors by exchanging directions. Code letters l and h refer to low and high magnitude in sum then difference order. The quantities p, u, v and q integrate mass, absolute directional means and squared latent amplitude. The columns e0 and e1 integrate return change **including** the edit fee for the sum and difference replacements. They use magnitude one on a code with one high entry and 1/3 otherwise. The columns m0 and m1 integrate each directional mean minus 2/3. Divide by mass for conditional values.
- [Section 6](paper.pdf#page=7) explains the reflected pair of fixed H optima. The displayed schedule favors the sum direction when both entries are low. When both are high the best single would favor the difference, but keeping the pair wins. [Independent quadrature](quadrature.csv) checks probabilities and absolute return losses in both bases at 16 and 24 nodes. Its change column excludes fees. The numerical estimates illustrate the decision. The inequalities use the strip enclosures.
- The original O control matches [study 90](../90-mechanism/bills.json) at both endpoints to 12 decimals. At flag prices 0.001 and 0.010 its original mass bounds left second scores 38 and 62, then 41 and 59 unresolved after unequal magnitudes. [Finer integration](refinement.csv) resolved these decisions. The original ambiguities remain recorded in [policy.json](policy.json).

These are known-law calculations. The decision precedes calibration and uses a common fixed range. No claim is made for learned rotations, a rescaled alphabet, different flag coding, actual hardware prices or field performance.

## Reproduce

Run in this folder with assertions enabled and the [six pinned inputs](PROTOCOL.md#released-inputs) in their repository locations. The decisive rational checks need only Python 3.12 and its standard library.

```sh
python3 -B verify.py
python3 -B optimize.py | cmp - optima.json
python3 -B policy.py | cmp - policy.json
python3 -B directions.py
```

The full replay used Python 3.12.3, NumPy 2.6.0, python-flint 0.9.0, Tectonic 0.17.0 and Poppler. No seeds or service observations are required.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
out=$(mktemp -d)
python3 -B inputs.py
python3 -B rotate.py > "$out/rotated.csv"
cmp "$out/rotated.csv" rotated.csv
python3 -B verify.py
python3 -B optimize.py > "$out/optima.json"
cmp "$out/optima.json" optima.json
python3 -B refine.py > "$out/refinement.csv"
cmp "$out/refinement.csv" refinement.csv
python3 -B policy.py > "$out/policy.json"
cmp "$out/policy.json" policy.json
python3 -B directions.py
python3 -B quadrature.py > "$out/quadrature.csv"
cmp "$out/quadrature.csv" quadrature.csv
python3 -B exhibit.py > "$out/exhibit.tex"
cmp "$out/exhibit.tex" exhibit.tex
tectonic --keep-logs -o "$out" paper.tex
pdftotext paper.pdf "$out/committed.txt"
pdftotext "$out/paper.pdf" "$out/rebuilt.txt"
cmp "$out/committed.txt" "$out/rebuilt.txt"
```

A clean export matched all six generated text files byte for byte and matched extracted PDF text. This single-thread run took 45.88 seconds elapsed and 40.46 CPU seconds with about 185 MiB peak resident memory. Last digits of numerical checks may vary with the platform.
