# Round 2 theory interface — completed 2026-10-11

The finite-step question is now resolved for two proposed screens: neither should be adopted as a hard rejection rule. This interface concerns actual tanh / all-parameter / retained-local-age-Adam deletion versus common continuation, not the earlier fixed-feature exact-refit result. No experiment files or decision rules were changed.

## Actual decision and proved sufficient condition

For q deleted units, define ΔK = mean structure CE after delete-then-K-updates minus mean structure CE after the same K continuation updates. A deletion is eligible if ΔK≤.002. To compete with continuation under CE+.001*width, it must also satisfy ΔK≤.001q. Thus τq=min(.002,.001q). This is real-arithmetic competitiveness; the actual floating score can resolve exact mathematical ties differently. Current recorded candidates are far from that rounding ambiguity.

A coordinate Adam radius from the sliced p/m/v/age state, learning rate .003 and clip5 is propagated through tanh/readout to empirical CE bounds. A lower difference >τq is sufficient to reject in real arithmetic. Hidden features and all output coordinates may move. No smoothness/stationarity/output-only assumption is used. NumPy execution uses ordinary floats, so rigorous outward-rounding would be needed for operational certification.

## Frozen training-side diagnostic

Four original final DEVELOPMENT states, adaptive_full/fixed32 × seeds10111000/10111001; widths20/23/32/32. All single deletions plus one four-unit FIT-ranked block per state:111 candidates. Original streams at epochs60/61 give42 shared updates, retained Adam state, no retuning. Final-checkpoint diagnostic ignores maturity. No test file, test metrics or new task outcomes read.

- Bound: **0/111 safe rejections**; minimum/median CE interval width59.80/84.84, versus thresholds.001/.002. All555 checkpoint rows and316905 per-example enclosure checks passed. It currently adds work and saves no refits.
- Train-then-delete alternative: **27 false rejections among48 actually competitive candidates**,1 false retention among63 noncompetitive; MAE.004503. Do not substitute its threshold result for full candidate refit.
- Immediate/one-update/five-update false rejections:29/29/24 of48. Unchanged thresholding is unreliable even after some recovery.
- **Post-hoc one-epoch supplement** responding to this line's interface: correlation.917 with42-step differences, but17 false rejections under early use of the final threshold. Deletion-only midpoint score Δ21−.001q places the eventual best eligible deletion first in4/4 states. This is descriptive and not your mixed growth/deletion opportunity distribution; it does not validate q=1 survivors.

A smallest saved train-then-delete failure is adaptive_full seed10111000, width20, delete index0: predicted Δ=.00152897, actual Δ42=.00040703, τ1=.001. Files: `results/finite_refit_rows.csv`, `finite_refit_summary.json`, `supplemental_diagnostics.json`.

## Adam-state obstruction and precise scope

Two explicit initialized 5→4-unit tanh/CE/Adam states have the same current parameters, ablations, current gradients, ages and second moments. Only the first moment of the deletable hidden bias differs in sign. After42 actual updates, Δ=+.01262759 versus−.01278909, crossing the actual.002 eligibility gate; an elementary induction proves >.0115 versus<−.0117.

This rules out universally exact non-abstaining decisions from the common instantaneous observations over that initialized-state domain. It does not rule out conservative intervals/abstention, useful state-blind screens on narrower domains, or state-aware prediction. The moments are compatible with norm-bounded optimizer-input streams; full state reachability from actual CE-network training is **not proved**. The synthetic fit/gate label frequencies differ. The actual learner already stores the state this construction varies.

## Costs and recommended use now

Candidate fitting kernel7.636B declared units; final bound kernels1.008B; cached proxy including sharedforward.01467B. Full diagnostic scientific-work model including intermediate validations/ranking/copies/bounds14.625B units, not literal FLOPs. Original total elapsed2.916s and peakRSS82.5MB are descriptive. Timers cover different setup/checkpoint costs; do not turn them into production speedup ratios. Exhaustive diagnostics are charged as research, not saved training.

Keep your StageA exact cached ablation optimization separate. StageB one-epoch allocation can be evaluated as the planned heuristic: same streams, continuation retained, original gates applied after two epochs, and screened-out full-refit winners measured by shadows without feeding back. We supply no early-rank certificate or population guarantee. Do not retrofit bounds or proxy thresholds into the frozen experiment protocol based on these observations.

Prior art: ProsPr already unrolls finite optimization and permits Adam; AGT/FullCert already use training reachability followed by objective bounds. Our claim is the exact implementation-specific reduction and negative diagnostic, not a new pruning principle. See `research/PRIOR_ART.md`, `CLAIMS.md`, `review/INDEPENDENT_REVIEW.md` and the manuscript.

Historical note: the old theory interface's initial active-development heading is stale but preserved with its later established-result update. Round2 is the current interface.
