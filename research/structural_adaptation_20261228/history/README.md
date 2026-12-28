# When more labels help a neuron choose fewer inputs

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Protocol](PROTOCOL.md) · [Primary results](result.json) · [Every contrast](contrasts.csv) · [All deployments](accounts.csv) · [Issue #22](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/22)

**Keep the switched single input.** On 48 fresh paired drift deployments, giving the 25-gate policy eight extra labels per finished task with a successor improved its total score by 0.03066. The single input improved by 0.01110 on the same labels. It still beat the wider search by 0.01303. The study separates the value of more observations from the value of a larger set of structural actions. These are simulation results at illustrative prices.

## Decision

A chooses among three axes. W considers those axes and 22 multi-input alternatives. Both choose before current calibration and pay for every input read, flip, projection and extra label. Subscript 1 buys 792 scalar labels over 99 completed tasks. Subscript 0 buys none. Current calibration stays at eight labels, service at 256 requests per scored task. A positive difference favors the second policy. Each band spans three paired standard errors on either side of the mean, without a coverage guarantee.

| Required drift contrast | Mean bill difference | Band | Second policy wins / ties / losses |
|---|---:|---:|---:|
| A1 − W1 at equal evidence | −0.01303 | [−0.02255, −0.00351] | 10 / 0 / 38 |
| A0 − W1 against the original smaller policy | −0.00193 | [−0.01633, +0.01247] | 20 / 0 / 28 |
| W0 − W1 within the wider policy | +0.03066 | [+0.01673, +0.04459] | 42 / 0 / 6 |

All three lower endpoints had to be positive. The first upper endpoint is negative and defeats that claim. The second comparison is unresolved. Even at zero acquisition price its sample mean is −0.00111. In the first comparison the label price cancels. W1's mean prediction error was lower than A1's by 0.00309, with a band spanning zero. Extra reads, edits and projections cost 0.01612. The originally tuned update and shrinkage were locked from [#21](https://github.com/wenhaoquestion/information-driven-neural-growth/blob/6a67552749d0a5d50259769230bd957de8aadf28/research/structural_adaptation_20261228/mechanism/evidence/lock.json). This incremental bill excludes that earlier tuning.

- **Strongest falsifier.** Under independent resets, past labels cannot predict the next direction. W still saved 0.02863 with the purchase. The share of multi-input choices fell from 47.05% to 23.39%. Every multi-input gate has higher expected error than an axis here. Within-policy gains alone cannot establish transfer.
- **Controls.** On drift, the greedy axis G1 ignoring edits in planning but paying for them beat W1 by 0.01751. W1 beat the signed-mean control M1 by 0.06128. The fixed mirror F1 matched all predictions and cost 0.03243 more. This last advantage comes entirely from serving reads net of switching costs.
- **Budget sensitivity.** Four extra cubes per release let W4 beat A0 by 0.01762 on drift. Against A4 the mean saving was 0.00087 with a band spanning zero and 12 wins out of 48. G4 beat W4 by 0.00410 on average. This diagnostic cannot replace the primary test.
- **Next decision.** Test whether observable history identifies occasions worth purchasing labels or using extra inputs. Compare conditional purchase with always and never buying for both menus. Keep the same information and timing available to a cheap adaptive rival.

## Theoretical limit and its scope

For a normalized binary event on the three-sign cube, shrinkage s and independent reset probability r, the sharp uniform read-price threshold is (2s − s²)(5 − 6r)/24. At or above it, every policy choosing before calibration can be matched in expectation by one serving a single axis, counting squared error, reads and physical flips. With the registered prices this applies for r ≥ 35/48. Below the threshold, one noisy past cube can create a strict opportunity for majority on a positive-probability set. That opportunity can be rare.

The proof uses one shared random ordering to choose an axis on each proposed support. It permits simulating the original planner, holds observations fixed and excludes search and acquisition from the bound. It does not prove optimality of A or G. The protocol tests specific paid learners. The theorem is a separate analytical result. See the paper, sections 2 and 6, for the proof, assumptions, exact enumeration and comparison to primary sources on correlated sampling, switching, linear transfer and label allocation. No claim about field performance follows.

## Reproduce

Run here with Python 3.12, NumPy 2.3.5 and a writable scratch directory. The reference run used Python 3.12.3 on little-endian Linux. No downloads of study data or prior branch checkouts are needed. The scratch arrays regenerate from fixed seeds. Use a fresh output directory each time. The scoring stage checks both seals before generating service noise. This separation is procedural, without organizational blinding.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
tmp=$(mktemp -d)
python -B test_study.py
python -B study.py issue "$tmp/run"
cmp seal.json "$tmp/run/seal.json"
python -B study.py score "$tmp/run"
for name in accounts.csv contrasts.csv result.json; do
    cmp "$name" "$tmp/run/$name"
done
python -B audit.py "$tmp/run"
python -B figure.py > "$tmp/intervals.tex"
cmp intervals.tex "$tmp/intervals.tex"
```

Build the seven-page paper with Tectonic 0.17.0 using `tectonic --keep-logs -o "$tmp" paper.tex`. Its vector plot reads the checked-in [intervals](intervals.tex). PDF metadata can vary between builds. Compare extracted text and inspect the rendered pages. During figure development two unescaped braces caused Python syntax errors when running `python -B figure.py`. The corrected generator reproduces the plot. Neither error involved scoring or the frozen sources.

## Evidence trail

[Registration](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/67dbaaeb33d10272ec604f7ad6fb40be485ea92e) → [code lock](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/f42fa5fb03fff4bba9bb3e183a4076120fe2005a) → [pre-score seal](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/e624569b6b0b6e56f3ea4b701a8c6817fa7b9589) → [results](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/c416e12f01d48b12d50ae09301d678b71be1ef6c) → [author reconstruction](https://github.com/wenhaoquestion/information-driven-neural-growth/commit/bf11e5da8d608a2e89f2dc52884825bcf0ac328f).

[seal.json](seal.json) records source and array SHA-256 values. The 15 arms are in listed order, followed by seed, scored task and vertex where applicable. The two laws have separate arrays. [result.json](result.json) hashes the raw float64 service panels. In the CSV files, mse denotes mean squared error, free includes all work except the label fee, and bill includes that fee. The wide field counts tasks whose chosen code uses multiple inputs. F always pays three reads regardless of that count. The opportunity and gap fields concern expected prediction and reads under knowledge of yesterday's direction, as defined in the protocol. Break-even values are on free rows for purchase comparisons. A negative value excludes a positive sample mean saving at nonnegative prices on the same paths.

The scheduler's second calculation in [audit.py](audit.py) imports neither learner nor scorer. It reconstructs all 138,240 choices, compares the 1,105,920 vertex predictions, checks 1,440 accounts and 120 contrasts, and enumerates 127 binary partitions modulo complement and 49 support transitions under all six orders. Independent review belongs to the separate review role on the linked PR.
