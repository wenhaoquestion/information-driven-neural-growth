# HB03 — independent final experimental evidence audit

**Decision: accept the executed pilot and its reported primary classification at the exact versions bound in `HB03_EXPERIMENT_FINAL_AUDIT.json`. Neither prespecified success condition is met. This does not establish general equivalence or a useful autonomous-growth advantage.**

This supplements, rather than rewrites, the earlier HB03 in-progress stage audit. The worker completed all remaining prescribed stages during coordinator wrap-up. This reviewer used saved evaluation vectors, checkpoint archives and original receipts; no training, model forward pass, evaluator invocation, retuning, or raw official-test read was performed. CONTROL was active and STOP absent.

## Lock, clearance and chronology

- Actual evaluation lock SHA-256: `fc01843f455a6b345603c95d64b98f82f2a94446de244609a4f47945fc16e776`.
- Current exact v4 clearance: `8a0e780cc253c6cc2085649874dbc118f9448bf4dacd06839855b4f85919a3e5`.
- Frozen analyzer: `14c58b9f660f59446e82dc4b713ea91e151f2b0a7cd9e8d4be90c301b18f6a05`.
- Analyzed summary: `4e03bb1e03cbf933129bed6ec0301bb5a89a36c944ddb1a664725fb5f1a4eff1`.

Independently rehashed all **608 locked pretest files** and **21 lineage artifacts**. Current scientific sources, protocol, split, actual v3/v4 lineage, legacy bindings and clearance agree with the lock. All nine stages have complete, failure-free receipts and expected original-versus-current signatures. There are **190 executed fits**, including 144 tuning fits and 46 final-cohort fits. No retained root failure, global partial or replaced seed was found.

Recorded chronology is consistent: final fixed stage completed at **22:10:28**, lock created at **22:10:54**, independent lock audit at **22:12:19**, test access marker at **22:13:07**, evaluator completion at **22:13:11**, analysis at **22:13:21**, independent test audit at **22:14:40**, all on **2026-10-12 America/Los_Angeles**. The marker and completion both bind the actual lock; all stage completion modification times precede access. These are retained filesystem/access records and guarded execution evidence, not a universal proof that no other process ever viewed data.

Test exposure is now recorded as one locked evaluator pass plus one authorized independent reconstruction from saved weights. This coordinator audit adds only saved-vector/statistical checks. The task cannot be described as test-unexposed after this point.

## Independent primary reconstruction

The reviewer independently checked every saved CE vector against positive true-class probabilities, recalculated all 46 path-level CE/accuracy values, and paired the eight seeds through original fixed aliases. The 97.5th percentile of the t distribution with 7 degrees of freedom was independently inverted from its closed-form CDF; no project analyzer function was imported.

| Quantity | Independent result |
|---|---:|
| Scratch minus screened mean CE | +0.001350188414 |
| Two-sided 95% t(7) interval | [-0.008326067802, +0.011026444630] |
| Scratch / screened ratio of mean complete fitting work | 0.440192633827 |
| Conditional scratch fitting-work reduction | 55.9807366% |
| Screened / scratch ratio of mean fitting work | 2.271732698720 |
| Mean selected width, both primary methods | 17.25 |
| Mean allocated parameters, both primary methods | 747.75 |

These match the frozen analysis to numerical precision. Width equality also holds seed by seed.

The scratch criterion requires upper CE bound ≤0.005 **and** work ratio ≤0.85. The work condition passes, but **0.011026 > 0.005**, so the joint criterion fails. The useful-dynamic criterion requires lower CE bound >0.005 **and** dynamic/scratch work ratio ≤1.15. The lower bound is negative and the work ratio is **2.272**, so both conditions fail. Thus the registered outcome `unresolved_or_quality_cost_tradeoff` is accurate. An interval crossing zero does not prove equivalence or noninferiority, and higher scratch accuracy cannot replace CE as the primary endpoint.

| Procedure | CE | Accuracy | Mean width | Complete fit work (B) |
|---|---:|---:|---:|---:|
| Screened | 0.294427 | 88.41875% | 17.25 | 4.256643 |
| Same-width scratch | 0.295777 | 88.70625% | 17.25 | 1.873743 |
| Fixed 16 | 0.302325 | 88.43750% | 16 | 1.740794 |
| Grid compact / best | 0.290199 | 88.73125% | 24 | 2.591674 |

Secondary results remain descriptive and conditional on this fixed dataset/split. Extra adaptive gate queries and the architecture supplied to scratch are retained limitations. Nothing here isolates a biological mechanism or demonstrates individual neuron necessity.

## Selection and state identity

Recomputed each fixed-width configuration winner from original development receipts and verified grid-best/grid-compact selection, same-width aliases and all pilot fixed requests. Grid compact and grid best both select width 24, rate 0.003 and cosine schedule. Their two labels share the same eight executed fits; they are not independent confirmations.

Independently loaded the selected state archives, checked parameter digests against locked trial/evaluation records and computed canonical full-state digests. Final cohort counts are **46 executed checkpoint paths**, **56 labelled seed records**, **44 distinct parameter states**, and **44 distinct full optimizer/metadata states**. The report distinguishes these correctly. `unique_evaluated_models` in the frozen analyzer is a path count; it must not be interpreted as 46 content-distinct models. Every executed path remains charged even when parameters coincide.

## Complete cost reconstruction

All stage totals, category sums and selection charges reconcile:

- Pretest training/search: **527,967,990,994** proxy units, below the unchanged 1.5T ceiling.
- Of this, HPO/selection: **369,916,188,379**; final-cohort fitting: **158,051,802,615**.
- Locked evaluation: **3,848,484,184**; probability summary analysis: **17,848,000**; retained independent test reconstruction: **173,922,000**, reported separately.

Independently reconstructed all **27** M=1/10/100 accounting scenarios from original trial charges and requested widths, including reused width-16 tuning, per-width/grid selection, dynamic tuning and per-delivery architecture discovery. All match. Illustrative M=1 totals are:

| Scenario | Work (B) |
|---|---:|
| Screened tuning + one complete fit | 49.698403 |
| Fixed-16 tuning + one complete fit | 22.630315 |
| Grid search + one complete selected fit | 122.355113 |
| Scratch with supplied architectures, including requested-width tuning | 113.979264 |
| Scratch with independent dynamic discovery plus all requested-width tuning | 163.677666 |

Consequently **55.98% less fitting work is a conditional result, not a 55.98% end-to-end saving**. The conservative scratch scenario pays for dynamic architecture discovery. These overlapping arithmetic reuse scenarios cannot be summed into actual study expenditure, and M=100 values are not 100 executed experiments. Historical research, auditing, hashing/serialization and this coordinator's vector/hash checks are not fully metered; no figure is represented as a fully measured grand total or hardware FLOP count. Across-version wall-time differences remain descriptive because v4 changed receipt I/O.

## Remaining work and boundary

No additional numerical run is required to establish this pilot's registered conclusion. Preserve the exact lock, sources, vectors, receipts and audit versions; finalize the report/interface manifest and integrate the negative/inconclusive finding without upgrading it to growth success. A different scientific mechanism would need its own hypothesis and prospectively reviewed study rather than further tuning this exposed test. Overall autonomous-growth research success and complete formal verification remain unmet.

Detailed independently recomputed values, source hashes, stage totals and chronology are in `HB03_EXPERIMENT_FINAL_AUDIT.json`. The report text was still being finalized; this audit accepts the specifically hashed report and evidence, not unspecified future narrative changes.
