# R04-T02: interpretation of the locked Landsat pilot

**Disposition: close the completed pilot as unresolved under its primary rule; do not extend its seeds, retune it or adopt the unchanged controller as a useful quality–cost improvement. The saved-ledger question investigated here rejects a restricted trigger-only remedy; pivot the next bounded work to a source-level edit-event cost contract before considering further training.** A narrow descriptive result supports screening relative to the more expensive cached controller. It does not satisfy the overall small-start research objective.

## What was independently checked

The evaluation lock is `fc01843f455a6b345603c95d64b98f82f2a94446de244609a4f47945fc16e776`. The protocol, analyzer and necessary locked selections match that lock. `verify_interpretation.py` independently joins the 46 saved evaluator/seed records to all seven aliases and eight seeds, checks matched widths/parameters, and reconstructs the primary and secondary seed intervals and ratios. Seventeen small original artifacts, including the draft report at review cutoff, are preserved under `sources/`; exact hashes and calculation results are in `INTERPRETATION_CALCULATIONS.json`.

This is an interpretation and scalar-accounting review. It does not rerun the evaluator, load official test data, reconstruct predictions or repeat the coordinator's full numerical audit. The coordinator's completed `HB03_EXPERIMENT_FINAL_AUDIT.md` independently accepts the locked numerical evidence and primary classification. Experiment delivery message R04-E01-M010 supplies final manifest `03f5c7572c29a3907bf2c2a15835bf7f4506cf4010533c61ebb8e3da0e5af5f4`; its report/interface, ledger and review snapshots are preserved separately in `final_delivery_sources/`, bound by `FINAL_SOURCE_RECEIPT.json`. Final report and interface confirm the interpretation here. There are 46 evaluated checkpoint paths, 44 distinct complete returned states and 56 labelled seed records; all executed paths remain charged.

Eight optimization seeds on one fixed split are not eight datasets or independent image scenes. The interval conditions on this data, model-selection design and shared tuning evidence; it does not quantify all sources of generalization or HPO uncertainty.

## The two primary routes both fail

Let Δ be scratch-minus-screened test cross-entropy. The reconstructed estimate is **+0.0013501884**, with two-sided 95% t(7) interval **[−0.0083260678, +0.0110264446]**. The eight paired differences include four positive and four negative values. This interval crosses zero and both practical-margin boundaries ±0.005. It establishes neither equivalence, scratch noninferiority under the protocol, nor a practically meaningful screened advantage.

| Frozen route | Required quality condition | Observed quality | Required fitting-cost ratio | Observed ratio | Decision |
|---|---|---|---|---|---|
| Useful conditional scratch | upper Δ ≤ .005 | .0110264: fails | scratch/screened ≤ .85 | .4401926: passes | Not established |
| Useful dynamic path | lower Δ > .005 | −.0083261: fails | screened/scratch ≤ 1.15 | 2.2717327: fails | Not established |

The quality limitation is uncertainty about a task-conditional difference, not evidence that the procedures are equivalent. The cost failure is already observed in the fixed ledger: even exact knowledge of quality would not make the current cost ratio meet the dynamic rule. At the observed scratch cost, screened would need to reduce mean fitting work from 4.256643232 billion to at most 2.154804445 billion units, a saving of **2.101838787 billion, or 49.3778%**, before its cost limb could pass. Every observed seed pair also exceeds 1.15; this is not a claim that all possible future seeds must do so.

The paired accuracy difference favors scratch by 0.2875 percentage points, with descriptive interval [0.1063, 0.4687] points. This does not replace CE after seeing outcomes. The selected widths and allocated sizes of screened and its scratch control agree by construction: mean width 17.25 and 747.75 parameters. There is no independent size advantage in that primary comparison.

## What the secondary evidence can support

The screened/cached fitting-work ratio is .7964892, a **20.3511% reduction**. Their screened-minus-cached CE interval is [−.004957, +.001846], so it meets the stated secondary .005 quality reference and 15% work-reduction reference descriptively. This is a useful narrow observation for the existing q=1 implementation on this fixed pilot. It is not a multiplicity-adjusted success claim, universal ordering guarantee, or evidence that dynamic learning beats competent fixed learning.

Other secondary comparisons expose tradeoffs. Against fixed16, screened has lower observed CE (difference −.007898, interval [−.013297, −.002499]) but 2.445 times fitting work and 7.74% more allocated parameters. Against the selected width-24 grid procedure, screened uses 27.96% fewer allocated parameters but 1.642 times fitting work; its CE difference is +.004228 with interval [−.002316, +.010773]. Neither contrast demonstrates the full desired quality–size–cost improvement.

Screened versus grow-only is **not a pure deletion ablation**. In the frozen kernel, only `screened` uses midpoint q=1 screening; `grow_only` both disables deletion and retains the cached full-candidate refit route. The protocol's informal “deletion ablation” label must not be used for causal attribution. Keep the frozen comparator and outcomes, but interpret them as a joint procedure contrast. The approximately 22.76% parameter reduction relative to grow-only does not prove deletion alone caused it, or that every retained neuron is useful.

All procedures share row pools, horizon and selection opportunities in the declared sense; they do not share gate-query counts. Screened averages 309 gate-loss calls versus scratch's 25 (12.36 times as many calls on the same rows). These observations concern complete adaptive procedures, not an isolated growth path with identical information use. Compactness, nonzero weights and survival are not deletion/recovery utility measurements. The historical recovery diagnostics cannot establish necessity of the Landsat units.

## Architecture discovery and repeated-delivery arithmetic

