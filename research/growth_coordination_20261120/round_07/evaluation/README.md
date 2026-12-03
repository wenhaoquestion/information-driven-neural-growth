# Real deployments with intermittent specialist search

The intermittent schedule reduced both work and loss on Jersey City. On I-94 and Beijing it traded a small increase in cumulative loss for fewer probes. The Italian schedules were identical on every row. Each probe pair below is one actual challenger forecast and its reached-side update; every row is part of the same four-stream exploratory benchmark.

| Deployment | Hours | Dense probe pairs | Square probe pairs | Pairs saved | Square − dense loss, nats | Nats per saved pair |
|---|---:|---:|---:|---:|---:|---:|
| I-94 traffic | 23,084 | 21,868 | 18,424 | 3,444 | +0.478138 | +0.000139 |
| Beijing PM2.5 | 39,724 | 37,612 | 24,736 | 12,876 | +7.612808 | +0.000591 |
| Jersey City trips | 17,516 | 16,812 | 13,926 | 2,886 | −0.459769 | −0.000159 |
| Italian CO | 4,414 | 3,786 | 3,786 | 0 | 0 exactly | Undefined |

Beijing illustrates the interaction with ensemble weighting. When both schedules reset on admission, square search saved **0.846328 nats** with the same 12,876 avoided probe pairs. Under the primary fixed-share transition it cost 7.612808 nats. The append-once dense and square policies made identical forecasts on each deployment; on I-94 square avoided 56 visits to an unfinished challenger window. [All losses, timings, acquisition histories and monthly comparisons](RESULTS.md)

This comparison asks how much loss a change in search frequency saves or costs per challenger forecast/update pair avoided. The same 45-feature dictionary, FTRL baseline and warm routing tree serve all policies on each of four reused public streams. The challenger stays outside the prediction mixture until it is admitted. [Registered protocol](PROTOCOL.md) · [Scoring lock](implementation_lock.json)

### The two search schedules

Each warm route owns its own visit counter. In one sweep, features 0 through 44 each receive a 64-visit window. Dense search starts a new sweep every 2,880 visits. Square search starts sweeps at local visits 1, 2,881, 11,521, 25,921 and so on. A resident feature's window is skipped. Outside a search window, the three resident specialists and the common calibration continue to learn. The primary pair preserves survivor weights with 5% fixed share at actual reviews. Separate paired policies reset on successful replacement, or permanently append the first successful challenger and stop searching that route. Before the scoring run the prototype clarified that resident block scores within 10⁻¹² nat of the minimum count as ties, with the first such slot selected. [Model interface](INTERFACE.md) · [Numerical clarification](registration/NUMERICAL_TIES.md)

Under both schedules the first two sweeps are adjacent. No schedule difference is possible on a route's first 5,760 visits. The evaluator tests equal probabilities, residents, probes and events at every such visit. It also reconstructs windows across month boundaries, partial probes, previously evicted specialists and actual search termination. An Italian CO calendar year alone is longer than 5,760 hours, but each eligible observation belongs to just one warm leaf. All six Italian CO routes in this deployment are inside the common prefix. [Exposure from prior route counts](../checks/schedule_exposure.md)

### Interpreting costs

A candidate pair means one reached specialist forecast using five offsets and one update to its observed side. An evaluated shadow uses one pair. An idle slot uses zero. For the primary pair both banks always serve three specialists, so the shadow-pair saving equals the total candidate-pair saving. A positive loss difference means square search costs accuracy. The signed ratio divides that difference by the realized saving when positive. It is undefined for zero savings and gives no price to latency or memory.

The four-bit additive comparator uses one joint logistic correction, four selected feature identities and five updated coefficients. The original vectorized full bank evaluates 45 reached candidate sides. The evaluator times direct fixed heads and corresponding fixed heads implemented with the exact same instrumented class as the scheduled banks. All receive the same pre-update numeric inputs. Reported times exclude source parsing, common feature construction, output logging and audit computations. Forecast and update are timed separately over three rotated model orders. Commissioning, shared warming, FTRL and persistent numeric storage are reported alongside head-call times. All 45 input predicates are already materialized, including on idle visits.

Hourly public records do not identify true latent feature changes. Admission times, visits since the first actual probe, repeat acquisitions, evictions and later visits to the admitted route are observable. The synthetic study in the neighboring prototype directory has known changes and answers a different delay question.

## Reproduction

From the project root, use the existing environment:

```sh
.venv/bin/python -B -m unittest discover -s research/growth_coordination_20261120/round_07/evaluation -p 'test_*.py'
.venv/bin/python -B research/growth_coordination_20261120/round_07/evaluation/run.py --output-dir /tmp/growth-r07-replay
.venv/bin/python -B research/growth_coordination_20261120/round_07/evaluation/verify.py
```

The replay checks all frozen input and code hashes. Round six's preserved Italian hourly bundle can substitute for the temporary ZIP in the replay. The verifier examines the official local artifacts. The compressed ledger for each stream includes every issued probability, local visit, ordered resident roster, scheduled and physically evaluated probe, review and membership change. Real timestamps, source cutoffs, output hashes and the per-arm work totals are durable. A separate timing file preserves all three raw passes. [Full results](RESULTS.md) · [Numeric results](results.json) · [Timings](timing.json) · [Independent verification](verification.json)
