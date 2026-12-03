# Revised prospective pilot: protocol and analysis review

Immutable bundle: `experiment_line_20261011/round4/pretest_snapshot_v2/MANIFEST.json`, SHA-256 `a3b5321084d8ad34e71712439a679358ccb92af8552dab296eab5ee4ad41425c`.

Protocol: `c2b4b34ce80652084bbbb84af7a9e6da04a1b661e939638a5f6aa5b4686f3162`.
Analyzer: `14c58b9f660f59446e82dc4b713ea91e151f2b0a7cd9e8d4be90c301b18f6a05`.
Study: `9b6f5c3d802c6c8b2a3857c92881b449f35c6342f5537204cca157b5d0586c90`.

**Decision for the protocol and analyzer: pass within the declared single-task pilot scope. Overall clearance is issued only by the separate consolidated pretest decision after the implementation guard review.**

The root reviewer read the complete frozen protocol, analyzer and study source, including the selected-model lock and evaluator. All 15 manifest-file hashes match. The analyzer's synthetic-only self-check was executed successfully by importing the exact frozen file and calling only `self_check`; no training, raw test data, model weights or held-out outcome files were read. The receipt is `ANALYZER_SYNTHETIC_REVIEW.json`. Its elapsed time includes imports and is not model-training time.

## Scientific and statistical fidelity

The primary estimand is scratch-same-width minus screened mean test CE over the eight prescribed optimization seeds. `paired_interval` computes the sample standard deviation with denominator n−1, divides by sqrt(n), and uses the two-sided 0.975 Student-t quantile with n−1 degrees of freedom. The analyzer checks each label's ordered seed list equals the eight-seed cohort before pairing; the primary degrees of freedom must be seven. It also checks exact scratch/screened width and allocated parameter agreement for each paired seed.

The classification matches the prospectively stated inequalities, including equality boundaries. Scratch requires upper CE endpoint ≤0.005 and ratio of mean full work ≤0.85. A dynamic path-associated quality signal requires lower endpoint >0.005, and the designated useful path additionally requires screened/scratch mean work ≤1.15. Otherwise the output is unresolved or a quality/cost tradeoff. Failure records suppress classification. These mutually exclusive uses of one primary interval are not relabeled by accuracy or another comparator. The cost estimator is explicitly a ratio of eight seed means, including the outer-development evaluation; the secondary mean paired work ratio is separately named.

All other comparisons and marginal method intervals are descriptive. Eight optimizer seeds on one fixed spatial dataset do not constitute eight independent datasets or an iid-example population interval. The protocol and analyzer preserve that limit and the inability to establish geographic independence. A useful result under these thresholds would remain conditional on this task, width-access rule and tuning procedure.

The metric implementation uses class-summed multiclass Brier averaged over examples. ECE uses ten bins with the last including confidence one; its count-weighted absolute accuracy-confidence gaps match the protocol. CE and stored positive true-class probabilities must agree within tolerance. Stable finite-logit CE with underflowed zero probability is disclosed rather than discarded. Empty correct/error subsets return null means; their zero total-CE contributions are valid. These checks supplement, rather than replace, the later independent reconstruction from saved model weights.

## Cost and source lineage

The analyzer verifies review clearance, exact source/protocol/split signature, the clearance hash, all locked training artifacts, and the evaluation completion's lock hash. It reconstructs stage work from per-trial complete work plus separately charged selection, checks component ledger sums and terminal epoch 120, and requires the complete fixed-grid/dynamic cohorts. It reports unique model evaluations and all predefined aliases rather than selecting a favorable comparator.

Procedure cost scenarios preserve architecture discovery. Conditional scratch reports supplied-architecture fitting separately from a conservative independent-discovery scenario that charges dynamic tuning, each discovery fit, all requested-width HPO and each scratch fit. Shared fixed-grid evidence is charged once in actual study totals and explicitly disclosed in incremental scenarios. M=1,10,100 are arithmetic amortization scenarios using this observed width pool and mean costs, not measured future trainings. Historical design/audit overhead is unknown where unmetered, not zero. The declared proxy remains a model of operations, not a measured hardware FLOP total.

The source lock precedes the single permitted evaluator directory creation and test decoding. Its absence/existence checks prevent an ordinary rerun in the same result location; the raw test byte hash is fixed in the reviewed signature. The evaluator checks stored model digests and writes per-example losses/probabilities for reconstruction. The scientific authorization remains the original scoped user mandate plus the actual independent decision; command-line flags alone cannot confer review clearance.

## Limits of this pass

No new empirical outcomes were inspected. The mathematical correctness of reported quantities does not prove the learner useful, its gate queries equivalent to fixed training, its search exhaustive, or the numerical implementation formally verified. The independent budget/failure/lineage review and final combined decision remain separate. Any scientific/source amendment changes the reviewed signature and requires review of that delta before held-out evaluation.
