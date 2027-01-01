# Who pays for a better average?

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Frozen protocol](PROTOCOL.md) · [Audit](AUDIT.md) · [Issue #298](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/298)

**No selective continuation can protect all 99 scores and improve the worst-rate average.** Every strict upgrade raises the expected bill at score 0.86 at half copying. This holds for every optimal common fit and survives randomization, under the [numerical allowances](paper.pdf#page=10).

The gate sees an old prediction and can buy a bit saying whether the public score is in 0.60–0.69. It pays four millionths even for a negative answer, plus one per actual override. The old pair still predicts twice. The continuation can change both address maps and all new decisions while keeping the entire old fit fixed. Each address still has 24 slots at each score.

## Why one score decides the question

At 0.86 every old code occurs. Each code induces a different prior for the new task, but the **same table works best for each of them**, even if the decoder could see the code. The common baseline can already use it. Any nonempty purchase rule therefore charges someone at this score without any possible offset. An empty rule realizes a common continuation, which cannot improve the optimized common average. See the [single-code test](paper.pdf#page=5) and [checks](check.txt).

## What if a loss is allowed?

Require a saving of at least 0.04 millionths on the original worst-rate average. The [previous guarantee](../285-mechanism/README.md) clears this for every optimal starting program. Compare each upgrade with that very program. Positive excess means a higher conditional bill at half copying.

| Quantity at the required saving | Bounds in millionths per three visits |
|---|---:|
| Excess at 0.86, every upgrade | Above 0.00008146 |
| Least excess at 0.70, each optimal common fit | Above −7.43 and below +0.52730 |
| Least excess at 0.70, allowed to choose an optimal fit | Above −7.43 and below +0.19337 |

**The randomized sign at 0.70 remains open.** Every draw that improves the average costs at least 0.0042094 extra there. Yet a draw losing on average may help at 0.70. The [joint bound](paper.pdf#page=8) includes all 10,319 potentially helpful splits, including zero edits and changes of the off map. Keeping a common-optimal off map on every draw would preclude compensation. Different upper bounds do not establish a difference between actual ties.

In a [fixed Gate illustration](paper.pdf#page=9), mixing in an average loser reverses the nominal sign at 0.70. The mixture raises 87 other bills. Gate lacks a certificate of common optimality and the apparent saving is smaller than the numerical allowances. [All 99 rows](illustration.csv) and [failed checks](PROGRESS.md) are retained.

## Reproduce

From this directory with Python 3.12.3, NumPy 2.6.0 and python-flint 0.9.0, leave assertions enabled. The short check uses the pinned integrals.

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
python3 -B checks.py | cmp check.txt -
python3 -B ordered.py | cmp ordered.txt -
```

The [clean replay](replay.sh) also uses g++ 13.3 with extended precision long double, Tectonic 0.17 with the standard bundle cached and Poppler. Supply an empty output directory. Add `numbers` as the second argument to skip typesetting. Byte comparisons target this toolchain.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```
