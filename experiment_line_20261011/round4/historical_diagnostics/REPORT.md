# Historical development diagnostics: probability quality and unit contribution

2026-10-12, HB01-corrected version. **The saved compact dynamic models contain units whose immediate removal is costly, but these diagnostics establish neither an indispensable-neuron guarantee nor a dynamic-model probability-quality advantage.** Same-width scratch controls have better mean development CE, Brier and descriptive ECE here. Limited recovery shows some individual units are replaceable even when immediate ablation is costly. The measurements concern archived checkpoints and a reused development split; they add no independent benchmark replication. The [identity addendum](IDENTITY_ADDENDUM_HB01.md) corrects the distinction between saved checkpoint paths and distinct numerical states; [v1 documents and manifest](versions/20261012_v1_before_hb01_identity_correction/PRESERVATION.json) remain preserved.

## Scope, provenance and execution

The prospective protocol and code/input/model hashes were frozen in `raw/freeze.json` before new metrics were computed. The cohort comprises eight archived optimization seeds (20112200–20112207), three Round 2 dynamic methods (screened, cached, grow_only), and Round 3 same-width scratch, fixed16 and budgeted-grid controls. The original request mapping yields **48 saved checkpoint paths with 64 method labels**, containing **40 distinct parameter states and 40 distinct full numerical states**. Labels referencing the same path were evaluated once. Identical states at different method paths were evaluated as originally planned; these repetitions do not add independent evidence. No seed or failed unit was discarded.

Only the official Pendigits **training** file, its existing split, saved full model/optimizer arrays and training-run histories were loaded. Fit has 5,242 examples and development has 1,132. The structure partition was not evaluated. No `.tes` file or `test_metrics.json` was loaded, and no new test prediction was made. Input and source hashes remain intact. Historical development and test exposure prevents treating this as a pristine evaluation; development metrics also informed the earlier tuning of these methods.

Execution used the existing NumPy environment and one BLAS thread. The forward batch covered both fit and development probability metrics plus **812 performed physical single-unit deletion evaluations, corresponding to 694 distinct source-state/unit pairs**. All 812 evaluations remain charged. Recovery used exactly the first two specified seeds and all units in four source models: **64 deleted-unit branches and four continuation branches**, each with 82 Adam updates from two full fit epochs. All raw results and refitted states are retained. The independent reviewer reconstructed the metrics, deletions, histories, streams, full-state ages and accounting from the saved arrays; see `../review/historical_audit.json` and `../review/audit_historical.py`. The coordinator's HB01 audit identified the denominator correction, independently confirmed here by source-array hashing in `identity_audit/identity_audit_v2.json`, without new forward evaluation or training.

## Probability quality on the reused development data

CE is in natural-log units; Brier is the unnormalized multiclass squared-error sum. ECE uses the fixed 10 confidence bins specified before outcomes, with empty bins retained in raw records. All table entries are means over the eight fixed optimization seeds. Width/quality comparisons inherit their original tuning, schedule and information-access differences and are descriptive, not a growth-path intervention.

| Model label | Mean width | Development CE | Accuracy | Brier | ECE (10 bins) |
|---|---:|---:|---:|---:|---:|
| Screened dynamic | 14.875 | 0.034853 | 99.039% | 0.015899 | 0.010909 |
| Cached dynamic | 14.750 | 0.034931 | 99.028% | 0.015927 | 0.010410 |
| Growth only | 16.500 | 0.032700 | 99.083% | 0.014822 | 0.008995 |
| Scratch at screened width | 14.875 | 0.029278 | 99.117% | 0.013805 | 0.004244 |
| Scratch at cached width | 14.750 | 0.029324 | 99.106% | 0.013685 | 0.004381 |
| Scratch at growth-only width | 16.500 | 0.026210 | 99.139% | 0.012669 | 0.005006 |
| Fixed16 | 16.000 | 0.027021 | 99.183% | 0.012614 | 0.004586 |
| Grid primary | 24.000 | 0.019624 | 99.415% | 0.008762 | 0.003092 |

