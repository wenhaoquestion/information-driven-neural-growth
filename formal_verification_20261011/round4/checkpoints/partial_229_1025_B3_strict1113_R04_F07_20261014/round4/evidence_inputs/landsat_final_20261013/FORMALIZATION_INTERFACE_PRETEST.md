# R04 deterministic interface — pre-outcome snapshot

Scope: prospective protocol and implementation in pretest_snapshot_v3/MANIFEST.json. No new-task outcome exists at preparation. This interface adds no theorem of empirical superiority, useful-neuron necessity, statistical coverage under arbitrary seed distributions, or hardware runtime. The formal owner should map reusable existing claims before creating duplicate obligations.

## Six-class model and parameter cardinality

For X in R^(n×36), W in R^(36×h), b in R^h, V in R^(h×6), c in R^6, logits are tanh(XW+b)V+c. Dense allocated scalar parameter count is P(h)=(36+1+6)h+6=43h+6. Optimizer arrays and unit metadata are additional storage, not additional trainable parameters. Zero-valued trainable coordinates still count as allocated parameters.

Physical deletion removes a W column, b entry and V row, together with matching optimizer-coordinate arrays and unit metadata. It does not mask a dense column. Birth adds zero incoming W columns/biases and task-dependent outgoing V rows; hence the current logits are unchanged exactly in real arithmetic, but the next ordinary Adam trajectory need not match. This is the actual inherited birth map, not random incoming/zero outgoing initialization and not an exact-duplicate neuron split.

## Class-count growth cap

For each fit row i, let p_i be a normalized six-class softmax vector and e_yi its one-hot target. Let R_i=p_i-e_yi and G=R^T X/n (6×36). In exact real arithmetic, sum_c R_ic=0, hence 1_6^T G=0 and rank(G)<=5. The frozen controller caps nominal growth counts [4,8] by C−1=5 and width headroom, then removes zero/duplicate counts, giving [4,5] away from the width cap.

This removes only a dimension forced null by class normalization. It does not claim G has rank exactly5; data-dependent smaller rank is not filtered. Floating-point SVD may show a small residual singular value rather than an exact zero. The cap is a deterministic task adaptation recorded before outcomes, not a learned threshold or test-tuned rule. Any formal statement must distinguish exact algebra from observed floating-point behavior.

## State and selection semantics

All survivors retain p/m/v/age and stable IDs. New coordinates start with zero Adam moments/ages. Unit count on an accepted structural transition is h'=h+accepted_births-accepted_deaths. Rejected branches do not create births on the accepted trajectory. Returning the minimum-gate-CE checkpoint can restore an earlier state: selected width/IDs need not equal terminal width/IDs, and selected-trajectory survival must be truncated at that checkpoint.

Gate-best selection uses epochs0,5,...120, ties to the earlier epoch. Every arm pays for the full120epoch training horizon. Structural selection uses paired gate losses and inherited deterministic threshold/score rules. Empirical SE in that decision is a statistic, not a population confidence guarantee; repeated adaptive gate queries are explicitly disclosed.

## Costs and guards

The inherited forward/train/CE/copy formulas and the additional selection/copy/stream charges define a declared operation proxy, not literal hardware FLOPs. The runner reserves a conservative shape-based per-trial bound before executing work: at most width48, five candidate states, two refit epochs per candidate, and a cached ranking plus a complete48-unit legacy fallback at every event. Fixed-run reservation follows its exact declared proxy. The fixed grid's predicted proxy total is119,763,436,356. Synthetic checks support implementation consistency; they alone are not a mathematical proof of an upper bound or an execution-time bound.

Failures preserve completed charges as a lower bound and label unknown in-flight work. They block automatic retry/complete-case claims. Every reused stage binds its original signature and files; no reviewed code amendment can silently relabel earlier trials.

## Empirical quantities

Primary paired CE, accuracy, Brier/ECE, selected sizes, actual operation ledgers, wall time and future unit interventions will be empirical records. Their future report must preserve the fixed margins, optimization-seed uncertainty scope, spatial-dependence limitation and conditional-versus-discovery cost distinction. Historical immediate/recovery definitions and findings are already in historical_diagnostics/INTERFACE.md and require no necessity theorem.
