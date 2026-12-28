# Which inputs should a neuron keep before learning a new task?

[Paper](paper.pdf) · [LaTeX](paper.tex) · [Protocol](PROTOCOL.md) · [Paired data](evidence/paired.csv) · [All contrasts](evidence/summary.json) · [Exploratory diagnosis](DIAGNOSTIC.md) · [Issue #13](https://github.com/wenhaoquestion/information-driven-neural-growth/issues/13)

**Keep the second moment. Prefer a single selectable input on this simulation.** When polarity changes, averaging signed updates can hide a useful feature. If a new task will supply calibration labels after wiring, track squared calibration fits instead. Change connections only when predicted improvement covers reads and edits. In the registered comparison, this beat seven fixed-wiring controls under a stipulated cost schedule. A three-coordinate search through one addressable input beat the 25-gate search on every priced primary pair. Repricing that simple rule with physical edits still favors it on average, an exploratory result.

## What is established

The paper proves a one-task risk identity for balanced calibration and characterizes a minimum menu of bits via a convex hull for each exact support. On three inputs only 25 directions can be necessary even with nonmonotone support fees. The exhaustive test checks all 127 nontrivial complementary pairs, including biased bits. The minimality claim concerns population value before calibration. It gives no finite-sample guarantee for searching those directions. A fixed threshold neuron with all weights nonzero reproduces the chosen gate exactly on the cube.

The experiment concerns a noisy scalar regression task changing every 256 service calls. Each learner sees eight labeled calibration points at each of four warm and 96 scored tasks. Decisions use only permitted prefixes, with no service labels. The 48 independent primary seeds share no examples with tuning. Each has 24,576 requests. All 1,179,648 primary requests per method were scored. Tuning used eight separate seeds. The six settings are fresh simulations with synthetic chronology and no field observations. No original study or unpublished assessment is used.

## Primary drift result and costs

Means over 48 deployments. Lower loss and lower J are better. R is mean serving inputs per request, E physical flips and P eight-point fits per deployment. Tune includes all trials amortized over 48 deployments. CPU is process milliseconds for all tuning / all six confirmation laws, using batched simulation, from [tune](evidence/tuning_cpu.json) and [issue](evidence/issue_cpu.json). It excludes simulation data generation, scoring and file I/O. These are single observations on a shared host. Serving uses each distinct vertex once in the simulator. Nominal charges assume 256 requests per task even during tuning. Actual memory traffic, dispatch, hardware energy and wall-time savings were not measured.

| Method | MSE | R | E | P | Before tuning | Tune | J | CPU ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wire | 1.3970 | 1.617 | 25.40 | 2500 | 1.4506 | .1283 | 1.5788 | 19.6 / 24.4 |
| zero | 2.0000 | 0 | 0 | 0 | 2.0000 | 0 | 2.0000 | 0.2 / 2.2 |
| one | 1.7086 | 1 | 0 | 108 | 1.7337 | .0335 | 1.7672 | 5.7 / 6.1 |
| pair | 1.5438 | 2 | 0 | 404 | 1.5942 | .1008 | 1.6951 | 11.3 / 9.3 |
| dense | 1.4172 | 3 | 0 | 2500 | 1.4948 | .1552 | 1.6500 | 16.4 / 22.7 |
| restart | 1.4902 | 3 | 0 | 2400 | 1.5677 | .1033 | 1.6710 | 8.6 / 18.2 |
| table | 1.5677 | 3 | 0 | 12192 | 1.6554 | .1169 | 1.7723 | 20.1 / 69.9 |
| mean | 1.5462 | 1.875 | 32.83 | 2500 | 1.6093 | .1356 | 1.7449 | 19.4 / 23.0 |
| mirror | 1.3970 | 3 | 0 | 2500 | 1.4746 | .1552 | 1.6298 | 19.2 / 22.8 |
| indexed | 1.3970 | 1.617 | 0 | 2500 | 1.4400 | .0933 | 1.5333 | 19.1 / 23.1 |
| axis | 1.3808 | 1 | 0 | 300 | 1.4061 | .0506 | 1.4568 | 10.1 / 7.8 |

Against the identical-prediction mirror, the saving was 0.05093 ± 0.00345. Against the signed-mean ablation it was 0.16609 ± 0.03091. Against axis it was **−0.12208 ± 0.01352**. Bands use three standard errors of paired seed differences conditional on the tuning lock. Axis also won on unpriced MSE by 0.01613 on average, winning 35 of 48 raw pairs. The physical selector diagnostic preserves a 0.08760 mean saving for axis after charging every edit including tuning. The exact equivalence check and the two address models delimit the structural claim.

The fixed-wiring decision failed on four secondary settings. Stationary favored one (1.4366 versus 1.5173), rapid resets favored restart (1.6729 versus 1.9914), null favored zero (1.0010 versus 1.2824) and parity favored the fixed table (1.7238 versus 2.0565). The decision passed on stable-polarity drift. Hyperparameters remained locked throughout. On pure noise wire still used three inputs on 2,516 of 4,608 tasks. It has no abstention gate.

## Reproduce

From the repository root, use Python 3.12 with NumPy 2.3.5 on little-endian Linux. The first check needs only the standard library.

```sh
cd research/structural_adaptation_20261228/mechanism
python -B audit.py
```

Expect 3,168 scores verified, mirror minus wire +0.050929 and axis minus wire −0.122077. For a full replay use a fresh scratch directory. The three stages refuse to overwrite their receipts. The source files and input arrays are hashed. No external data, network or assessors are needed.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -v
out="$(mktemp -d)/panel"
python -B experiment.py tune "$out"
python -B experiment.py issue "$out"
python -B experiment.py score "$out"
for name in tuning.csv lock.json seal.json paired.csv summary.json receipt.json; do
    cmp "evidence/$name" "$out/$name"
done
python -B audit.py "$out" > "$out/check.txt"
cmp diagnostic.txt "$out/check.txt"
python -B figure.py > "$out/intervals.tex"
cmp intervals.tex "$out/intervals.tex"
```

Run `tectonic --keep-logs -o "$out" paper.tex` to rebuild the paper with Tectonic 0.17.0. The PDF embeds build metadata. Timings and PDF bytes are excluded from the deterministic comparison. Original predictions occupy about 22 MB on scratch and regenerate from code, seeds and the [seal](evidence/seal.json). No private paths or payloads are needed. Compare the [receipt](evidence/receipt.json) and [diagnostic output](diagnostic.txt).

## Position and custody

The paper links primary work on transfer, indirect quantization, threshold functions and 2026 growth experiments with section and table references. The specific claim here is the minimal set of standardized first moments for a subsequent noisy refit with arbitrary support fees, paired with exact fixed-neuron emulation and costed replay. We make no priority claim for moment-based learning, generic threshold enumeration or dynamic sparsity.

[Project Phase 6](../../../phases/phase6/manuscript/main.tex) tested scheduled growth against fixed width and random growth. The historical rule beat fixed width on 118 of 256 seeds despite the favorable mean. [Round 11](../../growth_coordination_20261120/round_11/SYNTHESIS.md) showed a simpler pair could beat a new factor, and [Round 14](../../growth_coordination_20261120/round_14/SYNTHESIS.md) tested mutable interactions against protected and fixed alternatives. Here we preserve one hidden bit, let the decoder relearn after the structural choice and compare predictions pointwise with a continuously programmable fixed architecture.

Protocol `a68f1dd5`, implementation `0fd47fd2`, tuning and full panel commitments `21689759`, scores `3e311c0d`, exploratory audit `6993952e`. The issuer and scorer are separate stages in a reproducible simulation. There is no claim of enforced blinding or a prospective deployment. All checks described here are writer checks. Independent review remains with the designated checker.
