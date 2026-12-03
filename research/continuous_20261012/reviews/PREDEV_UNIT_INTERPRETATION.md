# Pre-outcome interpretation of neuron contribution

Task `PREDEV-UNIT-INTERPRETATION-01`, 2026-10-15. This is a source and protocol interpretation check before any new development outcomes. It adds no endpoint, threshold, experiment, execution admission or proof completion. The existing frozen protocol and R1 clarification already resolve the main reporting questions; no design change is required by this review.

## What the existing endpoint can establish

The protocol defines two different interventions for each retained candidate and matched-width scratch unit:

- Immediate: delete fixed ID j physically from the selected full state and subtract that selected state's development CE.
- Recovered: start a fresh deletion branch for fixed ID j, keep the inherited sliced optimizer state, train exactly two prescribed epochs, and subtract the CE of a common full-state continuation trained on the same batches.

The latter is the marginal effect of that specified removal and recovery budget, conditional on the selected state, data and optimizer. It is not an irreversible necessity claim. Neither width, survival, nor a positive immediate effect establishes the recovered endpoint. The frozen threshold is strictly greater than `.002`; a computed recovered value at or below it contradicts the corresponding operational claim that every retained unit of that observed model exceeds the threshold. No new tolerance or statistical threshold is introduced here. Numerical error certification for an underlying exact-real population quantity is a separate, unproved statement.

The prescribed report is per seed/model, with immediate and recovered distributions and fractions above `.002`, split by born/initial status. The neurons are not independent experimental replicates. A candidate and its same-width scratch model have no natural one-to-one correspondence between unit identities; subtracting arbitrarily paired neuron rows would introduce a new unsupported estimand. The four-seed CE intervals in the fitting protocol do not become uncertainty intervals for a general population of neurons.

Source: `experiment_line_20261011/round4/cost_contract/DEVELOPMENT_PROTOCOL_v1.md`, sections “Operational unit contribution” and “Predeclared outcomes and decision”. These qualifications are already explicit or follow directly from the specified intervention; they are not post-outcome changes.

## Completeness and unfavorable results

R1 explicitly requires the complete all-unit stage after every complete failure-free fitting cohort, including cohorts that fail quality, cost, size or edit-use feasibility. A failed feasibility condition therefore cannot suppress unfavorable utility findings. An incomplete or scientifically failed fitting cohort does not trigger replacement seeds or a complete-case report. An interrupted utility stage remains incomplete even if already observed units look favorable.

The checked synthetic adapter follows this source structure: `engine.py:406–433` requires a complete fitting receipt, gathers candidate/scratch fits, reserves all utility work, and does not condition execution on `feasibility_passed`. `_utility_model:436–502` records every selected physical ID, its birth metadata, both deltas and the complete unit count. It clones one full continuation, makes every deletion afresh from the same selected state, and uses streams120/121. It checks finite deltas before recording them. This is a source check, not a successful full-cohort runtime result.

## Connection to the newly accepted deletion-translation result

DG1–DG3 show that, over the declared exact-real state domain, class-common outgoing translations preserve the entire fixed-ID immediate/recovered vector even while the raw-norm selector changes. The source function `_utility_model` in the frozen DG evidence and current R3 adapter has exactly the same attribute-free AST, SHA-256 `cfb45fd8221871cbf05d1dd73c3017af6b2b2a9f6acdddb5ef0581fd40d6185c`. The numerical source is also byte-identical. This confirms that the accepted theorem's endpoint interpretation has not drifted during the R3 environment repair.

That bridge does not imply float64 equality, fixed-seed reachability of the witness, utility-threshold passage or an actual misdeletion in any run. The theorem's eight active units all have positive immediate effects, yet that alone supplies no recovered-necessity conclusion. Centered-norm invariance does not establish centered norm as a useful replacement estimator.

The current R3 adapter remains **synthetic-only**: `run_utilities` calls `require_synthetic`, and the fitting receipt identifies that scope. The intended Landsat protocol has3102 fit rows and25 batches per epoch, hence a50-update recovery endpoint; this is a protocol mapping, not evidence that the current adapter has executed or been admitted for those data. A later real-data adapter requires its own faithful source/whole-pipeline intake.

## Decision

Retain the existing endpoints, threshold, reporting domain and stopping rule. No scientific interpretation blocker is newly identified here. Keep the current cache-negative source task moving. Before any full scientific outcome is accepted, independently verify complete cohort/unit coverage and source identity under the separately admitted implementation. Report any future favorable observed unit fractions as conditional descriptive evidence, not as proof that all neurons are intrinsically necessary or that a growth path caused the difference.

No target/NumPy imports, numerical models, datasets, saved arrays, tests, compilers, external messages or owner-file edits were performed. Source hashes and the function comparison are recorded in `PREDEV_UNIT_INTERPRETATION.json`. Both global gates remain unmet.
