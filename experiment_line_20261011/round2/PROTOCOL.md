# Round 2 protocol: exact caching and a one-epoch candidate screen

2026-10-11. Written before new Stage B training outcomes. This is a local prospective protocol with separate implementation regressions, adaptive development, and a frozen transfer pilot. No confirmatory claim is planned. First-milestone sources, arrays, locks, reports and manifests remain unchanged.

## Aim and accounting

First eliminate redundant single-unit ablation forwards without changing the controller; then test one mechanism that removes second-epoch refits for low-ranked candidates. Separate quality (primary: CE), accuracy (secondary), dense allocated parameters/width, nonzero parameters, cumulative training work, structural-decision work and measured wall time. A cheaper declared proxy alone is not a runtime speedup. All proposal, screening, structure validation, construction, rejected work and tuning costs are charged. Observer-only full-refit shadows have a separate diagnostic ledger and do not make a production run free.

Original first-milestone ledger omitted duplicate softmax/CE work inside `losses` from its ablation forward proxy. Stage A supplies a shared corrected ablation basis for both old and cached paths, while keeping all other inherited forward/training proxy formulas unchanged. These formulas remain analytical proxies, not exact FLOPs or measured memory traffic. Report legacy and common-basis numbers separately. Stage B uses that same common basis in every arm. Structural work is the sum of proposal, ablation/common correction, structure copies, branch fits and candidate validation/screening; ordinary fit, initialization and monitors are also included in total work.

## Stage A: implementation reproduction

See `stage_a/PROTOCOL.md` for exact numeric tolerance, tie fallback, snapshots, seed list and alternating timing repetitions. Compare stable cached logits CE with the old model-removal scoring path on saved/pre-event states, identical and near-tied units, large cancelling contributions and edge cases. Cached scoring is an exact real-arithmetic identity; floating point is not assumed bitwise equivalent. Ambiguous rank ties trigger the old path before selecting deletion sets. Correct physical removal and optimizer slicing remain unchanged.

Reproduce all six previously locked full-controller pilot seeds and compare every selected decision and learned state to original records. They are the same data/seeds, not new evidence. Controlled alternating old/cache timing and cost comparison assess actual implementation savings. Do not repeat old-test metrics for a new scientific claim.

## Stage B: one focused mechanism

All eligible candidates (continuation, growth amounts4/8, deletion amounts1/4 under existing limits/probation) receive the SAME first epoch of the original two-epoch refit stream. Compute each candidate's structure CE after that epoch. Continuation always survives. Rank structural candidates by `midpoint CE + .001*width`, then smaller width, then stable original order. Keep q structural candidates. Only continuation and those q receive the SAME second epoch. The original final two-epoch eligibility/gain/width-penalty rule selects among survivors. Dropped candidates consume one epoch and their work is charged. There is no inferred guarantee that early ranking predicts final gain.

q is the only new rule parameter. Development compares q=1 and q=2; all other structural thresholds, candidate generation, event spacing, probation, selected-path60epochs and model are inherited. No threshold search or task switching after results. Full shadow runs complete the second epoch for rejected candidates only for observer diagnostics. The actual selected branch is determined exclusively from the preselected survivor set. Shadows never update the selected model or future controller and are charged separately. Record whether the full-refit winner was screened out, and count excluded candidates that would have been eligible and improved the continuation objective. These are conditional within-checkpoint comparisons, not independent samples.

## Development: Optical Digits training side only

The previously exposed official test is NOT pristine and is not used in this stage. Reuse the saved2672fit/571structure/580development training-file split and scaling. Initial development seeds20111000,20111001, inherited lr.003,60epochs, original full, cached-only, and screened q1/q2; at most8 scientific development trajectories plus two observer shadow trajectories per q. Production runs without shadows provide timing; shadow runs additionally validate misses and must reproduce their corresponding production decisions/hashes. No final-test metrics select q.

Select the smallest q whose mean development CE is at most cached-only+.005 and whose mean structural-decision work is at most85% of cached-only. If none qualifies, freeze the q with the smallest mean CE increase (smaller q tie-break), explicitly mark development failure and still report the attempt; do not change margins or retry new thresholds. Selection and all code/configurations are frozen before transfer task evaluation.

## Transfer task selection and discipline

UCI Pen-Based Recognition of Handwritten Digits (Pendigits, dataset81) is selected before any method outcome for its16numeric inputs,10classes, small CPU cost and official disjoint-writer train/test split. Provenance agent checks primary source, files and project history; if previously used, document the actual blocker before choosing an alternative. Selection does not depend on model accuracy. Original archives and checksums are retained. Test payload may be audited for format/provenance, but predictive test metrics are computed only after all methods' models and configurations are saved and locked.

