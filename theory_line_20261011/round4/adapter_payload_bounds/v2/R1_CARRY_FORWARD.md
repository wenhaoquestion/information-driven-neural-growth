# Narrow R1 carry-forward boundary

Frozen R1 manifest: `experiment_line_20261011/round4/adapter_io_v3_r1/MANIFEST_R1.json`, SHA-256 **0dca1ea9e7f5a0f8b5eeda8ee159b15437a40e58ff5de00e79b0477227362dca**. The manifest and selected scope documents/diff were copied to `r1_scope/` and checked against its members. This is a representation-boundary comparison, not an independent correctness review or rewrite of the owner's lifecycle implementation.

| Component | R1 relation to frozen E05v1 | Carry-forward |
|---|---|---|
| numerics.py | Identical1842400e… hash | State, numerical-return schemas, typed tolerance issue, operation counts and clone/content arguments carry over unchanged |
| costs.py | Identical9d9937ad… hash | Tiny-fixture cost expressions unchanged |
| synthetic.py | Identical074cea10… hash | Fixture schema and generation contract unchanged |
| object_pool.py | Identicalc4eb2e07… hash | Typed tree/object/admission grammar and default capacity unchanged |
| engine.py | Changed660c1338… to4d5efad0… | Manifest-bound diff changes source enrollment/make_journal signature/config only; fitter/utility payload topology is unchanged |
| durability.py | Changeda412e4d7… tod5e5d141… | Ordinary lifecycle records, identity and failure state require separate accounting; no unconditional transfer of the final journal-byte number |
| attempts.py, evidence.py | New enrolled sources | Supervisor/attempt/certificate artifacts outside the E05v1 journal bound |

The frozen engine diff expands source enrollment from seven to **nine** paths and adds an `execution` argument to journal construction; the config task label also changes. `R1_SCOPE_CHECK.json` verifies actual frozen file hashes and compares engine top-level definitions by stdlib AST: only `source_bindings` and `make_journal` change. This comparison does not execute or compile either module. The v1 cohort-identity allowance in `METADATA_AND_PREMISES.md` explicitly assumes seven paths. It must not be copied to R1 without recomputing escaping/identity overhead, even though the numerical state tree is unchanged.

R1 scope documents describe permanently consumed attempt identity, launcher/preflight enrollment, worker exit/reap evidence, external independent validation and certificate publication/final closure. Their new identity fields, outcomes, source/plan bindings, cancellation/timeout records, poison/failure markers, temporary files and supervisor certificate outputs are outside the successful E05v1 sum. Existing inner `cohort/fitting_complete` remains a journal call; it does not replace external certification.

To reuse this proof in R1 or later, independently establish: unchanged numerical/typed schemas; exact call/stage roster; all new ordinary JSON schemas/text limits; complete retained supervisor/file inventory; temporary coexistence and failure preservation; source-count/path/config/execution metadata limits; bounded public invocations and counters; and object quota identity. The active owner's lifecycle and cache-negative checks remain separate admission prerequisites. No R1 tests, launcher, worker, data or trace payloads were executed/read in this task.
