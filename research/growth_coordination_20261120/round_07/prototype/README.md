# Dense and intermittent challenger search

Square sweeps avoided about 10,000 candidate forecast/update pairs per 16,384 visits across 32 fresh seeds. Under lasting change they delayed first service of the useful feature by a median of 1,908 labels, compared with 372 under dense sweeps. Under recurring change they increased mean cumulative loss by 2,158 nats. The stationary result was smaller and uncertain. [Registered protocol](PROTOCOL.md) · [Source freeze](freeze.json)

## The price of searching less often

Each row is a paired comparison over all 32 seeds. The square and dense arms both served three features and used a 0.05 fixed-share transition after every actual challenger review. A pair is one five-offset candidate forecast and its selected-side update. The last column divides mean extra loss by mean saved pairs. A deployment can compare that ratio with its own price for a pair. The study assigns no price to memory or elapsed time.

| Synthetic condition | Mean square minus dense loss, nats | Approx. 95% paired interval | Mean pairs saved | Nats per saved pair | Square wins / ties / losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lasting | +307.90 | [+241.98, +373.81] | 10,026 | 0.03071 | 3 / 0 / 29 |
| Recurring | +2,158.34 | [+2,021.06, +2,295.62] | 10,206 | 0.21148 | 0 / 0 / 32 |
| Stationary | +18.47 | [−37.15, +74.08] | 10,128 | 0.00182 | 12 / 1 / 19 |
| Recurring, phase shifted | +1,773.85 | [+1,623.16, +1,924.54] | 10,194 | 0.17401 | 0 / 0 / 32 |

![Paired cumulative loss of square minus dense over deployment visits, with search windows and pointwise uncertainty](loss_paths.png)

On the registered recurring calendar, the B, D and returning-A spells fell wholly between square sweeps. The square arm never served the active feature in 28, 25 and 24 of those 32 spells, respectively. All eight square runs that served returning A had retained it continuously from the end of its first spell. Dense served returning A in every run, with a median delay of 496 labels and no continuous retention from that earlier boundary. These are different ways to have a useful feature ready at its return. [Admission and state-age records](results.json)

The secondary control rotated the entire recurring data-generating law by a prespecified offset for each seed. It preserved signal strengths, total duration of each regime, raw feature draws and label uniforms. The calm period moved with the signal, and a spell could cross the observation boundary. The square calendar overlapped B, D and returning A on 19, 16 and 20 of the 37 observed segments of each type, respectively. The penalty for sparse search persisted in all 32 runs, and its magnitude changed with timing. This design tests 32 alignments in one simulated family. [Phase-shifted ledger](recurring_phase_ledger.npz)

## Fixed and growing controls

Mean cumulative log loss in nats per 16,384-visit run, with all labels scored before update:

| Deployment policy | Lasting | Recurring | Stationary |
| --- | ---: | ---: | ---: |
| Dense, three residents, fixed share | 8,118.75 | 8,915.56 | 10,858.33 |
| Square, three residents, fixed share | 8,426.65 | 11,073.89 | 10,876.80 |
| Dense, reset on admission | 8,117.53 | 8,992.19 | 10,867.06 |
| Square, reset on admission | 8,441.47 | 11,264.74 | 10,879.72 |
| Dense, append once | 10,665.63 | 11,254.22 | 10,522.01 |
| Square, append once | 10,501.16 | 11,262.78 | 10,522.15 |
| Dense, repeated append | 8,095.49 | 10,606.76 | 10,520.63 |
| Square, repeated append | 8,401.24 | 11,008.53 | 10,521.12 |
| Warm top three, share / Bayesian | 10,710.64 / 10,811.60 | 11,157.67 / 11,305.37 | 10,513.49 / 10,522.58 |
| Warm top four, share / Bayesian | 10,630.70 / 10,730.22 | 11,150.75 / 11,305.35 | 10,515.53 / 10,522.87 |
| Full bank, share / Bayesian | 8,594.75 / 8,680.88 | 10,977.87 / 11,302.14 | 10,523.55 / 10,524.26 |
| Round-six rotating challenger | 8,128.27 | 8,856.13 | 10,890.72 |
| Fixed four-bit additive head | 10,234.89 | 10,525.82 | 10,335.79 |
| Bare exogenous base | 11,306.68 | 11,307.38 | 11,102.79 |

