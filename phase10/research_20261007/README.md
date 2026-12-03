# Phase10 research release — 2026-10-07

Wenyu Huang, UCSD. Internal working paper; no external peer review or originality certification.

New scope: arbitrary finite N, capacities(N−2,N−1). A factor-one deterministic reduction to a consecutive quartet preserves both flat denominators. With the inherited Phase9 quartet bound and a new costly-anchor embedding, the deterministic and stochastic degree envelopes are Θ(r²/log²r) with absolute constants and a large-degree threshold uniform in everyN≥4. N3hasprice1. General prescribed budgets and all-capacity degree orders remain open.

For an individual source the reduction asserts domination, not equality; exact deterministic preservation holds for the designed embedding only. No stochastic exact equality is asserted. Normalized absolute flat costs vanish, and there is no learning/training/generalization guarantee.

Read `PHASE10_RESULT_ZH.md` or `output/pdf/phase10_result_zh.pdf` for the Chinese report; `manuscript/` for the complete English paper and build entrypoint. New proofs and independently checked sources live in `research/upper/` and `research/adversarial/`; `reviews/` records cross-reviews and finite calculation audits. `research/experiments/README.md` specifies actual executions.

The earlier fixed-location anchor derivation in `research/adversarial/lower_embedding_subtask/fixed_N_anchor_embedding.tex` is retained as supporting work. Its degree threshold depends on N. The final main construction is `uniform_N_far_anchor_embedding.tex`, which uses a global curvature floor and has a uniform threshold. Do not confuse their quantifiers.

Phase9 was frozen and delivered before this stage. Its staging baseline and all earlier project file hashes are protected in `qa/`. The original stages are not modified. Later Library/install receipts are deliberately outside the frozen ZIP to avoid circular hashes. Explicit Astra Ultra research/review requests are recorded in the reports; backend and coordinating model identity cannot independently be attested. No installs, external publication, push, paid compute, security change, or neural training.
