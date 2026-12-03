# Round 3: do compact fixed controls remove the value of dynamic structure?

2026-10-11. Completed exploratory study on exposed Pendigits. [Protocol](PROTOCOL.md), [all seed outcomes](all_seed_results.csv), [machine-readable results](RESULTS.json), [independent review](review/REVIEW.md), and [formalization interface](FORMALIZATION_INTERFACE.md) accompany this report. Round1 and round2 evidence is unchanged.

## Decision

**The compact controls do not erase the observed dynamic CE/size/cost tradeoff under the frozen criteria. They also do not establish that the growth path is beneficial.** Same-width scratch is cheaper to fit, but its screened-reference CE difference is +0.007132 with a wide descriptive 95% interval [−0.028352, +0.042616], failing the preset +0.005 criterion. Fixed16 and the budget-selected width24 also fail that CE criterion; width24 additionally fails the compactness criterion.

Retain the compact dynamic result as an unresolved candidate, not a confirmed advantage. Do not extend or retune this controller on the exposed digit tests, and do not launch expensive benchmarks. The remaining signal warrants at most a small independently sourced evaluation with configurations and budgets frozen before its test is seen. This milestone executes the requested controls and resolves the missing-baseline gap without replacing CE by the more favorable accuracy results.

## Two questions, two procedures

**Q1, growth path given an architecture:** each archived dynamic run supplies a final width. A fixed model starts from scratch at exactly that width, with its own training-side rate/schedule/stopping selection. The standalone comparison conditions on the architecture. The discovery-plus-refit calculation separately charges the dynamic run that supplied it and all relevant tuning.

**Q2, architecture discovery under a budget:** a separately executed fixed-model search considers widths [8,12,16,24,32], without reading Q1 outcomes. Its search budget is exactly the archived screened method's task-specific learning-rate tuning work. Selection uses development CE and an explicitly frozen preference for smaller width within +0.005 of the best observed development CE. This is an autonomous fixed-grid procedure under a compactness preference, not a test-selected favorable width.

Fixed16 is an additional, explicitly post-hoc-motivated control from the previous review's approximately 15-unit gap. It is not a width discovered independently by the Q2 search. The primary Q1 comparison is same-width scratch minus screened; primary Q2 is selected grid minus screened. CE is primary, accuracy secondary. Neither a favorable point estimate nor an accuracy increase substitutes for the declared CE test. The eight paired optimization seeds are conditional on one fixed split; candidates, checkpoints, aliases and epochs are not additional independent replicates.

## Data, inherited methods and pre-outcome commitments

