# Fixed-subspace block orientation: completed source check

R04-T01 follow-up to HB01. The 64 prespecified full Adam updates passed the model-to-code checks. Rotating an actual 4/8-unit proposal basis preserved the output subspace, full initial clipping and first inherited-parameter update, while changing the newborn loss coefficient. A better coefficient still failed to guarantee a better finite-step fit loss or structure loss. No proposal rule or unseen-task arm is changed.

## Why this adds an implementation control

The earlier one-unit comparison changed its outgoing subspace and could change global clipping and the inherited update. Here the two outgoing blocks are O and Q^T O, with Q a fixed normalized Hadamard matrix. Their common scale, orthogonality, span and Frobenius gradient norm agree. Consequently the complete old Adam update agrees even with inherited nonzero moments and unequal local ages. The difference of full first-order loss slopes equals the negative difference of newborn F_epsilon scores; old parameters need not be frozen.

The corresponding paper derivation and valid two-unit finite-step CE witness are in `research/BLOCK_ORIENTATION_ASSESSMENT.md`, independently checked in `review/BLOCK_ORIENTATION_MATH_REVIEW.md`. The three exact mathematical statements are recorded in the separate `FORMALIZATION_DELTA_ORIENTATION.md`, with kernel status pending. Direct finite-epsilon Adam rotation dependence and classical block L1-PCA precedents are documented in `research/BLOCK_ORIENTATION_PRIOR_ART.md`. This is a scoped application, not a new optimizer, new rotation-search method or claimed novel principle. Tanh does not have an all-time bilinear rotation gauge.

## Prespecified execution and algebra checks

`BLOCK_ORIENTATION_PROTOCOL.md` fixed the four already exposed Optical/Pendigits midpoint states, two block sizes 4/8, two orientations, clip 5/.02 and rates 1e-6/inherited. These give 64 single updates and 32 paired comparisons. The production SVD proposal recipe is evaluated on the fixed 256-example diagnostic minibatch, including its charged but discarded random QR. These directions are not presented as reconstructions of the historical full-population proposals. All ten source classes and requested columns are retained regardless of observed singular values. The first 512 exposed structure rows are scored separately.

All recorded initial fit/structure logits agree within the fixed 1e-9 tolerance. Across the 32 pairs, maximum discrepancies are:

| Check | Observed maximum |
|---|---:|
| Output projector | 4.4409e-16 |
| Incoming-gradient right-rotation identity | 6.59195e-17 |
| Complete raw-gradient norm | 1.11023e-16 |
| Clipping multiplier | 2.77556e-17 |
| First updated old parameters | 0 |
| First updated old first moments | 3.46945e-18 |
| First updated old second moments/local ages | 0 |
| Exact fresh Adam incoming-update formula | 1.22125e-15 |
| Difference of full slopes versus newborn-score difference | 1.77636e-15 |

The table rounds nonzero maxima upward. Equality of old parameters, second moments and ages is an observed float64 result for these records, not a theorem of bitwise arithmetic. New outgoing gradients and parameter updates are zero. Clip 5 is inactive for all 32 records at that threshold; clip .02 is active for all 32 stress records. At eta 1e-6, the largest absolute discrepancy between observed paired CE slope difference and its prediction is 2.30903e-5; all 16 small-rate pairs favor Hadamard on the fit batch. This finite-difference check is descriptive and was not used to retune the rate.

## Finite-step outcomes retained without selecting a rule

At the inherited task rates, Hadamard has the better first-order coefficient in all 16 state×width×clip comparisons. Actual fit CE favors it in 14/16; structure CE favors it in 10/16. At the actual clip 5 alone, the counts are 7/8 and 5/8. These are repeated conditions on four exposed states, not independent trials, significance tests or a new-task performance estimate.

A concrete failure occurs for Pendigits event 1 with four newborn units, clip 5 and eta .01. The predicted Hadamard-minus-source slope difference is −0.0993649, yet its actual fit CE is **0.000244719 higher** and its structure CE is **0.00100680 higher**. At clip .02 the same first-order preference also reverses on finite-step fit CE. In Optical event 8, both 4/8-unit rotations improve the fit loss but worsen structure CE under either clip level. These counterexamples remain in the raw records.

Thus holding clipping and old updates fixed isolates the local orientation effect but does not remove finite-rate nonlinearity or between-batch disagreement. The results do not justify Hadamard adoption, a search over rotations, a full-refit guarantee, or a new arm in the cleared Landsat pilot. The source-verification question is answered; repeat runs on these same states are unnecessary.

## Execution, cost and evidence

Executed script SHA-256: `65936941d596f98ac764e869009268e1bac553681893769eac8a57df75997511`.
Protocol SHA-256: `e07ffc093fa29773a9a17f34190dc49539312b9f8400136d290a28d29db05636`.

The run records 1.496328 seconds, native macOS peak process RSS 51,593,216 bytes, and 5,082,888 bytes of final artifacts. Its pre-run estimated peak with one atomic NPZ replacement was 7,949,368 bytes, below 8 MiB. Eight compressed state archives preserve original states, both birth states, gradients, matrices and all 64 complete after states; CSV rows and 32 paired records retain individual outcomes and residuals. The output directory was created exclusively and no failed or successful run was overwritten. The run completed once without failure. The active-control/STOP checks and 120-second guard remained enabled.

Declared work is **191,281,304** operation/copy proxies, including 8 production proposals,20 complete gradients,64 Adam updates,16 grows plus 64 deepcopies,40 separate diagnostic forwards,136 CE calls, and explicit matrix/scoring/comparison work. Input loading/preprocessing, RNG generation, hashing, Python control and serialization/review overhead are explicitly outside that proxy. Work reservations are charged before attempted operations; these are not literal FLOPs or evidence of efficiency.

Combined with the two earlier root diagnostics, the adjusted Round 4 root subtotal is **4,989,831,056** proxy units and 2.490268 seconds of recorded successful execution. The independent synthetic conjugacy run and analyzer self-check remain separate, and the first failed synthetic check/unmetered overhead remain unknown rather than zero.

| Raw artifact under `results/block_orientation/` | SHA-256 |
|---|---|
| `summary.json` | `c5e188ecc57d9ddd67754b279764079fe39bb450856dcb8498b5717c3054f3cb` |
| `rows.csv` | `e7cf390d6878a1e15b1d022c4f8a5be8a4367da505d810a80173e7d8b8d8f1a3` |
| `pairs.csv` | `951ae3c4e890a7d97df1674e800eab24dc27f789a9b3fe01beae406f76e6c4ba` |

The summary binds every input and NPZ hash. The independent code review is `review/BLOCK_ORIENTATION_CODE_REVIEW.md`; the separate saved-output reconstruction is recorded in `review/BLOCK_ORIENTATION_RESULTS_REVIEW.md`. Neither is a Lean proof or an independent dataset replication.
