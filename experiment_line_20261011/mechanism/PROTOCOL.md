# Direction information versus fitting opportunity: exploratory intervention

Written 2026-10-11 before executing new smoke or pilot trajectories. This is a local, hash-recorded protocol, not an external preregistration or confirmation study.

## Question

Does the historical Gaussian quadratic direction retain a useful risk advantage when birth schedule and fitting opportunity are held fixed? Does the difference between limited and full-budget random growth explain the previous risk advantage? This bounded diagnostic does not test autonomous growth or deletion; the separate prototype does.

## Model and fixed controls

Copy `phase6/code/frontier.py` and `phase5_reference.py` into this directory before importing. Reuse generation, gradients, growth, Adam, replay, and cost formulas. The primary task is `indefinite_noisy`, dimension 12, seven arrivals of 1024 rows, teacher eigenvalues (0.65,-0.5,0.3,-0.2), Gaussian noise SD 0.3, reservoir 128, width 1 to 7, batch 128, global Adam age, LR 0.0075, clipping norm 20. No new LR tuning is performed: the inherited LR is a limitation, especially because it was the old grid minimum.

The five per-arrival caps are 3.2, 5, 6.4, 8, and 10 million Phase6 declared proxy units. Smoke uses independent seeds 106110000 and 106110001; the pilot uses all 32 independent teacher/data seeds 106111000 through 106111031. No optional stopping, seed exclusions, alternative task search, or extra confirmation after looking at the pilot. The pilot is a new exploratory sample, not a continuation of the old confirmation.

## Four paired arms

1. **H (historical):** maintain the historical moment, compute the leading absolute eigenvector of moment minus current effective matrix, and birth that unit direction with output coefficient zero. Also generate the same independent random candidate used by D; this candidate is discarded in H.
2. **D (discard):** execute the same moment maintenance and eigendecomposition as H, but discard the task-dependent direction and birth the independently generated random direction. Own current model enters the discarded residual matrix. Task information is computed but does not affect the selected direction, scale, budget, or fitting schedule. H and D have exactly equal declared non-fit cost, including random candidate generation in both.
3. **L (limited random):** compute only the independent random direction, then use exactly H's per-event fitting budget. The unused proposal allowance is withheld, recorded explicitly, and never described as executed compute. L and D must produce bitwise-identical parameters with the same fitting sequence; they are implementation controls, not independent scientific replications.
4. **R (efficient random):** compute only the independent random direction and spend all remaining per-event cap on fitting. It has the same sequential data permissions and reservoir; the additional fitting may change update counts and optimizer ages. This is a same-total-proxy comparison, separate from H versus D/L at matched updates.

H/D use original historical proposal work plus `8*d` random-direction units per birth. This symmetric surcharge is 96 units per birth and makes them a precisely documented variant of Phase6 H. L/R use original random costs. All arms have identical initialization, arrival/birth times, widths, unit norms, replay IDs, minibatch generator streams, learning rate, clipping rule and optimizer-age rule. H/D/L share batch sizes, order, visits, age arrays, fitting steps and declared fitting cost exactly. Actual gradients and clipping incidence may differ because the direction intervention changes parameters.

## Outcomes and integrity

All four arms at all budgets are trained before the teacher is supplied to post-run evaluation. The learner receives x/y only and accesses arrived rows; this is a program discipline, not process isolation. Exact evaluator risk is noise variance plus `2||B-A*||_F^2+c^2`. A seed is the independent unit. Primary descriptive contrast: normalized trapezoidal mean final excess risk over log total allocated work, H minus D. Secondary diagnostic: L minus R; algorithm comparison: H minus R. D and L are expected to coincide exactly.

Report paired mean, SD, descriptive 95% t interval, median, win count, full pointwise curves and all individual results. These intervals are exploratory and unadjusted, with no confirmatory significance or equivalence claim. A provisional practically useful AUC difference is 0.0005 in excess-risk units; it is a decision aid, not a powered confirmatory margin. Do not automatically proceed to confirmation if an interval excludes zero. A coherent mechanism would require a direction advantage beyond this margin and an interpretable cost tradeoff; otherwise retain uncertainty/negative evidence and proceed with simple alternatives in the autonomous prototype.

Audit function preservation, zero new optimizer state, retained old state/ages, reference fit equality, no future effect on past events, exact batch-sequence hashes, identical D/L parameters, equal H/D costs, finite outcomes and cap compliance. Save raw datasets, states, optimizer snapshots, event logs, category costs, execution order, code/config hashes and failures. Births remain scheduled; no deletion occurs here.

## Resources and timing

Observed environment before smoke: local macOS ARM64, 8 logical CPUs, existing Python 3.12, NumPy 2.3.5, SciPy 1.18.1, matplotlib 3.11.2. No GPU or remote resources are used. `sysctl` memory query was sandbox-denied; `threadpoolctl` is absent. Set OPENBLAS_NUM_THREADS, VECLIB_MAXIMUM_THREADS, OMP_NUM_THREADS and MKL_NUM_THREADS to 1. One serial worker. Matplotlib cache remains here. Expected small arrays (data roughly 0.75 MB per seed plus logs) and below 250 MB learner working memory; this is a planning estimate, not a measured peak. Expected pilot below 5 minutes from historical timing, to be revised only by smoke feasibility without changing scientific settings. Whole smoke/pilot invocation has a 900-second deadline. Log measured learner-block time, whole invocation wall time, and process high-water RSS separately. Proxy units are not hardware FLOPs and wall time is not matched. Archive/verification cost is not silently counted as learner time.
