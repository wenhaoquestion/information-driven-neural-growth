# Source identities and expression map

The source directory is `../source/`; it contains text copied from frozen E05v1 and individually hash-checked against the original manifest. The map below uses those copied files, not a later working tree. Function names supplement one-based line references so the proof clauses remain readable.

| File | SHA-256 |
|---|---|
| engine.py | 660c1338de620185c0b56c47dffe844aee3c0be44492261e4b5125bccf000b61 |
| numerics.py | 1842400e32cb01fd341d08b8682bd57125fb148bd34c6df101b672f032c12512 |
| costs.py | 9d9937ad65040445759157437625d884444642223420253ca3df269ecae342b3 |
| synthetic.py | 074cea10cce356ed6e724b84421bd0955c214ec47bdfef005af5614ed013f962 |
| object_pool.py | c4eb2e0739921bd9c1c015ca667f81448557b233c9582a3d944909d8492ab7d1 |
| durability.py | a412e4d75ce8fa696cb6f8db0b5cf6e7054081da75a320777ff5fc300285243d |

Original package manifest SHA-256:9259c3d6ecd0c4dcaabece7a635498b3648cee31ddebc4e42cf4a5334d1a20d6. Original SOURCE_FREEZE SHA-256:96a3b10aa12f5fdc49346080be2dbddd1aa1abeb3245b58e4577d801f9b299cd. Neither manifest nor numerical source has been modified. `../INTAKE.json` gives byte lengths and the remaining copied documentation identities.

| Frozen source clause | Abstract expression / argument |
|---|---|
| numerics.py state validation/constructor,76–143 | `state(h)` group keys, shapes, dtypes,18 arrays,25 nodes,B(h) |
| numerics.py grow/remove,188–273 |14 potentially new arrays per structural operation; four unchanged c arrays; partial-state shape scope |
| numerics.py batches,275–279 | One permutation of2 indices; at most2 distinct contents |
| numerics.py gate/shared_metrics,313–332 | losses vector plus native CE/accuracy fields |
| numerics.py train_epoch,396–422 | One update at batch128 for n2;16 changed group arrays; native returned counters |
| numerics.py proposal,425–453 | `(k,6)` matrix plus native singular-value/scale/digest/flag metadata |
| numerics.py outgoing norms,456–463 | Candidate vector length<=20 |
| numerics.py selectors,493–534 | Existing winning row, no newly computed losses; at most ten row fields |
| numerics.py rank_cached,564–602, especially591–598 | scores/base/metadata; mixed native/NumPy tolerance union, at most24 objects and48 persisted occurrences |
| engine.py Fitter context,104; checkpoint,160–174; copy,177–183 | Only current/best/alternatives in context; checkpoint metrics scalarized; duplicate return/context aliases |
| engine.py candidate event,189–241 | Six opportunities;5 refused/13 admitted calls; three growth opportunities |
| engine.py screened event,243–300 | Up to five alternatives/two survivors;25 calls/event; rank metadata retained in event record |
| engine.py full fit,314–354 |120 epochs,25 checkpoints,restore,terminal; terminal history/events/operations |
| engine.py utility,451–497 |6 preloop calls,5 per selected unit,bookkeeping+terminal; replaced deleted state and scalar endpoints |
| engine.py `certify_complete_cohort`,369–404 | One internal zero-numerical-proxy call; separate cohort stage |
| costs.py94–307 | Fixed-dimension cost expression induction and integer scalar length, without executing cost functions |
| synthetic.py full specification method | Persisted provenance/dimensions/digest only, not six data arrays |
| object_pool.py184–260,698–760 | Typed-node grammar, recursive alias expansion, native/NumPy discrimination and quotas |
| object_pool.py713–739 | Shape-() NumPy float64 scalar is a distinct typed-reference path; same header+bytes reuse object |
| object_pool.py769–784 | Open/close admission record grammar,582-byte pair upper |
| durability.py67–71,435–436 | Journal persisted JSON uses ensure_ascii=True; pool canonical UTF-8 differs for Unicode |
| durability.py119–193 | Constructor path/source/config/resource bounds and ordinary counter schema |
| durability.py341–380 | Atomic temporary coexistence R+b and replacement R+b-a |
| durability.py682–807 | Stage intent/receipt and call-name-list inventory |
| durability.py845–957 | Two snapshots per successful call; progress rewrites intent only; receipt fields and prechecks |
| durability.py988–993 | Completion receipt-name/digest map and required terminal calls |

`derive_bounds.py` is a new abstract-count program. Its `Node` records describe sizes and counts; they contain no target numerical model values. Union branches deliberately retain componentwise upper bounds even when those components cannot be attained simultaneously. Assertions check arithmetic consistency and explicit constraints only. Source completeness is addressed separately by `NUMERICAL_SCHEMA_REVIEW.md` and `POOL_REVIEW.md`; an arithmetic pass alone is insufficient.

The previous `../derive_bounds.py`, `../BOUNDS_v1.json`, draft reports and `../runs/attempt_001/` are preserved as superseded evidence with a known scalar omission. They are not the current certificate. The new package is identified by its final manifest, which binds this version and the shared frozen source files.
