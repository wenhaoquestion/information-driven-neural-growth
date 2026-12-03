# Round 3 prospective exploratory protocol: compact fixed controls

2026-10-11. Frozen before any new model outcome. Both digit test sets are exposed. This is authorized exploratory diagnosis, not confirmation; no new dataset, repartition, seed, baseline or repetition restores test freshness. Preserve all round1/round2 artifacts.

## Questions and endpoints

Q1 asks whether the inherited growth/deletion path is useful given its final architecture. Compare archived Pendigits cached, screened q1 and grow-only models with freshly initialized fixed models at each dynamic run's exact final width. Primary Q1 contrast is scratch minus screened test CE. CE tolerance is +0.005 nats/example; accuracy is secondary. A descriptive paired-t 95% interval with upper endpoint below +0.005 is exploratory consistency with this margin, not formal noninferiority. Report exact width, parameter and inference equality, fitting work/time, dynamic discovery plus scratch costs, and width-conditional tuning costs separately.

Q2 asks whether compact fixed architecture discovery offers a useful quality/size/cost point under a declared search budget. The independent width grid is [8, 12, 16, 24, 32], motivated by the unresolved region and existing user review, not new test outcomes. Primary Q2 procedure selects the smallest width within +0.005 mean development CE of the best observed grid checkpoint, then lowest CE, earlier checkpoint, smaller initial rate. Also report the minimum-development-CE selection as a prespecified secondary point. Primary contrast is compact-grid minus screened test CE, using the same +0.005 practical tolerance. Compactness means mean width and dense inference proxy no more than 110% of screened. Report actual costs rather than infer a win from passing only one criterion.

Fixed16 is an explicitly post-hoc-motivated exploratory control, tuned only on training-side data. It is not an architecture-selection-free discovery result. No test-optimal checkpoint or width will be selected. No new screen threshold or q search is permitted.

## Data, archived controls and randomization

Use the exact round2 Pendigits split and scaling: 5242 fit, 1120 structure, 1132 development rows; x/100. Fixed models train only on fit rows; they do not gain the dynamic gate rows as extra fitting data. Fixed checkpoint selection uses development rows. Dynamic rate selection also used these development rows; structural decisions additionally reused the separate gate. This information-use difference is disclosed.

Reuse archived dynamic models and their already reported test metrics for seeds 20112200–20112207, learning rate 0.01, 60 selected-path epochs. Reuse avoids unnecessary trajectories. Cached/screened/grow-only final widths require the union [13, 14, 15, 16, 17, 20]. Shared (seed,width) scratch requests will reuse one fitted artifact when their selected configuration is identical. The eight seeds and three dynamic references remain fixed regardless of outcomes.

New tuning uses the same two development seeds 20112100 and 20112101 as archived dynamic rate tuning. Same pilot seed means the same ordered minibatches through shared epochs, using SeedSequence([seed,2,epoch]); initialization includes width, SeedSequence([seed,1,width]), and therefore differs from the width8 dynamic start. All scratch parameters, moments and coordinate ages are initialized afresh. This conditions on a discovered architecture without reproducing the growth trajectory.

## Q1 competent fixed training and stopping

For each required width [13,14,15,16,17,20], run all initial rates [0.003,0.01,0.03] and two schedules on both tuning seeds. Constant schedule keeps its initial rate. Cosine120 uses lr(e)=lr0*(0.1+0.9*(1+cos(pi*e/119))/2) for zero-indexed epochs e=0,...,119; it reaches 0.1*lr0 at epoch119. Both run to 120 epochs and evaluate development CE/accuracy at epochs 30,60,90,120. All 72 full trajectories, failed/rejected settings and checkpoint evaluations are charged even when selecting an earlier checkpoint. There is no boundary expansion after results.

For each width, select rate/schedule/global stopping epoch by lowest mean development CE over the two seeds, with ties broken by earlier epoch, smaller rate, then constant before cosine. Pilot fitting stops at this globally frozen epoch, with the original schedule horizon (cosine120 does not rescale to the chosen stopping epoch). Pilot checkpoints are recorded and charged; no pilot-seed development or test feedback changes stopping. The fixed16 control uses the same width16 selection.

The optimizer, tanh/softmax model, clipping, batch size, float64 implementation and analytical fitting basis are inherited unchanged. Maximum 120 epochs is a small schedule/stop search, not exhaustive competence. Results must disclose if best configurations sit at a rate or horizon boundary; no post-test extension follows.

## Q2 budget-limited architecture search

The search budget is exactly 22,309,159,085 common-basis work units: all eight round2 screened Pendigits learning-rate trials plus their development scoring. This equality concerns task-specific tuning work only. Historical screen-selection development is charged separately in full end-to-end accounting. Three rates [0.003,0.01,0.03] and cosine120 are fixed in advance. Constant schedules are outside this small budgeted policy; that limitation is explicit.

