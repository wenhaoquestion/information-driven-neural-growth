# Independent empirical review

Date: 2026-09-20 UTC. Reviewer: prior-art attack subagent, separate from the experiment implementers. Main and adaptive experiment code, configuration, raw data, and results were read but not modified. Review-only scripts, reconstructed outputs and replay artifacts are under this directory.

## Verdict

The saved numerical results reconstruct, the frozen source hashes match, and the targeted replay/leakage checks pass. These checks establish reproducibility and data-flow consistency for this implementation. They do not establish a novel algorithm, a finite-sample safety theorem, general neural-network efficacy, or publication readiness.

The main study does not demonstrate a final-risk advantage attributable specifically to retaining the raw historical label moment. Its apparent noisy-task advantage against Random R138 is almost reproduced by Random R128, which uses less persistent storage. Further, the R128/R138 comparison changes minibatch boundaries and Adam-update counts, so it does not isolate a pure memory-size effect.

The adaptive extension genuinely makes data-dependent grow/continue/hold decisions. Current validation labels do not enter the branches before selection in the audited code and intervention. The gate is a disclosed heuristic. Its numerical successes and failures should both be reported; zero observed harmful acceptances in a subset of runs is not a safety guarantee.

## Artifacts and frozen-source reconciliation

* Main reconstruction: `audit_empirical.py`, `empirical_audit.json`, `empirical_audit_run.log`.
* Exact optimizer/access counts, verified constant across all48 main configurations: `empirical_optimizer_counts.json`.
* Full fresh replay and future-data intervention: `empirical_replay/results/`, `empirical_replay/data/`, `empirical_replay/perturbed_*.json`, `empirical_replay_check.json`.
* Adaptive reconstruction: `audit_adaptive_empirical.py`, `adaptive_empirical_audit.json`, `adaptive_empirical_audit_run.log`.
* Current-validation intervention: `adaptive_validation_perturbation/*.json`, `adaptive_validation_perturbation_check.json`.

Frozen main source SHA256:

`0ea28d3a245c51534968e6b2d26ae7bd9ce3790693a86ae3bbff01852435c4e2`

Frozen adaptive source SHA256:

`1f20d35524bab744153de58916103f27be1a7fb14725f8f643f4c1494dba2d6e`

All configuration/protocol file hashes in each frozen manifest also match. The earlier pre-freeze code reviewed in `research/prior_art_attack/code_check.json` had SHA256 `c0981c1ea9462244de00ac0d052429d6ef6a1e813c8d9936e15a1261788a4370`; it is not misrepresented as the confirmation source. Before freezing, the implementer added the current effective-matrix formation charge and the historical same-checkpoint reconstruction work/label charges. Both fixes are present in the frozen source and all corresponding raw event records.

Reproduction used the existing `.venv/bin/python`, NumPy/SciPy, with `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1`. The bundled Python lacked SciPy; that first failed invocation is not an experimental failure and produced no altered study data. Commands:

```
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python phase5/reviews/audit_empirical.py --replay
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python phase5/reviews/audit_adaptive_empirical.py
```

Replay/intervention destinations deliberately reject overwrite. Existing saved replay/intervention outputs can be inspected directly; use a fresh output-directory name in the scripts for another execution. Running `audit_empirical.py` without `--replay` reconstructs the main study again without rerunning training.

## Main study: independently reconstructed quantities

The audit covers all 48 task/seed configurations, 336 trajectories, 2,352 events, and 1,440 same-checkpoint choices. It verifies every raw run hash, all 96 data/access-file hashes, code/config identities, teacher-matrix consistency, and evaluator conditional means.

Population risks were recomputed independently from saved parameters using an einsum matrix representation, rather than calling the experiment evaluator. For quadratic tasks the calculation is `2||B−A*||_F²+c²+σ²`. For nonlinear tasks the same saved independent evaluator inputs and conditional means reproduce the recorded Monte Carlo-in-input risk. These are different statistical endpoints; the latter is not exact population integration.

All initial, pre-event, post-event, final, and same-checkpoint refit risks agree. Maximum final-risk discrepancy is `5.56e−17`; maximum event discrepancy is below `9e−16`. All direction gains/oracle gains in the quadratic diagnostics also reconstruct. Every method mean, standard error, Student-t interval, main paired contrast, seed-averaged checkpoint contrast, and CSV event row agrees to floating-point precision. Replication is at the seed level; the six same-checkpoint events are averaged within each seed before calculating uncertainty.

