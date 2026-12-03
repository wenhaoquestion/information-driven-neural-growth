# Cost of keeping the split search open

Each bicycle-demand model uses 45 candidate bits, five alternative offsets and 33 common offsets. A forecast follows one route of depth (d) and mixes the five weights of the selected leaf. Both models also pay for the features and shared FTRL forecast. The following counts cover the tree's per-leaf NumPy buffers on the project's 64-bit runtime. Object headers, allocator overhead, temporaries, routing nodes, FTRL and event records are additional. [Growth implementation](../continuation_20261120/application/shared_offset/branch.py) · [Forecast and state](../continuation_20261120/application/shared_offset/state.py)

| Array per leaf | Growing | Frozen copy in benchmark | Sufficient for fixed routing |
|---|---:|---:|---:|
| Five served log weights | 40 B | 40 B | 40 B |
| Two five-weight shadows per candidate | 3,600 B | 3,600 B | 0 B |
| Two visit counts per candidate | 720 B | 720 B | 0 B |
| Common likelihood grid | 264 B | 264 B | 0 B |
| **Total** | **4,624 B** | **4,624 B** | **40 B** |

The frozen benchmark clones the warm-up tree and sets the cap to its current width. Each subsequent visit updates the five served weights, then returns before updating any split statistic. With a fixed router, the five weights and routing tuples suffice to reproduce this prediction and update for all future inputs by induction. The benchmark continues to carry unused search buffers and a tree-wide 360-byte candidate index. Its clone had six leaves in Washington (27,744 B in leaf arrays) and five in Seoul (23,120 B). A compact fixed router at these widths needs 240 B and 200 B of served weights, respectively, plus routing and common forecast state. Both final growing checkpoints have six leaves. [Benchmark](../continuation_20261120/application/shared_offset/run.py) · [Recorded widths](../continuation_20261120/application/shared_offset/results.json)

For each label below the cap, growth updates 33 null scores, 225 selected shadow weights and 45 side counts on the visited leaf, in addition to its five served weights. Once any candidate passes the two-sided count gate, the code reduces all 450 shadow entries for evidence and picks a winner. A split replaces the leaf with a routing tuple and two freshly allocated leaves. At the cap the implementation skips search work and retains the allocated buffers. Leaf count measures capacity. Search work accrues even on stretches with no promotions. [Update loop](../continuation_20261120/application/shared_offset/branch.py)

These byte counts were checked by summing the NumPy arrays' `nbytes` after loading both saved checkpoints. As a fixed-router check, I copied only the routing tuples and served weights and applied the forecast and weight update above to 10,000 common random visits per city (NumPy generator seed 476, incoming uniform on [0.01, 0.99], fair bits and labels). The maximum forecast discrepancy from the capped full copy was zero in each case. The figures describe model state and operations. End-to-end latency and process memory require separate measurements.
