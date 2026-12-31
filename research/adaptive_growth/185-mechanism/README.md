# Two tables and one sign test

[Paper](paper.pdf) · [Source](paper.tex) · [Issue #185](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/185) · [Frozen protocol](PROTOCOL.md) · [Executable tables](circuit.py) · [Bounds](bills.json) · [Independent checks](audit.txt)

**A fixed gate on two frozen weights captures between 43% and 97% of the available transfer gain.** The gate asks whether the signs agree. With a shared hidden sign it strictly beats the best decoder that selects its table by public score alone. The full old pair and score together still do better. With conditionally independent signs the gate loses, and the two unrestricted alternatives tie exactly.

| Optimal expected bill difference | Shared sign | Independent signs at the same score |
|---|---:|---:|
| Score minus Sign | 14.11 to 30.79 | −49.96 to −40.30 |
| Sign minus Pair | 1.05 to 18.54 | 40.30 to 49.96 |
| Score minus Pair | 23.03 to 41.47 | Exactly zero |

Units are **millionths per three visits**. Positive means the second class costs less. The bounds use the arithmetic assumptions on [page 9](paper.pdf#page=9). They leave open whether the gate retains a majority. This is a known-law calculation with no sampled data or prospective claim.

## Where the fixed gate fails

The public score sets the prior probability of a positive hidden sign. Under the exhibited shared Sign policy, opposite old weights of magnitude 0.2 lower that probability from 0.50 to 0.361. At score 0.95 the same weights leave it at 0.879. Sign always selects the negative table in both cases. Pair can change its choice. With independent signs the new probability stays at the score for every old fit.

Both [tables](paper.pdf#page=3) store the 16 interior points and four corners of the 6 × 6 grid. Add one point on each side, pairing a unit coordinate with magnitude 0.6 of matching sign in the positive table and opposite sign in the negative table. Under the bounds, any different deterministic contents cost more in **both** laws, even though the encoders need not be optimal. The [previous per-score comparison](../173-mechanism/README.md) did not force two common tables.

The old fit pays for two visits. New encoders see the public score and actual frozen pair, then their legal evidence. The gate alone selects a table. The third level and two bits select a message. In [circuit.py](circuit.py) the functions `message` and `decode` express stored levels in integer fifths and posterior means in real units. Each visit pays its prediction loss. Reservation is 0.600, two installations cost 0.004, decoding costs 0.001 and each optional clue costs 0.020. Purchase is disabled.

Direct table storage is 288 bits for Sign plus a sign comparison, 14,256 for Score and 513,216 for Pair at three bits per level. Sign stores zero selector bits. The shared examples for Score and Pair can use 288 bits plus 99 and 1,188 selector bits respectively. The encoder may precompute its public policy, including the old assignment prices and new priors. No reply or label persists. The bill omits offline search, storage and hardware latency. A fixed decoder can exploit a useful signal without physical growth.

## What the shared programs pay

| Fitted policy | Both old visits | New visit upper estimate | Total upper bound |
|---|---:|---:|---:|
| Score | 2.94538509 | 1.46542973 | 5.03015836 |
| Sign | 2.94539069 | 1.46540120 | 5.03013543 |
| Pair | 2.94538851 | 1.46539447 | 5.03012652 |

Each example pays 0.605 in common charges and 0.020 for the first clue at 71 of 99 scores. Totals include the additional 0.0000001 arithmetic allowance and round up. Sign spends about 5.6 millionths more than Score on the returning task and cuts the new upper estimate by about 28.5 millionths. This fitted comparison illustrates why a bound on the old encoder matters.

## What to check

1. [Equation (1)](paper.pdf#page=5) bounds **all** old assignments. For each of 36 codes integrate how much it could save against a reference price before maximizing over continuation lines. Pool the clue replies first. [Implementation](price.cpp) · [curves](bound.py) · [aggregation](sweep.py).
2. [dual.csv](dual.csv) records both first clue choices per upper-half score. Add 6.605 and the first clue fee to the price, deduct the 12 applicable penalties and the 0.000001 allowance. Each penalty already sums over an orbit. For Sign keep each pair of families common through reflection and averaging. [refine.csv](refine.csv) repeats 55 branches for the leading Sign pair at twice the boundary resolution. [The initial calculation](pilot.json) separated Sign from Pair by just 0.0055 millionths approximately. [Refinement](refine.py) raises that lower endpoint above 1.05.
3. [program.csv](program.csv) gives 1,800 feasible shared program rows. The 12 orbits are ordered by increasing larger magnitude, then signed relative smaller value. Each row gives the clue decision, two old assignment prices, integrated masses P and Q, moments U and V, and the new table. Reflect lower scores. [report.py](report.py) recovers the old and new bills. All examples ask first from 0.15 through 0.85 and skip the second clue. A central-knot check initially compared different label partitions at 0.67. The check now reflects the exact positive-table policy.
4. [Equation (2)](paper.pdf#page=7) and [control.py](control.py) bound the cost of changing old signs deliberately in the independent control. [result.py](result.py) checks the competing table contents and aggregates both laws. Rows and columns of each Sign matrix refer to positive and negative products respectively, in order positive table, negative table, magnitude 0.2, missing core.
5. [audit.py](audit.py) checks 8,450 rational fits including 866 ties. It independently prices every corner on a small mesh, enumerates the 36 old pairs at two scores and integrates all 24 messages at six induced priors. Local enumeration and a separate public calculation agree on the earlier counts of 126 weak and 112 residual mask sets. These checks do not establish floating-point accuracy everywhere.

## Reproduce

Use Python 3.12.3, NumPy 2.6.0 and python-flint 0.9.0 with assertions enabled. From this directory, check the 18 [pinned inputs](inputs.sha256) and recompute contrasts from the stored ledgers.

```sh
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c inputs.sha256
python3 -B result.py | cmp bills.json -
python3 -B audit.py
```

The complete replay also uses g++ 13.3 with extended precision long double, Tectonic 0.17 and Poppler. It uses the released [Gaussian knots](../161-mechanism/knots.txt) as inputs. Supply an empty output directory. Exact comparisons target the recorded environment.

```sh
out=$(mktemp -d)
bash replay.sh "$out"
```

The single-thread clean export reproduced all three ledgers, both reports, the audit and the paper text in 77.26 seconds elapsed, 76.73 CPU seconds and about 184 MiB peak resident memory. This includes typesetting.