An independent reconstruction of the fit permutation schedule, proposal sampling schedule, and Algorithm-R reservoir reproduces every saved per-ID fit/proposal/moment access count exactly. It also checks each event's eligible prefix/pool, unique-access counts, model chain, width, persistent-array count, and declared arithmetic charges. This is stronger than merely summing the provided ledgers. The base reconstruction has 86,812 checks with no failed assertions; the full replay/intervention adds 16 checks, also without failure.

The complete `indefinite_noisy`, seed820000 case was rerun into a new directory, including all seven primary methods and all same-checkpoint diagnostics. It equals the original raw output exactly after excluding file paths and wall-clock timing. This includes the saved data and access hashes, not just aggregate risk.

For each of the seven methods, labels at indices3072 onward were changed to `1−y`, and corresponding future inputs were negated. All first-three-event parameters, optimizer snapshots, proposals, fit accounts, ID pools, retention, access counts, and ledgers remain identical. Every final parameter state changes, confirming that the perturbation was effective once the changed data arrived. This is a targeted intervention for one seed/task/prefix, not an exhaustive formal noninterference proof.

## Adverse comparison that must remain visible

The following are independently reconstructed final-risk differences, historical moment minus Random R128. The interval is a descriptive paired 95% Student-t interval over 12 seeds, without multiplicity correction.

| Task | Mean difference | 95% interval |
|---|---:|---:|
| Null | 0.00217432 | [−0.00137817, 0.00572681] |
| Rank-two noiseless | 0.0000000774 | [−0.0000243203, 0.0000244752] |
| Indefinite noisy | −0.000102590 | [−0.00196133, 0.00175615] |
| Nonlinear | 0.00164987 | [−0.000526752, 0.00382649] |

All four intervals include zero. These are supplemental adversarial contrasts, not newly declared prespecified primary tests. The noisy-task historical-minus-R138 difference is about−0.005141, while Random R128-minus-R138 is−0.00503841, interval[−0.00783408,−0.00224275]. Thus that particular positive comparison does not demonstrate a benefit attributable to the historical-moment mechanism. Conversely, these results are not an equivalence test proving all mechanisms identical.

## Resource matching and minibatch confound

All event costs satisfy the frozen 2,000,000 arithmetic-proxy cap. Mean total proxy across the main arms ranges from13,999,278 to13,999,727 out of a possible14,000,000. Exact FLOPs, wall-clock time, peak process memory and optimizer-update counts are not matched.

At the final width, historical retention is1,936 array-word equivalents; R138 retention is1,932, a four-word difference. Historical and random growth have the same scheduled model/Adam sizes, while fixed7 starts with larger model/optimizer state. BLAS/eigensolver/Python/archive/evaluator memory is excluded. The declared additional six controller/RNG words are a bookkeeping convention, not a comprehensive bit-state certificate.

All main tasks and seeds share the deterministic width/budget schedule, giving these exact fitting totals:

| Arm | Training-example accesses | Adam updates | Updates by arrival |
|---|---:|---:|---|
| Historical moment | 113,669 | 892 | 335,172,116,88,71,59,51 |
| Reservoir residual | 122,551 | 1,018 | 364,203,137,103,83,69,59 |
| Fresh residual | 115,738 | 960 | 364,187,125,94,75,62,53 |
| Learned probe | 93,338 | 768 | 364,131,86,63,49,41,34 |
| Random R128 | 124,285 | 975 | 364,189,128,96,77,65,56 |
| Random R138 | 124,285 | 1,034 | 364,207,140,106,85,71,61 |
| Fixed7 R138 | 49,469 | 422 | 56,61,61,61,61,61,61 |

`fit()` ends a minibatch at each pool-epoch boundary. After the first arrival, the1,152-row R128 pool is exactly nine128-row batches. The1,162-row R138 pool introduces a ten-row remainder batch each epoch. Consequently R138 performs59 more Adam updates over the run despite equal training-example accesses. The reservoirs also select different, nonnested subsets. The negative R138 comparison therefore mixes retained sample count, retained identities, replay mixture and optimizer batching. Do not report it as evidence that larger memory intrinsically harms learning, or as a clean retention-capacity effect.

The audit recommended batching across epoch boundaries (or otherwise controlling update count and batch-size distribution) and repeating using newly frozen seeds. The separately frozen follow-up below now executes that recommendation. The original frozen results remain preserved.

Same-checkpoint diagnostics charge candidate work in addition to identical refit work. Historical reconstruction from the archive is now explicitly charged with its all-prefix label accesses and arithmetic cost. This is an analysis interface, not evidence that the reference random learner itself possessed the historical moment or could reconstruct it from its bounded replay state.

