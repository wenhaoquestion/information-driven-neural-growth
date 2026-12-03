# E07 feasibility coordinator intake

Task: E07-FEASIBILITY-COORDINATOR-INTAKE01. Reviewer: /root/e06_validator_fidelity. Review baseline: immutable E07, not the experiment owner's active E08.

**PASS — scoped source and deterministic scalar review.** No arithmetic or source-semantics defect requiring correction was found in this theory package. Resource feasibility remains unproved. This accepts the analysis and the proposed next source task, not execution, a full-cohort storage certificate, numerical provenance, scientific advantage, or formal credit. scientific_acceptance=false; validated_trial_roots=[]; both global gates remain not_met.

The 16 bound members total 148,289 bytes. Manifest SHA256 is b616dfdba6484347ddd4c6f750443648b05a300efa5a822e78b19a72a893f9a1. All member hashes/sizes and all 31 SOURCE_PINS entries (29 source entries plus two protocol entries, 584,966 bytes) independently match. The package directory contains those members and its manifest, with no additional member. AUTHORIZATION and the collaboration protocol were reread; CONTROL was active and STOP/STOP.json absent at intake and publication. Exact bindings, 64 independent scalar comparisons, canonical-byte constants, and publication control hash are in the companion JSON.

## Independent verification

I read REVIEW.md, PATCH_PLAN.md, COUNT_RESULTS.json, count_model.py, DISPOSITION.json, and INDEPENDENT_REVIEW.md, then inspected the actual frozen engine, numerical stream/training code, cost model, Journal/Pool validation paths, bridge, reader, and development protocol/R1. The existing review's verdict was not used as evidence. I did not import or run count_model.py or any target module, NumPy, fixture, test, model, dataset, or Lean. The separate stdlib helper recomputed scalar formulas and canonical JSON sizes only.

Every one of the 64 scalar fields independently reconstructed from the source operation grammar agrees with COUNT_RESULTS. This includes rederiving, rather than merely multiplying, the E07 witness constants: checkpoint output increment 304 bytes; development correctness increment 147; request increments 54/61; and the signed-int64-width conditional admission-pair sizes 621/620/620. The proposed old/new tagged stream value trees are independently 3,416/250 bytes. These constants are conditional on exactly the stated grammar and field-width conventions, not universal encoding bounds.

Key bindings:

| Item | SHA256 |
|---|---|
| REVIEW.md | d115c0f7161056dcacb48a6e4031788f92412b89b982717d158fdbc4d145afb0 |
| PATCH_PLAN.md | e9c61a5ce34993e4cfd38a4151b80ed36652dc764c8c9655a2a55b7810b42452 |
| count_model.py | 07d2de3f7011f1468769d10cc88ef1ca4f466fe1e5f2b635709b3c264659cad6 |
| COUNT_RESULTS.json | eaabdc330e6da58b0aad20e34cd871fd60f4edcce238963baf999380098ce48a |
| E07 MANIFEST.json | 4b4d8df8812857123f66f746e8fbb48ff3d2c44f74b3fe14fc86c1130d3f47c2 |
| E07 SOURCE_FREEZE.json | efa11b743e3649babff035b99f1bb40a7a37a3964dbea397fd7a62de492cc466 |
| E07 engine.py | c880bce11e3f9b099ffa296d164648990ccaaef524d2c25b54c2b48409724e75 |
| E07 numerics.py | c8096d048862fac69581df9cd793810e40660a1dd5a45c8dd5a4b23fe47cb3eb |
| Trace durability.py | d5e5d14139e53dc32de7fafd16eb3746add6957dcc8fd9f3d0e9b4168f9d8fb6 |
| Trace object_pool.py | c4eb2e0739921bd9c1c015ca667f81448557b233c9582a3d944909d8492ab7d1 |

## Workload scope and bounds

The counts describe one complete, failure-free four-seed cohort in one Journal/pool, with all 12 fits and all eight candidate/scratch utility models. They are conditional mathematical counts: E07 synthetic.py:32,49,62 refuses the reserved full-shape/development-seed execution. Its current source cannot itself be treated as a runnable full development driver.

E07 engine.py:199–250 retains all six candidate decisions, including refused opportunities and their two continuation epochs. If A contests are admitted, candidate calls are 268+6+8A, training epoch calls 120+2A, and gate evaluations 25+2A. The copy, proposal/norm, second branch, gates, and selection are included. An accepted edit is not assumed merely because a contest is admitted.

At engine.py:253–310, screened distinct legal growth/deletion alternatives are clamped and deduplicated. With m structural alternatives, P indicating a proposal, R indicating width>4, and u=1+1[m>0], each event has 7+P+R+3m+2u calls. Ranking occurs when width>4 even if eligible count is zero; its numerical fallback is charged within that call. Every structural midpoint and discarded first-epoch branch is included. This gives screened calls≤772 and epoch calls≤240, without claiming all maxima are jointly attainable.

