# Block-orientation diagnostic: independent saved-output review

Decision: **PASS for protocol fidelity and reported one-step identities.** The saved experiment contains all 64 predeclared records and all 32 paired comparisons. Independent reconstruction found no material numerical or accounting mismatch. The evidence supports the local mechanism comparison; it does not justify choosing Hadamard proposals in the learner.

The audit called no optimizer, imported no learner/diagnostic module, ran no training loop, and read no pilot outcomes or test data. It reconstructed forward losses and gradients directly from saved states and the already exposed Optical/Pendigits training-source rows, then checked formulas and records. Control was active and STOP absent. The diagnostic itself was executed once by the root before this review.

## Identity and reproducible audit

Paths below are relative to `theory_line_20261011/round4/`.

| Artifact | SHA-256 |
| --- | --- |
| `BLOCK_ORIENTATION_PROTOCOL.md` | `e07ffc093fa29773a9a17f34190dc49539312b9f8400136d290a28d29db05636` |
| `code/block_orientation_diagnostic.py` | `65936941d596f98ac764e869009268e1bac553681893769eac8a57df75997511` |
| `results/block_orientation/summary.json` | `c5e188ecc57d9ddd67754b279764079fe39bb450856dcb8498b5717c3054f3cb` |
| `results/block_orientation/rows.csv` | `e7cf390d6878a1e15b1d022c4f8a5be8a4367da505d810a80173e7d8b8d8f1a3` |
| `results/block_orientation/pairs.csv` | `951ae3c4e890a7d97df1674e800eab24dc27f789a9b3fe01beae406f76e6c4ba` |
| `review/r04_block_orientation_audit.py` | `6949e0b8ea9cf5f4425625feaf26d6588046a102a92d8ed91bdbfedd70c4fed6` |
| `review/BLOCK_ORIENTATION_RESULTS_AUDIT.json` | `1662bc454aed320f61bb80b10fe86d4b6c6747050abb9d2dc8a8273251338cf1` |

The audit JSON binds every final raw artifact, including all eight NPZ archives and the journal, and retains all 32 reconstructed pair outcomes and all 32 individual actual-rate loss changes. It also records independently verified input/reference hashes. The code review is separately preserved at `review/BLOCK_ORIENTATION_CODE_REVIEW.md`, SHA-256 `47a520b5348ab61585649257647146f7a6c87b6fa4cf9c9cff295840d35c8644`.

## What was independently reconstructed

The 64 keys are exactly four source states × two widths × two orientations × two clip thresholds × two rates, without duplicates or missing cells. The 32 pair keys are unique. Original p/m/v/age and metadata match the saved continuation-source archives exactly. Recomputed minibatch indices, source-row mappings and structure-row mappings match the prescribed seed and first-512 conventions. Growth retains all inherited state and starts the specified newborn coordinates at zero.

Both initial functions, all saved full raw gradients, before losses, and all 64 after-state fit/structure loss vectors reproduce exactly under the independent NumPy formulas in this environment. The finite-positive-epsilon score uses effective epsilon `1e-8/alpha`; the reported name `F_epsilon` is interpreted accordingly. The outgoing SVD singular values reproduce within 1.12e-16, and the fixed Hadamard basis is verified directly. No SVD sign matching or outcome-based direction selection was introduced.

| Checked identity | Maximum absolute discrepancy |
| --- | ---: |
| Common-scale outgoing Gram | 4.885e-15 |
| Output projector equality | 4.441e-16 |
| Actual incoming gradient vs augmented matrix formula | 6.939e-17 |
| Incoming gradient right-rotation relation | 6.592e-17 |
| Complete raw-gradient norm equality | 1.110e-16 |
| Clipping multiplier equality | 2.776e-17 |
| Fresh Adam incoming update divided by rate | 1.221e-15 |
| Paired inherited parameters p | 0 |
| Paired inherited first moments m | 3.469e-18 |
| Paired inherited second moments v / ages | 0 / 0 |
| Paired inherited contribution to full slope | 0 |
| Full-slope difference vs negative F-score difference | 1.776e-15 |

Every inherited group includes output bias c, not just hidden parameters. Global step and identity metadata agree; newborn outgoing gradients/updates/moments are zero and ages increment correctly. The reported 1e-9 algebra tolerance is satisfied by wide margins. Full slopes are reconstructed from the saved displacement divided by the step size, so their floating-point measurement is distinguished from the real-arithmetic theorem.

