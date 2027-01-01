# A frozen fit wins, and refitting still helps

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Frozen protocol](PROTOCOL.md) · [Audit](AUDIT.md) · [Issue #285](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/285)

**Selective access still pays with every optimal common fit frozen.** Reoptimizing the old predictions buys a further strict improvement. Its size remains unresolved.

One ordered pair predicts twice and decides whether to buy an exact bit between visits. The learner pays four millionths even when the answer is negative and one more for an actual address change. The gate sees the old pair alone. The decoder gets the score and the chosen address. Its two tables still have 24 entries each.

| Access at four per query | Saving against the optimized common rule, in millionths per three visits |
|---|---:|
| Never ask, optimized common fit | 0 |
| Always ask, fully refitted | −2.98084 to −2.08937 |
| Worst optimal common fit frozen | Above 0.04003 |
| Best optimal common fit frozen | Above 0.13956 |
| Fully refitted selective access | Strictly above the best freeze and below 0.89188 |

These are bounds under the [numerical assumptions](paper.pdf#page=12). The sign holds for every tie. Different lower guarantees do not establish different actual savings among tied fits. The possible incremental benefit of joint refitting over the best frozen choice is strictly positive and less than 0.75232 millionths. This is an offline fixed-capacity result. No extra prediction slot is required.

## Why both claims can hold

1. **Freeze the learner before choosing the gate.** Keep its first clue decision and every mapping from legal observations to ordered old predictions. Reoptimize all downstream decisions for that fit. Take the worst and best over common programs within a tolerance of optimality, then let the tolerance decrease to zero. Compactness of the finite moment description gives the same answers as taking the extrema over exact ties ([page 3](paper.pdf#page=3)).
2. **Compare continuations on that very fit.** The [earlier construction](../272-mechanism/README.md) could replace the old fit inside the band. Here both policies see exactly the same old observations assigned to each code. A weighted difference of the two continuation costs and a separate credit for each queried entry give a uniform bound. The [750 offers](offers.csv) include both reflections. Only the best-case guarantee can select the better reflection.
3. **Look at a negative answer.** At score 0.70 the bit is always zero. Both classes can use a pair of identical plus tables at any optimum and every old code has positive probability. For fixed continuation policies the query fee moves the boundary between queried and unqueried codes. Continuous Gaussian evidence gives the intervening region positive probability. The same old rule cannot be optimal in both classes ([pages 9–10](paper.pdf#page=9)).

## What gets paid

In the [worked example](example.csv) the old product-sign fit stays unchanged on all 99 scores. The selective rule buys on 24.87037% of episodes. Negative answers take 22.75418% of episodes and overrides 2.11619%. The conditional band savings contribute 1.259218 millionths to the average. Negative replies cost 0.910167. The nominal difference of 0.349050 against that particular common example is below the combined numerical allowances. The optimized result uses the separate comparison above.

[All 297 score rows](scores.csv) report the same old loss per visit, both conditional new losses, event rates, fees and total bill at half copying. [Checks and negative results](NOTES.md) include a failed guarantee, the weaker unfiltered comparison and two example corrections.

## Reproduce

From this directory use Python 3.12.3, NumPy 2.6.0 and python-flint 0.9.0 with assertions enabled. The short checks use the saved numerical inputs.

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
python3 -B check_spline.py | cmp spline.txt -
python3 -B ordered_check.py | cmp ordered_check.txt -
python3 -B events285.py | cmp event.txt -
```

The [full replay](replay.sh) also uses g++ 13.3 with extended precision long double, Tectonic 0.17 with its standard bundle cached and Poppler. Supply an empty output directory. Byte comparisons target this toolchain. Add `numbers` as the second argument to skip the paper check.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```
