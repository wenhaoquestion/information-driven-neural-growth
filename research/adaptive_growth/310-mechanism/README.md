# Can relearning avoid a query fee?

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Frozen protocol](PROTOCOL.md) · [Audit](AUDIT.md) · [Development record](NOTES.md) · [Issue #310](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/310)

**Every strict average improvement still raises the bill at score 0.86.** This holds for every optimal common program and all legal mixtures, under the [numerical allowances](paper.pdf#page=10). Relearning helps with partial avoidance. It cannot protect all 99 scores.

The gate sees only the ordered pair used to predict an old task twice. It pays four millionths to learn if the score lies in 0.60–0.69 and one more for each actual address change. At 0.86 it always gets a negative answer. A refit can change the entire old assignment and first clue decision, so the [frozen proof](../298-mechanism/README.md) alone cannot establish the result.

## Why it still pays

1. **Give away the full pair.** Allow the decoder a separate table for each old pair. At 0.86 any competitive refit still uses all 36 pairs. Each induced new prior lies in a range where the same 24-entry table is optimal. Any common map can duplicate that table. This proves the unpriced comparison [on pages 3–5](paper.pdf#page=3) without identifying the common optimum.
2. **Let the learner buy less.** For each nonempty proper purchase set, optimizing the old fit at 0.86 strictly reduces purchase probability relative to any common optimum. The learner accepts a strictly higher cost before fees to do so. Its paid bill falls below the frozen bill and stays above the original common bill. This [strict response](paper.pdf#page=7) uses continuity of action costs. Its size remains unresolved.
3. **Include every draw.** Even a draw losing on average cannot offset an increase at 0.86. Protecting this single score forces the purchase set to be empty almost surely, leaving the common class. The [average target without safeguards](../285-mechanism/README.md) remains feasible on every tie.

| At half copying, conditional on 0.86 | Excess over the same optimal common bill, in millionths |
|---|---:|
| Never buy, optimized at this score | 0 |
| Any nonempty purchase set, even after a refit | Above 0.00269691 |
| Always buy, optimized at this score | 4 |
| Cheapest way to give a nonempty set zero probability | Between 51.8626 and 55.953 |
| Any mixture saving at least 0.04 millionths on the worst average | Above 0.00012095 |

Complete avoidance has four cheapest choices. Omit exactly one of (1, −0.2), (−1, 0.2), (0.2, −1) or (−0.2, 1). The [figure](paper.pdf#page=9) compares the three closest classes against one feasible reference. Only the final interval converts to excess over the unknown exact optimum. The comparison is local at this score. None of the constructed exclusions is claimed to maximize the average saving.

## Reproduce

From this directory with Python 3.12.3, NumPy 2.6.0 and python-flint 0.9.0, leave assertions enabled. For a short check using the saved integrals run

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
out=$(mktemp -d)
python3 -B decision310.py "$out" | cmp decision.txt -
cmp prices.csv "$out/prices.csv"
cmp deletions.csv "$out/deletions.csv"
```

The [full replay](replay.sh) includes the previous controls, two integration grids, both clue choices, unrestricted tables, the sign-sector calculation, all 36 ordered exclusions, a separate feasible upper, the figure, PDF text and links. Use g++ 13.3 with extended precision long double, Tectonic 0.17 with the standard bundle cached and Poppler. Add `numbers` as the second argument to skip typesetting. Byte comparisons target this toolchain.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```
