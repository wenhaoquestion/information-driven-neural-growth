# Autonomous neuron growth and deletion: an executed first milestone

2026-10-11. **A functioning trainable controller was built and tested, but an efficiency advantage was not established.** The synthetic mechanism diagnostic indicates that fitting opportunity explains much of the inherited algorithm difference. On a public digit benchmark, growth/deletion discovers smaller dense networks than scheduled growth, but its search overhead is substantial and training the discovered widths from scratch is competitive or better. These are exploratory results and an operational research platform, not a confirmed new growth algorithm or a submission-ready superiority claim.

## 1. Two independent experimental questions

The Gaussian quadratic diagnostic asks whether historical directions help when fitting opportunities are controlled. It preserves the old model/optimizer and uses new problem seeds. The tanh classifier asks whether an actual learner can decide to grow, retain, and physically delete neurons based on observed training needs. Its final widths are not prescribed. One experiment does not validate the other model, the old hierarchy theorems, or a biological equivalence.

All new work lives in this directory. Old experiments, confirmation locks, counts, manuscripts and additive-pilot evidence were left unchanged. No million-label confirmation was repeated. Runtime was inspected rather than assumed: Apple M1 Pro,8 cores,16 GB; existing Python3.12/NumPy/SciPy; CPU with one BLAS thread. No package installation or paid/remote compute. Public dataset download required an authorized network escalation after the sandbox DNS attempt failed.

## 2. Controlled direction-versus-opportunity diagnostic

See [full mechanism report](mechanism/REPORT.md), [protocol](mechanism/PROTOCOL.md), and [saved summary](mechanism/analysis/summary.json). The pilot used32 independent rotated teacher/data seeds, five separately trained budget settings and four arms:640 trajectories,4480 events, zero failures. Two earlier smoke seeds supplied40 trajectories and are excluded from scientific uncertainty.

H uses the historical residual eigenvector. D pays exactly the same proposal cost but discards the direction and substitutes an independent random unit vector. L uses that same random vector and H's exact fitting schedule, while avoiding the proposal computation. R spends its full inherited total-work cap on efficient random growth and fitting. H/D/L share actual minibatch contents/order, widths, birth times, norms, fitting steps, coordinate ages, data permissions and clipping policy. H/D share proposal costs; D/L are bitwise identical learned models and optimizer states. Teacher quantities are evaluator-only.

| Contrast (lower AUC is better) | Mean difference | Exploratory95% paired-t interval |
|---|---:|---:|
| H − equal-cost direction discard D | −0.0002023 | [−0.0004414,+0.0000369] |
| Limited-fitting random L − full-budget random R | −0.0004507 | [−0.0006957,−0.0002057] |
| H − full-budget random R | −0.0006529 | [−0.0009802,−0.0003257] |

The first contrast is uncertain and does not establish the predeclared practical direction margin0.0005. It is not equivalence. Reduced fitting allocation accounts algebraically for69% of the observed mean H−R difference in this sample; that percentage is not a universal causal mediation proportion. The opportunity intervention changes data visits, terminal batches and optimizer ages together. Mean updates were1144 for H/D/L and1203.2 for R. An early width-four historical-direction advantage appears at an inspected intermediate checkpoint, but was not promoted to replace the final-AUC endpoint.

The diagnostic weakens attribution of the old final-budget advantage to historical direction quality. It does not invalidate the earlier full-algorithm comparison. Its78.8-second whole invocation and81.95 MB process high-water RSS establish local feasibility; named-array memory estimates and learner-block timing have disclosed limitations. No general time or memory dominance is claimed.

## 3. Implemented autonomous learner

The public [UCI Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) benchmark has3823 official training and1797 official test rows. The official training file is split once into2672 fit,571 structure-selection and580 development rows, stratified by class with recorded IDs. Pixels are divided by the known maximum16. Test labels never enter fitting, structural decisions, hyperparameter choice or stopping. A separate dataset-integrity audit read the test payload before any predictive evaluation; predictive metrics were computed only after all54 pilot models and configurations were locked by hashes.

The model is a dense64→h→10 tanh classifier with cross-entropy and local-coordinate-age Adam. It starts at h=8; h∈[4,48]. Every five selected-path epochs, after three regular epochs, it compares continuation against candidate branches trained on the identical next two epochs of minibatch IDs. Eligible growth adds4 or8 units; eligible deletion removes1 or4. The layer is fixed because there is only one hidden layer. Opportunity spacing, maximum horizon60 epochs, candidate amounts, width cap, probation and numerical thresholds remain hyperparameters.

