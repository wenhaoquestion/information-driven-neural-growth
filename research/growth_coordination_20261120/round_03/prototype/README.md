# Fresh split searches on mature leaves

**Recommendation for the research lead.** Advance recurring epoch search to the chronological transfer comparison. On an unannounced, sustained interaction, it beat the lifetime detector on all 24 seeds at each of two commissioning ages, saving 131.23 and 227.62 cumulative nats over 3,072 deployment forecasts. It also beat resetting the search only at commissioning, by 100.23 and 101.82 nats. Keep frozen routing and updating FTRL as deployment references. Recurring search detected a transient interaction just as quickly, but the loss after withdrawal exceeded the gains during the pulse.

The reusable entry point is `make_policy(warm_tree, mode)` with modes `lifetime`, `reset_once` and `epoch`. All three use the original hard-tree update, retained-parent gates and shared-prior forecaster. The caller supplies the same pre-update base probability, bits and eventual label to each policy. [API and commissioning example](API.md) · [Implementation](epoch.py)

## Full-deployment prediction

The pre-scoring protocol fixed 24 fresh seeds, two warm ages, the full deployment horizon, an unannounced onset at visit 902 and a 384-visit transient pulse. The learner saw the pre-label FTRL forecast and one XOR candidate. The synthetic outcome law used that evolving base plus a representable ±1 log-odds interaction during the active period. Under the null, conditional risk equaled the current base. Each warm age has its own initial FTRL state. Comparisons pair arms within age and seed. [Locked protocol](PROTOCOL.md) · [Runner](study.py)

Each cell below is **mean cumulative natural log loss per 3,072-visit deployment**. Within each detector entry the first number is the hard component and the second is the shared-prior forecast served. Frozen routing continued to update its calibration. Its totals matched FTRL at the displayed precision.

| Warm labels | Regime | FTRL | Frozen | Lifetime hard / shared | Reset-once hard / shared | Epoch hard / shared |
|---:|---|---:|---:|---:|---:|---:|
| 256 | Sustained | 2088.137 | 2088.137 | 1993.414 / 1994.107 | 1962.415 / 1963.109 | 1862.183 / 1862.876 |
| 256 | Transient | 2038.359 | 2038.359 | 2038.359 / 2038.359 | 2038.359 / 2038.359 | 2049.754 / 2039.052 |
| 256 | Null | 2004.176 | 2004.176 | 2004.176 / 2004.176 | 2004.176 / 2004.176 | 2004.176 / 2004.176 |
| 2,048 | Sustained | 2115.689 | 2115.689 | 2115.689 / 2115.689 | 1989.196 / 1989.889 | 1887.374 / 1888.067 |
| 2,048 | Transient | 2091.755 | 2091.755 | 2091.755 / 2091.755 | 2092.076 / 2091.783 | 2103.251 / 2092.448 |
| 2,048 | Null | 2085.561 | 2085.561 | 2085.561 / 2085.561 | 2085.561 / 2085.561 | 2085.561 / 2085.561 |

The paired differences below subtract each reference's cumulative loss from epoch shared-prior loss. Brackets give approximate 95% intervals across seeds.

| Warm labels | Regime | Epoch − lifetime shared | Epoch − reset-once shared | Epoch − frozen | Epoch − FTRL |
|---:|---|---:|---:|---:|---:|
| 256 | Sustained | −131.23 [−138.29, −124.17] | −100.23 [−107.29, −93.17] | −225.26 | −225.26 |
| 2,048 | Sustained | −227.62 [−235.19, −220.06] | −101.82 [−109.48, −94.17] | −227.62 | −227.62 |
| 256 | Transient | +0.69313 | +0.69313 | +0.69313 | +0.69313 |
| 2,048 | Transient | +0.69313 | +0.66427 | +0.69313 | +0.69313 |
| Both ages, separately | Null | 0 | 0 | 0 | 0 |

At warm age 256, the epoch shared-prior policy saved 27.84 nats against FTRL during the pulse and lost 28.53 after it ended. At age 2,048 the corresponding amounts were 28.63 saved and 29.33 lost. The hard epoch components finished 11.40 and 11.50 nats worse than frozen on those transient paths. With a single possible promotion, the retained-parent forecast and the equal-weight hard/frozen mixture have the same likelihood. The shared prior over frozen, hard and local therefore also equals this two-way mixture on each deployment prefix, yielding the one-bit upper bound against the better full-path component. [All paired intervals, phase losses, events and per-seed costs](results.json)

## Opening times and misses

Before onset the unsplit root had 1,157 or 2,949 observations. Visit 902 fell inside epoch 4, which ended at visit 920. Every epoch detection occurred in the fifth bank, starting at visit 921. Neither the split search nor the serving policy received a reset at the true change. Delay counts include the triggering label. The new child first contributes a forecast on the following visit.

