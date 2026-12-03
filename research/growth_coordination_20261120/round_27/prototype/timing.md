# Incremental solver timing

Median milliseconds per complete issue, including native feasibility, objective certification, signed binary prices and joint lift. The technical tape uses eight bank levels for neutral, feasible and equal-cap cases, one rare strong correction for each full group of sixty hours, and independent continuous prices for the unique case. The oracle uses separate generating probabilities.

| Rows | Profile | Menu | Allocator | Forced general | Assessor oracle | Menu + allocator | Default path |
|---:|---|---:|---:|---:|---:|---:|---|
| 64 | neutral | 0.113 | 1.117 | 1.115 | 1.182 | 1.420 | neutral |
| 64 | full_feasible | 0.886 | 1.255 | 1.260 | 1.315 | 2.251 | unconstrained |
| 64 | equal_cap | 1.586 | 2.848 | 5.901 | 2.575 | 4.039 | equal_cap |
| 64 | rare | 0.782 | 3.903 | 3.420 | 0.649 | 4.634 | general |
| 64 | unique | 8.581 | 15.021 | 26.013 | 12.700 | 23.296 | equal_cap |
| 720 | neutral | 0.207 | 1.620 | 1.638 | 1.791 | 1.990 | neutral |
| 720 | full_feasible | 8.504 | 3.043 | 3.141 | 3.078 | 11.604 | unconstrained |
| 720 | equal_cap | 9.767 | 9.787 | 24.849 | 10.015 | 20.112 | equal_cap |
| 720 | rare | 3.495 | 10.971 | 11.078 | 13.630 | 14.482 | general |
| 720 | unique | 95.118 | 320.448 | 344.284 | 191.925 | 409.174 | equal_cap |

## Peak allocations on the unique-price panel

| Method | 64 traced bytes | 720 traced bytes | Persistent learner bytes |
|---|---:|---:|---:|
| menu | 73,697 | 786,837 | 0 |
| allocator | 59,600 | 675,767 | 0 |
| forced_general | 76,806 | 940,951 | 0 |
| oracle | 44,880 | 527,007 | 0 |
| all | 73,697 | 786,837 | 0 |

Three untraced passes and a separate allocation trace produced identical forecast, risk and certificate commitments. Forcing the general method preserves the exact all-neutral and feasible endpoint reductions. A standalone protected forecast requires one original bare bank and one certified-growth path in addition to these costs. The pair can supply both deployable outputs. Separate underlying predictors, post-issue evaluation and archive I/O are priced in their own receipts. [Technical timing, stage counters and memory](timing.json)
