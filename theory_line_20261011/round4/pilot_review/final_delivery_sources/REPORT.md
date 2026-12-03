# R04 Landsat Satellite prospective pilot

The prespecified primary criterion remains unresolved or exposes a quality–cost tradeoff.

The primary paired difference is scratch minus screened CE: **+0.001350**, optimizer-seed 95% t(7) interval **[-0.008326, +0.011026]**. The scratch/screened ratio of mean complete fitting work is **0.440193**. These figures come from all eight prespecified seeds; the numerical-failure-free cohort and independent reconstruction are required for this classification.

This is one dataset/split with eight optimization randomizations. It does not establish a general benchmark advantage, independent geographical generalization, or the isolated causal effect of growing rather than training at fixed size.

## Design and provenance

The public UCI Statlog Landsat Satellite task was selected for feasibility before downloading or observing its held-out outcomes. Source: Srinivasan (1993), DOI [10.24432/C55887](https://doi.org/10.24432/C55887), [UCI dataset and CC BY 4.0 licence](https://archive.ics.uci.edu/dataset/146/statlog+landsat+satellite). It has 36 inputs and six present classes. The official 4,435 training rows were split once into 3,102 fit, 662 gate and 671 outer-development rows, stratified with RNG 20114001. Mean and population standard deviation were estimated only on fit rows. The official 2,000-row test was opened only after all models/configurations and source lineage were locked. Its nearby image patches may overlap; row randomization does not establish spatial independence.

All procedures use the same fit/gate/development rows, 120-epoch horizon, three learning rates [.003,.01,.03], and constant/cosine schedules. Each configuration is tuned on seeds 20114100/101 and final comparisons use 20114200–20114207. Gate-best checkpoints from epochs 0, 5, …, 120 are returned, with earlier ties; the full 120-epoch fitting tail is charged. Dynamic methods make additional adaptive gate queries, recorded below. Equal label access does not imply equal query counts or adaptivity.

Dynamic arms start at width 8 and are bounded by 4–48. The inherited zero-incoming/nonzero-outgoing birth rule uses class-adapted growth counts 4/5 for six classes, further capped by remaining width headroom; it is not exact-duplicate splitting or random-incoming/zero-outgoing birth. Cached refits all proposed branches for two epochs; screened retains continuation plus one structural candidate for the second epoch; grow-only removes deletion candidates. The fixed grid covers widths 8, 12, 16, 24, 32 with all six configurations and both tuning seeds. Same-width scratch receives each screened-selected width and is tuned at that exact width, reusing identical grid trials when available. Grid best and smallest-within .005-CE grid compact are both reported.

The primary .005-CE margin and work limits were frozen before test outcomes. Conditional scratch qualifies only if the upper paired CE bound is ≤.005 and its ratio of mean full fitting work is ≤.85. A screened CE advantage requires the lower bound to exceed .005; useful dynamic performance additionally requires screened/scratch mean fitting work ≤1.15. All secondary comparisons are descriptive without a multiplicity-adjusted success claim.

## Held-out results

| Procedure | CE | Accuracy | Selected width | Allocated parameters | Full fit work (B) | Brier | ECE10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| screened | 0.294427 | 88.4187% | 17.250 | 747.750 | 4.256643 | 0.163452 | 0.021393 |
| cached | 0.295983 | 88.4500% | 17.625 | 763.875 | 5.344257 | 0.164224 | 0.021122 |
| grow_only | 0.292043 | 88.6625% | 22.375 | 968.125 | 4.384562 | 0.161794 | 0.018663 |
| scratch_same_width | 0.295777 | 88.7062% | 17.250 | 747.750 | 1.873743 | 0.163885 | 0.017959 |
| fixed16 | 0.302325 | 88.4375% | 16.000 | 694.000 | 1.740794 | 0.167942 | 0.016182 |
| grid_compact | 0.290199 | 88.7312% | 24.000 | 1038.000 | 2.591674 | 0.162076 | 0.015360 |
| grid_best | 0.290199 | 88.7312% | 24.000 | 1038.000 | 2.591674 | 0.162076 | 0.015360 |

Values are means over eight seeds; B denotes one billion proxy units. Full fitting work includes the complete training horizon, structural candidates, gate selection/copies and one outer-development score; HPO/discovery is separate. Brier is the mean sum over six classes. ECE10 uses the fixed bins [0,.1), …, [.9,1] and is descriptive.

| Procedure | Mean confidence | Correct-prediction CE | Error-prediction CE |
|---|---:|---:|---:|
| screened | 0.901917 | 0.084751 | 1.895228 |
| cached | 0.901304 | 0.086119 | 1.903117 |
| grow_only | 0.903603 | 0.084081 | 1.918365 |
| scratch_same_width | 0.898914 | 0.090300 | 1.909688 |
| fixed16 | 0.891719 | 0.098261 | 1.863135 |
| grid_compact | 0.898141 | 0.090945 | 1.859145 |
| grid_best | 0.898141 | 0.090945 | 1.859145 |

Correct/error subset CE pools predictions across the eight seeds, weighting by subset size. These reuse the same test examples; they are not independent additional observations. Empty subsets are n/a.

Paired scratch minus screened accuracy: +0.2875 percentage points, descriptive 95% interval [+0.1063, +0.4687] percentage points. CE and accuracy measure different prediction properties; neither replaces the frozen primary endpoint.

![Quality, size and full fitting work](results/analysis/quality_size_cost.png)

| Secondary contrast (left minus right) | Mean CE difference | CE 95% interval | Accuracy difference (pp) | Accuracy 95% interval (pp) | Work ratio (left/right) |
|---|---:|---:|---:|---:|---:|
| screened_minus_cached | -0.001555 | [-0.004957, +0.001846] | -0.0313 | [-0.2908, +0.2283] | 0.796489 |
| screened_minus_grow_only | +0.002384 | [+0.000020, +0.004748] | -0.2438 | [-0.5422, +0.0547] | 0.970825 |
| screened_minus_fixed16 | -0.007898 | [-0.013297, -0.002499] | -0.0188 | [-0.2685, +0.2310] | 2.445231 |
| screened_minus_grid_compact | +0.004228 | [-0.002316, +0.010773] | -0.3125 | [-0.5133, -0.1117] | 1.642430 |
| screened_minus_grid_best | +0.004228 | [-0.002316, +0.010773] | -0.3125 | [-0.5133, -0.1117] | 1.642430 |

## Selection, query access and state identity

All secondary intervals are descriptive. Their independent unit is the optimization seed.

| Method alias | Seeds | Initial width | LR | Schedule | Selected widths | LR-grid boundary |
|---|---|---:|---:|---|---|---|
| screened | 20114200, 20114201, 20114202, 20114203, 20114204, 20114205, 20114206, 20114207 | 8 | 0.003 | constant | 15, 16, 17, 18, 20 | yes |
| cached | 20114200, 20114201, 20114202, 20114203, 20114204, 20114205, 20114206, 20114207 | 8 | 0.003 | constant | 14, 15, 16, 17, 19, 20, 24 | yes |
| grow_only | 20114200, 20114201, 20114202, 20114203, 20114204, 20114205, 20114206, 20114207 | 8 | 0.003 | constant | 16, 18, 21, 26, 29, 30 | yes |
| scratch_same_width | 20114204 | 15 | 0.003 | constant | 15 | yes |
| scratch_same_width | 20114205, 20114206 | 16 | 0.003 | cosine | 16 | yes |
| scratch_same_width | 20114207 | 17 | 0.01 | constant | 17 | no |
| scratch_same_width | 20114200, 20114202, 20114203 | 18 | 0.003 | constant | 18 | yes |
| scratch_same_width | 20114201 | 20 | 0.003 | constant | 20 | yes |
| fixed16 | 20114200, 20114201, 20114202, 20114203, 20114204, 20114205, 20114206, 20114207 | 16 | 0.003 | cosine | 16 | yes |
| grid_compact | 20114200, 20114201, 20114202, 20114203, 20114204, 20114205, 20114206, 20114207 | 24 | 0.003 | cosine | 24 | yes |
| grid_best | 20114200, 20114201, 20114202, 20114203, 20114204, 20114205, 20114206, 20114207 | 24 | 0.003 | cosine | 24 | yes |

This table groups identical configurations within each method alias. Shared fixed requests remain visible under every alias and count only once in actual executed-fit totals. Initial width equals supplied architecture for fixed procedures; dynamic procedures can change width. Boundary selections are reported without extending the search.

| Procedure | Selected epochs | Mean terminal width | Mean gate loss calls | Mean gate rows | Mean learner seconds | Mean recorded trial seconds |
|---|---|---:|---:|---:|---:|---:|
| screened | [120, 90, 120, 105, 100, 95, 110, 105] | 17.250 | 309.000 | 204558.000 | 0.981 | 1.289 |
| cached | [120, 90, 115, 105, 100, 95, 110, 105] | 17.125 | 261.000 | 172782.000 | 1.174 | 1.471 |
| grow_only | [120, 90, 115, 105, 100, 95, 110, 110] | 23.375 | 169.000 | 111878.000 | 0.846 | 1.141 |
| scratch_same_width | [100, 90, 120, 105, 110, 120, 120, 35] | 17.250 | 25.000 | 16550.000 | 0.404 | 0.709 |
| fixed16 | [120, 110, 115, 110, 120, 120, 120, 120] | 16.000 | 25.000 | 16550.000 | 0.409 | 0.711 |
| grid_compact | [120, 110, 120, 95, 120, 120, 120, 120] | 24.000 | 25.000 | 16550.000 | 0.449 | 0.765 |
| grid_best | [120, 110, 120, 95, 120, 120, 120, 120] | 24.000 | 25.000 | 16550.000 | 0.449 | 0.765 |

Selected epoch 0 or 120 marks a horizon boundary; all runs still execute through epoch 120. Gate loss calls and rows are cumulative query access, not distinct examples.

| Procedure | Mean nonzero parameters | Dense forward proxy/row | Selected full state (KiB) | Peak live branch states (KiB) | Rank array bound (MiB) | Test-batch inference (ms) |
|---|---:|---:|---:|---:|---:|---:|
| screened | 747.750 | 1565.2 | 23.652 | 159.586 | 2.943 | 0.298 |
| cached | 763.875 | 1598.6 | 24.162 | 170.801 | 3.041 | 0.296 |
| grow_only | 968.125 | 2021.4 | 30.619 | 137.430 | 0.000 | 0.340 |
| scratch_same_width | 747.750 | 1565.2 | 23.652 | 23.652 | 0.000 | 0.296 |
| fixed16 | 694.000 | 1454.0 | 21.953 | 21.953 | 0.000 | 0.265 |
| grid_compact | 1038.000 | 2166.0 | 32.828 | 32.828 | 0.000 | 0.341 |
| grid_best | 1038.000 | 2166.0 | 32.828 | 32.828 | 0.000 | 0.341 |

Resource columns are eight-seed means; the peak columns average each run’s reported maximum. Memory columns are distinct reported state/array accounting quantities, not measured process RSS or an additive peak-memory estimate. Test-batch timing averages 20 dense forward calls per checkpoint path on the same 2,000 rows; it is descriptive shared-machine timing.

There are 56 labelled seed records represented by 46 evaluated checkpoint paths (one returned checkpoint per executed final-cohort fit), containing 44 distinct parameter states and 44 distinct full optimizer/metadata states. The frozen analyzer's field `unique_evaluated_models` means checkpoint paths; the content-based counts above provide the stricter identity denominators. Identical parameters may arise through different charged fitting paths. These counts describe the final evaluation cohort, not all tuning checkpoints. Actual study costs retain every executed fit, including fits whose parameter states coincide.

The returned checkpoint can precede the terminal state; selected widths, identities and parameter counts must not be replaced by terminal values. Dense allocated parameters are 43h+6, including zero-valued trainable coordinates. Wall time is descriptive on this shared local machine; the operation proxy is not a literal hardware FLOP count.

## Search and amortized accounting

| Procedure/scenario | M=1 (B) | M=10 (B) | M=100 (B) |
|---|---:|---:|---:|
| screened | 49.698403 | 88.008192 | 471.106083 |
| cached | 62.831037 | 110.929354 | 591.912520 |
| grow_only | 60.392773 | 99.853835 | 494.464459 |
| fixed16 | 22.630315 | 38.297461 | 194.968925 |
| grid_compact | 122.355113 | 145.680176 | 378.930807 |
| grid_best | 122.355113 | 145.680176 | 378.930807 |
| scratch_supplied_architecture | 113.979264 | 130.842951 | 299.479820 |
| scratch_conservative_independent_discovery | 163.677666 | 218.851142 | 770.585903 |
| scratch_incremental_given_paid_shared_search | 93.089743 | 109.953430 | 278.590299 |

These are arithmetic reuse scenarios, not additional trainings. Supplied-architecture scratch excludes discovery; the conservative discovery scenario charges dynamic tuning, one dynamic width-discovery fit per delivery, all requested-width tuning, and scratch fitting. The supplied-width scenario still includes tuning at every requested width, including reused grid evidence. The incremental scenario assumes dynamic tuning, width discovery and reused fixed-width search evidence already paid. All scenarios reuse the observed requested-width pool and eight-seed mean costs; they do not forecast which widths future runs would discover. Never add these overlapping scenarios to actual study totals. The fixed grid receives the same finite ceiling as a dynamic tuning arm, but its actual search expenditure is not matched to dynamic search expenditure.

Actual pre-test training/search work: **527,967,990,994** proxy units, including **369,916,188,379** HPO/selection and **158,051,802,615** final-cohort fitting. Locked evaluator work: **3,848,484,184**. Probability-summary analysis proxy: **17,848,000**. Independent test reconstruction proxy: **173,922,000**. Audit hashing/IO/interval arithmetic and accumulated earlier research/design costs are not fully metered and are not assumed zero. The analyzer-recorded historical diagnostics ledger is 3,461,197,364 proxy units, reported separately with the versioned corrections in historical_diagnostics/. Separate training-side audit ledgers are retained in review/. None of these categories is treated as a fully metered grand total.

## Stage wall times and instrumentation

| Stage | Runner lineage | Trials | Work (B) | Sum learner seconds | Sum recorded trial seconds | Recorded stage seconds | Outside trial timers (s) |
|---|---|---:|---:|---:|---:|---:|---:|
| tune_cached | v3 | 12 | 57.486780 | 13.391 | 15.992 | 36.015 | 20.023 |
| tune_screened | v3 | 12 | 45.441759 | 10.942 | 13.539 | 77.681 | 64.141 |
| tune_grow_only | v3 | 12 | 56.008210 | 9.675 | 12.320 | 112.177 | 99.857 |
| tune_fixed | v3 | 60 | 119.763436 | 23.880 | 36.854 | 646.677 | 609.823 |
| select_dynamic | v4 | 0 | 0.000001 | 0.000 | 0.000 | 3.856 | 3.856 |
| pilot_dynamic | v4 | 24 | 111.883705 | 24.013 | 31.206 | 77.041 | 45.835 |
| tune_conditional | v4 | 48 | 91.215999 | 20.729 | 36.030 | 131.326 | 95.297 |
| select_fixed | v4 | 0 | 0.000004 | 0.000 | 0.000 | 1.524 | 1.524 |
| pilot_fixed | v4 | 22 | 46.168098 | 9.305 | 16.091 | 62.007 | 45.916 |

The learner timer covers the numerical kernel plus its instrumentation. The recorded trial timer adds the outer-development score and model/checkpoint serialization, but stops before receipt hash calculation and the final JSON receipt write. Stage timers include repeated guard/ledger checks, setup, bookkeeping and some final-summary processing; the difference above is not pure guard overhead or additional training. The stage field covers its final invocation, not end-to-end process lifetime; if saved completed trials were resumed, their recorded trial totals may span invocations and the residual is not directly comparable.

Stage timing endpoints differ by runner version: v3 records after writing the full summary, while v4 records before writing the already-serialized summary/completion pair. Neither includes pre-stage review validation or the final completion write. Host contention and changed JSON bookkeeping prevent interpreting cross-version wall-time ratios as algorithmic speedups.

## Review, deviations and scope

The resource/orchestration amendment, prepared after development-side tuning and before test decoding, increased cumulative retained artifacts from the implemented 1 GiB ceiling to 2 GiB, preserving 1 GiB per stage, 1,800 seconds per stage and 1.5T training/search work. It followed a measured storage underestimate before held-out access. A compact in-memory ledger metadata cache was added after read-only timing showed repeated JSON parsing could exceed the unchanged batch time limit; each cache access still hashes all current receipt bytes and model/checkpoint hashes remain freshly validated. Original v3 HPO and v4 downstream wall times therefore include different bookkeeping overhead. No model, seed, margin, schedule, horizon, numerical kernel or analyzer changed. Original v3 stages retain their original signatures and completion hashes. The reviewed v4 lineage and coordinator storage decision are bound by the evaluation lock. The complete frozen cohort contains no retained failures or seed replacements.

Independent audits recompute checkpoint and test metrics and check saved full-state identities, recorded proposal/selection decisions, minibatch streams and declared cost ledgers. They also reconstruct the primary interval and classification from saved evidence; they do not replay every training gradient. This is an implementation/evidence audit of the same experiment, not independent dataset replication. Test access consists of the single locked evaluator pass and one authorized independent reconstruction; neither permits subsequent outcome-driven tuning.

Historical unit deletion/recovery diagnostics are reported separately in historical_diagnostics/REPORT.md with corrected identity denominators. They do not demonstrate necessity of every unit in this new task. Neither compactness nor survival alone proves useful causal contribution. The present procedure comparison also does not isolate SVD direction optimality or growth-path causality.

Evaluation lock SHA256: `fc01843f455a6b345603c95d64b98f82f2a94446de244609a4f47945fc16e776`. Frozen analyzer SHA256: `14c58b9f660f59446e82dc4b713ea91e151f2b0a7cd9e8d4be90c301b18f6a05`. Report formatter SHA256: `1a00d856d0c165ede2b71da218a4bfeb8561835c317ea986cdcc1d82528d3377`. Independent test audit SHA256: `e96381c99004a78fb0baca3520d4f5667593902b802455ffbb31f671627df4f9`.
