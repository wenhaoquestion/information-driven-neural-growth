# Independent review of R04-E01 historical diagnostics

Status: numerical, history and accounting reconstruction complete. This is a scoped review of archived Pendigits training/development diagnostics. It does not clear or substitute for the separate new-task protocol review. No official test file or saved test-metrics file was read. The diagnostic source freeze and raw records remain unchanged.

`audit_historical.py` independently recomputes logits/probabilities and all CE, accuracy, multiclass Brier, confidence, margin and fixed-bin reliability summaries for 48 saved model paths with 64 method/seed aliases. All 96 fit/development summary sets and all 48 development per-example archives match exactly. Shared aliases are not additional model replications. The CE/Brier/calibration summaries concern already reused development samples.

HB01 identity correction: the 48 checkpoint paths contain 40 distinct parameter states and 40 distinct full numerical states. The 812 performed physical deletions represent 694 distinct source-state/unit pairs; 118 evaluations repeat an intervention under another method path. `historical_identity_audit.json` independently reproduces these counts from every saved array, including optimizer state and unit identities, with no forward call. All performed evaluations remain charged; equal-state repetitions add no independent evidence.

All 812 immediate physical unit-deletion losses were reconstructed from saved source arrays with zero discrepancy. Accepted births and deaths were reconstructed from the selected candidate at every saved event, excluding rejected proposed changes. Initial units plus accepted births minus accepted deaths equal final width for all 48 sources, and final identities/birth events agree with model arrays. These checks support the stated intervention/history definitions; small width or survival alone cannot establish usefulness.

For all 68 recovery branches across four prespecified source states, the audit reconstructs initial and final development losses, immediate and recovered deltas, source-specific terminal rates, absolute epoch streams, saved minibatch indices/offsets, update counts and coordinate-age increments. Each source has one continuation, reused and charged once, plus every physical single-unit deletion. The code supplies identical ordered fit minibatches within each source, with the saved optimizer-state slicing. This is a within-checkpoint deletion-versus-continuation intervention. Different dynamic and scratch terminal rates/epoch indices remain a between-source confound and are explicitly disclosed.

The screened and matched-scratch groups each have 119 final units across eight seeds. Every one of those immediate deletions increases development CE by more than .002 at the frozen weights. This is meaningful immediate contribution on the recorded sample, not proof that every unit is population-necessary. In the two-seed recovery subset, 1 of 32 screened removals and 3 of 32 scratch removals have recovered loss increase at most .002 after two epochs. These are dependent unit outcomes under a short specified recovery budget, not independent successes or a causal method superiority comparison.

The diagnostic development means favor scratch over screened on CE (.029278 versus .034853), Brier (.013805 versus .015899) and fixed-bin ECE (.004244 versus .010909). This does not establish the cause of the previously observed test CE reversal. Probability quality can change across samples; these development calculations alone do not demonstrate test overconfidence, source shift or a calibrated generalization guarantee. No calibration fit, checkpoint change or new predictive evaluation is warranted by this scoped audit.

## Explicit accounting correction

The reviewer found one omission: recovery computed both immediate and post-refit loss differences but charged only one subtraction/reduction per branch. The original records and frozen code are preserved. The transparent [accounting addendum](../historical_diagnostics/ACCOUNTING_ADDENDUM.md) adds 68 × (2 × 1132 + 1) = 154,020 units, including the four continuation branches whose zero-valued difference was still computed.

Independent reconstruction confirms:

- Forward diagnostics: 1,297,498,284 proxy units.
- Raw recovery: 2,163,545,060 units.
- Corrected recovery: 2,163,699,080 units.
- Corrected combined diagnostics: 3,461,197,364 units.

All per-source corrections and raw ledger categories match. These are declared analytical proxies, not exact FLOPs. Audit replay/array inspection, plotting and orchestration are extra overhead. No numerical rerun or outcome-dependent model change was needed. No unresolved numerical, source-integrity or accounting blocker remains for the historical-diagnostic scope.