Growth uses the published GradMax SVD birth recipe: compute `G=(softmax(f(X))-Y)^T X/n` on fit data, append zero incoming weights/bias and top left-singular outgoing directions. Each new outgoing norm equals the mean old norm clipped to[.05,2]. Tanh has zero output and derivative one at zero, so birth preserves predictions and can receive incoming gradients. The clipping fallback is an implementation choice, not a reproduction of all published settings. New Adam moments/ages are zero; old coordinates retain their states.

Capacity deficit is operationalized as the short-refit candidate beating continued training on structure CE by more than`.002+.5*empirical paired SE`. It is not merely a plateau trigger. Deletion candidates rank mature units by fit-set immediate ablation cost, slice actual weight/optimizer tensors, and refit. A deletion is eligible if its structure CE is at most continuation+.002. Among eligible branches choose minimum`structure CE+.001*width`. Probation means`event_index−birth_event≥2`; it is not a guarantee of useful lifetime. Every rejection and its cost is saved. No merge, residual connection or normalization dimension is present.

Repeated reuse of571 structure rows is adaptive development. The SE threshold is a heuristic, not a valid per-decision confidence bound. The procedure has no guarantee of population descent or globally minimal width. The theory line's fixed-feature, exact-refit obstruction is relevant motivation for joint replacement, but is not a theorem for these trainable tanh units.

## 4. Development and benchmark pilot results

Three smoke trajectories checked timing and integrity. Initial development used two seeds, seven methods, three rates(.003,.01,.03):42 runs. Five methods selected the lower endpoint. Before any pilot/test result, all seven methods received the same two additional rates(.0003,.001):28 more runs. All70 results were retained; the extension is disclosed as adaptive development. Final rates are interior to the five-rate grid: .01 for fixed8/adaptive-random and .003 for the others. This is limited fair tuning, not exhaustive optimal tuning. Fixed-final-width controls reuse fixed32's rate and lack width-specific tuning.

The six pilot seeds are optimization randomizations of one fixed dataset/split, not six independent datasets. Nine methods per seed give54 runs. Fixed-final controls use each full-controller's discovered width; one trains60 epochs and one spends the full controller's charged-work cap. Their architecture dependence is explicit. No failed run or seed was excluded.

| Method | Test accuracy | Test CE | Width | Dense params | Work (G proxy) | Learner s |
|---|---:|---:|---:|---:|---:|---:|
| Fixed 8 | 94.24% | 0.1897 | 8.00 | 610 | 0.655 | 0.231 |
| Fixed 32 | 95.66% | 0.1383 | 32.00 | 2410 | 2.544 | 0.345 |
| Scheduled random | 95.36% | 0.1543 | 48.00 | 3610 | 2.609 | 0.379 |
| Scheduled GradMax | 95.36% | 0.1513 | 48.00 | 3610 | 2.609 | 0.362 |
| Adaptive growth | 95.33% | 0.1486 | 24.67 | 1860 | 3.884 | 0.601 |
| Adaptive growth + deletion | 95.28% | 0.1492 | 21.83 | 1648 | 7.242 | 0.873 |
| Adaptive random + deletion | 95.55% | 0.1645 | 14.83 | 1122 | 4.659 | 0.778 |
| Fixed discovered width | 95.65% | 0.1400 | 21.83 | 1648 | 1.744 | 0.262 |
| Fixed discovered width, full budget | 95.83% | 0.1808 | 21.83 | 1648 | 7.242 | 1.048 |

These are means; all seed-level outcomes and descriptive intervals are in [analysis_summary.json](results/pilot/analysis_summary.json) and [metrics.csv](results/pilot/metrics.csv). Intervals describe optimization variation conditional on this one dataset and split. They are not confirmation tests or simultaneous task-population guarantees.

The full controller selected13 growth and11 deletion events across72 opportunities; final widths were[23,20,24,24,22,18]. Two seeds validly never deleted. The grow-only arm ended[24,24,24,24,24,28]. The random-direction full arm selected8 growth/13 deletion events and ended[15,15,15,14,13,17]. Thus timing/acceptance, growth amount, deletion amount and retention are genuinely data-dependent within a predefined candidate family; location/depth and opportunity schedule are not autonomous.

**What the comparisons establish:**

