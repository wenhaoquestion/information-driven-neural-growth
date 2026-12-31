# Twenty-four messages and a returning task

[Paper](paper.pdf) · [Source](paper.tex) · [Issue #161](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/161) · [Frozen protocol](PROTOCOL.md) · [Bills](bills.json) · [Purchase audit](audit.json)

**Buying a fourth slot at 0.201 strictly lowers expected cost in both decoder classes, under the numerical assumptions in [Section 9](paper.pdf#page=10).** This holds with shared or conditionally independent hidden signs, even after both old visits, clues, encoders and tables are reoptimized. The average gain can be very small.

**Indexing helps even in the independent-sign control.** Each encoder already knows the public score and the old prediction. Only the indexed decoder sees the prediction, which carries information about that score. A gain need not demonstrate transfer of the hidden sign.

## What the bounds settle

All savings below are differences of optimal expected bills in **millionths per episode**. Buying is optional after calibration. The indexing bounds hold both with and without that option.

| Sign law | Gain from indexing | Gain from buying with Universal | Gain from buying with Indexed |
|---|---:|---:|---:|
| Shared | [0, 160] | [0.0033, 160] | [0.0033, 160] |
| Independent at the same score | [40, 100] | [2.136, 2.154] | [0.0033, 160] |

The **combined** gain from indexing and purchase is at most 160 millionths in either law. For shared signs the exhibited indexed program beats the fitted universal program by over 70 millionths, but a universal optimum could still tie the indexed optimum. The [full bills](paper.pdf#page=8) bound each program's gap to the best legal competitor by 0.00431 for shared signs and 0.000054 for independent signs. The shared lower bound reveals old evidence for free. Closing that gap requires tighter control of what the old pair can communicate while it must still predict twice.

## Why buy when 24 entries can prevent every purchase?

Fill the inner 4 × 4 points and all four corners of the 6 × 6 output grid. On each outer side add one point. Its smaller coordinate has the same sign as the unit coordinate in the following examples.

- **Add 0.2 in magnitude.** The worst loss relative to a fresh pair is 0.16. The buyer always ties. This strategy avoids buying at a cost in average prediction quality.
- **Add 0.6 in magnitude.** This is an optimal universal table in the independent control. Buy if the larger absolute posterior mean exceeds 1.3 and the other mean, measured relative to the larger one's sign, lies strictly between −0.35 and −0.05. Decode on ties. About 78 episodes per million qualify.
- **Use the old product sign.** The indexed program uses the second table for equal old signs. For opposite signs it reverses the relative sign of all four side points and reflects the purchase interval.

[Section 5](paper.pdf#page=6) bounds all 24-entry tables. An uncovered corner or side has a costly open region. Tables meeting a necessary coverage condition can instead be compared with a mixture of the two signed tables. The remaining uncertainty about the hidden sign guarantees a strictly positive average improvement. This argument keeps the upstream policy fixed for each comparison and applies to every optimizing sequence. The [earlier 0.161 cutoff](../150-mechanism/README.md) used a different route menu and separate scores.

### Resources and scope

Two old slots stay occupied. The new message uses the third slot and two bits. Buying replaces that message with two fresh slots. Pay 0.600 reserved, 0.004 for both installations, 0.020 per clue and either 0.001 decoding or 0.201 buying. A direct decoder needs 144 bits per table with three bits per level, up to 5,184 bits for 36 independent tables. Our indexed example uses 288 bits and a product-sign test. No table-bit fee enters the bill.

The constructed encoder can precompute 99 old clue decisions and two conditional costs plus a new prior for each of 99 × 12 score and old-pair classes. The latter can be recomputed from the public policy. No realized label or reply persists. All classes have the same evidence. The finite search groups sign and exchange symmetries only for feasible encoders. The lower comparison permits arbitrary assignments, mixtures and precommitted tables. The calculation uses the registered Gaussian law, with no sampling seeds, empirical data or prospective claims.

## Reproduce

From this directory with the four [pinned public inputs](PROTOCOL.md) in place, use Python 3.12.3 with assertions enabled, NumPy 2.6.0, python-flint 0.9.0 and g++ 13.3 with extended precision long double.

```sh
set -euo pipefail
out=$(mktemp -d)
g++ -std=c++17 -O3 -shared -fPIC cells.cpp -o "$out/cells.so"
python3 -B verify.py "$out/cells.so"
```

The [quick replay](verify.py) uses [stored conditional lines](knots.txt), recomputes the defect bounds and the universal control, and checks the reported separation against the feasible bills. [Integer enumeration](check.py) verifies 24,642 fits including 328 purchase ties. A separate public arithmetic replication and the local enumeration both recover 0.680 versus 0.520 before fees at means (2, 0) with two old +0.6 weights in the earlier menu. This gives the earlier 0.161 conditional threshold.

For a clean rebuild also use Tectonic 0.17 and Poppler. Use a new empty output directory. Exact byte checks target the recorded environment. Other floating-point environments may change final digits.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```

- [Integration](cells.cpp) and [axis checks](bounds.py) regenerate 233 prior knots from 0.5 to 1. Each line of `knots.txt` gives the prior, five pairs of conditional costs (full, negative table without and with buying, positive table without and with buying), two purchase masses, the full-grid chord gap, eight singleton charges and two blocks of 16 side-mask charges. Masks use bits 1, 2, 4, 8 in ascending order of the signed interior levels. The first block omits purchase.
- [Table bounds](certify.py) price missing core points and the remaining 112 competing side allocations in the independent control. An early pilot reflected prior columns without swapping the two tables and spuriously erased the control contrast. The corrected checks require reflection symmetry and a strict table difference at prior 0.75.
- [Policy search](policies.py) and [billing](build.py) regenerate the 9,504-row ledger. Its SHA-256 is `984d6210bd17f7bfa0b969d5d1aad5473869f25edf7eb5ace51ec2fc8ef4b616`. The three digits in the JSON keys mean shared signs, indexed decoding and buying, in order. `new_with_increment` includes the extra 0.200 when buying. The 0.001 common decoding component is in the fixed charges. Old visit loss is charged twice.
- [Independent integration](audit.py) checks the actual buyer programs by transforming to posterior means. In each row of [the audit](audit.json), the two quadrature estimates give purchase mass and net savings at fixed upstream decisions. Only the independent universal control has a proof equating those savings with the fully reoptimized comparison.

A single-thread clean export regenerated the knot file and both JSON files byte for byte, matched the ledger digest and reproduced the extracted PDF text. It took 101.54 seconds elapsed and 83.74 CPU seconds, with peak resident memory about 184 MiB. These are offline search, verification and typesetting costs. No device latency was measured.