## Adaptive extension: complete gate reconstruction and intervention

The adaptive audit covers all 48 fresh task/seed configurations, 240 trajectories and1,680 events. It verifies frozen source/dependency/config/protocol identities and all raw run/data/access hashes. From saved branch parameters and the raw validation examples it independently reconstructs every loss difference, mean gain, standard error, complexity penalty, qualification threshold, selected branch and grow/continue/hold action. It also reconstructs all branch fitting/proposal/validation ID counts, eligible pools, reservoir states, work allocation, rejected branch costs, risk endpoints and reported paired summaries. No failure was found in64,993 reconstruction checks. Gate mean discrepancies are at most4.45e−16; final-risk discrepancies are at most2.78e−17.

The validation ledger counts logical label exposures once per current validation example while the arithmetic proxy charges predictions for every compared branch. It should not be interpreted as physical memory loads or as a count of every arithmetic reuse of a label.

For seed840000 on the indefinite task, current second-arrival validation labels at indices[1792,2048) were replaced with `10*Normal(seed4371)`. All five methods were rerun through that event. Every branch's fitted parameters, proposal and pre-branch optimizer remained exactly identical to the original run. Validation statistics changed for each gated method. Fresh-adaptive and random-adaptive selected continuation instead of growth; fixed7-gated selected the incumbent instead of continuation; fixed2-gated held in both cases. The ungated arm's statistics and choice were unchanged. These ten additional intervention checks pass. Completed validation labels are released to replay only after the selected state is fixed; later training on them is intentional and disclosed.

The adaptive results support a limited mechanism demonstration. Fresh-residual adaptive growth ends at mean width1.083 on null,2 on rank-two,4.083 on indefinite and2 on nonlinear tasks. Its indefinite-task final risk improves on random adaptive growth by−0.00466445, descriptive paired interval[−0.00897645,−0.000352459]. Comparisons against both fixed7 variants on that task remain unresolved by their intervals. On the noiseless rank-two task, fixed7-ungated has *lower* final risk than fresh adaptive growth: fresh-minus-fixed difference0.000122171, interval[0.00000770964,0.000236633]. This useful adverse outcome must not be hidden behind smaller achieved width.

The fixed2-gated arm has observed population-risk increases on one accepted post-warmup event in the noiseless task and one in the nonlinear task. No such post-warmup increases were observed for the adaptive arms in these runs, but the unbounded-loss, multiple-comparison-unadjusted heuristic provides no coverage theorem. Fixed2 is also structurally undercapacity for the rank-four indefinite target, so beating it there is not a demanding architecture-search result.

## Scope limitations

The main study uses prescheduled births and is not evidence of autonomous capacity selection. The adaptive extension is explicitly a fresh-seed exploratory extension developed after main results, not retroactively prespecified confirmation. Both studies are small centered-quadratic learners in dimension12 with one fixed teacher rotation per task, ordinary Adam, a fixed tiny task suite and twelve random streams per task. These conditions do not establish performance for broad deep networks or unknown distributions.

This empirical audit does not change the prior-art access status. The source manifest hashes files; it does not certify that every named source's full theorem was accessible. In particular the zero-byte Blackwell download remains failure evidence, Huang's local downloads failed although selected HTML sections were read through the web tool, and the Chen2026 XML is publisher metadata rather than full text. Chen2026 full-manuscript theorem comparison remains unresolved. The source reports explicitly distinguish inspected statements/proofs, inspected code/abstracts, and access limits.

## Separately frozen full-minibatch follow-up

The implementation response to the minibatch confound was separately frozen and run on seeds850000–850011, after the original outcomes and audit were known. It is a post-hoc diagnostic follow-up, not a replacement of the original experiment or retroactive confirmation. All48 configurations,192 trajectories and1,344 events completed. Artifacts for this independent audit are `audit_fullbatch.py`, `fullbatch_audit.json`, `fullbatch_audit_run.log`, and `fullbatch_replay/`.

Fullbatch source SHA256 is `21055e8e31a28dd450bc5727ad7e3a341ae61d2930816457a8bdbdc15d5cb720`. Original main and adaptive frozen source/config/protocol hashes still match, and all96 original main data/access-file hashes remain unchanged. Direct diff and AST comparison show exactly two changed definitions relative to the original main runner: `fit`, and `run_one`. `fit` carries an epoch tail into the next permutation until a128-example minibatch is assembled, unless the event's remaining budget permits fewer examples. `run_one` only replaces the same-checkpoint diagnostic call with an empty list. The module title and returned batching metadata also change. Model, proposals, risk evaluation, learning rate, clipping, optimizer state, seed construction and data timing are unchanged. The new configuration changes only the seed set and selected four arms. No diagnostic branch can feed the learner; diagnostic execution is disabled in every follow-up run.