| Warm labels | Regime | Lifetime openings / 24, median delay | Reset-once openings / 24, median delay | Epoch openings / 24, median delay |
|---:|---|---:|---:|---:|
| 256 | Sustained | 24, 1,204.5 | 24, 934.5 | 24, 99.5 |
| 2,048 | Sustained | 0 | 24, 932 | 24, 102 |
| 256 | Transient | 0 | 0 | 24, 99.5 |
| 2,048 | Transient | 0 | 1, 399 (after withdrawal) | 24, 102 |
| Both ages, separately | Null | 0 | 0 | 0 |

All transient epoch openings occurred before the pulse ended. At age 2,048 the single reset-once transient opening was 15 visits late. No detector opened prematurely before onset. On the null, the three detectors' served forecasts tied on every seed at each age. These are 24 matched paths per setting. The two ages share random draws.

![Cumulative fraction of 24 seeds with a post-onset split. Recurring epochs detect all sustained and transient changes. At the older age, lifetime search misses all sustained changes.](detection.png)

## Implementation checks and cost

Each expiry clears only the active leaf's candidate likelihoods, counts, common grid and search age. The served parent keeps learning through the boundary. The original search sees the endpoint label before the reset decision. A successful split initializes its children from the two winning shadows in that epoch. Six deterministic tests cover clone isolation, changing bases, separate sibling clocks, search stopping at the cap, the summed epoch error allocation and stable array storage across eight successive expiries. One fixture promotes on the **217th and last visit of epoch 2** and independently reconstructs child and retained-parent weights. See the API notes for the address allocation and the separate warm-up error budget. [Unit tests](test_epoch.py) · [Check receipt](unit_checks.json) · [Error and memory accounting](API.md)

The independent audit implemented the FTRL update and synthetic labels separately, found each eligible threshold crossing from prefix likelihoods, and reconstructed child, parent and policy losses. Across all 144 deployments and 11 forecast paths, the largest cumulative-loss discrepancy over all prefixes was **1.94 × 10⁻¹¹ nats** (rounded up). Every recorded event, epoch, reset count and numeric footprint matched. [Independent audit](audit.py) · [Verification receipt](audit.json)

All detector policies performed **3,072 candidate-side updates** per stream. Each row adds five shadow scores, 33 common-grid scores and one selected-side count. Frozen routing performed zero searches. The same FTRL baseline used 9,216 coordinate updates per stream. Epoch and reset-once cleared one warm bank at commissioning. Recurring search averaged 12 subsequent bank expiries on changed streams and nine on null streams. At one candidate, each clearance writes 360 bytes of array payload plus a visit counter.

Each hard component needed 3,072 calibrator forecast/update pairs. The epoch shared-prior forecasts averaged 5,135.8 and 5,135.4 pairs on changed streams at the two ages, including roughly 2,064 extra parent predictions and updates. On the null all shared policies used 3,072 pairs. A hard tree with one unsplit leaf used 408 bytes of counted arrays, including the candidate index. The shared-prior policy used 424 numeric bytes before opening and 872 after one promotion. Epoch search retained one active bank per leaf plus a current epoch ordinal. These byte totals exclude the FTRL state, Python objects, variable-width counters, events and temporary allocations.

On the W = 2,048 sustained stream for seed 73200, median forecast-plus-update wall time was **26.80 μs per row** for epoch shared-prior, 25.24 for reset-once, 23.37 for lifetime and 7.47 for frozen routing. On its matched null stream the medians were 23.20, 23.71, 23.52 and 7.55 μs. Each arm ran in four rotated orders on this host using pre-generated bases, bits and labels. Timings exclude FTRL, cloning and loss scoring. The seed's epoch detector opened earlier and thus served more parent predictions on the sustained stream. [Benchmark](benchmark_timing.py) · [Raw timings, arm checks and environment](timing.json)

The experiment uses one representable interaction, two warm histories and one fixed change phase. A short signal that straddles an epoch boundary can divide its evidence between two banks. A gain on the seeded sustained paths supports testing the mechanism on changing streams. Its net value depends on signal duration, interactions available to the search, and the cost of maintaining the extra predictors.

## Reproduce

Run from the project root using the NumPy-enabled environment. Matplotlib is used for the detection figure.

```sh
work=research/growth_coordination_20261120/round_03/prototype
.venv/bin/python -B "$work/test_epoch.py" --receipt
.venv/bin/python -B "$work/study.py"
.venv/bin/python -B "$work/audit.py"
.venv/bin/python -B "$work/benchmark_timing.py"
.venv/bin/python -B "$work/plot_detection.py"
```
