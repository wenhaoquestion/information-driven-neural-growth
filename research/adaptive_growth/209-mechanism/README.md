# Which two bits should a decoder read?

[Paper](paper.pdf) · [Source](paper.tex) · [Issue #209](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/209) · [Protocol](PROTOCOL.md) · [Decoders](decode209.py) · [Bills](results.json) · [Score panel](scores.csv)

**The score and the product sign help, but they leave value in the magnitudes.** Pair still saves 2.39 to 9.12 millionths per three visits after the competing decoder gets the public score and both individual signs. At equal selector width, the product sign plus a flag for both magnitudes reaching 0.6 beats the ordered signs.

| Starting decoder | Additional or replacement information | Optimized saving in millionths |
|---|---|---:|
| Score | Add the product sign (Gate) | 9.00 to 12.69 |
| Gate | Read both individual signs (Signs) | 0 to 2.02 |
| Gate | Read both full weights (Pair) | 2.39 to 9.12 |
| Signs | Read both full weights (Pair) | 2.39 to 9.12 |
| Signs | Read the product and a strength bit (Flag) | 0.55 to 8.52 |
| Flag | Read both full weights (Pair) | 0 to 6.29 |

Each decoder in the table gets the public score. Bounds compare the infima of worst expected bills under the [arithmetic assumptions](paper.pdf#page=9). The intervals allow a tie between Gate and Signs and between Flag and Pair. The equal-width comparison is exploratory. The lower bound concerns optimized programs. It does not prove that one particular two-cutoff fit beats every Signs policy.

## Why the distinction matters

At public score 0.64 the exhibited Pair policy assigns a positive probability of 0.575569 to the new sign when the old weights are +0.2 and −0.2. For +0.6 and −0.6 that falls to 0.454689. For +1 and −1 it falls to 0.361525. Neither individual sign changed. The decoder can use magnitude to decide whether this disagreement with the prior deserves a different table.

The original [Sign policy](../197-mechanism/README.md) selected a table by product alone and lost to Score. Gate may use both p and the product. Every second encoder already sees p and the old ordered pair. A single unknown probability from 1/2 to 1 controls whether task two copies the old sign or draws afresh at p. Each class commits one program for the whole interval. The two old weights pay their loss twice. The learner serves tasks 1, 2, 1 and keeps no old reply or label. It pays 0.600 reserved, 0.004 for two installations, 0.001 to decode and 0.020 per requested clue. No fourth slot.

## Two short implementations

Take the distance from 0.50 in hundredths. At or below a cutoff use the old product sign. Farther away follow the sign favored by the score. The [Gate example](decode209.py) uses cutoff 13. The Flag example uses cutoff 19 when both magnitudes reach 0.6, otherwise 9. The code takes integer hundredths for the score and integer fifths for levels. All 85,536 input combinations per example match the corresponding released programs, including all 24 messages.

At three bits per scalar the direct table costs are 14,256 bits for Score, 28,512 for Gate, 57,024 each for Signs and Flag, and 513,216 for Pair. Two shared 144-bit tables plus six-bit cutoffs suffice for the fitted Gate (294 bits) and Flag (300 bits). Magnitude and sign logic, the public encoding program and offline search are separate. Equal selector width leaves hardware cost open.

## Three decisive checks

1. **Common law.** The [endpoint lemma](paper.pdf#page=3) covers all five classes. Every fixed program has affine risk in the copying probability. A feasible half-copy Score bill is strictly below even the independent Pair lower bound. Thus sufficiently good half-copy programs have decreasing risk. Only after this reduction do we compare programs at individual scores.
2. **Both signs.** Each of the 36 old codes has a charge for the most it could save against a reference price. Joint negation pairs the two sign quadrants within a product group. They have equal charges for every table type. This gives the same lower bound for Signs and Gate even with asymmetric old assignments. The aggregate bill intervals for Signs and Pair overlap. [Equation (1)](paper.pdf#page=3) instead adds positive certified savings at 38 scores and allows zero elsewhere.
3. **Equal width.** Signs and Flag cannot in general copy each other. An asymmetric choice must give up at least one quarter of a complete table's side additions or pay for a missing core. [Equation (3)](paper.pdf#page=7) charges the possible cost of losing the individual signs. Across 20 scores the saving contributes over 2.0081 millionths to the average. The possible loss elsewhere contributes at most 1.4527. The [chart](paper.pdf#page=8) shows both terms.

## Audit trail

- The [first pass](pilot.txt) already separates Pair from Signs using the [released prices](../197-mechanism/fine.csv). [The refinement note](REFINEMENT.md) records the subsequent two-bit question. With the original mesh the Signs versus Flag interval includes zero.
- [Refinement](refine.py) keeps reference prices, encoders, costs and the two clue choices intact. [tight.csv](tight.csv) replaces only the two signed charge columns per orbit for 54 branches, refining boundary width from 8/4096 to 8/16384. [Aggregation](bounds209.py) uses rational arithmetic on the decimals. In [scores.csv](scores.csv) absolute bill columns are rounded to 12 decimals. The difference columns are in millionths. Use the unrounded calculations for decisions.
- [Independent enumeration](verify.txt) exposed a column-order mismatch in the first panel check and a conservative [earlier bound](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/ff310211e31d48eea6ed9fc3818f95436916e3c8/research/adaptive_growth/209-mechanism/results.json) that discounted the missing-core charge. With aligned columns and the full charge, 6,553,600 quadrant allocations reproduce the analytic bounds. The audit prices the same programs at four rates. A separate public check and local enumeration agree on 102 negative Pair representatives and 85,536 decoder inputs.
- [Risk checks](risk.txt) compare all old moments on four branches and use independent midpoint quadrature at twelve new fits. These diagnostics do not certify every floating operation. This is a calculation under a specified law with no field data or hardware measurements.

### Arithmetic correction · December 31, 2026

[Independent review](https://github.com/wenhaoquestion/information-driven-neural-growth/pull/214#pullrequestreview-6575504609) found that halving an integer zero rounded the asymmetric floor to floating point before subtraction at scores 93–99 on both grids. At 94 this put the floor below Gate despite zero displacement. [The corrected calculation](bounds209.py) keeps zero rational and checks that twice the difference from Gate equals the displacement in every branch.

Only the Gate minus Signs upper bound and Signs minus Flag lower bound changed on each grid. Their refined values are 2.0134177126980135 and 0.5555212627462394 millionths, respectively. The rounded panel, intervals and decisions are unchanged.

| Results | SHA-256 |
|---|---|
| [Before correction](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/b3a331403bbe9e850912aa349eb9bf20256bef52/research/adaptive_growth/209-mechanism/results.json) | `f5f2da3f05156491d674ea471fa88fe5470ce4c502af00c6b06117fc67b6df36` |
| [Corrected](results.json) | `f8b319c0bc51db9a1ea4be89d635895bace42dd73802805e60f64680effd5e67` |

## Reproduce

Use Python 3.12.3, NumPy 2.6.0 and python-flint 0.9.0 with assertions enabled. From this directory, check the 42 pinned public inputs and recompute the comparisons.

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
python3 -B gate.py | cmp pilot.txt -
python3 -B bounds209.py | cmp results.json -
python3 -B verify.py | cmp verify.txt -
```

The [complete replay](replay.sh) starts from the released inputs. It also uses g++ 13.3 with extended precision long double, Tectonic 0.17 and Poppler. Supply a fresh empty directory. Exact file comparisons target this environment.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```

A single-thread run from a clean export reproduced the controls, initial comparison, refined charges, score panel, bills, two audit reports, chart source and paper text. It took 62.18 seconds elapsed, 62.06 CPU seconds and about 183 MiB peak resident memory, including compilation and typesetting.
