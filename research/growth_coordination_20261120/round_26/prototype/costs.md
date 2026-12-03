# Standalone cost of bounded issuance

Every protected path pays for the original bank and served proposal once. The combined standalone time adds their original measured calls and the newly measured calls on the same seed. These components were timed in separate executions. Distinct seeds run concurrently. Elapsed call times therefore reflect host load. The native fit and terminal costs come from the original deployment. Transform state retained between issues is zero.

| Law / delay | Mode | Bank ms | Proposal increment ms | Transform ms | Transform CPU ms | Combined ms | Input bytes per issue | Returned bytes per issue |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| band / 2 | uniform | 107.25 | 158.91 | 279.74 | 215.30 | 545.90 | 3,072 | 6,720 |
| band / 2 | casewise | 107.25 | 158.91 | 305.38 | 244.37 | 571.54 | 3,072 | 6,720 |
| band / 2 | common_hour | 107.25 | 158.91 | 292.92 | 226.03 | 559.08 | 3,072 | 6,720 |
| band / 2 | common_subset | 107.25 | 158.91 | 349.17 | 273.02 | 615.33 | 3,072 | 6,720 |
| band / 2 | All four sharing bank and proposal | | | | | 1493.37 | | |
| band / 1 | uniform | 128.56 | 212.30 | 252.45 | 212.76 | 593.30 | 3,072 | 6,720 |
| band / 1 | casewise | 128.56 | 212.30 | 296.06 | 241.27 | 636.92 | 3,072 | 6,720 |
| band / 1 | common_hour | 128.56 | 212.30 | 267.64 | 224.26 | 608.49 | 3,072 | 6,720 |
| band / 1 | common_subset | 128.56 | 212.30 | 336.65 | 273.32 | 677.51 | 3,072 | 6,720 |
| band / 1 | All four sharing bank and proposal | | | | | 1493.66 | | |
| threshold / 2 | uniform | 145.64 | 601.13 | 40.36 | 34.49 | 787.14 | 3,072 | 6,720 |
| threshold / 2 | casewise | 145.64 | 601.13 | 41.24 | 34.56 | 788.02 | 3,072 | 6,720 |
| threshold / 2 | common_hour | 145.64 | 601.13 | 41.97 | 36.15 | 788.74 | 3,072 | 6,720 |
| threshold / 2 | common_subset | 145.64 | 601.13 | 49.36 | 42.88 | 796.14 | 3,072 | 6,720 |
| threshold / 2 | All four sharing bank and proposal | | | | | 919.71 | | |
| stationary / 2 | uniform | 121.56 | 519.18 | 23.85 | 17.23 | 664.59 | 3,072 | 6,720 |
| stationary / 2 | casewise | 121.56 | 519.18 | 26.63 | 18.74 | 667.37 | 3,072 | 6,720 |
| stationary / 2 | common_hour | 121.56 | 519.18 | 24.54 | 18.05 | 665.28 | 3,072 | 6,720 |
| stationary / 2 | common_subset | 121.56 | 519.18 | 25.99 | 20.47 | 666.74 | 3,072 | 6,720 |
| stationary / 2 | All four sharing bank and proposal | | | | | 741.75 | | |

First issuance including archive authentication, commitment generation and storage used 18.69 s wall, 74.11 s CPU, 51,937,280 bytes maximum worker RSS. Retrospective assessment and commitment checks used 56.67 s wall, 182.64 s CPU, 123,256,832 bytes maximum worker RSS. Those process peaks include Python, tape slices, ledgers and outputs. [Controlled issuer](study.py) · [Assessment](assess.py)

The four original case archives occupy 575,757,328 bytes in their original location. The four compact issue archives occupy 34,828,942 bytes, including both price vectors, movement fractions, work and commitments. Source lookup, checks, timing and assessment have separate receipts.

Per-seed resource rows carry the original census, support, grid, bank, review and terminal counters. Work columns ending in bytes for returned arrays, input arrays and exact groups give per-call maxima; integer-product bit width also reports a maximum. Other event counters sum across the 216 original issues. The separate phase table gives incremental calls in the original windows. [Standalone per-seed costs](results/resource_costs.csv.gz) · [Phase times](results/resource_phases.csv.gz) · [All 17 deployment comparator costs](../../round_25/prototype/results/seed_resources.csv) · [Native resource definitions](../../round_25/prototype/costs.md) · [Isolated measurement and allocations](timing.md)
