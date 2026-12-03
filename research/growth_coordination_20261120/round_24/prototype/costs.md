# Bank, search and confirmation costs

A common bank issued once per physical stream. The table shows means across all 24 delayed interaction seeds. The standalone column adds the measured bank construction, issue and first-release calls to each residual’s own calls. The bank row is the full native bank workload. The other historical controls start from the fixed exogenous base.

| Policy | Structural census | Penalized global / stump / pair fits | Historical offset losses | Forward role-loss slots | Own model ms | Standalone ms |
|---|---:|---:|---:|---:|---:|---:|
| Direct pair | 663.0 | 8.5 / 102.0 / 591.5 | 82,955 | 19,648 | 200.13 | 368.62 |
| Staged | 225.5 | 17.9 / 216.0 / 30.7 | 82,955 | 18,376 | 104.02 | 272.51 |
| Bare bank | 0.0 | 0.0 / 0.0 / 0.0 | 0 | 0 | 168.49 | 168.49 |
| Global refit | 0.0 | 39.0 / 0.0 / 0.0 | 82,955 | 14,762 | 64.70 | 233.20 |
| Immediate fixed pair | 2,574.0 | 0.0 / 0.0 / 2574.0 | 82,955 | 0 | 642.57 | 811.06 |
| Immediate fixed stump | 468.0 | 0.0 / 468.0 / 0.0 | 82,955 | 0 | 130.28 | 298.77 |

The structural census counts examined topologies, including ineligible candidates. Each eligible historical fit can evaluate several leaves, 11 offsets per leaf and many physical rows. The same precomputed per-row offset losses can support multiple topology fits. The archived counters record this reuse, selection from refitted leaves, actual nominee and nested roles, prospective waits and terminal settlement. The native bank issues 16,355,328 expert-hour forecast equivalents per stream on the scored window and stores four 1,331-element recent expert-loss vectors.
Across warm and scored feedback the bank priced 14,295,938 expert-reading equivalents per delayed interaction seed. Serving the bank and all five residuals together consumed 1,310.20 ms per seed in measured model calls, which includes the common bank once.

## Historical alternatives

Original native candidate counts include commissioning, refits, splits and merges when applicable. The constant calendar and direct rates price their supplied or estimated marginal without enumerating candidates. The known-law oracle serves as an assessment reference.

| Policy | Ranked candidate functions | Candidate-row evaluations | Known A readings | Native call ms | Peak retained numeric bytes |
|---|---:|---:|---:|---:|---:|
| Prior guarded tree | 24,682.2 | 4,838,721 | 10,740.8 | 123.52 | 87,808 |
| Prior unguarded tree | 24,282.7 | 4,761,375 | 10,740.8 | 111.31 | 87,808 |
| Prior immediate tree | 61,735.2 | 12,209,305 | 10,740.8 | 180.70 | 87,808 |
| Prior refitted root | 631.6 | 136,465 | 10,740.8 | 99.54 | 87,808 |
| Constant calendar | 0.0 | 0 | 10,740.8 | 36.25 | 5,120 |
| Pooled A rate | 0.0 | 0 | 10,740.8 | 11.36 | 16 |
| Four-release A rate | 0.0 | 0 | 10,740.8 | 9.70 | 96 |

## Residual buffers and terminal work

Each size is the maximum over the 24 paths of a model-reported numerical buffer or returned ranking record. The standalone retained column adds the peak retained residual buffers to the bank peak. The two component peaks can occur on different issues. Terminal call time uses the mean per stream over all final due releases.

| Policy | Peak retained bytes | Standalone retained bytes | Fit workspace bytes | Returned ranking bytes | Terminal release µs per stream, including bank |
|---|---:|---:|---:|---:|---:|
| Bare bank | 65,016 | 65,016 | 31,136 | 0 | 1,173.64 |
| Global refit | 13,056 | 78,072 | 97,536 | 3,222 | 1,872.06 |
| Staged | 15,104 | 80,120 | 97,536 | 10,936 | 1,269.11 |
| Direct pair | 16,128 | 81,144 | 97,536 | 52,302 | 1,291.45 |
| Immediate fixed stump | 13,056 | 78,072 | 97,536 | 10,444 | 1,241.40 |
| Immediate fixed pair | 13,056 | 78,072 | 97,536 | 44,416 | 1,240.69 |

## Standalone timing on a separate fixed tape

Medians over three independent complete runs in a fresh process for each arm and delay. Values include both the live bank and the indicated residual. The opening column includes the full census and fitting cost of any unserved alternatives. Terminal release costs appear separately.

| Policy | Delay | Opening issue µs | Other scored issue µs | Ordinary scored release µs | Terminal release µs | Process peak RSS MiB |
|---|---:|---:|---:|---:|---:|---:|
| bank | 2 | 146.87 | 145.86 | 141.23 | 135.42 | 37.67 |
| bank | 1 | 146.12 | 142.98 | 134.23 | 135.67 | 37.80 |
| global | 2 | 456.86 | 218.61 | 190.60 | 184.79 | 38.23 |
| global | 1 | 629.31 | 292.88 | 212.72 | 177.67 | 37.98 |
| staged | 2 | 1490.29 | 234.01 | 192.70 | 191.12 | 38.39 |
| staged | 1 | 1218.71 | 237.47 | 184.28 | 174.12 | 38.19 |
| direct | 2 | 9230.77 | 941.06 | 509.65 | 979.52 | 38.67 |
| direct | 1 | 7258.79 | 683.92 | 536.88 | 189.00 | 38.48 |
| immediate_stump | 2 | 1799.74 | 451.61 | 327.54 | 164.31 | 38.23 |
| immediate_stump | 1 | 1972.36 | 914.09 | 385.55 | 162.29 | 38.31 |
| immediate_pair | 2 | 12254.21 | 511.49 | 299.47 | 166.98 | 38.44 |
| immediate_pair | 1 | 15817.03 | 239.95 | 264.54 | 170.29 | 38.58 |

The six-worker original run took 65.59 wall seconds and 197.73 combined CPU seconds, including generation, native processing, archive assembly and original checks. The largest worker reached 94,093,312 bytes RSS. The case and event archives occupy 596,483,007 and 80,288,571 bytes. Separate buffer peaks in the resource table are sums of component high-water marks. Standalone process RSS includes the interpreter, numerical libraries, the fixed tape and outputs. The known-law oracle receives assessment information and has no operational cost estimate.

[Each seed and standalone allocation](results/seed_resources.csv) · [Every nonzero cost by issue-time and original model phase](results/phase_costs.csv.gz) · [Timing samples](timing.json) · [Controlled runtime](results/runtime.json) · [Archive storage](results/storage.json)
