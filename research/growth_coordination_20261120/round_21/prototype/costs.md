# Standalone and conditional costs of A-support growth

Means per seed on the delayed subgroup law with a permanent B outage. Every native method receives the same supplied joint base and A marginal. Total modeling time includes emitting both the A vector and its lifted joint. Data generation, evaluation-only labels, action selection and file writing are outside the standalone timings.

| Policy | Warm candidates | Live candidates | Matched A / legacy eligible locations | Discarded / issued shadows | Peak retained bytes | Later issue, µs | Ordinary release, µs | Terminal release, µs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | 0 | 0 | 0.0 / 0.0 | 0.0 / 0.0 | 5,120 | 27.0 | 45.0 | 48.2 |
| Fixed warm root | 11 | 0 | 0.0 / 0.0 | 0.0 / 0.0 | 87,808 | 37.3 | 45.1 | 47.7 |
| Fixed warm tree | 5,459 | 0 | 0.0 / 0.0 | 0.0 / 0.0 | 87,808 | 63.9 | 47.7 | 47.8 |
| Warm topology, refitted | 5,459 | 1,741 | 0.0 / 0.0 | 9.9 / 160.2 | 87,808 | 215.8 | 115.6 | 71.9 |
| Immediate A-support | 11 | 39,119 | 227.0 / 47.8 | 0.0 / 0.0 | 87,808 | 392.7 | 61.3 | 55.2 |
| Gated A-support | 11 | 65,359 | 525.0 / 18.0 | 17.5 / 164.5 | 87,808 | 320.4 | 104.7 | 74.5 |
| Gated legacy support | 11 | 2,772 | 645.0 / 18.0 | 3.1 / 142.2 | 87,808 | 300.5 | 72.5 | 72.2 |
| Refitted A root | 11 | 592 | 0.0 / 0.0 | 2.6 / 141.5 | 87,808 | 117.7 | 58.9 | 57.9 |
| Fixed A bank | 0 | 0 | 0.0 / 0.0 | 0.0 / 0.0 | 65,016 | 146.1 | 159.0 | 137.5 |

Eligible locations compare both support rules at the actual incumbent. The actual rule determines which location receives 121 child-coefficient combinations. Different incumbents can offer different locations. Historical candidate-row equivalents count exhaustive scoring. The native kernel computes the offset loss grid and shares projections. The fixed bank has 1,331 functions and produces 16,355,328 expert-hour equivalents per scored path. Its four retained update vectors occupy 42,592 bytes. The original per-seed ledgers price the fixed topology and fixed warm tree at their actual warm search costs.

Each timing uses three rotated serial passes and a separate allocation replay. Scored release time in the original run is assigned by call time, while deterministic model work is credited to the originating panel. The four phase tables reconcile warm-origin work, commissioning, ordinary scored work and terminal work. Peak retained state counts element buffers, and a separate tracemalloc replay measures tracked transient allocations.

[All native per-seed costs](results/seed_resources.csv) · [Per-phase operation counts](results/phase_resources.csv) · [Standalone and lift kernel measurements](timing.json) · [Schedule selection cost](results/decision_costs.json) · [Elapsed time of the original study](results/runtime.json)
