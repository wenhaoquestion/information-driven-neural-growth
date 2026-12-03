# Standalone technical timings

Median native call time in milliseconds per pass on 24 warm and 48 scored blocks of 64 rows. Each residual runs its own bank. The values include construction, warm updates, scored forecasts and final releases. The informed band searches its single designated pair.

| Policy | Band, delay 2 | Band, delay 1 | Threshold, delay 2 | Stationary, delay 2 |
|---|---:|---:|---:|---:|
| Bare bank | 21.21 | 40.31 | 24.02 | 20.40 |
| Global refit | 43.01 | 30.89 | 30.94 | 29.90 |
| Original staged | 118.94 | 84.27 | 43.25 | 41.67 |
| Certified staged | 91.38 | 48.08 | 51.84 | 51.42 |
| Original direct | 180.51 | 162.37 | 121.84 | 156.70 |
| Certified direct | 92.29 | 99.25 | 129.27 | 123.52 |
| Immediate fixed stump | 53.58 | 43.32 | 49.47 | 39.30 |
| Original immediate pair | 199.21 | 114.30 | 108.20 | 132.79 |
| Certified immediate pair | 164.59 | 173.79 | 114.05 | 113.80 |
| Informed immediate band | 38.16 | 39.51 | 37.69 | 49.20 |
| Prior guarded tree | 22.37 | 19.05 | 34.32 | 17.07 |
| Prior unguarded tree | 23.96 | 19.94 | 16.60 | 32.83 |
| Prior immediate tree | 34.57 | 23.43 | 25.20 | 27.70 |
| Prior refitted root | 13.68 | 13.77 | 13.95 | 14.31 |
| Constant calendar | 12.87 | 5.37 | 5.48 | 5.88 |
| Pooled A rate | 1.04 | 2.97 | 1.03 | 1.12 |
| Four-release A rate | 1.08 | 1.08 | 1.07 | 1.08 |
| Generating law | 0.44 | 0.44 | 0.44 | 0.45 |

Each cell used one fresh process, three timed passes and one separate allocation-traced pass. All four produced the same forecast hash. Seed 731861 and a change at block 36 define this technical tape. Standalone times depend on the realized search path and machine load. The generating-law row times only evaluation of its four-state probabilities.

The timing receipt includes per-stage wall and CPU samples, history ages, remaining FIFO and history bytes after each terminal release, traced peaks and per-process RSS. Logical component buffer maxima can occur at different calls. The separate certificate, bank-catalog and temporary allocations have their own accounting scopes. [Full timing receipt](timing.json)
