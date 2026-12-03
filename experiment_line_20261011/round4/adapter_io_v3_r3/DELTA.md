# Minimal R2 → R3 delta

Baseline: experiment_line_20261011/round4/adapter_io_v3_r2. The accepted R2 source/resource intakes and failed-execution intake stay at their original coordinator paths. No old runtime directory, source snapshot, nested review history, or failed attempt was copied into R3.

- launch_envelope.py changes R3 task/schema identity, adds the metadata-only runtime guard, and propagates/binds the runtime digest through preflight, role bootstrap and parent_bind. All owned-process, session, signal, cleanup, acknowledgment, publication and cutoff logic is retained.
- run_checks.py changes R3 task/path/resource identity; binds runtime digest in admission, supervisor spec and resource receipt; requires the independent environment_recovery review alongside outcome_repair and resource. Its test discovery, learner-facing behavior and supervision remain unchanged.
- evidence.py changes plan/resource/counter version identity and fresh-reads the runtime JSON to match spec/plan/resource receipt. Existing R1 lifecycle/evidence schemas stay intact for compatibility. No validator is widened to scientific acceptance.
- io_bounds.py and finite_bytes.py change only the R3 namespace/schema/version wording. The 43 byte allocations, protection slots, counter temporary protection and resource caps remain unchanged.
- FAULT_PLAN.json changes task/schema/retained attempt and adds the runtime binding path/hash. The ordered test IDs, all Journal fixtures, all mock cases and expected outcomes remain identical.
- resource/BYTE_SCHEDULE.json changes version/task and explanatory wording only; its 43 counts/caps/allocated byte amounts and protected allocations remain identical. RESOURCE_DELTA documents the one extra evidence-map member and final metadata census.
- New RUNTIME_BINDING.json and concise source/interface/admission/review artifacts record the already-observed environment, exact command and narrow review. Freeze/manifest bind the final result.

Byte-identical from R2: attempts.py, costs.py, durability.py, engine.py, numerics.py, object_pool.py, synthetic.py, tests/test_outcome_policy.py, tests/test_cache_negative.py and FAULT_FIXTURES.json. The held cache suite is retained as unchanged source; it is not added to the one proposed test pattern.

The unchanged behavior reuses research/continuous_20261012/reviews/R2_FINAL_SOURCE_INTAKE.md, R2_FINAL_RESOURCE_INTAKE.md and R2_FAULT01_FAILURE_INTAKE.md. Their decisions are conditional/source-scoped, not R3 execution approval. review/PY312_SOURCE_COMPATIBILITY_v1.json records source/API checks; the final independent narrow review binds exact changed runtime files.

All preparation observations are source/hash/AST/metadata only. No claim is made that the proposed R3 suite has passed. Historical E03/E04 costs, the failed R2 reservation, separate environment probe reservation, and unmetered reasoning/orchestration overhead remain retained without a reset.
