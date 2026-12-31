# When should a bit change its meaning?

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Issue #221](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/221) · [Protocol](PROTOCOL.md) · [Results](bills.json) · [Score panel](panel.csv) · [Runnable selector](hybrid.py)

**A single Boolean function of the old weights cannot match the product sign plus a strength flag.** This holds even when the decoder knows the score and can change both tables at every score. Give the selector itself the score, and a one-bit answer can beat every score-independent bit. The rule changes on only 20 of 99 scores.

| Decoder | Input beyond the public score | Worst expected bill after optimization |
|---|---|---:|
| Gate | Product sign | 5.04356882 to 5.04357201 |
| Bit | Best common Boolean function of the ordered pair | 5.04356882 to 5.04357201 |
| Hybrid | Specified score-dependent bit, a separate diagnostic | 5.04356599 to 5.04356918 |
| Flag | Product sign and both magnitudes at least 0.6 | 5.04356499 to 5.04356918 |

The bill intervals overlap. A paired comparison over the same scores gives tighter bounds on differences. Savings are in millionths per episode of three visits.

| Change | Lower saving | Upper saving |
|---|---:|---:|
| Gate to Bit | 0 | 1.7570 |
| Gate to Flag | 2.3255 | 7.0144 |
| Bit to Flag | 0.8445 | 7.0144 |
| Bit to Hybrid | 0.8445 | 3.3376 |

The best common partition could still tie Gate. Hybrid may or may not match Flag. The strict savings concern optima under the [numerical assumptions](paper.pdf#page=9). Direct subtraction leaves the refined Flag example 0.347 millionths short of certifying that this particular program beats all common bits.

## The decision at the selector

The old weights must predict again. At a score of 0.64, weak opposite signs can favor a positive new sign while strong opposite signs favor a negative one. On scores 0.31–0.40 and 0.60–0.69, [Hybrid](hybrid.py) reports the score's favored sign when either magnitude is 0.2. Otherwise it reports the product sign. At every other score it always reports the product sign. This is **outside Bit** because computing the bit needs the score. The full two-bit Flag can implement it. A fresh choice of partition at every score is a relaxation and cannot establish feasibility for Bit.

Gate, Bit and Hybrid each have 198 tables of 24 entries, or 28,512 direct bits at three bits per scalar. Flag has 396 tables. Bit can use a 36-bit truth table. The examples share two 144-bit tables plus one six-bit cutoff for Gate or two for Flag and Hybrid. Sign, strength and score logic, the numerical encoding program and offline search are separate. The result is about access to information in a fixed design. No hardware cost or field advantage follows.

## What makes the comparison work

- **One uncertain law.** Nature fixes a hidden copy probability between one half and one. Each fixed program has affine risk. The [independent Pair floor](../197-mechanism/bills.json) exceeds an attainable Score bill at half copying. Every selector class can run that Score program. Thus each class can optimize at half copying. Keep the first weights unchanged on both old visits. The new encoder sees the full pair and score, with clues available only before each calibration. Both clue choices and the effect of the first assignment on subsequent priors enter the bounds. The common charges are 0.600 reserved, 0.002 per installation and 0.001 for decoding, plus 0.020 per clue.
- **One partition across scores.** [The first pass](first.json) uses the [corrected controls](../209-mechanism/results.json). The old assignment charges are invariant within 12 orbits. The floor is concave in their address counts, even with the label permutation needed at scores below 0.50. The aggregate floor is smallest at Gate among 2,048 complementary pairs of corners. Minimizing before averaging would instead give the Pair floor at the displayed precision. Neither statement identifies the true optimum.
- **One-code changes.** [Equation (5)](paper.pdf#page=6) uses the fact that both controls can imitate identical table contents. Different contents require a separate price. Treating Gate separately leaves 2,059 complementary vertex pairs, including 12 deviations of a single ordered code. The limiting one sends an extra member of the orbit of (1, 0.2) to the negative address. Its [score contributions](panel.txt) after refinement are +2.335191 and −1.490680 millionths. Negative terms must count. The [figure](paper.pdf#page=8) includes all 99 scores.
- **Exploratory resolution.** The registered lower bound was −0.008593 millionths, leaving a tie possible. The [refinement plan](REFINEMENT.md) kept the same lower charges, old reference lines, clue decisions, tables and selectors. Both feasible programs got finer encoders. [Policy rows](policy.csv) store all 12 orbits at the 50 upper scores, with separate Flag rows only where required. Low scores reflect the second coordinate. Costs come from the same unchanged program at all copy rates.

The paper compares [ordered binary-channel quantization](https://arxiv.org/pdf/1107.5637#page=4), [sequential quantization](https://arxiv.org/pdf/1901.01659#page=4) and [zero-error computation with side information](https://www.mdpi.com/1099-4300/26/4/338). Here the old fit determines the distribution of the symbol being summarized. Matching every table of an example would be more restrictive than competing on loss.

## Reproduce

From this directory use Python 3.12.3 and NumPy 2.6.0 with assertions enabled. The first two scripts aggregate the partition costs exactly on the decimal inputs before final output rounding. The third checks by expanding all 36 ordered codes, both labels and 254 relaxed pairs of table allocations for distinct contents.

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
python3 -B common.py | cmp first.json -
python3 -B bills.py | cmp bills.json -
python3 -B verify.py | cmp verify.txt -
```

The [full replay](replay.sh) also uses python-flint 0.9.0, g++ 13.3 with extended precision long double, Tectonic 0.17 with the standard bundle cached and Poppler. Use a fresh output directory. Byte comparisons target this environment.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```

[Enumeration](verify.txt) checks 256,608 message addresses and four fixed-program rates. A separate public calculation and the local enumeration agree on the 4,118 vertices after removing Gate and its complement. [Risk checks](risk.txt) include two full old grids, signed envelopes at all 720 new fits and twelve midpoint checks over all 24 legal actions. These diagnostics do not prove the integration allowances. The lower bills deduct one millionth and the feasible bills add 0.2 millionths. The [panel](panel.csv) rounds absolute bills to twelve decimal places and differences in millionths to nine.

A single-thread run from a clean export matched the 65 inputs, corrected controls, initial result, encoders, new bounds, panel, audits, chart source, paper text and links. It used 54.34 seconds elapsed, 49.13 CPU seconds and about 184 MiB peak resident memory including compilation and typesetting.