Scratch has exactly 268 calls. Candidate selected width is at most 8+3×4=20, tighter than screened maximum 48. The matched scratch width is the selected candidate width. With H the sum of all eight utility widths, H≤160. Engine.py:417–512 and frozen_costs.py:283–288 include a common full-model continuation and every physical unit deletion, each immediate endpoint and exactly two recovery epochs 120/121. Thus utility calls are 64+5H≤864. Feasibility failure does not omit utilities; numerical/operational failure or STOP blocks incomplete cohorts as required by R1. No .002 utility threshold is changed or used to truncate this workload.

| Quantity | Classification | Value |
|---|---|---:|
| Fits / utility models / stages / checkpoints | Exact under complete-cohort premise | 12 / 8 / 21 / 300 |
| Fitting calls | Conditional upper | 5,448 |
| All calls including cohort terminal receipt | Conditional upper | 6,313 |
| Training epoch calls / minibatches | Conditional upper | 2,304 / 57,600 |
| Gate / development metric calls | Conditional upper | 924 / 340 |
| Stream occurrences / seed-epoch keys | Exact under premise | 1,456 / 488 |
| Logical chunk-reference occurrences | Exact under premise | 36,400 |
| Normal live strict pool guards | Conditional upper, specified schedule | 6,435 |
| Call-only snapshot verifications at upper N | Exact function N(N+1) | 39,860,282 |

The extra cohort terminal call is present; no 6,312 total is adopted. The 87 unused call slots and 11 stage slots are count slack, not time/memory/resource authority. Extra driver loads, reopens, audits, retries, or status probes require their own counts.

## Deduplication and I/O

Numerics.py:275–279 generates the same ordered permutation for a common (seed, absolute epoch, n). Engine branches and utility deletions reuse the generated stream, rather than generating one per model branch. Pool object_pool.py:719–739 keys exact dtype/shape/bytes. Therefore known same-key dedup gives at most 12,200 stream objects in the common pool; it does not establish 12,200 distinct objects. One epoch guarantees 25 distinct typed chunks: 24 disjoint 128-row chunks and the 30-row tail of a different shape. No source-only argument here proves more than the 8,192-object cap is unavoidable.

Dedup is per actual pool/root. Distinct trial/attempt roots retain and charge their own objects; no global cross-attempt physical dedup or cost amortization follows from equal hashes. The report's single-live-Journal premise is adequate, but must remain explicit in all adopted tables.

Stream encoding visits exactly 36,132,096 raw bytes under the complete-cohort premise; unique retained stream bytes have upper bound 12,110,208. Semantic identity counts, logical references, raw encoding traffic and physical union counts are different quantities. Cross-category object equality can lower the union, but does not remove logical slots or tobytes/hash work. A proposed stream bound above a cap is inability to certify that cap, not a proof of failure.

A full state's 18 arrays occupy 1,392h+192 bytes; adding 16 for two scalar counters is a declared cost-proxy convention, not Python-memory measurement. The 16-state-appearances per call envelope is coarse. Its 1,818,144 state reference slots and 6,768,344,064 encoded state bytes are not actual cohort counts. Auxiliary references remain explicit; a stream alone has 25, so the older casual eight-auxiliary assumption is not a valid whole-lineage certificate. The ≤1,008 clone/edit operation count is also not an allocator-copy count.

Durability.py:374–379 discards the PoolView after a public operation. _validate at 639 obtains a fresh strict view; _verify_bundle at 601–613 rereads/hashes snapshot bytes even if parsing summaries are cached. Its prefix branch at 655–665 skips old bundles only during the same operation's close. Thus each pair j is checked at its close plus each later call entry, giving sum_j(N−j+1)(before_j+output_j) bytes and exactly N(N+1) _verify_bundle invocations. Every additional guard adds its prefix, while direct load adds another output read/decode.

Call pre-receipt and close both validate new tails (durability.py:1090,1104; object_pool.py:820–838); the entry watermark is not advanced. Accordingly the raw typed hashing identity sum_g B_g + E + 2sum_i DeltaB_i is valid under the stated successful schedule. Typed headers/domain bytes, admission logs, snapshot/control/source metadata, packaging and final readback are additional. Begin/finish-stage tail checks have no new typed payload on this success path.

The normal engine contributes 72 fit guards, four scratch loads, 16 cohort guards, and 28 utility guards, plus Journal initialization and one explicit enrollment. G=N+122 follows only for that schedule. Minibatch callbacks (durability.py:1063–1072) also reread enrolled source bytes after progress; they are not free because they are outside model proxy work.

