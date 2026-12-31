# How reliable must an override be?

[Paper](paper.pdf) · [Source](paper.tex) · [Protocol](PROTOCOL.md) · [Issue #260](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/260) · [Numerical audit](AUDIT.md)

**At 1% independent indicator error, the sign of the optimized gain remains open.** The saving lies between −1 and 0.82238 millionths per three visits. That interval includes a tie. A fair coin loses exactly the flat fee. Under the [numerical assumptions](paper.pdf#page=10) the unique first tie is **above 0.00111757% and at most 13.3246607% error**. This is an offline Gaussian calculation. There are no samples, live predictions or field results.

| Indicator error | Lower net saving | Upper net saving |
|---:|---:|---:|
| 0 | 0.01916 | 0.91063 |
| 0.001% | 0.00201 | 0.91063 |
| 1% | −1 | 0.82238 |
| 10% | −1 | 0.20380 |
| 13% | −1 | 0.01601 |
| 14% | −1 | −0.03328 |
| 50% | −1 | −1 |

These are outward bounds in millionths per episode. Positive favors the paid selector. The [earlier perfect-signal bounds](../245-mechanism/bounds.csv) use the row with unit firing toll. The zero-error calculation in [upper.csv](upper.csv) recovers its upper endpoint within 0.000000001 millionths.

## One signal, two kinds of error

Before play commit two Boolean maps on the 36 ordered pairs of old predictions. They can differ on at most six entries in one physical alignment. After fitting the old pair, independently flip the indicator for scores 0.60 through 0.69 inclusive. Only the selector sees this noisy bit. The decoder still knows the exact score and the resulting address. Each table still holds 24 predictions. Pay one millionth per episode and another only when the reported bit is on and the actual addresses differ. The free rival can fit any one common Boolean map. Both sides can change the old fit, both clue decisions and downstream policies at every error rate.

[The examples](examples.csv) separate true and false activations per episode. With the old fit responding to expected charges at 1% error, **2.09556%** of episodes activate in the band and **0.22754%** outside. The example flips opposite signs whose magnitudes sum to at most 0.8. The column `net_half` is the charged bill at half copying. [The score panel](panel.csv) gives bills before the two extra charges and a separate firing probability. Its on-minus-off difference excludes both fees.

For the fixed example, missed activations cost 0.01989 millionths and false activations cost 0.07301 millionths at 1% error. Net firing fees add 0.00206 millionths. [Freezing both sides' assignments and signed policies](tolerance.txt) leaves product sign optimal among all common maps. The paid example then saves a nominal 0.25225 millionths, smaller than the combined feasible allowances. Its sign cannot settle the unrestricted question.

## Why the bounds cover refitting

1. [At half copying](paper.pdf#page=3), a program's bill is affine in indicator error. A fair reported bit mixes two legal common programs before extra charges. The optimized saving is convex and decreases strictly until it reaches −1. The endpoint chord alone gives a 23.832% ceiling.
2. [For the upper bound](converse.py), a given old pair has the same new-task posterior at either address. Weight its two possible assignment costs by routing probability. Compare against extending the off rule to all scores and against product sign. The noiseless screen retains 23,083 pairs of count vectors and bounds the rest by interpolation. The converse prices true activations inside the band and conservatively drops the nonnegative outside fee. The examples charge both. In [upper.csv](upper.csv) divide the larger of `retained` and `discarded` by 990000000000 and subtract one to get the upper bound. The last two columns identify a maximizer of the retained bound only.
3. [For the lower bound](tolerance.py), every optimal receiving table can retain a common subset of 20 or 14 predictions, depending on the score. [The deletion margins and fallback costs](fallback.csv) protect a near-optimal noiseless policy when the wrong address arrives. The resulting slope bound of 169761/99 millionths per unit error is conservative. The unresolved interval reflects slack in these cost comparisons. [Initial tests](PILOT.md) and [exploratory refinements](REFINEMENT.md) are preserved.

[Xu et al., Theorem 1](https://arxiv.org/pdf/1611.00270#page=2) study when noisy encoder state gives no capacity increase in binary-input channels. [Yoon et al., pp. 3–4](https://arxiv.org/pdf/2605.07260#page=3) compare expert routes with equal-compute alternatives under frozen models. Here a charged old prediction determines how often a switch fires. With both decoder tables already present, the result concerns routing at fixed capacity.

## Reproduce

From this directory, use Python 3.12.3, NumPy 2.6.0 and python-flint 0.9.0 with assertions enabled. The following checks use the saved numerical inputs. The [independent search](check.py) uses a suffix dynamic program and explicit mixtures. [The subset check](subset.py) enumerates all unordered side-mask quadruples and verifies the affine caps.

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
python3 -B check.py | cmp check.txt -
python3 -B subset.py | cmp subset.txt -
```

[Full replay](replay.sh) uses g++ 13.3 with extended precision long double, Tectonic 0.17 with its standard bundle cached and Poppler. It also checks both predecessor searches, rebuilds the conditional lines and refits, repeats the [ordered events and unpruned grids](events.py), and compares PDF text and links. Byte comparisons target this environment.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```

A clean single-thread replay matched the 155 input hashes, calculations, unpruned grids, PDF text and links. Including compilation and typesetting it used 88.58 seconds elapsed, 87.81 CPU seconds and about 238 MiB peak resident memory.
