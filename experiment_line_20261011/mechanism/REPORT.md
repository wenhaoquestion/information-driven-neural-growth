# Fitting opportunity explains much of a historical-direction pilot advantage

Exploratory intervention completed 2026-10-11. This report describes new executed neural training, not a reanalysis or extension of the old confirmation sample. It makes no autonomous-growth or algorithmic novelty claim.

## What was executed

After source-level integrity checks, two smoke seeds completed 40 trajectories in 5.31 seconds. A configuration and source hash record was then written before a separate 32-seed pilot: 640 trajectories, 4,480 saved arrival events, zero failed or excluded seeds. Independent units are the 32 teacher/data seeds, not the 640 trajectories or 4,480 events. The pilot took 78.78 seconds of whole-invocation wall time with 81,952,768 bytes of process high-water RSS on local CPU. No package installation, GPU, external compute, or new hyperparameter search was used.

The copied Phase6 model is a trainable signed centered quadratic network, dimension 12, noisy rank-four rotated Gaussian teacher, Adam LR 0.0075, global optimizer age, gradient clipping 20, 128 replay rows, and scheduled width 1→7 over seven arrivals. All four arms train hidden weights, output coefficients, and intercept. Final allocated width is seven and all 92 dense parameters are nonzero in every pilot trajectory. This diagnostic neither removes units nor shows a compactness improvement; its role is to select justified mechanisms for the separate autonomous prototype. Final inference tensor shapes are equal. Inference latency was not measured here.

H selects a historical-moment residual eigenvector. D computes the same-cost proposal then discards its task direction and uses a random unit vector. Both pay for the same random candidate generation, an explicit 96-proxy-unit surcharge at each birth relative to original Phase6 H. L uses that same random direction and exactly H's fitting budget but withholds the saved proposal allowance. R uses random direction generation and spends its full cap on fitting. D and L are deliberately identical learners with different executed proposal work; they are not two independent replications.

H/D/L share actual minibatch contents and order, batch sizes, birth times, widths, norms, fitting steps, data visits, optimizer ages, learning rate and clipping threshold. The actual gradient/clipping values can change as a consequence of the direction intervention. H and D additionally share label-access operations and declared proposal cost. The teacher enters only post-trajectory evaluation after all arms and budgets for a seed finish. This is API and program-flow separation, not process isolation.

## Main descriptive results

The endpoint is normalized trapezoidal final excess risk over log allocated total work, using the five original per-arrival caps (3.2, 5, 6.4, 8, 10 million). Each budget is a separate complete training trajectory. Lower is better. The population risk evaluator is exact for this Gaussian model; uncertainty below is across independent training problems.

| Arm | Mean AUC | Median AUC | Mean Adam updates per trajectory |
|---|---:|---:|---:|
| H: historical direction | 0.00532021 | 0.00507505 | 1144.0 |
| D: equal-cost direction discard | 0.00552247 | 0.00547418 | 1144.0 |
| L: limited random | 0.00552247 | 0.00547418 | 1144.0 |
| R: full-budget random | 0.00597316 | 0.00596835 | 1203.2 |

| Paired contrast | Mean AUC difference | Descriptive 95% t interval | Left arm wins |
|---|---:|---:|---:|
| H−D: direction selection at matched fitting opportunity/cost | −0.00020226 | [−0.00044139, +0.00003687] | 21/32 |
| L−R: reduced fitting allocation for random directions | −0.00045069 | [−0.00069566, −0.00020572] | 22/32 |
| H−R: whole algorithms at the same allocated cap | −0.00065295 | [−0.00098017, −0.00032573] | 25/32 |

The direction contrast does not clearly establish an advantage and its mean is below the provisional practical threshold 0.0005 fixed before this pilot. Its interval crossing zero is uncertainty, not proof of equivalence or absence of a useful direction effect. The interval also does not support a mean H advantage of at least 0.0005 under the exploratory t approximation. These are unadjusted descriptive intervals, not confirmation tests or simultaneous coverage statements.

Random growth with reduced fitting allocation performed better on average than random growth spending the full inherited budget. Since D and L are bitwise identical, the observed mean H−R difference decomposes exactly as `(H−D)+(L−R)`. The L−R component is 69.0% of that observed net mean difference. This arithmetic ratio is sample-specific, has no reported uncertainty, and is not a universal mediation proportion. The opportunity intervention changes sample visits, terminal minibatches, optimizer ages, and ensuing optimization trajectories together; it is not a pure intervention on a scalar count of updates.

The data therefore weaken the claim that the old final-budget advantage primarily establishes better historical directions. They do not invalidate Phase6's original comparison of complete algorithms. H still has a lower mean final AUC than full-budget R in this pilot, but limiting random fitting captures much of that gap under the inherited constant learning rate. Learning-rate decay, stronger tuning, or stopping could change the comparison. No new competent fixed-width baseline was added in this bounded diagnostic, and no general resource superiority is inferred.