Let D=4.256643232 and S=1.873742996 be observed mean complete fitting costs in billions. Let H_D=45.441759357 be screened tuning/selection; H_S=112.105520748 be exact-width tuning for the observed pool {15,16,17,18,20}; H_new=91.215999936 be only its new-width part. Width 16 reuses 20.889520812 billion of already executed fixed-search evidence. Reused evidence appears once in actual study cost.

Under the frozen scenario assumptions:

- Direct screened delivery costs H_D+MD.
- Supplied-width scratch costs H_S+MS, explicitly excluding width discovery.
- Conservative independent discovery followed by scratch costs H_D+H_S+M(D+S).
- Incremental scratch, given already-paid dynamic discovery and reused fixed-search evidence, costs H_new+MS. Its omitted costs remain paid elsewhere.

Thus conservative scratch exceeds direct screened by **H_S+MS>0** for every M≥0. This is a property of that particular pipeline, which already trains a complete dynamic model for each delivery; it does not prove dynamic discovery is optimal. Conversely, ignoring width discovery while charging the same observed five-width tuning pool, supplied-width scratch becomes cheaper than screened at **M=28** (real tie 27.9759). The width-24 grid scenario becomes cheaper than screened at **M=45** (real tie 44.6385), since its larger 119.763439236-billion upfront grid search is eventually offset by its 2.591673675-billion fit cost. Fixed16 has both lower upfront and per-fit cost throughout, at its observed quality/size tradeoff.

These crossings solve H_A+Mc_A=H_B+Mc_B for fixed observed coefficients. They are not measured reuse deployments, forecasts of future widths, uncertainty intervals, or acceptance conditions. In particular, M=1 supplied-width scratch still charges the entire five-width pool discovered across the eight pilot seeds; it is not an optimal single-known-width workflow. Comparing incremental scratch with a fully charged dynamic scenario uses unequal cost boundaries and cannot establish standalone superiority. No scenario total should be added to the actual study total or used to replace the primary fitting-cost rule.

Actual pretest training/search cost is 527,967,990,994 proxy units: 369,916,188,379 HPO/selection plus 158,051,802,615 final-cohort fitting. Evaluation, audit, analysis and earlier research costs remain separately reported, with incomplete historical/overhead measurement explicit. Wall times retain their v3/v4 orchestration provenance. This is not a fully metered hardware-cost comparison.

## Relation to the mechanism mathematics

The Adam duplication result supplies an optimizer-state control, not a source of useful extra capacity. The newborn-gradient and fixed-subspace orientation results isolate first-step effects under explicit initialization/state assumptions. Their saved finite-rate and structure-set reversals already show that better local coefficients cannot substitute for branch refitting or the gate. The present pilot neither isolates these directions nor converts their local statements into global learning guarantees. The failed Round 3 hard-screen bounds and orientation-adoption routes remain closed.

## One new question investigated without training

**Could a perfect, free pre-event trigger that skips every contest eventually won by continuation meet the dynamic cost gate, while preserving the observed full training trace and leaving edit-winning contests unchanged?** `MECHANISM_NEXT_QUESTION.md` and its source-bound ledger calculation answer this restricted question negatively.

Across the eight 120-epoch screened traces, the 192 events contain 157 continuation, 21 growth and 14 deletion winners. Mean work partitions exactly as:

| Recorded component | Billion proxy units |
|---|---:|
| Ordinary updates plus adopted branch updates | 1.754132229 |
| Branch updates not adopted | 1.821195608 |
| All remaining work, including gate/ranking/proposal/bookkeeping | 0.681315395 |
| Total | 4.256643232 |

Making all unadopted refit updates free while retaining all other charges still costs 2.435447624 billion, or 1.29978 times scratch. The sharper trigger scenario removes both unadopted candidate training and the complete recorded controller overhead at the 157 continuation-winning events, charges zero for knowing those future winners, and retains all actual ordinary/continuation updates, checkpoints and all 35 edit-winning contests. It still costs **2.189376784 billion**, or **1.16845095 times scratch**, exceeding the frozen 1.15 limit by **34.572339 million units** on average.

This is a conditional ledger calculation, not an executed trigger, an accuracy-preserving experiment, or a lower bound on every possible growth algorithm. It preserves a specific observed trace and a specific edit-contest implementation; altered paths or reduced edit-event costs change its premises. It nevertheless rules out training a trigger as the sole remedy under those premises. Making ranking/proposal free alone is even less sufficient: those categories total only 0.320937723 billion versus the needed 2.101838787-billion saving.

## Concrete next action and disposition

Close this completed pilot and the restricted trigger-only extension. Retain the q=1-versus-cached result as descriptive implementation evidence. Do not add seeds, repeat exposed tests, widen the selected boundary learning-rate grid, or treat cheaper supplied-width fitting as free architecture discovery.

The next action is a **source-level cost contract for the edit-event implementation**, using the already recorded event table: enumerate which operations and causally available inputs a proposed revision would retain, charge the trigger itself and all retained searches, and show a bound compatible with the 2.154804445-billion reference ceiling. Even the free perfect-trigger case requires at least another 34.572339 million saved units; a real trigger or mismatched trajectory requires its own accounting. This is a design/analysis deliverable, not authorization to implement a new training study or a promise that the observed scratch cost transfers.

No training extension is warranted now. Before a future training proposal, the owner must supply an explicit implementable change and development-side evidence for both its real cost and predictive/decision behavior, including errors that change future states. Any prospective study would preserve the exposed-test history, use an independently reviewed new protocol and independent held-out evidence, retain the .005 quality margin and 1.15 fitting-cost reference if claiming the same objective, and charge discovery/tuning plus evaluate operational unit utility. A resource-saving certificate alone cannot satisfy the missing quality or utility requirements.
