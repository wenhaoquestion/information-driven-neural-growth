# How much can a learner trust an old fit?

[Paper](paper.pdf) · [Source](paper.tex) · [Issue #197](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/197) · [Protocol](PROTOCOL.md) · [Decoder](selector.py) · [Bills](bills.json) · [Rational checks](exact.txt) · [Fit checks](audit.txt)

**A one-half guarantee of copying is enough to justify reading both old weights alongside the public score.** The best decoder that uses only their product sign to select a table loses even to the score-only decoder. Both conclusions hold under the [numerical assumptions](paper.pdf#page=9).

| Optimized worst expected bill | Lower | Upper |
|---|---:|---:|
| Pair | 5.04356349 | 5.04356919 |
| Score | 5.04357824 | 5.04358361 |
| Sign | 5.04358523 | 5.04359043 |

In millionths per three visits, Pair saves **11.40 to 20.11** over Score and **16.04 to 26.93** over Sign. Sign costs **1.62 to 12.19** more than Score. The first comparison uses a sharper lower bound from nesting. These are small effects under a specified law. We have not identified the smallest sufficient copying probability or the exact best encoder.

## A decoder with six thresholds

One public score p sets the chance of a positive sign on either task. An unseen coin copies the old sign with a fixed unknown probability r from 1/2 to 1. Otherwise the new sign is drawn afresh at p. A redraw may agree by chance. Both old slots remain frozen and their actual predictions are charged twice.

At p = 0.70, opposite old signs with weights of magnitude 0.2 leave a nominal positive probability of 0.6315 for the second task. With opposite unit weights it falls to 0.3966. Our fitted Pair decoder uses the score in the first case and the old signs in the second.

| Magnitudes of old weights | 0.2, 0.2 | 0.2, 0.6 | 0.2, 1 | 0.6, 0.6 | 0.6, 1 | 1, 1 |
|---|---:|---:|---:|---:|---:|---:|
| Trust the product through a distance of | 5 | 9 | 7 | 19 | 22 | 34 |

Measure distance from 0.50 in hundredths. Up to and including the cutoff, use the sign of the product. Farther away, use the sign favored by the score. The resulting sign selects one of the [two 24-entry tables](../185-mechanism/paper.pdf#page=3). In [selector.py](selector.py), scores are integer hundredths and levels are integer fifths. All 85,536 combinations of score, ordered old pair and message agree with the exhibited program. The cutoffs compress this fit exactly. No assumption about threshold structure enters the lower bounds.

Direct table storage costs 144 bits per table at three bits per level. Full lookup storage takes 513,216 bits for Pair, 14,256 for Score or 288 for Sign. The exhibited Pair implementation uses 288 table bits, 36 cutoff bits and logic for signs, magnitudes and comparison. The fitted Score and Sign each use 288 table bits plus a comparison. Offline computation, encoder programs, logic and table storage have no fee in this bill. We reserve 0.600, install twice at 0.002, decode at 0.001 and charge 0.020 per requested clue. No fourth slot.

## Why one program works

For every fixed program the expected bill is affine in r. At half copying each of the three feasible programs costs less than even the independent Pair optimum. Every sufficiently good half-copy competitor therefore has a negative slope. Its worst bill is attained at half copying. The [endpoint lemma](paper.pdf#page=3) applies separately to each class, including randomized competitors.

At this common law, Pair can copy Score at every p. The certificates show strict improvements at every score from 0.26 through 0.74. Averaging certified savings there and allowing zero elsewhere raises the lower saving from 9.05 to 11.40 millionths. Sign must retain two common tables across scores. Its lower comparison keeps all 16 family pairs through averaging.

- **Full copying.** The [earlier optimized programs](../185-mechanism/README.md) put Sign ahead of Score by 14.11 to 30.79 millionths. The ranking reverses under the partial guarantee.
- **Independence.** Pair and Score tie exactly. Sign loses 40.30 to 49.96 millionths. If independence were allowed, the [separate-fit policy](../194-scheduler/README.md) would still guarantee the tie.
- **Mismatched fit.** An exploratory [full-copy Pair variant](mismatch.py) keeps the earlier old policy and tables and builds its new label partitions at full copying. At half linkage it pays 5.05037646, even more than the independent separate-fit policy. This is a specific fitted comparison.

## Evidence and reproduction

The [first lower pass](lower.csv) separated Pair from both alternatives but left Score and Sign overlapping. A [new integration](envelope.cpp) bounds maximum regret on each rectangle for the two signed menus. [999 fresh prior evaluations](signed.csv) and [denser chords](sharpen.py) resolve that overlap without changing any fitted program. Both passes remain in [bills.json](bills.json).

- [lower.csv](lower.csv) and [fine.csv](fine.csv) each keep both old clue choices at 50 upper-half scores. [Equation (2)](paper.pdf#page=6) prices all 36 codes. The 12 penalties per type already include all equivalent orientations. Reflect the other scores by swapping both product signs and signed table types. The final `winning_scores` count is 25 in the stored half, from 0.50 through 0.74. The midpoint appears only once, so reflection gives 49 scores. Sign matrix rows index the family for positive products and columns for negative products, each ordered positive, negative, magnitude 0.2 and missing core.
- [fixed.csv](fixed.csv) records 1,800 rows. The old fit uses 12 representatives ordered by larger absolute weight then signed relative smaller weight. P and Q are joint sign masses, U and V folded first moments. Joint negation and swapping leave the folded policy unchanged. Within each orbit, all members have the same posterior because every folded history has four equally likely orientations, with equal multiplicities per member. The two new conditional bills price the same partition at every r. [full.csv](full.csv) contains the diagnostic's conditional bills.
- [exact.py](exact.py) independently expands the four joint sign probabilities in rational arithmetic and reconstructs all 99 scores from the decimal ledgers. A separate public calculation agreed on both archived differences and the 43.2324% to 96.6858% retention interval for full copying.
- [check_fit.py](check_fit.py) tests message choices, signed corner costs, old moments and nine new conditional fits. The initial integer corner test doubled the dot product. Correcting the checker left the evidence unchanged. Midpoint quadrature checks scale and direction. The numerical bounds assume aggregate error budgets.

With assertions enabled, Python 3.12.3, NumPy 2.6.0 and python-flint 0.9.0, run from this directory.

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c inputs.sha256
python3 -B totals.py | cmp bills.json -
python3 -B exact.py | cmp exact.txt -
python3 -B selector.py
```

The full replay uses the 25 pinned public inputs, g++ 13.3 with extended precision long double, Tectonic 0.17 and Poppler. Use a fresh empty directory. Byte checks target this environment.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```

A single-thread replay from a clean export matched the five ledgers, both released endpoint comparisons, bills, both audits and the paper text. It took 130.69 seconds elapsed and 119.41 CPU seconds with about 184 MiB peak resident memory, including compilation and typesetting.