The smaller dynamic fit/development CE gap is not evidence of better development quality. Screened dynamic has development-minus-fit CE **0.001149**, while its scratch counterpart has **0.016105**; scratch nevertheless has lower absolute development CE. Optimization horizon, schedule and structural decisions differ, so an overfitting/growth causal interpretation does not follow from the gap alone.

The CE decomposition also prevents a simplistic “more confident is better/worse” interpretation. Across the eight development prediction sets, screened dynamic's mean CE on incorrect predictions is **1.9130**, versus **2.4510** for same-width scratch; their incorrect-prediction mean confidence is **0.7022** versus **0.7615**. Scratch has fewer errors and lower CE on correct predictions (**0.007694** versus **0.016635**), yielding lower overall CE despite its more costly mistakes. Error predictions contribute **0.018378** of screened CE and **0.021652** of scratch CE. These pooled conditional summaries are weighted by subset sizes; they are not extra independent example/seed replicates.

All per-example development logits, probabilities, CE, confidence, Brier, correctness and predicted/true-class logit margins are saved. Reliability plots are descriptive and some low-confidence bins have very few observations; raw bin counts should accompany interpretation. Lower descriptive ECE is not a calibration guarantee. These development summaries **do not establish the cause of the prior test CE/accuracy disagreement**, and no test result was recomputed or used to choose an explanation here.

![Development probability diagnostics](figures/probability_quality.png)

## Immediate contribution and birth/death histories

Every final unit is physically removed in turn, slicing incoming/outgoing weights, biases and all relevant optimizer arrays. The measured effect is `CE(deleted checkpoint) - CE(original checkpoint)` on development, with other surviving parameters fixed. All these are actual dense-shape interventions rather than zero masks. The denominator below counts unit measurements within each labelled cohort; path aliases and identical states across method paths mean the rows must not be summed into a larger evidence count. The per-method 119-unit screened denominator remains valid.

| Model label | Units measured | Delta CE <= .002 | Median delta CE |
|---|---:|---:|---:|
| Screened dynamic | 119 | 0 | 0.059408 |
| Cached dynamic | 118 | 0 | 0.060315 |
| Growth only | 132 | 1 | 0.047598 |
| Scratch at screened width | 119 | 0 | 0.067855 |
| Scratch at cached width | 118 | 0 | 0.069394 |
| Scratch at growth-only width | 132 | 0 | 0.050160 |
| Fixed16 | 128 | 0 | 0.057043 |
| Grid primary | 192 | 7 | 0.017233 |

Thus every final screened unit exceeds the inherited `.002` immediate-CE threshold in this particular development measurement. The smallest screened increase is **0.002963**. This establishes a narrow fixed-parameter fact, not individual indispensability under retraining, joint unit changes, another dataset, another loss margin or additional training. Units interact and these deltas are not additive. No unit-level significance test treats them as independent samples.

Accepted trajectory histories conserve unit counts exactly:

| Dynamic method, all eight seeds | Initial units | Accepted births | Deaths | Final units | Surviving initial / born |
|---|---:|---:|---:|---:|---:|
| Screened | 64 | 68 | 13 | 119 | 59 / 60 |
| Cached | 64 | 68 | 14 | 118 | 59 / 59 |
| Growth only | 64 | 68 | 0 | 132 | 64 / 68 |

Births count units accepted into the selected trajectory; rejected growth candidates are excluded. Each unit has a recorded birth event, selected-epoch marker, death event when applicable, and final survival/age. The selected-epoch marker identifies the end of the structural refit block, not the exact instant a new tensor was constructed. Survivor-age versus immediate-loss correlations are saved per model as descriptive associations. Survival, birth cohort and age are not interventions: the controller selected which units survived, and the dead units do not have observable final-checkpoint ablation values.

## Recovery under a fixed fit-only budget

Each deletion and continuation starts from its source checkpoint's **full** saved Adam state. Every branch within that checkpoint receives the same ordered two-epoch fit stream, clipping and fixed terminal learning rate. The rate is the last actually applied archived rate, without resetting moments or ages. The recovered effect is relative to continued fitting, not relative to the frozen source CE.

