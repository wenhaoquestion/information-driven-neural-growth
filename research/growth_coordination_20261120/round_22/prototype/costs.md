# Costs of deciding between the incumbent, refitted parent and nominated split

Means per seed on the delayed common-shift-then-subgroup law with a permanent B outage. Every native method receives the same supplied joint base and A marginal. Total modeling time includes emitting both the A vector and its lifted joint. Data generation, evaluation-only labels, action selection and file writing are outside the standalone timings.

| Policy | Warm candidates | Live candidates | Extra parent forecast rows, operating / diagnostic | Discarded / issued shadows | Peak retained bytes | Later issue, µs | Ordinary release, µs | Terminal release, µs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | 0 | 0 | 0.0 / 0.0 | 0.0 / 0.0 | 5,120 | 32.3 | 48.3 | 47.5 |
| Fixed warm root | 11 | 0 | 0.0 / 0.0 | 0.0 / 0.0 | 87,808 | 58.9 | 46.3 | 48.0 |
| Fixed warm tree | 5,459 | 0 | 0.0 / 0.0 | 0.0 / 0.0 | 87,808 | 69.2 | 66.5 | 48.8 |
| Warm topology, refitted | 5,459 | 1,828 | 0.0 / 0.0 | 14.2 / 162.5 | 87,808 | 165.6 | 64.1 | 66.8 |
| Immediate growth | 11 | 85,559 | 0.0 / 0.0 | 0.0 / 0.0 | 87,808 | 777.2 | 73.9 | 53.1 |
| Original log(10) gate | 11 | 54,989 | 0.0 / 3586.7 | 17.9 / 164.7 | 87,808 | 260.2 | 83.4 | 67.4 |
| Unguarded with fallback | 11 | 60,568 | 3626.7 / 0.0 | 13.7 / 162.5 | 87,808 | 381.7 | 159.3 | 68.3 |
| Parent-tested with fallback | 11 | 85,091 | 5594.7 / 0.0 | 14.9 / 163.4 | 87,808 | 288.1 | 73.1 | 73.9 |
| Unguarded without fallback | 11 | 56,315 | 0.0 / 3624.0 | 14.0 / 162.5 | 87,808 | 475.5 | 466.0 | 68.2 |
| Parent-tested without fallback | 11 | 94,045 | 7461.3 / 0.0 | 25.6 / 167.8 | 87,808 | 414.3 | 127.3 | 76.0 |
| Refitted A root | 11 | 1,308 | 0.0 / 0.0 | 12.4 / 86.0 | 87,808 | 138.6 | 60.6 | 64.9 |
| Fixed A bank | 0 | 0 | 0.0 / 0.0 | 0.0 / 0.0 | 65,016 | 178.4 | 150.9 | 132.7 |

## Confirmation and counterfactual comparisons

| Policy | Distinct parent A rows priced for its gate | Distinct parent A rows priced for diagnostics | Operating dispositions | Extra matched choices recorded | Extra forecast rows on next-issue comparisons |
| --- | ---: | ---: | ---: | ---: | ---: |
| Unguarded with fallback | 2,420.2 | 0.0 | 26.9 | 80.6 | 2,530.7 |
| Parent-tested with fallback | 3,811.6 | 0.0 | 40.8 | 122.4 | 3,794.7 |
| Unguarded without fallback | 0.0 | 2,409.2 | 26.0 | 77.9 | 2,432.0 |
| Parent-tested without fallback | 4,538.5 | 0.0 | 45.8 | 137.4 | 4,224.0 |
| Original log(10) gate | 0.0 | 2,300.5 | 0.0 | 78.7 | 2,440.0 |

Every factorial policy uses the same historically ranked nominee and best fitted parent given the same history. With live histories allowed to diverge, the number of searches and nominations can differ. An aliased parent forecast or loss is charged once. Unguarded without fallback and the original gate need only I and T for their own decisions. Their measured parent forecasts are separately charged to diagnostics. The other three matched policies use P operationally. Costs for repricing all four recommendations and extra I/P/T forecasts on the next actual issue are retained separately.

The A bank has 1,331 distinct functions, with 16,355,328 scored expert-hour prediction equivalents per seed and clock. Four update vectors require 42,592 bytes. Grouped numerical contractions and total conceptual work appear in the per-phase records. All warm fixed and fixed-topology policies pay for their actual training. Timings come from three rotated standalone runs and a distinct allocation replay. Peak retained bytes count numerical buffers. Tracemalloc measures tracked transient allocations.

[Every arm and seed](results/seed_resources.csv) · [Phase counts](results/phase_resources.csv) · [Standalone timings](timing.json) · [Decision arithmetic and parent prices](results/gate_costs.json) · [Schedule timing](results/decision_costs.json) · [Original runtime](results/runtime.json)

The five original case archives occupy 864,002,489 bytes and their five original event ledgers occupy 214,263,222 bytes. These archives include assessor-only data and all policies. Native issue and release timings include the diagnostics computed inside the shared head. [Storage by original field](results/archive_storage.json)