The products 6,400×96 MiB=600 GiB and 6,435×96 MiB=603.28125 GiB are illustrative full-pack scan ceilings for that component. They are neither measured total I/O nor unavoidable lower bounds. Likewise, 6,400 times new witness bytes is not a complete-cohort hashing bound. The theory package expressly corrects this earlier wording.

Reader FrozenFiles keeps sealed raw files resident; Pool separately hashes typed payloads, and bridge stream reconstruction joins each occurrence into a virtual whole permutation. This creates another cost center. The input-byte cap is not a peak-RSS cap. Final outside counters must include receipt/close, independent readback and cleanup costs excluded by inner snapshots.

## Proposed changes and adoption obligations

B, whole-epoch storage, is a reasonable smallest next versioned source change. Its exact record is {batch_size:128, codec:R04-EPOCH-I64-v1, indices:int64[n]}. Calling unchanged batches once, concatenating the already generated slices, and presenting exact 128-row views preserves order and the 30-row tail. The concatenation adds 36,132,096 bytes of copy traffic across this workload. Stream references fall exactly from 36,400 to 1,456; stream-object upper bounds change from 12,200 to 488; stream raw-byte upper bounds are unchanged. Actual raw retained bytes can increase when distinct permutations share chunks. There is no guaranteed reduction of 11,712 physical objects.

The 4,609,696-byte output-value subtree saving is a valid conditional scalar result. New codec, enrollment, request, version and derivation metadata must be added. Before/output state contexts and repeated strict validation remain. The bridge may eliminate its old join, but an implementation cannot assume all read/copy costs vanish.

The patch plan correctly preserves all failed/abandoned attempts, branch and checkpoint records, all-unit recovery, original cost charges, row identity, and strict corruption checks. Before adoption, source review must confirm:

1. Exact version/codec dispatch, dtype/shape/permutation checks and binding to seed, absolute epoch and enrolled row order; no silent mixed-format output.
2. The training consumer receives the same slices and never writes indices or re-enables writeability. Non-writeable flags help detect ordinary bugs, but do not prove adversarial immutability. Sealed readback cannot establish that a live index array was not transiently changed and restored.
3. New concat/serialization failures preserve the open intent, available partial-state/array evidence, pool tails, original failure and outside cleanup outcome. No implicit rerun or favorable subset is allowed.
4. Complete logical-reference and object lineage, including finite/error paths and auxiliary arrays, is used for the next resource decision. Loose all-new or stream-only bounds are not promoted to measured complete-cohort sizes.
5. Model proxy formulas and frozen scientific thresholds remain unchanged; new transport/validation/source/readback work is separately charged rather than described as zero cost.

A, session-prefix reuse, is correctly deferred. Advisory locking and stat/size checks do not make prior bytes immutable. Boundary/final scans detect persistent changes but can miss restored transient changes between checks. Matching the current between-operation detection requires enforceable immutable-prefix/trusted mediation or an explicit new trusted-writer premise. Current strict checks are themselves bounded observations, not continuous adversarial monitoring. A does not solve object pressure, and B does not remove quadratic metadata rechecks.

No owner correction is required to adopt the theory package as a scoped analysis. Before adopting an implementation or feasibility conclusion, the five obligations above and the E08 rebind are mandatory. A conditional complete all-new lineage fixture that fits can support storage sufficiency only if its lineage and encodings dominate every relevant reachable case. An oversized loose fixture proves only that that envelope fails.

## Follow-up after E08

Do not interrupt or modify active E08. Once its execution/config/Stage 2 source is frozen and independently intaken, assign a nonoverlapping versioned epoch-codec source patch against that final baseline. Recheck source deltas before seeking any execution admission.

The meaningful subsequent measurement is a separately admitted storage-only lineage census: all 488 stream keys plus full candidate/screened/scratch checkpoint, branch and eight all-unit utility lineages, including dedup-heavy and deliberately unique synthetic-state cases. Record prefix object/byte/reference counts, metadata and allocation, copy/hash/read/write totals, strict-guard/source service time, final reader cost and peak RSS. Enumerating stream identities alone does not settle the larger state and metadata costs. No real model/data execution belongs in that census; any numerical-smoke driver remains under its own reviewed admission.

Every attempt requires its own recorded bound and aggregate accounting through final readback and cleanup. With unbounded retries there is no finite global cost bound. Numerical quality, actual lifecycle provenance, and both project gates remain unresolved.

Only these coordinator review files were written. No peer messages, child agents, authority changes, owner edits or target execution occurred. All sequential lightweight helpers completed; independent scalar/hash helper internal time was 0.008486167 seconds. A conservative 30-second helper charge is reserved against this review's 180-second helper budget; composition/review wall time is not represented as that helper runtime.

