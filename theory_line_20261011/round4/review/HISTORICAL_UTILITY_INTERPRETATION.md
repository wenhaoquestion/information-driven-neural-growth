# Independent interpretation of historical unit and probability diagnostics

Task R04-T01, local2026-10-12. **Decision: the reports' scoped claims are supported; no material conflict with the current theory mechanism brief/results was found.** Positive instantaneous deletion costs do not establish irreducibility after training, and the development probability metrics do not establish the cause of earlier test behavior. No new training, forward pass, recovery rerun, test-file access or held-out-array read was performed for this review. CONTROL was active and STOP absent before each batch.

## Evidence checked without rerunning models

Read the historical INTERFACE, REPORT, ACCOUNTING_ADDENDUM, independent `historical_audit.json`, summary and saved forward/recovery JSON records. The independent audit reports reconstruction of48 unique models,64 labelled records,96 fit/development probability summaries,48 development-array archives,812 physical deletions and68 recovery branches; its immediate-delta discrepancy is zero. This review independently recomputed the aggregate values below from those saved JSON records, rather than treating report prose as evidence. It did not repeat the previous saved-array audit.

There are48 unique model records with64 aliases and812 single-unit deletion entries. Aliases must not be summed as additional models. All eight method-label cohorts contain eight seeds, but unit observations within and across aliased models are dependent. The record counts cannot be used as an independent-sample denominator for inference about methods or datasets.

## What each unit measurement establishes

Let `s` be the complete saved model/optimizer state and `D` the named reused development set. The immediate effect

\[
\Delta_j(0)=L_D(\mathrm{delete}_j(s))-L_D(s)
\]

holds every surviving parameter fixed. It answers what this particular physical removal does immediately. For the eight screened states, all119 final-unit values exceed0.002; minimum0.0029633014 and median0.059407876. The corresponding same-width scratch cohort also has119/119 values above0.002, with median0.067854708. This supplies no distinctive screened-method guarantee, and larger marginal disruption is not automatically better unit quality or stronger population necessity. Joint deletions, redistribution among units, changed parameters and longer optimization are different interventions.

The recovery effect is

\[
\Delta_j(2)=L_D(T_2(\mathrm{delete}_j(s)))-L_D(T_2(s)),
\]

where both branches receive82 updates over two common source-specific fit epochs, source-specific last-used fixed LR, clip5, and inherited/sliced moments and local ages. The common continuation matters: it is not the frozen source reference. For example, screened seed20112200 continuation increases development CE from0.041009315 to0.042007104. Subtracting the frozen source instead would shift every recovered effect by0.000997790 and answer a different question.

The exact saved counts are:

| Source | Deleted units | Recovered <=.002 | Recovered <=.001 | Recovered <=0 |
|---|---:|---:|---:|---:|
| Screened20112200 |15|0|0|0|
| Screened20112201 |17|1|1|0|
| Scratch20112200, width15 |15|1|1|0|
| Scratch20112201, width17 |17|2|2|2|

All64 deletions started above0.002 immediate cost. A particularly clear counterexample to immediate-cost indispensability is scratch20112201 unit16: immediate CE increase0.0872175973, but recovered difference **-0.0009265713** against its continued model. Screened20112201 unit18 moves from immediate0.0029633014 to recovered0.0005204609. These observations support *replacement within this finite intervention and empirical tolerance*. They do not establish permanent redundancy, a method-level utility difference between1/32 and3/32, or safe simultaneous deletion of the individually affordable units.

The0.002 threshold is the controller's deletion eligibility tolerance, not its entire score rule. For one-unit deletion with width price0.001, competitiveness against continuation also requires `Delta<=0.001`; exact equality is favored by narrower width. The saved four affordable deletions happen to meet this tighter threshold too, so counts remain1/32 versus3/32. They still were not competing against the production full structural menu, and their source-specific82-update recovery is not a complete replay of a future controller event. Avoid labeling these counts as observed production deletion selections.

The source streams differ across methods (epochs60/61 versus90/91 or120/121), and one scratch rate is0.00701727 while the others are0.01. Within-source comparisons are controlled; cross-method recovery-count differences combine different optimization histories, terminal rates and streams. Failure to recover within82 steps supplies no lower bound on all future recovery. A negative recovered difference is a realized empirical comparison, not a guarantee of a population improvement.

Birth/death arithmetic independently checks: screened64+68-13=119; cached64+68-14=118; grow_only64+68=132. These count committed births only. Survival and survivor age describe the selected history; they do not randomize birth/death decisions, and dead units have no final-state ablation measurement. The reports correctly avoid treating age correlations as causal usefulness.

## Probability quality and the tempting incorrect explanation

Saved-record recomputation gives screened versus same-width scratch development means:

