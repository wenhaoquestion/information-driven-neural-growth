# Round 2: exact ablation caching and early candidate screening

2026-10-11. Completed local exploratory study. All first-milestone artifacts are preserved. Machine-readable results are in [RESULTS.json](RESULTS.json), individual outcomes in [paired_seeds.csv](paired_seeds.csv), and independent checks in [review/REVIEW.md](review/REVIEW.md).

## Decision

Retain the cached ablation implementation. It reproduces the inherited controller's states and decisions while reducing measured runtime. Retain the one-epoch screen as a bounded engineering option: it meets the prospectively specified quality/resource pilot criteria on one new recorded task. Neither result establishes a new structural-learning principle or a useful training frontier over competent fixed models. **Do not escalate to expensive confirmation or larger benchmarks on this evidence.**

On Pendigits, screening reduces structural-decision work by 23.81%, total production work by 19.00%, and observed training time by 18.23% relative to cached full refitting. Mean test CE changes by −0.000518, with a descriptive paired-t 95% interval [−0.001744, +0.000707], below the frozen +0.005 tolerance. Seven of eight paired outcomes are exactly identical; all quality difference comes from one seed. The screen misses nine beneficial candidates, including one full-rule winner, in the observer audit. Fixed width 32 achieves lower mean CE with less training work and about half the wall time, although it is wider.

## Evidence boundary and correction

The original Optical Digits test was already exposed. Round 2 never uses it for a new quality claim. Stage A replays inherited seeds and states; Stage B develops the screen only on Optical training-side data, freezes it, and transfers to the official Pendigits split. Pendigits is another digit task, not broad domain transfer. Its official test is now exposed by this pilot and must not be reused as pristine confirmation for a revised rule.

The [erratum](ERRATUM.md) corrects an earlier prose statement equating allocated and nonzero parameter counts. Independent array inspection finds a difference in 30 of 54 inherited models. For the full controller, means are 1647.5 allocated and 1616.8333 nonzero parameters. Original JSON and arrays were correct; the report sentence was not. Dense shape deletion remains valid. The old 558-file evidence manifest is unchanged.

## Stage A: a decision-preserving implementation improvement

For this additive single-hidden-layer classifier, cache H = tanh(XW + b) and Z = HV + c. Removing hidden unit j gives logits Z − H[:, j] V[j, :], so every unit can be scored without copying a model or recomputing hidden activations. The production implementation processes one unit at a time and uses stable CE.

The identity is exact over real arithmetic; floating-point scores need not match bitwise. The engineering ambiguity envelope scales with dimensions, machine epsilon, logits and absolute contributions. Adjacent scores within twice the envelope trigger the complete legacy ranking; wasted cached work and fallback work are both charged. Identical units, near ties, zero outgoing weights, large logits and cancellation are explicitly exercised. This is a tested numerical policy, not a proof for every possible input or architecture.

The 150 real states comprise 78 saved endpoints and 72 actual pre-decision checkpoints. Their maximum per-example CE discrepancy is 4.22e−15, with no fallback. An extreme cancellation example has raw discrepancy 2.44e−4 and falls back under its larger scale-dependent envelope. All six inherited full-controller final states, including Adam moments, coordinate ages and identities, and every parameter checkpoint match bitwise. All 72 structural choices match. Physical deletion still slices all corresponding model and optimizer arrays.

| Stage A measure | Original | Cached | Reduction |
|---|---:|---:|---:|
| Mean total common-basis work, billion units | 7.278030 | 5.134044 | 29.46% |
| Mean ranking work, billion units | 2.307347 | 0.163361 | 92.92% |
| Whole controller, 18 alternating pairs, seconds | 0.780840 | 0.642280 | 17.75% |
| Ranking microbenchmark, 20 alternating pairs, ms | 16.3567 | 4.9611 | 69.67% |

Cached execution is faster in 17/18 whole-controller pairs and 20/20 ranking pairs. These are host measurements of repeated existing trajectories, adding zero independent scientific replicates. Full details, frozen code, edge cases and timing order are in [stage_a/REPORT.md](stage_a/REPORT.md).

## Stage B: one focused candidate-refit reduction