Reuse the [UCI Pendigits](https://archive.ics.uci.edu/dataset/81/pen+based+recognition+of+handwritten+digits) files and exact round2 split: 5242 fit, 1120 structure and 1132 development rows, with inputs divided by 100. The official 3498-row test was already exposed in round2. Every new predictive observation here is exploratory. No new data partition or seed is treated as fresh confirmation. Optical is not expanded in this bounded milestone.

Fixed models fit only the same 5242 fit rows, without gaining the dynamic structure-gate rows. They evaluate development checkpoints; archived dynamic methods used these same development rows for rate choice and additionally reused the separate structure gate for decisions. The latter information-use difference is disclosed.

Archived cached full, cached q1-screened and cached grow-only models at learning rate 0.01 and 60 selected-path epochs are reused for seeds 20112200–20112207. All archived rate trials are counted; none is rerun merely to obtain another quality estimate. Exact final widths are:

| Seed suffix | 00 | 01 | 02 | 03 | 04 | 05 | 06 | 07 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cached full | 15 | 16 | 16 | 13 | 14 | 15 | 15 | 14 |
| Screened q1 | 15 | 17 | 16 | 13 | 14 | 15 | 15 | 14 |
| Grow-only | 16 | 20 | 16 | 16 | 16 | 16 | 16 | 16 |

This needs six widths [13,14,15,16,17,20] and sixteen unique (seed,width) scratch models. A scratch model is reused across references only when its seed, width and frozen configuration coincide. Fixed16's eight models are already contained in those sixteen. The two Q2 selectors coincide and therefore share eight additional models. The pilot has **24 unique fitted models and 48 reporting aliases**, not 48 independent fits.

Initialization uses SeedSequence([seed,1,width]); minibatches use SeedSequence([seed,2,epoch]). Equal seeds match ordered training examples through common epochs but generally do not match initial parameters when width differs. All fixed weights, moments and coordinate ages start afresh. Dynamic hidden/readout weights remain trainable during their original run. No inherited growth path or optimizer state is smuggled into scratch.

## Competent conditional-width fitting

Each of six required widths receives rates [0.003,0.01,0.03], constant and cosine schedules, and both development seeds 20112100/20112101: **72 full 120-epoch trials**. Development CE/accuracy is recorded at epochs30/60/90/120. Cosine uses lr(e)=lr0[0.1+0.9(1+cos(πe/119))/2] for zero-indexed e, with horizon120. No schedule is rescaled after selecting a stopping epoch.

Each width's minimum mean development CE selects rate, schedule and a single global stopping epoch before pilot fitting. The entire 120-epoch tuning tail is charged even when selecting epoch90. This is checkpoint selection during development and a frozen deployment stop, not free early stopping of the completed tuning trials. All parameters use the inherited float64 tanh/softmax model, local-age Adam, clipping5 and batch128.

| Width | Selected initial rate | Schedule | Pilot stop | Mean development CE | Boundary limitation |
|---|---:|---|---:|---:|---|
| 13 | 0.03 | Cosine120 | 120 | 0.029217 | Upper rate and horizon |
| 14 | 0.01 | Constant | 120 | 0.027623 | Horizon |
| 15 | 0.03 | Cosine120 | 90 | 0.027140 | Upper rate |
| 16 | 0.03 | Cosine120 | 90 | 0.026571 | Upper rate |
| 17 | 0.01 | Constant | 120 | 0.021947 | Horizon |
| 20 | 0.03 | Cosine120 | 90 | 0.019771 | Upper rate |

This provides materially stronger compact controls than inheriting fixed32's old rate and extending it blindly. It is still a finite two-seed tuning exercise, with several rate/horizon boundaries and no regularization or probability-calibration sweep. The boundary limitation is retained; no setting is extended after seeing test results. Q1's richer 72-trial search cannot alone establish end-to-end fairness against each archived method's eight rate trials.

## Executed budgeted grid search

The budget is **22.309159085 billion proxy units**, equal to all eight screened Pendigits rate trials plus their development scoring. A separate 41.289246033-billion historical Optical screen-development allocation is considered later, not silently included in this task-only search cap.

All five widths, three rates and two seeds first receive 30 cosine120 epochs, costing 16.207867128 billion units. Ranking at that checkpoint retains (24,0.03) and (32,0.03), in that order. This ranking is frozen before promotions. Both pairs reach epoch60; width24 then reaches90 and120. Width32 cannot afford its next paired block and stops at60. Every promotion keeps its actual Adam state and absolute-epoch schedule; unaffordable blocks are not partially executed.

Total grid search work, including the selection proxy, is **22.233356020 billion**, leaving 0.075803065 billion unspent. Both the compact-within-margin and minimum-CE selectors choose width24/rate0.03/cosine120/epoch120, mean development CE0.015918. Width16 and other initial candidates remain in the record. The policy is a modest successive-allocation search; slow learners can be discarded, and constant schedules lie outside its limited budget. Selection at an upper rate and horizon boundary limits claims of exhaustive competence.

A constant fixed32 60-epoch smoke reproduces its archived full parameter/Adam/identity state bitwise. Independent audit also verifies uninterrupted versus resumed updates and ledgers. All final selections are saved before pilot models. All pilot states, sources, protocol and selections are hash-locked before evaluating the exposed official test. These locks establish reproducibility, not test freshness.

## Quality, size and fitting cost

All entries are means over the eight frozen seeds. Cost is the inherited Stage B analytical basis, including every fit and checkpoint/validation call. For archived controls, this table adds their separately saved final development-evaluation work to the original production ledger. Consequently the screened total here is 2.260923B rather than round2's training-only 2.258842B. New fixed runs already charge all development checkpoints. Historical and current wall times are descriptive, not a controlled head-to-head speed benchmark.

| Procedure | Test CE ↓ | Accuracy | Mean width | Allocated parameters | Fit + checkpoint work, B | Selected-path epochs | Seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Archived cached full | 0.205344 | 96.119% | 14.750 | 408.250 | 2.790927 | 60 | 0.868689 |
| Archived screened q1 | 0.204825 | 96.134% | 14.875 | 411.625 | 2.260923 | 60 | 0.710419 |
| Archived grow-only | 0.208167 | 96.058% | 16.500 | 455.500 | 2.137730 | 60 | 0.591803 |
| Same-width scratch for cached | 0.208440 | 96.527% | 14.750 | 408.250 | 1.466861 | 101.25 | 0.499659 |
| Same-width scratch for screened | 0.211957 | 96.537% | 14.875 | 411.625 | 1.539996 | 105 | 0.520038 |
| Same-width scratch for grow-only | 0.243035 | 96.655% | 16.500 | 455.500 | 1.461082 | 90 | 0.435562 |
| Motivated fixed16 | 0.235733 | 96.627% | 16 | 442 | 1.419057 | 90 | 0.429971 |
| Budget grid, width24 | 0.226013 | 97.098% | 24 | 658 | 2.788614 | 120 | 0.622962 |
| Archived fixed32, context | 0.180611 | 97.030% | 32 | 874 | 1.893486 | 60 | 0.356203 |

Allocated and nonzero counts agree in these final models and were recomputed separately. Exact matching width implies matching dense inference proxy: screened and its scratch both use897.875 units/example. Fixed16 uses962 (+7.14%), grid24 uses1418 (+57.93%). Their mean widths are +7.56% and +61.34% relative to screened. Measured full-test forward times are approximately0.518ms for same-width scratch,0.504ms for fixed16,0.611ms for grid24; these tiny timings are not deployment guarantees.

| Contrast, fixed minus dynamic CE | Mean | Descriptive paired-t 95% interval | Fitting-work ratio | Frozen +0.005 consistency criterion |
|---|---:|---|---:|---|
| Scratch cached − cached | +0.003097 | [−0.032578, +0.038771] | 0.525582 | Not met |
| **Scratch screened − screened (Q1)** | **+0.007132** | **[−0.028352, +0.042616]** | **0.681136** | **Not met** |
| Scratch grow-only − grow-only | +0.034869 | [−0.005121, +0.074858] | 0.683474 | Not met |
| Motivated fixed16 − screened | +0.030908 | [−0.005798, +0.067614] | 0.627645 | Not met |
| **Budget grid24 − screened (Q2)** | **+0.021188** | **[−0.007081, +0.049456]** | **1.233396** | **Not met** |

Q1 scratch saves31.89% fitting work at exactly the same shape, but its CE point difference exceeds the +0.005 tolerance and its interval permits substantial advantage in either direction. Q2 is wider than the110% compactness boundary and uses23.34% more fitting work; its CE consistency criterion also fails. Fixed16 meets the size boundary and costs less but misses the CE criterion. Failure to demonstrate matching quality is not proof that dynamic training is superior.

All these new fixed controls increase accuracy while their mean CE worsens. CE depends on predicted probabilities, not only the argmax label; this distinction is central to the result. An overconfidence or source-shift explanation remains a hypothesis, not an established mechanism. No post-test temperature fit, checkpoint switch, rate extension or accuracy-based winner is introduced. Archived fixed32 remains better in mean CE at greater size, preventing a claim that the dynamic method dominates fixed training generally.

![Compact-control comparison](figures/compact_controls.png)

## Architecture discovery, tuning and amortization

All successful and rejected task-specific rate trials remain charged. Historical Pendigits tuning costs are cached28.756494B, screened22.309159B and grow-only22.518297B. Across all seven round2 arms and56 trials, the reference-portfolio total is148.556475B; it is not erased because only three dynamic arms are plotted. Archived shadows, cache regressions and smoke remain separate research overhead.

Q1's full six-width search costs134.884584B plus0.000008640B selection. Width16 alone costs22.704900B including its selection allocation. Per-width trial costs and every rejected setting are in RESULTS.json. The actual research ledger counts all duplicated Q1/Q2 computations because the searches executed separately; one policy does not claim the other's outcomes for free.

For an independently selected fixed architecture, total(M)=search+M×fit, assuming its selected width/config is reused across M retrainings on the same task distribution. For a dynamic method, rate/q can be reused but every new training run rediscovers structure. Report two regimes: task-only search treats prior algorithm development as sunk; the conservative regime additionally charges the entire eight-run Optical q-selection experiment,41.289246B, to screened. This is an explicit sensitivity allocation, not a claim that cached/grow-only or fixed algorithms had no earlier research costs.

| Procedure and assumption | Search/development charged once, B | Mean fit, B | Cost/model M=1 | M=10 | M=100 |
|---|---:|---:|---:|---:|---:|
| Screened, task-only rate search | 22.309159 | 2.260923 | 24.570082 | 4.491839 | 2.484015 |
| Screened, plus conservative historical q selection | 63.598405 | 2.260923 | 65.859328 | 8.620764 | 2.896907 |
| Budget grid24, selected width reused | 22.233356 | 2.788614 | 25.021971 | 5.011950 | 3.010948 |
| Fixed16, width given by prior motivation | 22.704900 | 1.419057 | 24.123957 | 3.689547 | 1.646106 |

Under task-only accounting, screened's one-off cost24.570B is slightly below grid24's25.022B, while its observed CE and size are also lower; the wide CE interval still prevents a firm dominance conclusion. Charging historical q selection reverses one-off cost ranking (65.859B versus25.022B), but does not change either model's quality or size. At M=100 the screened per-model cost is again below grid24 in both regimes because the latter has a higher per-fit cost. These are explicit reuse scenarios, not extra empirical deployment trials.

For same-width scratch, calling the1.539996B fitting cost an end-to-end architecture result would omit its dependency. Under an on-demand conditional scenario, screened width discovery costs2.260923B, expected tuning for the supplied width costs21.191990B, and scratch fitting costs1.539996B. Thus discovery+tuning+scratch is24.992909B before the dynamic method's own22.309159B task-rate search and41.289246B conservative q-development allocation; including those gives88.591315B. The conditional cost is averaged over the observed discovered widths and is not a width-selection-free procedure.

If one discovered width is reused for M fresh fits, that latter scenario costs88.591315B/model at M=1,10.245128B at M=10 and2.410510B at M=100. If structure is rediscovered before every scratch fit, charge every dynamic fit as well: using the observed screened-width union's full tuning cost gives174.199780B,20.840806B and5.504908B/model for those M values. The full six-width suite costs more than tuning just one realized width; both are disclosed. Cost amortization does not repair the unresolved CE difference, and the assumed task/distribution/configuration reuse may not hold in another application.

## Executed work, failures and reproducibility

| New stage | Saved execution segments | Distinct training starts | Work, B | Stage seconds |
|---|---:|---:|---:|---:|
| Smoke | 2 | 2 | 2.001741 | 0.415 |
| Budget search | 38 | 30 | 22.233356 | 5.792 |
| Conditional-width tuning | 72 | 72 | 134.884584 | 43.424 |
| Deduplicated pilot | 24 | 24 | 46.317546 | 12.800 |
| Total model stages | 136 | 128 | 205.437228 | 62.430 |

Eight budget-search segments resume existing states. These136 segments/128 starts include development and repeated implementations, not136 independent scientific replicates. Scratch selection adds8640 proxy units; test metrics plus30 timed forwards per new model add2.964429072B and0.464 seconds. Total new metered work is **208.401665520B**, below the prospective300B soft cap. Independent audits, plotting, hashing, file serialization and orchestration have extra overhead not claimed as fully metered. All model work uses the existing local CPU environment with one BLAS thread, no installs/GPU/paid compute. Highest observed process RSS is74.24MB; stage and trial guards remain600/120 seconds.

There are zero training failures and one preserved orchestration failure: the selector was invoked while tuning was still running, found no completed summary and raised FileNotFoundError. It produced no selection or model. After confirmed completion it was rerun successfully; the original error JSON and stdout remain. The only source-inventory change after smoke adds a transitive inherited module to the recorded hashes; no numerical rule changed. Every stage preserves its own source snapshot.

Independent review reconstructs all136 records,427 saved checkpoint metrics, all rates/streams/costs/shapes/ages, eight resumed segments, Q1 and Q2 choices, all75 pilot-lock files and full source/protocol/selection hashes. It recomputes all24 new test models and24 reused dynamic references directly from arrays, with exact CE/accuracy agreement. It also verifies full-state constant-rate reproduction, actual synthetic gradient minibatch equality, resumed/uninterrupted full-state equality, and every cost scenario. Archive review independently checks188 old model shapes/hashes and both historical manifests. See [review/REVIEW.md](review/REVIEW.md), [archive audit](archive_audit/ARCHIVE_AUDIT.md) and [README.md](README.md).

## What survives, and the smallest useful next evaluation

The compact-baseline falsification does not succeed under the frozen CE criterion. The observed tradeoff is concrete: at mean width14.875, dynamic screened CE0.204825 costs2.260923B per fit, while independently initialized same-width CE0.211957 costs1.539996B. The dynamic point may buy probability-quality at extra fitting cost; the evidence is too imprecise to attribute that benefit to its growth trajectory. Q1 uses richer tuning than dynamic controls, whereas Q2 has a different limited allocation and does not deliver a near15-unit selected model. These are tested procedures, not an exhaustive frontier.

Stop adding controller variants or test-driven rescue controls on these exposed tasks. The next justified step, if pursued, is one small previously unused source with train/development/test separation established before method outcomes, comparing the frozen screened method, competent compact fixed search and conditional-width scratch under declared work caps. Match information access and train-side tuning effort as far as practical; develop any calibration/stopping option symmetrically before viewing test predictions. Keep CE primary and the +0.005 practical tolerance unless a different deployment loss is motivated prospectively. A fixed eight-seed run would be a minimal feasibility replication, not a precision guarantee: the present intervals are wide, so a confirmatory seed budget would need a separate prospective precision calculation. Do not expand seeds until an interval happens to pass.

A genuinely different scientific question would specify why static architecture reuse is inadequate—such as changing task distributions or a constrained online adaptation budget—and charge repeated discovery accordingly. No such benefit is demonstrated here. The present study supports retaining an unresolved compact CE/cost tradeoff for independent falsification, not escalating a universal structural-learning claim.

## Theory and formal verification boundary

[FORMALIZATION_INTERFACE.md](FORMALIZATION_INTERFACE.md) gives exact source hashes and implemented CE, scoring/ties, local-age Adam, shapes/counts, common streams, schedule, stopping, budget and dependency definitions. It distinguishes real-arithmetic identities and deterministic implementation claims from finite-precision behavior and empirical accuracy/runtime. The theory line's continuation-coupled proposal was read as context and is not adopted. No formal-verification or theory artifacts were modified, and no empirical observation is presented as a theorem.
