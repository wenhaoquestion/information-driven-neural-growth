# What the four-slot budget buys

A scored visit to a 45-candidate route requires four reached candidate predictions and four reached-side posterior updates in each restricted bank. The full bank requires 45 of each. Every bank also predicts and updates its incumbent. At fixed width, the adaptive arm serves three candidates and tests a fourth. The growth arm starts by serving one and testing three. When it expands, it moves a tested candidate into service. All four candidates already occupy memory and receive labels. Both learning policies review every 64 visits to the specific route. [Code and counter contract](../prototype/cost_bank.py) · [Growing-width implementation](../evaluation/grow_bank.py)

## Warm-up and commissioning

Each arm in the public comparisons inherits the same fitted routing tree, FTRL, and candidate side evidence. Below the 32-leaf cap, the warm detector updates 45 reached-side vectors, 45 counts and 33 null-grid values per observed label. It can update all 45 candidate posteriors using one shared five-offset increment. It does not need to produce 45 candidate probability predictions. On each eligible visit, it also computes and compares the evidence of all candidates. A trained deployment can reuse the resulting arrays. Cold-start accounting includes producing them. FTRL, feature acquisition and traversal of the warm tree are additional common costs. [Original detector](../../../continuation_20261120/application/shared_offset/branch.py) · [Warm work accounting](../evaluation/run.py)

The sparse policies read 450 historical offset entries per warm leaf to obtain 45 marginal scores, then scan 45 scores four times to choose the top four. The full policy copies the 45 pairs of side posteriors with no ranking. Ranking and warm FTRL can each be shared across a paired benchmark. One standalone head incurs its own commissioning cost. When all sparse policies are constructed separately the implementation repeats the ranking. Candidate choices and posterior updates diverge during service, with a common pre-label FTRL probability still available to all policies. [Constructor](../prototype/cost_bank.py)

## Memory and runtime

The independent profile fits the full original I-94 warm-up and evaluates the first 4,096 deployed labels on the resulting six-route tree. It counts distinct NumPy backing allocations reachable from each head by object identity and checks candidate-component counts from the update tickets. Five passes rotate execution order on the same tuples and labels. Times exclude loading, feature construction, shared FTRL, warm-up, scoring and per-ticket profiling. [Profile](resource_audit.py) · [Timings, hashes and environment](resource_audit.json)

| Head | Median forecast + update, µs/row | Persistent NumPy bytes at cut → end | Additional NumPy bytes in first ticket |
|---|---:|---:|---:|
| Fixed four | 24.76 | 2,664 → 2,664 | 72 |
| Adaptive replacement | 25.55 | 2,808 → 2,808 | 72 |
| Growing served width | 25.38 | 2,712 → 2,728 | 72 |
| Instrumented full bank | 39.15 | 24,448 → 24,448 | 728 |
| Original full bank | 22.02 | 24,448 → 24,448 | 728 |

The full-bank wrapper revalidates all 45 binary inputs at prediction and update through Python loops. The original implementation uses NumPy conversion/indexing directly and emits bit-identical forecasts. Its end-to-end head was fastest in this prefix despite evaluating more experts. Input types, implementation, workload and hardware matter for latency. [Instrumented head](../prototype/cost_bank.py) · [Original full head](../../round_03/checks/fixed_bank.py)

For L warm leaves the fixed-four head owns 72 + 432L bytes of persistent NumPy data. Adaptive replacement owns 72 + 456L. Growing width starts at 72 + 440L and adds eight bytes per net increase in total served width, up to the adaptive replacement footprint. The full model owns 400 + 4,008L. These figures omit Python objects, including router, counters and any saved event history, shared module constants and per-call temporaries. None of the profiled heads retains a warm-tree NumPy allocation by reference. The shared warm tree had 28,104 B in its own arrays at commissioning. The warm and deployment heads can coexist briefly during construction. Distinct resident-model bytes alone cannot establish peak process memory.

## Complete historical replays

The independent reconciliation checked each ledger digest, counted every row's served and shadow width, reconstructed route-local 64-visit review counts, and matched both sparse and exhaustive start/end memory figures from their dimensions. All checks passed. Both sparse policies that change membership made the same number of review decisions on each stream. Their decisions and the numbers of served and shadow forecasts can differ. [Ledger reconciliation](resource_reconcile.py) · [Complete accounting](resource_reconciliation.json)

| Stream | Deployment hours | Reviews per adapting head | Reduction in warm + deployed candidate-side updates, four vs. 45 | Median head time, µs/row, grow / native full |
|---|---:|---:|---:|---:|
| I-94 | 23,084 | 357 | 51.8% | 25.8 / 22.5 |
| Beijing PM2.5 | 39,724 | 619 | 86.7% | 25.8 / 22.7 |
| Jersey City | 17,516 | 271 | 45.5% | 26.3 / 23.1 |
| Italian air quality | 4,414 | 66 | 52.4% | 25.6 / 22.4 |

The fresh Italian stream required 146,565 warm candidate-side updates. The four-slot policies then used 17,656 more and the full bank used 198,630. Growing width peaked at 2,744 B versus 24,448 B for the full bank. The matched fixed-four arm peaked at 2,664 B. The shared feature builder forms the whole 45-bit dictionary on each row even for a four-slot policy. The separately studied additive model also chooses four bits, updates scalar logistic coefficients, and performs a different warm selection pass. Its four bit accesses have a different execution cost from four five-offset candidate predictions. [Fresh stream](../evaluation/FRESH_SOURCE.md) · [Recorded runtimes](../evaluation/timing.json) · [Additive control](fixed_protocol.md)

## Reproduction

From the repository root run `.venv/bin/python -B research/growth_coordination_20261120/round_06/checks/resource_audit.py` for the timing and object census. Execute `resource_reconcile.py` from the same directory or by its full path to verify candidate exposures and bytes against the complete published ledgers.