The inherited learner is a dense tanh hidden layer and ten-class softmax, trained with local-age Adam, global gradient clipping at 5, batch size 128, and 60 selected-path epochs. It starts at width 8 and permits widths 4–48. Every fifth epoch, after three ordinary epochs, the controller compares continuation, available GradMax births of 4/8 units, and available deletions of 1/4 units. New units have a two-event deletion probation. All hidden and readout parameters remain trainable.

Originally every candidate receives two matched refit epochs. The screen gives every candidate the same first epoch, ranks structural candidates by midpoint structure CE + 0.001 × width, and retains continuation plus q structural candidates for the same second epoch. Smaller width and original order break ties. Final selection uses the unchanged original rule: growth gain > 0.002 + 0.5 empirical SE, deletion CE increase ≤ 0.002, then minimum penalized objective among eligible candidates. The SE term is a reused-gate heuristic, not a calibrated significance test.

The only new rule parameter is q ∈ {1, 2}. Optical development uses the inherited 2672/571/580 fit/structure/development partition, learning rate 0.003, and two frozen seeds. The prospective rule selects the smallest q with mean development CE increase ≤ 0.005 and mean structural-work ratio ≤ 0.85. Both preserve the cached trajectories exactly; q1 is selected, with structural ratio 0.749112 and total-work ratio 0.800442. q2 ratios are 0.846304 and 0.877749. Six alternating cache/q1 timing pairs on these same trajectories show 18.79% lower mean time (0.604679 → 0.491032 seconds).

Observer shadows complete rejected second epochs in separate ledgers and never feed back into production selection. On Optical, neither q misses a full-rule winner in 24 events per q. q1 nevertheless misses five eligible candidates that improve the continuation objective: four births and one deletion. Zero winner regret therefore does not mean perfect CE ranking. The independent [screen-development audit](data_provenance/SCREEN_DEVELOPMENT_AUDIT.md) retains this distinction.

## Transfer task, tuning and locks

