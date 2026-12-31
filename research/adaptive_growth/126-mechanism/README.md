# Paying for memory with prediction error

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Issue #126](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/126) · [Frozen protocol](PROTOCOL.md) · [Executable policy](policy.py) · [Accounting](accounts.json)

**Change the first prediction about 2.78% of the time. Keep three slots.** The optimal rule sometimes rounds two magnitudes to the same value even when their nearest levels differ. This costs about 0.00030 on the initial visit but saves 0.00060 to 0.00064 over the episode compared with ordinary rounding. The rounded weights carry the entire record. A separate free bit with the original nearest prediction still does better.

## The trade

Two independent tasks have a score, a paid clue and one calibration pair each. Commit to a single signed weight or two independent weights before calibration. Serve the first task, then the second and finally the first again. Charge all three visit losses. Both capacity classes pay 0.600 for three slots, 0.002 per task installation and 0.020 per clue. A new signed route costs 0.001. Converting an old pair costs 0.001 plus its route. Late alone can buy a fourth scalar at arrival two for 0.201. No service feedback or replay is available.

| First pair rule | Expected episode bill | Conversion probability | Purchases |
|---|---:|---:|---:|
| Nearest, no bit | [5.110659, 5.110684] | [0.95470, 0.95504] | 0 |
| Redesigned, no bit | [5.110052, 5.110055] | [0.96727, 0.96734] | 0 |
| Nearest, optimal free bit | [5.109715, 5.109725] | [0.96499, 0.96510] | 0 |

Each row applies to both Reuse and Late. The [released controls](../114-mechanism/bills.json) and the redesigned policy choose the same first allocation and first clue schedule. The learner always takes a pair initially and buys the clue at scores 19 through 81 percent. In the new design, the two actual serving weights are all the memory it gets. The free-bit control has one further message.

## Three predictions from one rounding cell

Write **b** and **f** for the larger and smaller posterior magnitudes. Keep nearest rounding if it yields equal magnitudes. Otherwise preserve nonzero signs and coordinate order, compute the increases in loss from lowering the large entry or raising the small one, and choose the row with the smallest cost. Here d = (2/3)(b − 2/3) and a = (2/3)(2/3 − f).

| Magnitudes served | Implemented comparison | Example (b, f) | Action at second score 0.20 |
|---|---:|---:|---|
| (1/3, 1/3) | 2d | (0.68, 0.30) | Share one scalar, install a pair |
| (1, 1/3) | 0.026155016925 + (15421/41250)d | (0.90, 0.30) | Ask, convert only after a positive reply |
| (1, 1) | 2a | (0.90, 0.62) | Share one scalar, install a pair |

[Figure 1](paper.pdf#page=1) shows the regions. The first and last choices can release a slot without changing either output. At the middle choice the remaining mixed code now has conditional conversion damage around 0.09545. Its larger weight is worth keeping for some second tasks. The slope 15421/41250 is the conditional probability of conversion across all new scores. Rounding the intercept for implementation adds at most 0.0000000187 in expected cost.

After a mixed code take a single at 1–15 and 85–99 percent, a pair at 43–57, and ask elsewhere. At 16–42 take a pair for a positive reply and at 58–84 take one for a negative reply. Otherwise choose a single with sign favored by the updated prior. Convert the old pair only for a new pair. See [costs and losses by visit](accounts.json) and [Section 9](paper.pdf#page=10).

## Encoding ties · 2026-12-31 UTC amendment

Keep the nearest code whenever it minimizes total cost. Otherwise choose the lexicographically smallest minimizing pair. At a zero posterior mean, nearest rounding prefers a positive value. [The earlier implementation](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/61bf00775272ee1d9ccb5c170e3f56293a53e1ad/research/adaptive_growth/126-mechanism/policy.py#L21-L27) carried that preference into both equal-magnitude alternatives after nearest lost. [Review 6569566013](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/133#pullrequestreview-6569566013) identified the discrepancy.

For (−17/25, 0), lowering costs 4/225 in excess versus about 0.029478 for nearest. The two low pairs tie on the second coordinate, so the answer is (−1/3, −1/3). For (−9/10, 0), nearest wins and stays (−1, +1/3).

The [policy check](policy.py) ranks all 16 codes by exact squared losses and continuation costs on 625 rational inputs. These include both axis orders, both signs, offsets of ±10⁻³⁰, and exact cost ties. Twelve choices changed on this grid. Each change preserves both visit losses and the new task plan. The affected boundary has probability zero under the specified law. All bills, bounds and capacity conclusions stand.

| policy.py | SHA-256 |
|---|---|
| Before | `238a3118809b83e25e02f07455b9f25ba8e2381b6426ffb42129b327964ae272` |
| Corrected | `2021a6f920babf89436b07fd6a59db5500ba4090291e8b5a462c66320dbdd46f` |

## Which checks matter

- [Lemma 4](paper.pdf#page=6) accounts for all sixteen physical codes. It leaves one possible sign change as a competing message. Equations (2) and (3) let the alternative use the more favorable replacement signs at each history. Per-score first decisions can adapt to each competing menu. The [first screen](screen.json) tests 161 × 161 ordered combinations. Every menu using the purchase line B misses the reference upper cost by over 0.00016. This screen alone separates both nearest controls.
- D lowers the large magnitude on conversion. A raises the small one. Numbers refer to [second decisions](../114-mechanism/menu.csv). The initial bound leaves D24 through D75. An exploratory bound choosing the opposing line separately at each history still left twelve labels at resolution 32,768. [Joint comparisons](refine.json) enforce one line per code and leave D46 through D51. The first proposed minimum slope of 32 in (5) missed the most widely separated pairs. Using 24 for those cases covers all 15 distinct pairs.
- [The final integral](boundary.json) bounds how much a sign reversal can possibly save. Only D48 on both signs survives, so the sign-preserving feasible policy meets the relaxed lower bound. The closest competing pair (47, 48) misses by more than 0.00000022. The earlier capacity conclusion is independent of this small gap.
- [Cell bounds](cells.json) pool the five regions under the actual first policy. The fields p, u, v, q, d, a are unconditional integrals of mass, dominant and other posterior direction magnitudes, latent squared amplitude and the two affine damage expressions. Only inside the original mixed cell do d and a denote conversion costs from the nearest code. [Independent quadrature](reconstruction.csv) uses both latent signs to reconstruct absolute losses at orders 12 and 20. The executable policy also matched exhaustive comparisons of all sixteen serving actions under the winning continuations at 9,801 posterior vectors.

The paper compares the result with implicit communication in decentralized control and finite-level quantization in [Section 10](paper.pdf#page=11). These are expected-cost bounds for this specific law, rounding grid, return probability and tariff. The analysis does not measure device costs or estimate performance on field data.

## Reproduce

Run here with the [seven pinned inputs](PROTOCOL.md#inputs) at their repository locations and assertions enabled. The stored calculations and decision cases can be checked with Python 3.12 and its standard library.

```sh
set -euo pipefail
python3 -B inputs.py
python3 -B accounts.py | cmp - accounts.json
python3 -B policy.py
```

The full replay regenerates all bounds, the independent checks, figure and PDF. Use Python 3.12.3 with NumPy 2.6.0 and python-flint 0.9.0, g++ 13.3.0, Tectonic 0.17.0 and Poppler. The script uses one thread and an empty output folder. Last digits of floating point results may vary by platform. Appendices A through D describe the numerical allowances.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```

A clean export matched seven generated files byte for byte and matched the extracted PDF text. All 15 pages were inspected. The replay took 110.62 seconds elapsed, 110.13 CPU seconds and about 215 MiB peak resident memory.