## Outcomes, including reversals

There are **16 pairs at the inherited rate**, formed from only four exposed source states. They are not 16 independent training replications. Hadamard has the larger training first-order F score in all 16; its finite-step training CE is lower in 14 and higher in two. Its structure CE is lower in ten and higher in six. There are no exact ties. All 32 clip-5 records are unclipped; all 32 clip-.02 records are clipped.

At rate 1e-6, all 16 paired training losses follow the coefficient ordering; the maximum observed-minus-predicted slope-difference magnitude is 2.3090231e-5. This is descriptive agreement at the prespecified rate, not a tuned numerical theorem threshold. Structure ordering already disagrees in six of these small-rate pairs because its gradient need not equal the training-minibatch gradient.

The table shows **Hadamard CE minus source-basis CE** after the inherited full Adam step. Negative means Hadamard is lower. All values are in CE units, rounded here; exact values and both individual changes from the common before-state are retained in the audit JSON and CSV.

| Source / width | clip 5: fit | clip 5: structure | clip .02: fit | clip .02: structure |
| --- | ---: | ---: | ---: | ---: |
| Optical e1 / 4 | -0.000392640 | -0.000598684 | -0.000397398 | -0.000603888 |
| Optical e1 / 8 | -0.001374650 | -0.002603055 | -0.001386886 | -0.002612619 |
| Optical e8 / 4 | -0.000239509 | +0.001337616 | -0.000250201 | +0.001326530 |
| Optical e8 / 8 | -0.000456352 | +0.002224732 | -0.000477717 | +0.002202561 |
| Pendigits e1 / 4 | +0.000244719 | +0.001006799 | +0.000075804 | +0.000976456 |
| Pendigits e1 / 8 | -0.000079711 | -0.002083833 | -0.000352371 | -0.002151753 |
| Pendigits e8 / 4 | -0.001128849 | -0.001094693 | -0.001251062 | -0.001291026 |
| Pendigits e8 / 8 | -0.002123709 | -0.000685448 | -0.002351443 | -0.001042276 |

Both training reversals occur at Pendigits event 1, k=4, one per clip threshold. The six structure disagreements are Optical event 8 at both widths and Pendigits event 1 at k=4, each at both clips. All 32 individual actual-rate fit changes from the before-state are negative. Structure changes are positive for both orientations in the eight Optical-event-8 records; “better than the other orientation” must therefore not be conflated with improvement from the common before-state. The maximum actual-rate observed/predicted training slope discrepancy is .226216589. Neither these reversals nor the structure disagreements contradict the scoped first-derivative identity.

## Cost and artifact reconciliation

The full journal reconstructs every summary category, charge count and example-visit count, with **191,281,304 declared work units**. Independent formulas from the saved shapes reconstruct **189,279,480** of that subtotal in forward, loss, gradient, matrix products, proposal, proposal supplement, state copy, external norm and Adam categories. The remaining **2,001,824** units are the explicitly enumerated score/array/comparison categories; their journal entries agree with the summary. This does not relabel those proxies as complete physical FLOPs.

Actual call counts are eight proposals, twenty full gradients, sixty-four Adam calls, forty separate forwards, 136 CE calls, eighty state-copy charges, sixteen separate norms and seventy-six matrix products. The operation grid and these counts match the source. All journal record/pair payloads match the CSV tables field by field. No failed or omitted case is being silently dropped.

The diagnostic reports 1.496328125 seconds through its declared timing boundary; final metadata/hash/summary overhead and this independent audit are separate. Final raw artifacts total **5,082,888 bytes**, including the completed journal and summary, below the predeclared 8 MiB storage budget. The pre-run estimate was 6,703,648 bytes final / 7,949,368 bytes including one temporary replacement. Peak disk use was not directly measured. The independently reconstructed audit took about .329 seconds and is not added to the diagnostic's scientific work subtotal; it is separately identified review work. Loading/preprocessing/scaling, RNG, hashing, filesystem, compression/report and Python overhead remain unmetered as declared.

The operational conclusion is limited: the fixed-subspace comparison successfully isolates the first-step inherited-state contribution, and the saved actual-rate reversals show why this local coefficient cannot replace the existing gate/refit decision. Keep the frozen pilot unchanged; no production proposal adoption or universal benefit follows.
