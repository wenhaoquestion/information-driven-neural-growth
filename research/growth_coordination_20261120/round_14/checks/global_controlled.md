# Global four-block search on the controlled primary stream

All 24 add-then-retire-original streams contributed 192 scored blocks of 64 cases to each release clock. Each global state minimized the rounded log loss on the latest four released blocks. The registered immediate model could move by one edit each issue. The table gives held-forward cumulative loss per seed in nats. Intervals use ±1.96 paired seed standard errors. Wins mean lower loss for global search.

| Release delay | Phase | Global | Local immediate | Global minus local [95% interval] | Seed wins / ties / losses |
|---:|---|---:|---:|---:|---:|
| 2 | full | 6812.18 | 6809.18 | +2.99 [+1.13, +4.86] | 7 / 0 / 17 |
| 2 | stable | 1175.90 | 1175.28 | +0.63 [-0.27, +1.52] | 3 / 13 / 8 |
| 2 | middle | 2097.71 | 2097.57 | +0.14 [-0.22, +0.50] | 3 / 16 / 5 |
| 2 | final | 3538.57 | 3536.34 | +2.23 [+0.63, +3.83] | 6 / 3 / 15 |
| 1 | full | 6803.77 | 6800.09 | +3.68 [+1.62, +5.73] | 6 / 0 / 18 |
| 1 | stable | 1176.70 | 1176.39 | +0.31 [-0.60, +1.22] | 5 / 13 / 6 |
| 1 | middle | 2089.57 | 2089.01 | +0.56 [-0.12, +1.24] | 2 / 16 / 6 |
| 1 | final | 3537.50 | 3534.70 | +2.81 [+1.19, +4.42] | 4 / 3 / 17 |

## What the single-edit restriction excluded

At each eligible mutable-two issue, the two searches use the same four released blocks and the same archived incumbent. Positive gaps count strict improvement in the rounded history score. The forward comparison applies both chosen states to that issue’s 64 newly issued cases. Historical sums repeatedly count overlapping releases.

| Delay | Eligible / all issues | Positive gaps / contributing seeds | Equal gaps | Two edits to global | Historical gain, total / maximum nats | Forward global minus neighbor on positive gaps, total nats | Better / tied / worse forward issues on positive gaps |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 2,919 / 4,608 | 44 / 21 | 2,875 | 44 | 39.53 / 3.60 | +52.56 | 11 / 0 / 33 |
| 1 | 4,608 / 4,608 | 79 / 23 | 4,529 | 79 | 78.12 / 3.60 | +127.61 | 21 / 0 / 58 |

Across eligible issues, distinct full-ID tuples describe distinct functions on the full signed cube. Different functions can share the same rounded historical objective.

At delay 2, 0 eligible issues had different canonical winners at equal rounded loss. There were 1,700 nominations and 1,219 eligible issues without a strictly improving neighbor. Global and registered immediate service differed on 76 issues and 4,413 of 294,912 settled probabilities (absolute tolerance 1e−12).

At delay 1, 0 eligible issues had different canonical winners at equal rounded loss. There were 2,989 nominations and 1,619 eligible issues without a strictly improving neighbor. Global and registered immediate service differed on 75 issues and 4,364 of 294,912 settled probabilities (absolute tolerance 1e−12).

The largest adverse next-block difference after a strict historical gain occurred at delay 1, seed 91417, issue 167. The global state (63, 194) saved 0.643 nats on the released window against neighbor (193, 255), then cost 10.432 extra nats on the next 64 labels.

## Search expense and verification

Each standalone clock ranked 159,367,680 candidate states over 4,608 windows. The registered immediate model ranked 2,400,900 local candidates at delay two and 2,400,896 at delay one. The shared audit ranked 160,197,720 candidates across 4,632 distinct histories, building 4,704 released blocks. Reusing a window preserves the history while the two clocks issue separate forecasts on different target blocks.

The peak score vector used 276,680 bytes. Four retained block payloads used up to 268,512 bytes and the persistent index arrays used 35,376 bytes. These numeric sizes exclude work arrays, Python objects, audit records and process overhead. Building all shared blocks took 1.36 s and building windows plus ranking all global candidates took 3.25 s in this audit. Extra local rankings and forward verification are charged separately in the receipt.

All eligible registered nominations and pending blocks matched. The maximum absolute difference between reconstructed and archived immediate probabilities was 1.11e-16. Direct row sums agreed with selected global and neighbor historical losses to 2e−10 nats. The scorer refined 242 global contender rankings at decimal boundaries and changed 0 provisional global winners.

Full results cover one controlled law. The intervals describe seed variation on this law. [Registered scope](global_controlled_protocol.md) · [Summary, input digests and costs](global_controlled.json) · [Every issue](global_controlled_issues.csv.gz) · [Runnable check](global_controlled.py)