Split only the official training file per class into70% fit /15% structure /remaining development with fixed seed20112026. Divide known0--100 inputs by100 (no fitted preprocessing). Use the same two-layer tanh architecture, start8/max48,10class output, candidate rules and60selected-path epochs. All competing arms get the same new-task development budget: two seeds20112100,20112101 and learning rates{.001,.003,.01}. If ANY arm selects a boundary, prospectively add .0003 for a lower-boundary selection and/or .03 for an upper-boundary selection to ALL arms and BOTH seeds, once only, before pilot evaluation. Pick each arm's minimum mean development CE, smaller rate breaks ties. All tuning cost is retained. This equal budget is not exhaustive tuning.

Transfer arms: original full, cached-only full, cached+selected screen, fixed8, fixed32, cached grow-only, scheduled GradMax. A fixed32 full-work control may spend the selected screen's entire common-work cap with the fixed32 selected rate; this is separately labeled and its optimization schedule is not claimed optimal. The published control inherits the GradMax birth recipe; no advantage over all published adaptive grow/prune methods is asserted.

Eight pilot optimization seeds20112200--20112207, one fixed dataset/split. Independent statistical units are eight conditional optimization randomizations, not datasets, epochs, candidates or individual neurons. Whole-method comparisons use method-specific selected rates; same-checkpoint screening diagnostics retain identical rates/states/streams for their causal question. Original/cache should select identical rates and trajectories. Freeze chosen q, sources/configs, splits, selected rates, all seeds, primary comparison and metrics before predictive evaluation. Test labels never enter controller, tuning or stopping.

## Primary comparison and interpretation fixed before evaluation

Primary quality contrast: screened minus cached-only final official-test CE; meaningful tolerance+.005 nats/example. Resource target: mean structural-decision work ratio<=.85; report total work and measured time independently, and final width separately rather than replacing CE by accuracy. Report the paired mean, all seeds and a descriptive two-sided95% paired-t interval. An upper endpoint below+.005 would be pilot evidence consistent with the margin, not a formal confirmation or task-population guarantee. An interval crossing the margin is uncertainty, never proof of noninferiority. No optional stopping or seed expansion based on interval outcomes.

Also report fixed32 and other controls at their exact quality/size/work points; success against cached-only does not establish usefulness versus fixed training. More expensive benchmark/confirmation is warranted only if actual cost reduction, acceptable CE uncertainty, bounded missed-candidate harm and a useful frontier relative to competent controls jointly justify it. Preserve and retire an unhelpful screen rather than changing thresholds after test feedback.

## Resources and failure handling

Existing NumPy/SciPy CPU runtime, one BLAS thread per process; no installations, paid compute, external publication or contact. Parent/source boundaries unchanged. Before expansion, small smoke calibrates runtime and peak RSS. Initial expected<150MB per runner and<3seconds per60epoch trajectory on Optical; Pendigits may be larger. Soft per-stage guard600seconds plus an in-loop controller deadline, hard process supervision when running expanded stages; adjust only for measured feasibility before outcomes. Every planned run, exception and attempted correction is archived. Numerical bug fixes require new source/config snapshots and preserved failure records.

## Pre-transfer-development accounting and implementation clarification

Optical smoke3runs completed in0.270s with52.85MB process high-water RSS. Pendigits smoke3runs completed in0.334s with52.18MB RSS. No failure. Independent screen-state, shared-stream and shadow-isolation checks passed before development. Optical8production plus4shadow runs complete; q1 selected by the prospective rule before transfer development.

Stage B common accounting additionally includes the duplicate CE operation in every candidate validation and monitor call, symmetrically for original/cache/screen. Thus its absolute totals refine the Stage A basis and must not be compared across those two bases as if a savings. Stage A comparisons remain unchanged and self-contained.

Independent review found development metric computations used for selection were outside learner costs without separate fields in the18early smoke/development/shadow records. Raw records are preserved. `development_eval_accounting_addendum.json` reconstructs their analytical work from saved shapes; their per-call metric wall time was not measured. Before transfer development, `save()` was changed to store development-evaluation work and measured seconds separately. Future tuning totals include both training and these scoring costs. The evaluator now checks source hashes as well as run/model hashes before reading test data. These are recording/guard fixes; no model, candidate rule or selected q changed.

## Before transfer pilot: shared-shadow and timing specification

Initial42transfer-development runs all selected the upper learning-rate endpoint. As prospectively specified, add .03 to ALL seven arms and BOTH development seeds (14runs); no further grid expansion. Preserve every original trial. Freeze selections from the pooled four-rate grid before transfer pilot.

Also run observer-only full-second-epoch shadows for the selected screen on ALL eight planned transfer pilot seeds, at its frozen task rate, before test evaluation. These8runs are duplicate trajectory diagnostics, not additional scientific replicates. They quantify transfer missed candidates and must match the production screen's models, decisions and production ledger. Full shadow computation is separately charged and cannot be advertised as the deployed screen's runtime. No shadow result changes the selected q, rate, seed list or primary criterion.

Controlled screen timing uses the two existing Optical development seeds, three alternating cached/screened pairs per seed, fixed .003, q selected above, no shadows and no test scoring. It repeats existing trajectories rather than adding evidence; all hashes must match the saved development models. New-task whole-run timings are descriptive, separate from this controlled implementation timing.