| Source | Width | RNG epochs | Fixed refit LR | Continuation CE | Immediate <= .002 | Recovered <= .002 | Recovered <= 0 |
|---|---:|---|---:|---:|---:|---:|---:|
| Screened, 20112200 | 15 | 60, 61 | .01 | 0.042007 | 0/15 | 0/15 | 0/15 |
| Screened, 20112201 | 17 | 60, 61 | .01 | 0.030459 | 0/17 | 1/17 | 0/17 |
| Same-width scratch, 20112200 | 15 | 90, 91 | .00701727 | 0.035456 | 0/15 | 1/15 | 0/15 |
| Same-width scratch, 20112201 | 17 | 120, 121 | .01 | 0.024740 | 0/17 | 2/17 | 2/17 |

Short refitting turns **1/32** screened-unit deletions and **3/32** same-width scratch deletions into effects within `.002`. Both nonpositive effects occur in the second scratch checkpoint and are retained, including the minimum **−0.000927**. These counts do not establish a statistically supported difference in unit usefulness between training methods. The two source seeds, different training histories, distinct terminal rates and absolute minibatch epochs restrict the intervention interpretation to each checkpoint. The prescribed short budget may leave recoverable solutions undiscovered; failure to recover within two epochs does not prove irreducibility. Multiple individually affordable deletions cannot be combined from these data without a new intervention.

![Immediate and recovered unit contributions](figures/unit_contributions.png)

## Costs, numerical checks and retained correction

Physical-forward diagnostics took **1.662 s**, with process high-water RSS **85.46 MB**. Recovery took **1.344 s**, with RSS **47.96 MB**. These are measured computational batches on a shared CPU, including their scripted checkpoint/file work; they are not portable deployment speed estimates. Summary/plot regeneration has its own timing record. Earlier font-cache startup and authoring time are not reconstructed as measured learner time.

The declared proxy separately charges diagnostic forward/CE/statistics, physical removal copies, all branch evaluations/refits and continuation exactly once per source. Proposal and shadow costs are explicitly zero because neither operation occurs. The mathematical forward proxy is `2n(dh+hc)+2nh+nc`; stable CE adds `n(4c+3)`. Probability summaries reuse exponentials for softmax/CE, charge `5nc+3n`, and use the explicit conservative statistics proxy in code. Recovery training and copy charges retain the original approximate train/copy formulas. These are operation proxies, not exact hardware FLOPs or calibrated time.

- Forward batch: **1,297,498,284** proxy units.
- Recovery raw ledger: **2,163,545,060**.
- Reviewer correction for an omitted second per-branch difference reduction: **154,020** units, detailed in `ACCOUNTING_ADDENDUM.md` and `raw/accounting_addendum.json`.
- Corrected recovery: **2,163,699,080**; combined diagnostic work: **3,461,197,364**.

The frozen code, raw ledgers and outputs remain unchanged. The accounting correction is additive and changes no numerical outcome. Independent audit reconstructed **48 checkpoint-path hashes/aliases, 96 fit/development probability summaries, 48 per-example archives, all 812 performed physical-deletion CE values, birth/death conservation, and all 68 recovered-state metrics/ages/stream arrays**, with zero discrepancy in physical-deletion values. HB01 subsequently clarified that the 48 paths contain 40 distinct full states and the 812 evaluations represent 694 distinct source-state/unit pairs. The frozen numerical summaries retain their original path-count fields; the versioned identity audit supplies the corrected interpretation. Every planned branch completed; no unsuccessful task, seed or unit was silently dropped.

## Implications for the research objective

This milestone operationalizes three different notions: immediate functional contribution, contribution after a short controlled recovery, and observed survival. They provide useful diagnostics for compact autonomous learning, but cannot be substituted for each other. No claim that “every neuron matters” follows solely from a narrow architecture or positive immediate ablation loss.

The present evidence does not repair the missing useful task-quality/final-size/total-cost advantage. The new task study should retain fair information access and competent compact fixed/scratch controls, report probability quality and accuracy separately, and use these diagnostics without turning the historically reused development set into a confirmation source. No mechanism or threshold was retuned from these outcomes.
