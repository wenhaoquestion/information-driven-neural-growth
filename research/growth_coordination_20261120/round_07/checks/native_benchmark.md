# How bank width affects forecast throughput

On the first 4,096 I-94 deployment hours, dropping from 45 to four served candidates reduced compiled bank time from **1.163 to 0.154 µs per forecast and update**. The comparable rowwise NumPy reduction was **24.10 to 20.12 µs**. Dropping the fourth candidate saved another 0.018 µs in C. The three- and four-candidate NumPy timing ranges overlapped. [Full measurements](native_benchmark.json)

| Implementation, median µs per forecast and update | 3 served | 4 served | 45 served |
|---|---:|---:|---:|
| One compiled loop over a prepared input matrix | 0.136 | 0.154 | 1.163 |
| One rowwise NumPy route, gather and original bank kernel | 20.10 | 20.12 | 24.10 |
| Round-six metered fixed bank | 24.80 | 25.20 | 39.38 |
| Same metered bank, with prevalidated bit extraction | 24.30 | 24.23 | 27.83 |
| Original full bank on its original tuple input | — | — | 22.33 |

Each comparison uses the six routes fitted to all 17,491 original warm-up hours. Three- and four-candidate banks take the top warm-ranked features per route. The full bank uses every feature. Members stay fixed, every candidate is served and updated, and each bank includes the incumbent. All implementations use the same ordered base forecasts, inputs and labels. The raw and metered original full paths agreed bit for bit. The maximum absolute probability discrepancy over the 4,096 rows, all widths and implementations was 3.0 × 10⁻¹⁵. [Benchmark driver](native_benchmark.py) · [C kernel](native_bank.c)

**Where time went.** Most of the savings from narrowing either kernel came during prediction. The matched NumPy implementation still spent about 11.6–11.7 µs predicting and 5.5 µs updating at widths three and four. Medians below come from separate passes with per-phase clock reads. The overall timings above come from passes without those reads. Only the two matched implementations have phase samples. [Saved measurements](native_benchmark.json)

| Median µs per hour | 3 served | 4 served | 45 served |
|---|---:|---:|---:|
| C route and gather | 0.021 | 0.024 | 0.026 |
| C predict | 0.096 | 0.111 | 0.878 |
| C update | 0.051 | 0.055 | 0.252 |
| NumPy route and gather | 2.894 | 2.825 | 2.899 |
| NumPy predict | 11.595 | 11.746 | 14.142 |
| NumPy update | 5.475 | 5.541 | 7.118 |

**Why the round-six wrapper ran slower.** It collects and validates selected feature bits via a Python generator at forecast and update, checks the update ticket and records work counters. Replacing only its bit-extraction helper with a NumPy gather on previously validated inputs saved 11.55 µs for the full bank and 0.96 µs for four candidates. The full bank still took 5.49 µs longer than its original raw implementation after this change. The residual includes repeated gathers, update validation, ticket construction and counters. This ablation does not identify the individual cost of each remaining operation. [Metering and checks](../../round_06/prototype/cost_bank.py) · [Original full bank](../../round_03/checks/fixed_bank.py)

**Scope.** Six timing passes rotated width and implementation order on one Apple arm64 machine. The C timing measures sequential throughput within a single native call. Preparing the contiguous matrix, base forecasts and labels from the already constructed Python rows cost 1.07 µs per row separately. Source loading, feature generation, FTRL, serving-request boundaries, warm selection, scheduling and candidate acquisition are outside the timed kernel. The fixed membership fixture isolates width and implementation overhead. The round-seven deployment experiments measure the effects of actual search and admissions.

All paths allocate model state and the output buffer before timing. C reads the prepared arrays, uses fixed stack buffers and writes predictions and updated state. It performs no per-row heap allocation or ticket validation. Matched NumPy converts each 45-bit tuple to an integer array and gathers selected bits, even at width three. Both it and the original raw bank include per-row NumPy temporaries and a forecast ticket, with no explicit bit or ticket validation. The raw bank uses the full bit array directly. Both metered paths include ticket validation, a second bit extraction and counters. Only the original metered path also validates each selected bit during extraction. Memory traffic and peak memory were not measured separately. [Benchmark driver](native_benchmark.py) · [C kernel](native_bank.c)

From the repository root, run `.venv/bin/python -B research/growth_coordination_20261120/round_07/checks/native_benchmark.py`. The driver compiles a temporary shared library with the system C compiler, checks every forecast against the round-six references, and writes the timing record beside the driver.