First train every (width,rate) on both tuning seeds for 30 epochs: 30 trajectories, with one charged development evaluation each. Rank configuration pairs by mean development CE, then smaller width/rate. Retain the top two configuration pairs. In that frozen order, extend each pair in 30-epoch blocks, cycling through target epochs60,90,120, only if both seeds' entire next block and evaluation fit inside the remaining budget. An unaffordable block is not partially run. Stop after epoch120 or when no remaining pair can afford its next block. Do not allocate more because of a favorable test outcome. The deterministic analytical next-block cost is known from shapes before executing it.

Select the primary compact and secondary minimum-CE configurations among all actually observed checkpoint pairs using development data alone. Preserve every initial and promoted trial, model/optimizer checkpoint and budget decision. This is a modest successive-allocation architecture search, not exhaustive width/rate optimization. It can mis-rank slow learners; its discarded training work is not free. This policy executes separately from Q1 tuning, so actual duplicate computations remain in the research-cost ledger. Q1 outcomes are never fed to Q2 allocation or selection.

## Execution and locking

First smoke-check a constant-rate fixed32 60-epoch reproduction against its archived parameters and a short cosine-width16 trajectory. No smoke test selects a hyperparameter. Then execute Q2 search and Q1 tuning, freeze all development-only selections, train the deduplicated pilot requests (same-width controls, fixed16, primary grid and secondary grid), save all states and source/run/model hashes, and only then evaluate their exposed official test. Hash locks are for reproducibility, not fresh-test claims. Pilot order uses a deterministic seed-based shuffle to reduce order bias.

Every saved run includes all stage histories, schedules, stream hashes, full model/Adam states at declared checkpoints, timings, work categories, failures, width, allocated/nonzero counts and inference proxy. Test evaluation and latency measurements have their own costs. No optional seed addition or test-driven rerun. Bugs require preserving failure records and source snapshots, plus a labeled amendment before replacement runs.

## Search and discovery accounting

For every procedure report (a) standalone fitting cost; (b) task-specific tuning/search including all rejected runs and validation; (c) historical method-development cost; (d) one-off total; (e) mean total per trained/deployed model at M=1,10,100 under an explicit reuse assumption.

For grid selection, reuse a selected width/config after its search: total(M)=C_grid_search+M*C_fixed_fit. For a dynamic algorithm, reuse its chosen q/rate but rediscover structure each fit: total(M)=C_dynamic_tuning+C_screen_development+M*C_dynamic_fit. Cached/grow-only have no q-selection term. Separate a conservative shared-method-development allocation and a zero-sunk-cost deployment view; do not silently mix them. All archived dynamic tuning arms and their aggregate reference-portfolio search cost are also tabulated. Engineering regression/shadow work is research overhead, not erased or treated as necessary per-deployment fitting.

For same-width scratch, width discovery is a dependency: standalone fit C_scratch; discover-then-refit includes C_dynamic_fit+C_scratch, plus applicable dynamic tuning/development and conditional-width scratch tuning. Show the full six-width conditional tuning suite cost and per-width cost; do not charge it to the independent grid policy. When a discovered architecture is reused for M scratch models, charge discovery once and label the assumption. When structure is rediscovered each time, charge M discovery runs. Saved fitting results are reused only where configurations coincide, and the overall executed-research ledger counts unique actual work once.

Analytical work is the inherited Stage B proxy, not exact FLOPs/energy. Include every train/validation/checkpoint call, initialization and selection/sorting arithmetic; serialization and audit/plot overhead are separately acknowledged. Actual wall times remain separate, and historical versus current-run timings are not a controlled head-to-head benchmark.

## Decision and bounds

Stop extending this controller on these digit tasks if competent same-width or independently selected compact fixed controls are consistent with the +0.005 CE tolerance at comparable size and charged budget, leaving no useful dynamic tradeoff under the disclosed one-off/amortized assumption. If a quality/size/search-budget tradeoff survives or uncertainty is too wide, quantify it instead of declaring a universal negative. A surviving signal warrants at most a minimal independent task/evaluation planned later, not automatic scaling here. A scientifically different justification would require a specified changing environment, online adaptation constraint or architecture-discovery benefit that static compact training cannot provide; this study does not establish one.

Pendigits answers the immediate gap. No Optical expansion is planned in this bounded milestone: it would remain exposed exploratory evidence, and the two questions already require a full compact-control suite. Do not acquire a new task or run costly benchmarks automatically.

Use the existing CPU environment with one BLAS thread, no installs/GPU/paid compute. Each stage has a 600-second guard, each training call a 120-second deadline. Expected RSS <200MB. Soft total new model-work budget is 300 billion proxy units, checked prospectively before each stage and reported; exceeding it requires reporting the measured reason rather than silent expansion. The initial shape-only search-budget feasibility calculation and smoke precede expanded execution. Preserve old manifests and all sources.