All raw run/data/access hashes match their records. Independent reconstruction verifies every final and event risk, all method means and paired confidence intervals, fitting-source ID counts, declared event work, full-minibatch counts, terminal batch sizes and optimizer-step counts. The audit has15,797 passing checks and no failure. Maximum final-risk discrepancy is2.78e−17; maximum paired-interval discrepancy is6.94e−18. One complete indefinite-task seed850000 replay, all four methods, is exactly equal to the saved run after excluding paths and timings.

The replay instruments actual calls to `grad`, rather than relying only on batching metadata. In all28 fitting calls every nonterminal minibatch contains exactly128 examples; only the final budget-limited batch can be smaller. Both random arms now have exactly124,285 fitting-example accesses and975 Adam updates. Their per-arrival update counts are `[364,189,128,96,77,65,56]`, their per-arrival example counts are `[46511,24096,16260,12269,9852,8230,7067]`, and their final batch sizes are `[47,32,4,109,124,38,27]`. The equality holds in all48 configurations, including identical declared fitting work. Historical-moment remains at113,669 fitting accesses/892 updates, because it spends part of the budget on the moment and proposals. Fixed7 now uses49,469 fitting accesses/392 updates. This removes the identified small-epoch-tail/update-count confound for the random-arm comparison; different reservoir identities and replay proportions still belong to the memory-size intervention.

Reconstructed final-risk means:

| Method | Null | Rank-two noiseless | Indefinite noisy | Nonlinear |
|---|---:|---:|---:|---:|
| Historical moment | 0.26077668 | 0.0000215126 | 0.09620528 | 0.16298711 |
| Random R128 | 0.25925772 | 0.0000472278 | 0.09831901 | 0.16116098 |
| Random R138 | 0.25968663 | 0.0000115206 | 0.09682115 | 0.16309761 |
| Fixed7 R138 | 0.25918230 | 0.0000213726 | 0.10403543 | 0.15996762 |

All targeted follow-up contrasts are included below. Values are first-minus-second final risk with descriptive paired95% Student-t intervals over12 seeds, without multiplicity correction.

| Task | Contrast | Mean | 95% interval |
|---|---|---:|---:|
| Null | R128 − R138 | −0.000428915 | [−0.00450560,0.00364777] |
| Null | Moment − R128 | 0.00151896 | [−0.000590886,0.00362880] |
| Null | Moment − R138 | 0.00109004 | [−0.00313101,0.00531110] |
| Null | Moment − Fixed7 | 0.00159438 | [−0.000474676,0.00366343] |
| Rank-two | R128 − R138 | 0.0000357072 | [−0.00000229824,0.0000737126] |
| Rank-two | Moment − R128 | −0.0000257152 | [−0.0000622397,0.0000108094] |
| Rank-two | Moment − R138 | 0.00000999202 | [−0.00000181203,0.0000217961] |
| Rank-two | Moment − Fixed7 | 0.000000140006 | [−0.0000192026,0.0000194826] |
| Indefinite | R128 − R138 | 0.00149786 | [−0.00112092,0.00411664] |
| Indefinite | Moment − R128 | −0.00211373 | [−0.00445304,0.000225585] |
| Indefinite | Moment − R138 | −0.000615867 | [−0.00173586,0.000504123] |
| Indefinite | Moment − Fixed7 | −0.00783015 | [−0.02225347,0.00659316] |
| Nonlinear | R128 − R138 | −0.00193663 | [−0.00502697,0.00115371] |
| Nonlinear | Moment − R128 | 0.00182613 | [−0.00131068,0.00496295] |
| Nonlinear | Moment − R138 | −0.000110495 | [−0.00538376,0.00516277] |
| Nonlinear | Moment − Fixed7 | 0.00301949 | [−0.0000309934,0.00606998] |

All16 intervals contain zero. The original noisy-task adverse R138 comparison is not reproduced in this equal-update follow-up; its mean changes sign and remains uncertain. This supports withdrawing a robust claim that the larger random reservoir is harmful. It does not prove that batching alone caused the original outcome because the follow-up also uses new seeds, and it is not an equivalence test.

The substantive conclusion remains conservative: no resolved final-risk benefit of the historical-moment mechanism against either competent random-growth comparator is established. The follow-up closes the identified implementation-control gap with new evidence while preserving the original findings. It does not turn the established mechanisms into a novel learning principle.