[UCI Pendigits](https://archive.ics.uci.edu/dataset/81/pen+based+recognition+of+handwritten+digits), DOI [10.24432/C5MG6K](https://doi.org/10.24432/C5MG6K), was selected before outcomes for its small public numeric representation and official disjoint-writer test. It contains 16 inputs and ten labels. The official training/test files contain 7494/3498 rows, with no exact cross-file feature duplicates. The provenance search found no recorded prior use in accessible project text, filenames or 29 ZIP member lists; it cannot establish absence of unrecorded external use. See [DATA_SOURCE.md](data_provenance/DATA_SOURCE.md).

Divide inputs by the documented constant 100. Stratified splitting of the training file with seed 20112026 produces 5242 fit, 1120 structure and 1132 development rows. Only the input dimension changes. Test labels were inspected for the disclosed format audit before training; model predictions and predictive metrics were withheld until all pilot models and configurations were saved and hash-locked. Historical kNN scores present in source metadata were incidentally visible and unused.

Each of seven arms gets the same two development seeds and rate grid {0.001, 0.003, 0.01}. Because all select the upper endpoint, the prospectively permitted one-time extension adds 0.03 to every arm and both seeds. All 56 trials are retained and charged; every arm selects 0.01, an interior point of the resulting grid. Equal trial budgets are not equal compute or exhaustive tuning.

Eight frozen optimization seeds, 20112200–20112207, then train original, cached, screened, fixed8, fixed32, cached grow-only and scheduled GradMax. A supplementary fixed32 control spends each seed's screened total-work budget using the fixed32-selected rate. Its budget depends on the screened run, whose discovery cost is recorded. It is a compute-allocation diagnostic, not an independently budget-selected method. It runs approximately 70.5–83.1 epochs; its schedule is not tuned for that longer duration. The scheduled GradMax control inherits the birth recipe, not a claim of exhaustive reproduction of all published methods.

All 64 pilot models are saved before test evaluation. The evaluator verifies source, run and model hashes. Eight duplicate screened shadow runs are also completed before predictive evaluation, with exact production-state, decision and ledger agreement. No test result changes q, rate, seed count or stopping.

## Transfer outcomes

Values below are means over the eight fixed optimization seeds. Work is an analytical proxy in billions of declared units; seconds are measured production training, including selection and monitoring but excluding separate development/test scoring. All arms use their independently selected rate of 0.01.

| Arm | Test CE ↓ | Accuracy | Width | Allocated parameters | Total work | Structural work | Seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original full | 0.205344 | 96.119% | 14.750 | 408.250 | 3.510129 | 2.956435 | 0.983181 |
| Cached full | 0.205344 | 96.119% | 14.750 | 408.250 | 2.788862 | 2.235167 | 0.868254 |
| Cached + screen q1 | 0.204825 | 96.134% | 14.875 | 411.625 | 2.258842 | 1.702944 | 0.709968 |
| Fixed 8 | 0.277837 | 94.107% | 8 | 226 | 0.510741 | 0 | 0.267651 |
| Fixed 32 | 0.180611 | 97.030% | 32 | 874 | 1.889195 | 0 | 0.355637 |
| Fixed 32, screened budget | 0.191157 | 97.098% | 32 | 874 | 2.258509 | 0 | 0.417669 |
| Cached grow-only | 0.208167 | 96.058% | 16.500 | 455.500 | 2.135439 | 1.553450 | 0.591346 |
| Scheduled GradMax | 0.195904 | 96.369% | 48 | 1306 | 1.929397 | 0.097515 | 0.363518 |

In these particular final Pendigits models, allocated and nonzero counts happen to agree; both are saved independently. That observation does not undo the inherited-model erratum. Screened dense inference proxy is 897.875 units/example versus 1874 for fixed32. Measured full-test forward means are 0.519 ms versus 0.714 ms; these small same-host batch timings are descriptive, not deployment latency guarantees.

The frozen primary contrast is screened minus cached test CE, with +0.005 tolerance and a structural-work ratio target ≤ 0.85. Observed difference is −0.000518444; paired-t 95% interval is [−0.001744369, +0.000707481]. Structural ratio is 0.761887; total-work ratio is 0.809951. The pilot satisfies both stated criteria. However, seven paired CE differences are exactly zero and the remaining difference is −0.004147553. With eight seeds, this sparse distribution makes the t interval especially fragile. It describes optimization variation on this one fixed split, not population risk or a formal noninferiority guarantee.

Original/cached states and metrics match for all eight seeds. Screen/cached states match for seven. The one divergence follows a missed deletion at seed 20112201, event 6. Across 96 dependent decision opportunities and 272 discarded candidates, shadows reveal nine omitted eligible objective-improving candidates in total, including one full-rule winner (eight births, one deletion; 31 beneficial candidates existed). The missed winner is a one-unit deletion: its CE is 0.08836465 and penalized objective 0.10736465, versus the retained continuation's 0.08887089 and 0.10887089. Local objective regret is 0.00150624. The final test outcome happens to improve; this cannot turn the local miss into evidence of reliable ranking. Minimum CE over survivors also exceeds unrestricted minimum CE at 32/96 events, by up to 0.00660814. Those CE minima need not satisfy the final eligibility rule.

![Transfer pilot](figures/transfer_pilot.png)

## Cost accounting and resources

The ledger charges proposal computation, cached/legacy scoring, structure construction, every accepted and rejected refit, validation and screening. Structural work includes continuation's candidate refit, not just topology changes. Total work additionally includes ordinary fitting, initialization and monitoring. Model/optimizer copies, screen sorting and numerical fallback have explicit charges. These remain documented analytical proxies, not exact FLOPs, energy or memory traffic.

Stage A corrects legacy ranking omissions on a shared basis. Stage B additionally charges duplicate CE work in non-ranking validation and monitoring for every arm. Therefore Stage A/B absolute totals are not directly comparable; savings are computed only within a common stage basis. Independent review found separate development scoring absent from 18 early records. Their raw files are preserved, analytical work is reconstructed in [the accounting addendum](development_eval_accounting_addendum.json), and unmeasured per-call wall times remain unknown. Later records contain both scoring work and time.

| Stage B block | Saved trajectories | Inclusive work, billion units | Stage wall seconds |
|---|---:|---:|---:|
| Optical smoke | 3 | 1.417564 | 0.270 |
| Optical development | 8 | 41.289246 | 5.000 |
| Optical shadows, including duplicate production | 4 | 20.682445 | 2.736 |
| Pendigits smoke | 3 | 0.995041 | 0.334 |
| Pendigits development, original grid | 42 | 119.132111 | 28.303 |
| Pendigits development, symmetric extension | 14 | 29.424364 | 8.879 |
| Pendigits locked pilot | 64 | 138.445992 | 38.195 |
| Pendigits shadows, including duplicate production | 8 | 22.954125 | 7.906 |
| Total staged executions | 146 | 374.340887 | 91.623 |

Inclusive work includes separate development metrics and observer suffixes. The shadow suffix alone costs 3.728966 billion units on Optical and 4.866739 billion on Pendigits; duplicate production is also charged in the table. Controlled screen timing adds 12 replay trajectories and 54.518701 billion work units over 6.580 seconds. The test evaluator, including 30 repeated forwards per model, adds 9.600191 billion proxy units and 1.840 seconds. These metered Stage B components total 438.459779 billion proxy units. Stage A takes 43.143 seconds on its separate basis. Independent audit executions, plotting, filesystem hashing and orchestration are additional research overhead; the staged total is not a claim to meter all machine activity.

Every runner uses the existing Python 3.12.14 / NumPy 2.3.5 / SciPy 1.18.1 CPU environment, one BLAS thread, on an Apple M1 Pro with 16 GB RAM. No package install, paid compute or GPU is used. Maximum measured Stage B process high-water RSS is 98.75 MB; Stage A is 58.10 MB. Cached ranking's Stage A working-array upper estimate is 4.11 MB. Branch-state sums are not whole-process memory measurements. Per-stage 600-second guards and controller deadlines remain in force. All 146 staged executions and all planned timing repetitions complete without training failures.

## Interpretation and next decision

The cache is an implementation contribution for this architecture. The screen is a CE-guided allocation heuristic with measurable savings and observed misses. Neither supplies an information-theoretic splitting theorem, a validated mutual-information estimator, a universal early-rank guarantee, or a certified risk test. The experiment uses separate birth/deletion with trainable hidden features and Adam state; fixed-feature refit theory does not directly cover it. The theory line's displacement-bound and train-then-delete suggestions were read but not adopted or evaluated here.

Screening improves the expensive controller relative to itself, but the larger motivation remains unproven. Versus fixed32, screen CE is worse by 0.024214 on average, with a descriptive paired interval [0.001270, 0.047159]; it uses 19.57% more work and approximately twice the time. Its smaller final width preserves a size tradeoff, so fixed32 does not dominate every objective. The budgeted fixed32 has better mean CE but an inconclusive paired interval, and greater accuracy does not replace the declared CE endpoint. Grow-only and scheduled GradMax also provide no broad superiority result for the full screen.

The inexpensive missing control is fixed width near 15–16, or a separately developed same-width-from-scratch comparison, before any expensive scaling. That is a future development question; no post-test control or threshold is added to this frozen pilot. The present decision is to archive the evidence, retain the verified implementation optimization, and withhold a claim that adaptive growth/deletion produces a useful learned training trajectory.

## Reproducibility and audit

[PROTOCOL.md](PROTOCOL.md) preserves prospective rules and labeled pre-pilot amendments. [configs/](configs/) stores exact splits and selections. Each result stage stores a source snapshot, execution freeze, all run JSON, model/optimizer arrays, parameter checkpoints, completion record and stdout log. [evaluation_lock.json](results/transfer_pilot/evaluation_lock.json) predates predictive evaluation. [README.md](README.md) gives bounded replay and read-only-analysis entry points. [SHA256SUMS.json](SHA256SUMS.json) indexes final delivered artifacts.

The independent reviewer reconstructs the corrected inherited counts, numerical cache/fallback behavior, full-state equality, actual shared gradient input streams, shadow isolation, all 146 stage records, all 56 tuning trials, all 131 evaluation-lock entries, budget caps, and all 64 official-test metrics directly from saved arrays. Primary results and missed-candidate counts agree. The independent data reviewer verifies the train-side q selection and all Optical shadow conclusions. These audits verify implementation and records; they do not increase the number of independent scientific tasks.