| Metric | Screened | Same-width scratch |
|---|---:|---:|
| CE |0.034853481|0.029278289|
| Accuracy |0.990393110|0.991166078|
| Unnormalized multiclass Brier |0.015899281|0.013804870|
| Descriptive10-bin ECE |0.010909008|0.004243545|

Thus the retained scratch checkpoints have better mean values on this reused development split. The larger scratch development-minus-fit CE gap (0.016105 versus0.001149) does not reverse that absolute comparison or prove that dynamic training reduced overfitting. These development observations were exposed to prior tuning, and the two procedures differ in schedules, histories and information use.

The pooled CE decomposition is internally consistent. Across9056 seed/example predictions, screened has87 errors and scratch80. Screened error-conditional CE1.913049 is lower than scratch2.450993; error-conditional confidence0.702166 is also lower than0.761487. Nevertheless, scratch has fewer errors and lower correct-conditional CE0.00769438 versus0.01663484. Error predictions contribute0.01837845 of screened overall CE and0.02165188 of scratch overall CE; combining with correct-prediction contributions recovers the reported total CE exactly to numerical rounding.

These are subset-size-weighted descriptive decompositions, not9056 independent examples or a causal account of earlier official-test behavior. A lower empirical ECE with one fixed binning is not a calibration guarantee. The data therefore do not warrant a general “dynamic has better probability quality” or “scratch is overconfident, explaining the test result” conclusion. REPORT and INTERFACE correctly reject those extrapolations.

## Accounting and compatibility with the theory artifacts

The additive correction is exact under its declared model:68 branches times `(2*1132+1)` gives154,020 additional subtraction/reduction units. Original recovery2,163,545,060 becomes2,163,699,080; adding forward1,297,498,284 gives **3,461,197,364**. This matches the independent audit. Original code/results are preserved, and proxy units are not literal hardware FLOPs.

`MECHANISM_BRIEF.md` already distinguishes instantaneous removal, fixed-budget recovery and survival and warns that small width does not imply every neuron matters. `MECHANISM_RESULTS.md` likewise rejects an every-neuron guarantee and distinguishes removal/recovery from full training-path interventions. There is no material contradiction. The new Adam/SVD one-step mechanism results cannot turn these empirical unit measurements into a long-horizon recovery guarantee; the historical measurements also do not validate a proposed newborn score or authorize a new direction-selection arm.

**One operational implication for current work:** preserve an explicit measurement label in the current interface and reports—`immediate / retained parameters / frozen source` versus `82-update recovery / inherited state / paired continued source`—and do not use the first as a pruning or indispensable-neuron certificate. The already frozen Landsat algorithms, arms,0.002 eligibility rule, primary endpoint and stopping plan need no modification from these historical outcomes. Both the full predictive quality/size/cost gate and any broad unit-necessity claim remain unmet.

## Exact source hashes

| Artifact | SHA-256 |
|---|---|
| Historical `INTERFACE.md` | `6f2f501d07171dd27564e194f3f23d895fbdb99b0bd083426dcc6346b4acaec5` |
| Historical `REPORT.md` | `a1495113f68fc507414c592b68ef1a9f445d86bd41e7e4366e63c6bda79895b4` |
| Historical `ACCOUNTING_ADDENDUM.md` | `a2ada595d11ee6ad635744d4cc3a56009c3970127ad73b61dea7bf3018ab445d` |
| Experiment `round4/review/historical_audit.json` | `618bdaf5b8e9034d7a3c69cc9e5b53e9497a6a00ccc655ec655d404349c89c00` |
| Historical `summary.json` | `9e9dbdad85cc42d17fc4f6ade75b7cbc02846821ea18da597609f1eed13a6c13` |
| Historical `raw/forward_records.json` | `eb7cb796324d7b7a1a365d6b102dd94c6f36f78d3d9ec4678c823e28eb430f7e` |
| Historical `raw/recovery_records.json` | `9797cfa7e0bb000e76798a0122995a1c68e6dbee49ad3421c6302c649438bc61` |
| Historical `raw/accounting_addendum.json` | `2c34be273e108b9ae8172689b95c3c3026cff0c81b3ce8e4ae62ca9f67238832` |
| Historical `raw/freeze.json` | `0083c0f65f8dfe0f2a301743cfdbca0d8a330e065ae4a9ee5e5a0d052a6f8813` |
| Theory `round4/MECHANISM_BRIEF.md` | `f479f50ee612cefa8eb331211d8471e068017db2f89315c83961bae604f3091f` |
| Theory `round4/MECHANISM_RESULTS.md` | `76fe53618527383850f0802ca05c6d79bb97a102530a4a7e6c27a8798392305f` |
