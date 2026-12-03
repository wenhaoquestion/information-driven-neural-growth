# Final bounded review of the new evidence report

Date: 2026-09-15 UTC. Reviewer: the independent theoretical workstream. This records a source and arithmetic review, not author approval, external peer review, or a claim of global novelty.

## Scope and conclusion

Read in full the current `phase4/new_research/evidence/manuscript/main.tex`, `retained_theory.tex`, `neural_experiments.tex`, `neural_table.tex` and `references.tex`. Also read the complete R1/R2 runner and post-hoc `phase4/code/retention_supplement.py`. The theoretical note's direct primary-source comparisons are in `independent_source_audit.md`.

No substantive mathematical or inference defect was found in this bounded review. The report appropriately treats moment recovery, control variates, conditional fresh-audit validity, and confidence-region transfer as established tools or specialized synthesis. It does not claim evidence retention has been implemented in the trained neural experiment. It preserves the oracle/finite-history distinction and the adverse comparison against larger fixed-capacity learners.

## Statistical guarantees checked

1. **Fresh evidence after release.** The conditional union-bound argument remains valid when completed audits enter later fitting. The current pair, margin and allocation must be fixed before the independent current audit. The error budget is per trajectory, not across all experimental seeds and methods. Holding the installed predictor exactly is necessary for the cumulative checkpoint statement, and the report states this.
2. **Historical uncertainty.** With a precommitted dictionary, simultaneous coverage of all historical moments gives the coefficient-weighted uncertainty term for every later data-dependent coefficient. Conditional fresh residual concentration then gives the displayed union bound. Coefficients may depend on old labels; dictionary columns fitted on those same labels need a different uniform-inference argument. The report explicitly excludes that unsupported extension.
3. **Post-hoc radius control.** The supplemental coefficient is chosen by minimizing the analytic radius using geometry, sample sizes and the fixed error split. It does not inspect sample values. The candidate endpoints include both the original coefficient and zero, so it cannot have a radius larger than either endpoint and can avoid a fixed historical-error floor by shrinking to zero. The old signed-mean factor and Hoeffding radius agree with the mathematical statement.
4. **Full-pool comparator.** R1 pairs are fixed before all data, and the historical and fresh counts are independent samples from the same law. Direct testing of their pooled counts is valid. This comparator would not automatically remain valid for the adaptively selected R2 pair. The distinction is preserved.
5. **Pointwise interpretation.** R1's six nested sample sizes are fixed-size diagnostics. Their displayed tests are not jointly anytime valid without an additional allocation. The report states this; zero observed R2 uniform-region failures are not asserted to prove zero true error.
6. **Old betting product counterexample.** The old positive-gain pair has positive expected log growth. It crosses every fixed threshold almost surely. Swapping the pair changes the risk sign, and carrying the old wealth over certifies a harmful pair. One new factor is bounded below by 3/4 at the chosen bet, so a 4/3 larger old threshold preserves the example. This does not attack a test of a genuinely prequential null, a distinction made in the report.
7. **Residual cost.** Upper and lower constants are consistent. The lower theorem correctly restricts to exact population moments, symmetric pairs, the small-margin regime, and almost surely terminating procedures. It is not a rank-based physical memory lower bound or a lower bound for arbitrary empirical sketches.

Three nonblocking precision suggestions were sent to root for its generator: state independence from the complete pre-audit sigma field including proposal randomness; repeat the symmetric-pair qualification in the concluding minimax-order sentence; and handle the zero-residual case before displaying expressions containing `1/M` in the Bernstein proof. The theorems themselves already contain the relevant restrictions or final zero-residual statement.

## Actual arithmetic execution

Executed:

```bash
.venv/bin/python phase4/research/independent_report_checks.py
```

This new check reads the 48 raw confirmation JSON files and the reporting CSVs. It verifies the initial/final/tail risks and final widths for all 336 method trajectories, confirms all 8,064 archived events are present, and independently recomputes all 128 paired contrasts, sample standard deviations and Student-t intervals. Maximum raw-risk discrepancy: **0**. Maximum paired-summary discrepancy: **0**. The complete checks and input hashes are in `independent_report_checks.json`.

This is an arithmetic audit from stored outcomes. It does not re-execute neural training or independently reconstruct all candidate predictions/e-values. The separate experiment agent's saved audit reports 8,064 reconstructed events, 14,976 betting comparisons, and maximum log-e error 9.947598300641403e-13; its separate seven-arm replay report records agreement for all 168 events of interaction seed 750000. Those reports were inspected and their scope was retained; their execution must not be attributed to this arithmetic check.

The supplement summary at `z=1/64`, `n=8192` contains 726/1000 acceptances for the full pool and 184/1000 for the shrunken moment control, compared with the frozen 129 direct, 1000 oracle and 168 fixed finite-history results. The report's interpretation is appropriately cautious: known moments can give a large effect, while historical estimation error can destroy most of it. The full-pool and shrunken controls were added after viewing the frozen outcomes and are labeled post hoc.

The root's R1/R2 reconstruction and full replay reports were also inspected. They record all 153,000 base decisions reconstructed, direct squared-loss reconstruction error below 4.6e-17, 62 raw count arrays matched on replay, and identical raw/summary files including the supplement. These are execution records from that workstream, not extra experiments performed by this reviewer.

## Authorized corrections applied to the preparation candidate

Edited only the following authorized candidate files:

- `phase4/publication/evidence/manuscript/theory.tex`: the stopped-KL lemma now explicitly says the common stopping rule is almost surely finite under both laws; the shared-coordinate test now rejects if a coordinate has zero observations.
- `phase4/publication/evidence/manuscript/findings.tex`: the opening paragraph attributes complete reconstruction checks to the original research record and distinguishes the present preparation's representative complete replay.

No changes to its `main.tex`, no changes to original research files, and no new disclosure or acknowledgment text were made. Root was sent exact descriptions for its generator and handles final builds.

## Final finite-theorem transcription check

Read the integrated `phase4/publication/finite/manuscript/sharp_source_mass.tex` completely after its preservation of the editorial baseline. No transcription defect was found. In particular, the source-cell term `A_S` appears in the regrouping bound; the `r=0` and emptied-source-cell cases are explicit; the entropy perturbation lemma includes boundary coordinates; and the total-risk/stochastic corollary follows as stated. The matching four-state square-root-logarithmic source-mass order remains the strongest mathematical advance found in this project. This review does not establish priority against every external work.

## Remaining scientific boundary

The trained experiment is synthetic, finite-horizon and matched by a parameter-example operation proxy, not every resource. Releasing data lowers measured risk in the four task means, but this does not demonstrate a novel information score or broad structural-adaptation advantage. Residual-vs-random intervals do not resolve an advantage or establish equivalence; larger fixed learners have stronger risk on the interaction and radial tasks and larger inference capacity. The report retains these limits. Author proof review, source assessment and any later release approval remain outstanding.