- Against fixed8, growth improves mean accuracy, but pays for more final capacity and training.
- Against scheduled growth to48, the full controller uses approximately half the final width at similar mean quality, but roughly2.78 times the training-work proxy. The cap48 is not binding on its final widths.
- Deletion reduces mean width11.5% versus adaptive grow-only, but adds86.5% total work (ratio of mean costs). Mean CE and accuracy do not improve. The paired mean CE difference is+.00058 with an exploratory interval[−.00364,+.00480]; this is uncertainty, not equality.
- The same discovered widths trained from scratch for60 epochs achieve better mean accuracy/CE at about24.1% of the controller's standalone fitting cost. This comparison does not support a beneficial growth trajectory. Treating architecture discovery as free would be unfair: discovering then retraining costs the full search plus scratch fitting, approximately8.986 B proxy units on average. Fixed32 does not depend on that discovery and is also a strong control.
- Cost-matched scratch improves accuracy but worsens CE. These different metrics must remain separate; this alone does not diagnose calibration. Its unused final budget remainder is≤1.067 M proxy units per run (well below0.02% of the cap). No best checkpoint was chosen with test feedback.
- Adaptive random has smaller widths and slightly higher accuracy than the SVD full controller but worse CE; its separately selected learning rate differs. This is an algorithm comparison, not an isolated direction intervention.

## 5. Contributions and actual compactness

All removal is structured tensor slicing, not a zero mask. Dense parameter count is`75h+10`; final allocated and nonzero parameter counts coincide for these saved models. Model/Adam/age shapes are independently checked. Runtime inference measurements use full1797-row batches repeated20 times; their sub-millisecond values are noisy on a shared host and are not deployment speed guarantees. For example, full-model mean batch latency is0.371 ms versus0.337 ms for the same-width scratch models: smaller nominal widths alone cannot certify a runtime win.

A separate post-lock evaluator deletes each final unit individually, then compares two epochs of fit-only recovery with a continuation model receiving the same two epochs. This never feeds back into the trained models. Across the six full models,56 of131 unit deletions have test-CE increases≤.002 after recovery; only24 of131 meet that threshold immediately. These are conditional descriptive measurements. Units are interacting components, not independent replicates, and individually cheap deletions cannot be combined additively. The controller has **not** made every remaining neuron indispensable; short-refit evaluation reveals substantial substitutability. Fixed-final models also contain49 of131 individually recoverable units by the same criterion. Raw data are in [contributions.json](results/pilot/contributions.json).

## 6. What the cost ledger says

The full controller spends a mean7.242 B declared units:2.271 B on fit-set ablation ranking,1.703 B on grown branches,1.154 B on deleted branches,.668 B on continuation branches,1.002 B on ordinary fitting,.242 B on candidate validation,.149 B on proposals, with monitoring/copy/initialization accounting for the rest. All branches, including rejected candidates, are charged. The largest avoidable burden is repeated candidate/ranking work, not just the SVD.

Seventy development trajectories cost299.778 B proxy units and36.99 learner seconds; all54 pilot trajectories cost199.122 B and29.27 learner seconds. Whole pilot invocation is30.36 seconds with61.87 MB process high-water RSS. Ablation/recovery diagnostics took3.76 seconds and their fit costs are stored separately; test evaluation and figure generation are outside training costs. No tuning/search cost is silently assigned to deployment. Proxy formulas are explicit in code but are not hardware FLOPs, and copied-array estimates are not exact memory traffic. Timings include instrumentation and shared-host variation. The600 second between-run guard is not a preemptive hard timeout; all stages finished far below it.

## 7. Integrity, prior art, and decision

[Independent review](checks/REVIEW.md) verifies analytical gradients (max absolute finite-difference error<8e−10), birth prediction drift<2e−16, deletion versus ablation, old/new optimizer states, actual identical candidate gradient inputs, all127 benchmark-stage records,578 adaptive decisions, all rejected branch costs, final checkpoint hashes and pre-evaluation model locks. These checks establish implementation properties, not originality or efficiency.

[Primary-source audit](literature/PRIMARY_METHODS.md) covers GradMax, TINY, MorphNet, RigL, GNAP and GECO/Livni. The GradMax baseline is an independent small-MLP implementation with an inspected official-code pin; it does not reproduce the paper's full benchmark. GNAP already combines small-start growth and pruning. TINY already selects complementary directions. Broad autonomy or grow/prune novelty is not claimed. GNAP official-code availability and TINY's paper-linked repository internals remain unverified.

**Decision:** retain this functioning prototype and the negative cost result; stop asserting that the present search-heavy controller improves efficiency. Continue research on cheaper, less repetitive structural evidence and joint substitutability only through separately versioned development. The most immediate falsifiable successor is to test whether cached/batched contribution screens can reduce the measured ranking/refit overhead without degrading held-out CE beyond a predeclared margin. It requires new development and a frozen total-cost comparison against competent fixed training; the current test set must not become a tuning oracle. No such successor or confirmation was executed here, and more seeds alone would not repair the observed overhead. The user's compact capable self-adapting-model objective remains open.
