# Final read-only numerical and claim-scope review

Date: 2026-10-07 UTC. Decision: **pass after wording corrections; no remaining numerical or conclusion-scope blocker identified**.

This review compared `manuscript/main.tex` and `PHASE6_DECISION_ZH.md` with the complete saved experiment results, completion indices, generated analysis CSV/JSON, and the independent audits. It ran no new training, hypothesis test, seed search, or endpoint selection. The reviewer did not edit either manuscript. PDF layout and rendering were reviewed separately by the main thread.

Reviewed file hashes:

- `manuscript/main.tex`: `b387e84a1198b37f27db6cd7818853f836fa442a38172060984cd901b48cfb74`.
- `PHASE6_DECISION_ZH.md`: `f42924a90721ef983316ec2bb83492c31731802ecc55a29968c8bc8465911008`.
- `experiments/PROTOCOL_CLARIFICATIONS.md`: `2f9478f7e48d5f3c59a8c3e57aee429756335a9d03a073d889aeae677a1c6489`.
- The frozen analysis remains `1077efa84dc86e7b89ee2a4425578b874f1b9f45c73e12841383ceb3ae010157`.

## Verified numerical statements

- **Sample and trajectory counts:** 16 independent development teachers generate 960 paired method/rate/budget trajectories. Primary confirmation has 256 independent seeds and 5,120 trajectories. Secondary tasks add 1,280 trajectories and local-age sensitivity adds 640, yielding 7,040 confirmation/sensitivity trajectories. The local-age seeds reuse the first 32 primary teachers. Repair-before and repair-after smoke each contain 32 trajectories. No fixture is counted as a confirmation run.
- **Primary endpoint and decision:** the four mean AUCs, three paired mean differences, two-sided intervals, one-sided decision rule, bootstrap description, and intersection-union `p=0.00311735` match the independently reconstructed statistics. Negative H-minus-comparator differences favor H. The reported 9.79% and 7.45% reductions concern excess-risk areas, not total risk or cost.
- **Nonuniform budget behavior:** smallest-budget mean risks H/R128/R138 are approximately `0.005514/0.005284/0.005126`; H's mean is lowest at 5 million per arrival and rises to approximately `0.005940` at 10 million. The text does not claim pointwise dominance or impose a monotonic envelope.
- **Fixed7 tail:** median AUCs, maximum fixed7 AUC, H's 118 wins versus 138 losses, paired median `+0.00008489`, and the five-seed contribution of 68.34% match the complete primary sample. The text correctly limits the result to mean risk and large-error outcomes rather than majority-seed superiority. Bootstrap is not described as resolving unobserved-tail uncertainty.
- **Targets:** independently recounting every complete primary risk curve gives smallest-grid attainment H/R128/R138/F7=`255/256/256/237`, any-grid attainment=`256/256/256/248`, and later failure following first success=`3/16/19/3`. Thus eight fixed7 seeds never attain the threshold. First-grid target saturation and the lack of an identified minimum-cost saving are accurately stated.
- **Secondary and age controls:** null and rank-two means/intervals match their CSVs. The null H-minus-fixed7 interval crosses zero. Local-age H-minus-R138 and H-minus-fixed7 t intervals cross zero; the text treats this as limited precision, not another independently confirmed three-way success. Fixed7 local/global results are identical. H's local-minus-global change and interval are correctly paired on the same 32 seeds.
- **Resource table:** charged-work means, Adam-step means `1144.0/1203.2/1203.4/547.4`, and per-trajectory mean learner seconds `0.08494/0.08840/0.08840/0.04790` match the full CSV. The primary totals are 233,665,981,952 charged versus 233,676,800,000 allocated units, with per-trajectory unused work from 413 to 7,269. Summed primary learner time is 396.351708 seconds. These are proxy work and recorded implementation timing, not hardware-equivalence claims.
- **Stage elapsed times:** completion indices give development total `41.186024`, primary `215.186633`, secondary `54.553732`, and age `29.545289` seconds, correctly rounded as `41.19/215.19/54.55/29.55`. Development work `43,812,371,616` and summed learner time `75.075368` seconds are also correct. Invocation wall time is not confused with summed concurrent learner time.
- **Audit and preservation counts:** the 10-unit-test log, 1,344 exact smoke-equivalence checks, 7,040 trajectories, 49,280 events, 112,640 saved parameter-risk checks, and maximum reconstruction discrepancy approximately `1.11e-15` agree with the audit record. The prior-file integrity report records 1,936 unchanged files.

The previously executed **279 deterministic budget-boundary cases** are documented in `fit_budget_boundary_prior_execution_transcript.txt`, including the original command and successful tool output. This record was transcribed from the executing agent's retained history during final review and is explicitly marked as a retrospective transcript, not a rerun. It extracts the budget functions and substitutes numerical gradient/Adam operations; these are budget-control fixtures, not 279 additional NumPy training experiments.

## Wording corrections verified in the reviewed versions

1. The English manuscript now says the learner **does not access** future observations. The implementation receives full arrays through its harness, so an assertion that it never receives those arrays would have overstated API isolation. The protocol clarification preserves the original frozen document while disclosing this distinction.
2. Learner timing now excludes named external blocks and major counter updates while explicitly retaining minor control, allocation and instrumentation overhead. It no longer implies separately timed measurements of every excluded component.
3. The frontier caption now describes independent training for each budget and seed, and identifies plotted points as means over 256 seeds.
4. The Chinese document now calls the 960 development trajectories paired within 16 independent seeds, unifies secondary timing to 54.55 seconds, and states that the evidence does not support a uniform cross-task advantage rather than claiming that an inconclusive null-task interval proves population inferiority.

## Scope of the conclusion

The major conclusions are proportionate to the evidence: a prespecified mean-AUC advantage for the tested synthetic setting, explicit fixed7 tail sensitivity, saturation of the target criterion, observed timing favoring fixed width, and no general risk/runtime guarantee or autonomous-growth claim. Proposed follow-up work is clearly labeled unexecuted and does not rewrite this experiment's decision rule. No additional correction to the main scientific conclusion is requested.
