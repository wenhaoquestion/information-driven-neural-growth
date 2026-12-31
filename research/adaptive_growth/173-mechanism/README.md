# What the frozen pair still tells the decoder

[Paper](paper.pdf) · [Source](paper.tex) · [Issue #173](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/173) · [Protocol](PROTOCOL.md) · [Per-score bounds](scores.csv) · [Bills](prices.json) · [Control](independent.json)

**When the tasks share a hidden sign, reading the frozen pair saves between 1.48 and 82 millionths of the expected three-visit bill.** This holds against the best score-dependent 24-entry tables with or without the fourth-slot option, under the [numerical assumptions](paper.pdf#page=10). When the two signs are independent given the same public score, the optima tie exactly.

The [previous comparison](../161-mechanism/README.md) withheld the score from both decoders. Reading the old weights then helped even with independent signs. Here both decoders receive the score, so the hidden sign is the only remaining link between tasks at a given score.

| Law | Saving from also reading the old pair | Saving from a purchase option at 0.201 |
|---|---:|---:|
| Shared sign | 1.48 to 82 | 0.0033 to 82 |
| Independent signs given the score | Exactly 0 | 2.20 to 2.69 |

Units are millionths per episode. The purchase bounds hold in either decoder class. For shared signs even the **combined** gain from indexing and purchase is below 82. The broad intervals leave the effect size uncertain.

## Why the old encoder cannot erase the result

**Score** commits a table for each score. **Pair** may also select by the actual frozen ordered pair. Both encoders see both inputs. After calibration, one new scalar and two bits select an entry. Unless buying, no other message is available.

Suppose the score is 0.50. Every Score table has a relative sign for which its coverage is weak. Pair can copy all old decisions and substitute a different table whenever the remaining sign probability favors that direction by the specified amount. The difficulty is that Score may change the old encoder to avoid those situations.

[Equations (3) and (4)](paper.pdf#page=5) charge for both responses. The proof bounds the Score bill **plus 450 times the saving from the substitution**. A concave function of the retained sign probability gives a lower bound on that sum. Erasing old evidence cannot drive its expectation below the value with full old evidence. Both visits still pay for the old predictions. At score 0.50 this transformed lower bound exceeds 5.1129. A legal Pair policy costs below 5.10837. Dividing the difference by 451 gives a strict advantage at this score. Pair can copy Score at every other score.

The full calculation gives positive lower bounds at all scores from 0.38 through 0.62. The remaining 74 lower bounds are zero. Equality there remains open. Subtracting separate global bill intervals failed to establish the result. They overlap by much more than the fitted policies differ.

## What to implement

Use the inner 4 × 4 grid and four corners. Fill one position on each outer side with magnitude 0.6 for the smaller coordinate. One reference table uses like signs for those four positions. The other uses opposite signs. In the fitted shared Pair program, select like signs when the posterior probability of a positive hidden sign given the score and old code exceeds one half. This rule can be precomputed before the episode. Both tables are used at each score. The fitted Score program uses just one of them per score.

For the like-sign table, fold the two posterior means to a larger magnitude b and smaller coordinate f measured relative to its sign. Pay 0.201 instead of 0.001 exactly when b exceeds 1.30 and −0.35 < f < −0.05. For opposite signs reflect f. Decode on boundary ties. The estimated purchases per million episodes are 60.84 for shared Score, 62.23 for shared Pair and 82.12 for either control using these reference tables. These are rates for the exhibited policies. [Section 7](paper.pdf#page=8) establishes optimal control tables for 87 scores and bounds the other twelve.

The prices include 0.600 reserved capacity, two installations at 0.002 each and 0.020 per requested clue. The actual old pair predicts twice. The two old slots stay occupied even at equality. Each uncompressed table costs 144 bits using three bits per level. Direct storage is 14,256 bits for Score and 513,216 for Pair. The fitted shared implementations use two distinct tables, 288 bits, plus selectors of 99 or 1,188 bits when grouping equivalent old codes. The scored objective does not charge offline table bits, computation or hardware latency. No retained reply, label or service feedback helps either decoder.

The shared competitors' gaps to their own unrestricted optima are below 0.00426. The independent control brackets have width below 0.000006. This known-law calculation uses deterministic integration and no sampled or prospective data.

## Check against the earlier information limits

The original 9,504-row policy ledger has SHA-256 `984d6210bd17f7bfa0b969d5d1aad5473869f25edf7eb5ace51ec2fc8ef4b616`. Rebuilding it before changing the decoder inputs reproduced [all eight original bill intervals](../161-mechanism/bills.json) and [the old purchase audit](../161-mechanism/audit.json). With the score withheld, the earlier independent-sign advantage was between 40 and 100 millionths, and the earlier shared-sign bounds included a tie. Neither earlier comparison is amended here.

The new shared program ledger has 4,752 rows with SHA-256 `c6eb73afb16f985c3198855caf53f600f6d39df70ffb72bbe3749a5788797946`. The replay builds both ledgers outside the evidence tree.

## Reproduce

The quick test uses the released Gaussian integrals. Run from this directory with Python 3.12.3, NumPy 2.6.0, python-flint 0.9.0 and assertions enabled.

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
python3 -B certificate.py
python3 -B audit173.py
python3 -B receipt.py
```

- [Certificate](certificate.py) verifies the polygon and the simple 0.50 witness in both purchase regimes. The choice of polygon and multiplier followed exploratory searches. Every segment must pass against unrestricted competitors.
- [Second check](audit173.py) uses fractions on the published decimals and a dynamic program over labeled sides and individual core points. It checks all 211 active intervals, brackets the decisive old integrals on observation boxes, and enumerates 25,921 folded fits including 91 ties. A separate public replication of the earlier purchase region agreed with this enumeration. The exact decimal check inherits the original Gaussian integration assumptions.
- [Receipt check](receipt.py) reconciles 198 score rows. In [scores.csv](scores.csv), the two force columns bound the transformed bill for each possible weak direction. Use their minimum, subtract the Pair upper bound, divide by 451 and truncate below at zero.
- The full rebuild first reruns [the released study](../161-mechanism/replay.sh) under its original information limits. [Fit](fit.py) then reprices the original old policies and their reflections and tries another old assignment. [Comparison](compare.py) recalculates posterior probabilities, bills and purchases. [Control](independent.py) cancels common decisions where the optimal tables are known.

Install the earlier study's pinned inputs at their repository locations. The complete replay also uses g++ 13.3 with extended precision long double, Tectonic 0.17 and Poppler. Supply an empty output directory. Exact file comparisons target this environment.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```

A single-thread clean export matched the numerical files, both ledger digests and the extracted text of both papers. The complete replay including the preceding study took 174.61 seconds elapsed, 134.26 CPU seconds and about 184 MiB peak resident memory. These measure offline computation and typesetting.
