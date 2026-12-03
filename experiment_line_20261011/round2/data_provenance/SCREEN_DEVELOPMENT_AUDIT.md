# Independent audit of the Optical Digits screening development study

Date: 2026-10-11. Scope: the eight saved production runs in `results/development/` and four observer reproductions in `results/shadows/`, using seeds 20111000 and 20111001 and learning rate .003. **No model was trained, no test-data file was accessed, and no new predictive evaluation was performed for this audit.** Results were reconstructed from saved arrays, per-example structure losses, candidate records, and cost ledgers. [Machine-readable audit](SCREEN_DEVELOPMENT_AUDIT.json) includes input hashes and event-level diagnostics.

## Finding

On these two development seeds, q=1 and q=2 exactly reproduce cached-only learning while reducing charged production work. Neither screen misses the full-rule winning candidate at any recorded checkpoint. However, q=1 excludes five eligible candidates that would improve the continuation objective; retaining the winner is weaker than retaining every beneficial candidate. The predeclared development selection rule correctly chooses q=1. This is development evidence on two conditional optimization replicates, not a noninferiority or generalization result.

## Independent reproduction and numerical decisions

All eight production runs have parameter hashes recomputed from saved parameter-array bytes matching their recorded hashes. Within each seed, original, cached, q1, and q2 have byte-identical final parameters, Adam moments, coordinate ages, IDs, birth events, step and next-ID state. All corresponding checkpoint arrays are byte-identical, and event actions, selected candidate orders, widths, and starting hashes agree. Final widths are 17 and 23; development CE is respectively 0.1323196982657829 and 0.1217646839226757 for every arm.

Every midpoint ranking was recomputed from its saved loss vectors using `mean(CE)+.001*width`, then width and original order. The survivor set matches the recorded q rule at all events. Every final candidate's growth/deletion eligibility, mean paired gain, and penalized score was independently reconstructed from saved structure losses. Full-candidate and survivor-only winners, logged missed-winner flags, and excluded-beneficial lists all agree with the reconstruction. Final refit candidates within each event have the same minibatch hash and 42 updates.

Each observer shadow reproduction has byte-identical final state and checkpoints to its corresponding production run. Its selected candidate records, every cumulative production ledger, and final production ledger are exactly equal. Thus the extra rejected-candidate refits did not alter the observed controller path, optimizer state, or its recorded production costs.

## Production cost comparison

All ledger totals and structural totals were re-summed independently. Structural work excludes only ordinary fitting, initialization, and monitors from the production ledger. These are common-basis analytical work proxies, not measured FLOPs.

| Arm | Mean total work, G | Mean structural work, G | Total/cached | Structural/cached | Mean learner seconds |
|---|---:|---:|---:|---:|---:|
| Original | 7.113830 | 6.081289 | 1.409576 | 1.514927 | 0.719617 |
| Cached | 5.046788 | 4.014246 | 1.000000 | 1.000000 | 0.597459 |
| Cached + q1 | 4.039662 | 3.007120 | 0.800442 | 0.749112 | 0.492634 |
| Cached + q2 | 4.429812 | 3.397271 | 0.877749 | 0.846304 | 0.534667 |

q1 reduces structural work by 25.09% and total production work by 19.96% versus cached. q2 reductions are 15.37% and 12.23%. The recorded learner-time reductions are 17.55% and 10.51%, respectively. These timings are one production measurement per seed under randomized arm order; they do not replace the separate controlled timing experiment or establish a portable latency advantage.

## Candidate losses and conditional regret

For each q there are 24 opportunities and 92 structural candidates across the two seeds. These opportunities are dependent observations, and the q arms share the same observed state trajectories; they are not 48 independent replicates.

Here, **beneficial** means eligible under the final two-epoch rule and strictly better than continuation in `CE+.001*width`. A full-rule winner minimizes that objective among eligible candidates, with the original tie-breaks. Conditional objective regret is the survivor-only winner's objective minus the full-candidate winner's objective at the same state and batch stream.

| Diagnostic | q1 | q2 |
|---|---:|---:|
| Excluded structural candidates | 68/92 | 44/92 |
| Excluded growth / deletion candidates | 39 / 29 | 22 / 22 |
| Full-rule winners excluded | 0/24 | 0/24 |
| Beneficial candidates excluded | 5/14 | 0/14 |
| Excluded beneficial growth / deletion | 4 / 1 | 0 / 0 |
| Mean / maximum conditional objective regret | 0 / 0 | 0 / 0 |

The full-rule choices are four growth, five deletion, and fifteen continuation decisions in each arm. q1's five excluded-beneficial records are seed 20111000 events 1 and 2 (growth candidate order 1), event 11 (deletion order 3), and seed 20111001 events 1 and 2 (growth order 1). All are worse under the final rule than a retained candidate. This is why five beneficial misses coexist with zero winning-candidate misses. The useful-candidate recall is 9/14 for q1 and 14/14 for q2 under this stated definition.

As a secondary description, ignoring eligibility and the size penalty, the minimum full-refit CE among survivors exceeds the minimum across all final candidates at eight q1 opportunities and five q2 opportunities. Mean/maximum gaps are 0.000653808/0.006225023 nats for q1 and 0.000305990/0.003131305 for q2. These are not the controller's primary regret: an excluded lower-CE candidate can require additional width or fail the prescribed eligibility threshold. Reporting them prevents interpreting zero objective regret as perfect preservation of the CE ordering.

## Selection and total research expenditure

The protocol selects the smallest q with mean development CE increase at most .005 and structural-work ratio at most .85. Independently recomputed CE increases are zero for both q values; structural ratios are 0.7491120676837043 and 0.8463035161747589. Both pass, so q=1 is selected. This exactly matches `configs/selected_screen.json`; no test metric is needed. The development freeze's inherited `primary` string mentions test CE as the later transfer endpoint, while the actual stage records used here contain development-only metrics.

The eight production trajectories consume 41,260,185,713 proxy work. The four full observer reproductions consume an additional 20,667,914,664, including their repeated production paths; rejected-branch diagnostic work alone is 3,728,965,553 of that amount. For each seed, q1 and q2 observer total work is equal; its excess over cached equals the charged midpoint-screen evaluation plus sorting. Shadows are not free production runs.

The early `save()` implementation computes final development metrics outside the learner ledger. This omission was independently found during this audit and was already resolved by the parent in [development_eval_accounting_addendum.json](../development_eval_accounting_addendum.json), leaving original raw records intact. The twelve scoped addendum entries independently agree with the saved-shape formula `2*forward_work(final_model,580)+ce_work(580,10)`, totaling 43,590,480 additional proxy work. Earlier separate metric timings were not recorded and correctly remain null; whole-stage timing includes those calls. The sum of these declared scoped expenditures is **61,971,690,857**, excluding unrelated smoke/transfer runs. The parent also updated later-run instrumentation; this audit does not inspect transfer outcomes.

## Interpretation and limits

The screen has a coherent development justification: it avoids selected rejected second-epoch refits, retains the complete controller path on both saved seeds, and meets the fixed work target. It should not be described as a new mathematical equivalence or as guaranteeing safe candidate exclusion. The q1 misses show that early refit ranking is imperfect even here. These two seeds were used to select q; exact observed agreement supplies no honest out-of-sample quality bound. A frozen transfer pilot is the appropriate next test. Broader claims about useful autonomous growth/deletion still require comparison against competent fixed and growth controls, final-size reporting, full development/search costs, and evidence on more than this reused task.
