# What restricting the triple search actually saves

On the registered shared-parent law at delay two, the generated head scored **1.80 million** history candidate-rows per seed versus **37.19 million** for the flat head. It nevertheless performed **219,413 grouped logistic loss evaluations versus 211,093**. Both kernels reuse the same five losses per valid history row. The generated head was free to search on more issues. The independent checker reproduces these counts from all 24 deposited seed records and verifies native counters on fixtures with exactly matched search opportunities. [Registered resources](../prototype/results/resources.json) · [Checker](check_cost.py)

## Same history, same number of searches

Take 12 signs, 24 warm blocks, 40 scored blocks and 64 rows per block. In the correct-anchor fixture, both heads commission the same true pair and each approves a half-sized triple followed by its full coefficient. In the empty-anchor fixture, outcomes balance within each of two mirrored inputs. No residual strictly improves the rounded history loss, so every adaptive arm can rank on all 40 issues. Each comparison below uses identical original inputs, masks and issue dates. [Underlying finite paths](COUNTEREXAMPLES.md)

| Fixture and delay | Arm | Searches | Candidate-rows | Residual sign multiplications | Contraction terms | Shifted logistic losses |
|---|---|---:|---:|---:|---:|---:|
| Correct, 2 | Served or ranked parent | 38 | 398,848 | 97,280 | 194,560 | 38,912 |
| Correct, 2 | Flat | 38 | 8,570,368 | 4,280,320 | 4,280,320 | 38,912 |
| Correct, 1 | Served or ranked parent | 40 | 419,840 | 102,400 | 204,800 | 40,960 |
| Correct, 1 | Flat | 40 | 9,021,440 | 4,505,600 | 4,505,600 | 40,960 |
| Empty, either | Served parent | 40 | 10,240 | 0 | 0 | 0 |
| Empty, either | Ranked generator | 40 | 419,840 | 112,640 | 204,800 | 40,960 |
| Empty, either | Flat | 40 | 9,021,440 | 4,505,600 | 4,505,600 | 40,960 |

For \(m\) physical triples and \(H\) valid rows across the four released blocks, the native kernel accounts for \(H(4m+1)\) candidate-rows. When \(m>0\) it evaluates \(H\) baseline and \(4H\) shifted logistic losses, then forms \(2Hm\) contraction terms against the feature signs. Flat triples need \(2Hm\) sign multiplications. A generator reuses its parent product across children, needing \(Hm\) plus \(H\) if that product must be built separately. Forming a nonempty anchor costs a further \(H\) products in either arm. Thus, at width \(d\) on the unrestricted cube, feature-column work scales with \(d-2\) generated triples or \(\binom{d}{3}\) flat triples. Both heads scan the full physical triple catalog at commissioning. All preserve the original pair-and-triple IDs. [Kernel and library construction](../prototype/generator_head.py)

With an empty anchor the served-parent head still rereads four blocks and calculates the baseline on their valid rows. A separate missing-block check removes the labels from one block and verifies that the four subsequent searches read all the original bytes while doing 256 fewer valid row evaluations in total.

## Warm work, serving and pending reviews

Adaptive arms at delay two score 23 arrived warm blocks against all 265 pair states, or **390,080 candidate-rows**. At delay one they score all 24 blocks, or **407,040**. Commissioning examines all 220 physical triples in either search and retains 40 nonempty signed IDs for a served pair or 880 for flat. Neither adaptive arm replays the warm archive at cut. The fixed warm-child and warm-flat controls each separately replay the 1,472 arrived rows (30,912 bytes) at delay two. With a correct anchor this costs **60,352 vs 1,296,832** residual candidate-rows. Those fixed heads subsequently perform zero four-block searches. At delay one the replay covers 1,536 rows (32,256 bytes). If the fixed child library is empty its replay still touches the archive and decays the single empty entry, and its warm residual kernel evaluates zero logistic losses.

On the matched delay-two correct-anchor paths, both adaptive heads read 9,728 history rows, issue 128 shadow-row forecasts, evaluate 256 fresh row losses for two reviews, perform 3,328 serving-and-shadow sign multiplications, and write 53,248 pending payload bytes. The warm anchor product is shared between the two original predictions. A served or shadow nonempty triple still takes two sign multiplications on each prediction row. Every adaptive issue retains \(8+d\) bytes per row for the original base and signs. A pending nomination adds two float64 logit arrays, 16 bytes per row. Retained four-block history uses \(9+d\) bytes per stored row including its int8 label. The library reduction changes neither of those row formats.

## Retained and temporary storage

These are native delay-two high-water or point-in-time measures in bytes. End-of-run array state includes retained history after the terminal flush. The kernel peak spans warm and scored calls and covers the kernel buffers tracked by the native code.

| Anchor | Arm | Static arrays | End-of-run arrays | Peak resident arrays | Peak tracked kernel workspace | Peak pending payload |
|---|---|---:|---:|---:|---:|---:|
| Correct | Served parent | 3,496 | 8,872 | 12,456 | 27,128 | 3,584 |
| Correct | Flat | 8,456 | 13,832 | 17,416 | 90,968 | 3,584 |
| Empty | Served parent | 3,176 | 8,552 | 11,112 | 13,368 | 2,560 |
| Empty | Ranked generator | 3,496 | 8,872 | 11,432 | 27,128 | 2,560 |
| Empty | Flat | 8,456 | 13,832 | 16,392 | 90,712 | 2,560 |

The warm pair search sets the empty served-parent kernel peak. On this Python build every arm also reports **138,112 bytes** for its full catalog metadata. Eligible-ID metadata is 1,516 bytes for ten generated children and 31,756 bytes for flat. Commission receipts retain additional Python objects. These categories have different lifetimes and may share objects. Summing their separate peaks would not measure process memory.

## Wall time and the deployed clocks

The published timing rehearsal uses 12 warm and 36 scored blocks, rotating policy order across three serial passes. Its median later-issue time was **81.3 vs 490.4 µs** for generated versus flat at delay two and **130.9 vs 692.4 µs** at delay one. The delay-two paths made 21 vs 26 searches across all scored issues, while both delay-one paths made 36. The later-issue times include forecasting, ranking when free and opening eligible reviews. The separately traced later-issue allocation peak above call endpoints was 40,552 vs 128,928 bytes at delay two. Hardware, allocation tracing and gate opportunity all affect these measurements. [Timing receipt](../prototype/timing.json) · [Timing method](../prototype/timing.py)

On the registered primary law the two-block paths made 171.42 vs 164.92 searches per seed and issued 1,320 vs 1,736 shadow-row forecasts. At delay one both made 192 searches and evaluated the same 245,760 grouped losses. They scored 2,015,232 vs 43,302,912 candidate-rows. The controlled resource record gives costs for all five laws, both clocks and every policy. [Registered resources](../prototype/results/resources.json) · [Controlled results](../prototype/results/tables.md)

~~~sh
.venv/bin/python -B research/growth_coordination_20261120/round_16/theory/check_cost.py
~~~