On the stationary law, preserving surviving weights and sharing on review reduced loss relative to resetting on admission by 8.73 nats for dense and 2.92 for square. Both treatments also differ in their response to a rejected review. The original warm signal was evicted at least once on all 32 dense runs and 29 square runs. Keeping the three warm-selected candidates with periodic share had lower loss and used only 49,152 candidate pairs. [Stationary ledger](stationary_ledger.npz)

Append-once permanently closed search on its first qualifying admission. On the stationary streams it opened on 32/32 dense and 29/32 square runs, averaging 3.91 and 3.78 served candidates per visit. On the lasting and recurring streams all append-once runs ended at four residents. The repeatedly appendable dense policy reached all 16 candidates on every recurring seed and averaged 208,880 candidate pairs, versus 62,780 for dense replacement. A retained expert's side posteriors include the intervening regimes, so mere occupancy does not establish that its old predictive law survives. [Lasting ledger](lasting_ledger.npz) · [Recurring ledger](recurring_ledger.npz)

## What the work counts cover

Both primary arms made 49,152 resident candidate pairs and 16,384 incumbent forecasts and updates per seed. The remaining candidate work came entirely from challengers. Mean challenger pairs were 13,426 dense versus 3,400 square under lasting change, 13,628 versus 3,422 under recurrence and 13,516 versus 3,388 when stationary. In recurrence this meant 212.94 versus 53.47 actual reviews. Peak retained policy arrays were 448 bytes per primary arm on the one-route fixture, 336 bytes for fixed three, 432 for fixed four and 1,584 for the full bank. The additive head retained 64 numeric bytes and made four feature reads per forecast, then updated a single joint logistic prediction.

The common warm fit made 6,144 candidate updates over 384 labels and retained 1,320 bytes of sufficient statistics. The shared synthetic generator materialized all 16 bits on every row. The scalar bank read only its reached candidates during forecasting and reread those bits to validate the update ticket. The batch runner gathered those same columns once per block, reused them for validation and updates, and computed predictions using only earlier labels. Its measured runtime covers a complete synthetic replay with precomputed inputs, including policy commissioning. [Full work counters](results.json) · [Timing scope and measurements](timing.json)

## Reproduction and integration

The deployable learner is `search_bank.SearchBank`. It accepts the existing warm router and exposes chronological forecast/update calls, actual challenger IDs, per-route visits, admissions, feature accesses, work and retained arrays. [API and exact transitions](API.md) · [Source](search_bank.py) · [Batched replay](batched.py)

**Integration note.** The early evaluation registration says ties go to the first resident slot. Before running the registered synthetic seeds, an independent fixture found equivalent calculations differing by 7.1 × 10⁻¹⁵ nat on two weakest residents. The executable convention takes the first slot within 10⁻¹² nat of the minimum. The admission margin remains the unrounded ln(10). The round-six legacy comparison keeps its original numerical tie behavior. Evaluation can pin the implementation hash in the source freeze with its output receipts. [Tie rule](API.md)

Eight technical tests cover sequential/batched equivalence, independent mixture and schedule calculations, dormant feature access, two interleaved route clocks, tie handling, actual admissions and deterministic replay. Across 15 bank modes on a 2,561-visit fixture, every admission and logical work count agreed and forecast discrepancies were at most 2.22 × 10⁻¹⁶. An independent ledger audit reconstructed all 128 input streams and verified all 28,311,552 issued probabilities by hash. Rescoring differed by at most 3.64 × 10⁻¹² nat. The lead's 96 additive-control receipts matched on warm inputs, complete input streams and forecast digests. [Sequential verification](verification.json) · [Ledger verification](ledger_verification.json)

From the project root, run the following commands in order. The study checks the frozen sources and refuses to replace a differing deterministic ledger.

```sh
d=research/growth_coordination_20261120/round_07/prototype
.venv/bin/python -B "$d/test_search_bank.py"
.venv/bin/python -B "$d/study.py"
.venv/bin/python -B "$d/check_ledgers.py"
.venv/bin/python -B "$d/plot_paths.py"
```