## A distinct intermediate observation

The saved trajectory figure shows a potentially useful early effect: at 6.4M proxy per arrival, after arrival four (width four), mean excess risk is 0.004576 for H, 0.025644 for D/L, and 0.024293 for R. Continuing the fixed schedule to width seven greatly reduces the final difference. This is an exploratory inspection of one checkpoint, not the protocol's final-AUC endpoint, and the checkpoint was not promoted to a new primary result. It suggests that autonomous stopping/growth gating is worth studying without assuming final historical-direction superiority. It does not justify selecting that checkpoint with test/teacher knowledge in an actual learner.

## Cost, size and timing

The work proxy uses the exact copied Phase6 formulas; it is not hardware FLOPs. H and D have equal category costs at every event. L withholds 2,272,876 proxy units per seven-arrival trajectory, in addition to explicit terminal integer remainders. R spends this saved proposal allowance on fitting. All method comparisons distinguish allocated versus executed work; the planned AUC uses the common allocated-work axis.

| Arm | Mean executed proxy per trajectory | Mean measured learner-block seconds |
|---|---:|---:|
| H | 45,638,625.8 | 0.1014 |
| D | 45,638,625.8 | 0.1073 |
| L | 43,365,749.8 | 0.1075 |
| R | 45,636,510.6 | 0.1092 |

Pilot executed proxy totals 28,844,721,920; smoke totals 1,802,795,120. Their measured learner-block totals are 68.06 and 4.57 seconds respectively. No new tuning cost occurs because the inherited LR is fixed. Correctness checks additionally run five short three-arrival trajectories and three fit calls on a dedicated non-study seed; their declared fitting/learner caps sum to at most 54,798,400 proxy units, but their precise executed cost was not archived. They are verification overhead and are not independent empirical evidence.

Proposal/statistics maintenance, eigendecomposition, replay, initialization/birth, minibatch permutation, fitting gradients and optimizer costs are separately available in `analysis/cost_ledger.csv`. There are no validation gates, rejected candidates, pruning searches or test-driven decisions in this scheduled diagnostic. Dataset creation, output archives and analysis are excluded from the proxy and from named learner-block time, but whole invocation time includes generation, serialization and checks. The complete raw data and optimizer/event states are retained.

Independent source review found two measurement limitations that are disclosed without altering the frozen completed runs. First, proposal dictionary creation and array-to-list conversion remain inside the learner timing block; H/D serialize more proposal metadata than L/R. Timings are descriptive and do not isolate proposal-runtime efficiency. Second, the reused named working-array estimator omits overlap with prior event arrays during reassignment, and prior eigensystem temporaries can remain live. It is not a verified peak working-memory bound. The measured process RSS includes accumulated archives and cannot be interpreted as deployment learner memory. The reference copied model-array counts remain exact; no claim of runtime or memory equivalence is made.

## Integrity and evidence limits

The checks verify zero-output function-preserving birth, preservation of old parameter and optimizer coordinates, zero new optimizer states, bitwise equality of instrumented fitting to the copied Phase6 fit, no effect of perturbed future data on past events, exact reference-source copying, and exact H/D/L fitting-sequence/age parity. Every pilot result is reloaded during analysis and these pairing assertions are rerun. D/L parameter and optimizer states match after every event at every budget; H/D costs match. Six optimizer updates were clipped across all 640 trajectories, with one common clipping rule. No scientific seed failed.

H−D is the downstream effect of selecting historical residual directions under this fixed schedule. It does not separately identify retention, residualization, eigenvector selection, or subsequent optimization effects. The primary direction estimate remains imprecise at 32 independent problems. Fixed Gaussian input geometry, exact teacher evaluator, inherited LR, scheduled width, one replay size and one task sharply limit external validity. Neither the pilot nor its figures establish real-benchmark performance, autonomous growth/deletion, or that every unit is useful.

## Decision for the autonomous line

Continue the autonomous prototype without assuming historical-moment directions are already justified by final-risk efficiency. Prefer a simple trainable growth operation whose cost can be measured, a data-dependent capacity-deficit decision, and a retention/deletion check that observes actual contribution after probation. Include a no-deletion arm and an efficient schedule/random baseline. The early H trajectory is a hypothesis for development, not permission to use teacher risk to choose growth or stopping. A confirmation study should wait for separate development that sets a meaningful margin, variance estimate and competent optimization schedule; this pilot is not relabeled as confirmation.

All figures are generated from saved raw runs: `figures/mechanism_contrasts.{png,pdf}` and `figures/training_cost_and_size.{png,pdf}`. The fixed-cost diagnostic is complete; it should not delay autonomous benchmark work.
