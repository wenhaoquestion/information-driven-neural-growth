# Independent failure-path source audit

Task: R04-T-COHORT-READINESS02. Reviewer: `/root/failure_audit`. Source-only, no imports, payload reads, test/model execution, or scalar helper. CONTROL was active, theory owner was `01a162e0-6f99-7e13-b46a-f94552b980ac`, and live STOP was absent at 2026-10-22 09:13:02 UTC and at 09:15:44 UTC. Old STOP05 is historical.

## Disposition

**Conditional pass for the bounded numerical-array reserve; changes required for a complete failure-preservation claim.** The prior 8 MiB raw-tail proposal is ample for the fixed source grammar below. It is not a bound on arbitrary exceptions, fault hooks, traceback memory, custom state fields, metadata construction, or observer output. Fail-closed behavior does not imply that a partial-state dump succeeds.

Four actual source SHA256s were read and recomputed, matching evidence_lineage_v1/SOURCE_PINS.json:

| Source | SHA256 |
|---|---|
| adapter_witness_bridge_v1/engine.py | c880bce11e3f9b099ffa296d164648990ccaaef524d2c25b54c2b48409724e75 |
| adapter_witness_bridge_v1/numerics.py | c8096d048862fac69581df9cd793810e40660a1dd5a45c8dd5a4b23fe47cb3eb |
| adapter_trace_v1/durability.py | d5e5d14139e53dc32de7fafd16eb3746add6957dcc8fd9f3d0e9b4168f9d8fb6 |
| adapter_trace_v1/object_pool.py | c4eb2e0739921bd9c1c015ca667f81448557b233c9582a3d944909d8492ab7d1 |

All source references below are relative to `experiment_line_20261011/round4/` and the named directories above. The prior RESULT.md was read as the premise inventory, not accepted as a replacement for source inspection.

## Handler census and an important correction

1. `Journal.call` has one protected execution/output/close region, durability.py:1047–1114. Its handler invokes `_failure` once. `_failure` tries one marker and one partial snapshot, lines 970–994. Failures before line 1047 do not enter this handler: source validation, argument validation, guard, reservation, and before-snapshot errors may retain only existing admission/pool evidence.
2. Each fit, cohort certification, and utility-model engine scope has one outer handler: engine.py:312–322, 406–414, 453–515. `_fail_stage_preserving` invokes `fail_stage` at most once and suppresses secondary errors, lines 368–373. Utility reservation refusal uses the same helper, lines 433–438.
3. **These do not usually yield two preservation snapshots.** `Journal.call` poisons before its private `_failure`, durability.py:1106–1109. `_poison` clears `_live_stage`, lines 168–178; the public `fail_stage` wrapper calls `_access`, lines 112–125, which rejects a poisoned journal, lines 185–187. Consequently the engine's outer stage handler cannot produce a second dump after a call error. A between-call, previously unpoisoned engine error can reach one `fail_stage` dump, lines 912–933.
4. `finish_stage` has a separate marker-only handler, durability.py:883–902; it poisons first, so the engine outer handler cannot add a stage snapshot afterward. No recursive dump or retry exists in these fixed handlers.
5. The prior four-times-4096 reference allowance remains a safe redundant reserve (before, output, two hypothetical preservation trees), but must not be described as two actually reachable successful dump writes. Zero, one, or failed partial preservation is possible.

At most one primary failure propagates and stops this fixed top-level path. The reserve assumes the driver does not catch it and start new calls/roots or invoke handlers repeatedly. Each separately authorized root needs a separate reserve.

## Numerical retained-array envelope

Premises: exactly the fixed engine-owned dictionaries; d=36, c=6, n=3102, widths at most 48; no custom fault hook, custom callback, ndarray subclass, external mutation, or injected exception attributes. These are the full-cohort premises in the preceding lineage package, not universal Journal API restrictions. One full state has 18 array occurrences and `S(48)=1392*48+192=67,008` raw bytes.

The context is bounded by current + best + at most five alternatives = seven state appearances. See engine.py:111, 186–192, 253–282, 305–310. Utility context has only selected/continuation/deleted, lines 451–493. Aliasing can reduce unique objects, but it does not remove logical reference appearances.

| Failure attachment | Actual source and maximum retained addition |
|---|---|
| deepcopy | numerics.py:188–201 retains incomplete copied state plus memo arrays; `_retain_partial` excludes arrays already reachable from that state and deduplicates extra identities, lines 154–183. Together these are at most the source state's 18 arrays and S(48) bytes, not two complete copies. |
| growth | lines 221–239: one partially expanded state, plus pending extra and expanded arrays. A width-48 state bounds every mixed-width field. Each pending array is no larger than the largest w block, 36*48*8=13,824 bytes. Growth deepcopy failure exits before this handler. |
| removal | lines 249–272: one mixed-width partial state, one bool keep vector of at most 48 bytes, one pending slice of at most 13,824 bytes. Removal deepcopy failure exits before this handler. |
| fallback | lines 538–562: one previous/current deleted state `t`, plus at most three length-n double vectors base/loss/delta. If a subsequent remove fails before assignment to `t`, its own partial record can coexist with that previous `t`; this is why two extra states are reserved. At most two annotation records arise on this source path. |
| ordinary finite checks | forward/CE at lines 282–333 and cached rank at 565–603 attach no temporary activation/logit/gradient arrays by themselves. They can survive in a live Python traceback but are not part of `_failure_state`'s serialized tree. This distinction is essential for RSS. |

One deliberately redundant partial snapshot therefore has at most

`7*18 + 2*18 + 2 + 1 + 3 = 168` array occurrences,

`9*S(48) + 2*(36*48*8) + 48 + 3*(8*3102) = 705,216` raw array bytes.

This combines mutually exclusive growth/removal/fallback maxima. A more exact reachable maximum is unnecessary for admission. It includes repeated appearances, so physical unique bytes and object count cannot be larger. This proves the proposed per-tree 1 MiB raw planning allowance for these failure attachments, conditional on the listed grammar. It is not the configured generic `max_array_bytes` limit (which is per array).

Before snapshots have at most seven states. Ordinary success output snapshots have at most nine state appearances; frozen outputs add small metrics, stream indices, proposal blocks, or fallback base/tolerance. A redundant raw output bound is nine S(48), one full n-int64 stream, and three n-float64 vectors = 702,336 bytes. The output alternatives are not all simultaneous. Existing lineage maximum of 163 logical references covers old/new streams as well as shortlist output. Thus the same 1 MiB raw allowance covers a before/output attempt in this fixed grammar. The metadata-heavy terminal fit output has fewer array leaves.

For conservative reconciliation against the old *whole successful cohort* envelope, retain four complete tree attempts even though the actual handler chain is tighter. This gives at most 672 additional typed-array occurrences/possible new objects and 4 MiB serialized/raw append bytes. Recommend rounding to **1,024 additional objects and 8 MiB raw pack reserve**, retaining the old **16,384 reference reserve**. At the preceding conditional 628-byte admission-pair bound, the 1,024-object reserve needs **643,072 admission-log bytes**. The successful object/pack/log upper must be added to these reserves before selecting caps. These figures are not actual object counts, measured I/O, or a claim that all failure cases reach the serializer.

The fixed partial-state tree is shallow: root failure mapping -> partial-record list -> record -> state -> group -> array, maximum tagged depth 5; state-provider alternatives take the same depth. Two partial records, seven context states, their groups/arrays, small scalar indices and attachment names comfortably fit a conservative 512 tagged-node bound. This excludes arbitrary exception attributes and arbitrary secondary exception class names; the generic decoder quotas still have to apply. A full success-terminal node census is outside this independent failure audit.

## Persistence and metadata limits

ObjectPool.encode prepares/validates the whole tagged tree, reference allowance, planned unique objects and admission pairs before appends, object_pool.py:698–784. Partial pack/log appends can remain on I/O failure, lines 785–816. A failed view is invalidated and refuses subsequent encode, lines 585–588, 814–816. There is no deletion of torn evidence. A failure while encoding the before snapshot can leave pool evidence before the call directory exists.

Atomic writes check per-record and aggregate quotas before opening the temporary file, durability.py:476–528. Old destination plus temporary may coexist. Failed writes invalidate size knowledge and the next write rescans. However `_json` materializes the full bytes first, lines 69–78, and only `_atomic` later checks the metadata quota. Oversized/erroring `str(exc)` at lines 919, 975, 1020 and formatted CallFailed at 1114 is **not bounded before construction**. Marker construction is even outside `_failure`'s inner try. Custom exception `__str__`, arbitrary `numerical_partial_states`, or a custom fault hook can allocate or execute without a source-derived bound. `_fault` deep-copies context then runs the hook, lines 966–968; pool hooks can split a blob write, object_pool.py:793–803. These must be excluded or separately bounded, not covered by 8 MiB.

The nominal generic quota vector permits far more raw payload than this fixed numerical grammar: 4,096 members times 8 MiB per array is 32 GiB before aggregate pool limits. Therefore reference/member limits alone cannot justify the small failure reserve. Generic scalar strings/keys/nodes/depth limits are checked by object_pool.py:184–259; even these do not bound arbitrary callback execution or JSON construction memory.

## Minimum concrete changes / census requirements

1. Full-cohort admission must bind the exact engine state grammar and dimensions, and require `fault_hook is None`; a fault-injection census must use its own bounded source-hashed hook and output partition. Reject extra state/exception metadata through a schema check before serialization. Keep the original error and incompleteness even if that check refuses a dump.
2. Add a small bounded emergency marker path that does not depend on arbitrary `str(exc)` or arbitrary class names. Fixed error codes plus a bounded optional text field suffice. Full diagnostic text, if retained, needs its own pre-reserved bounded stream and explicit truncation record. Do not claim lossless arbitrary error text under a finite cap.
3. Reserve success + failure vector together before launch: 1,024 objects, 8 MiB raw pack, 643,072 log bytes, 16,384 references, snapshot metadata and atomic overlap. The four generic snapshot metadata allowances are 2 MiB at 512 KiB each; marker, registry, intent, receipt, torn-tail, and temporary overlap accounting must come from the driver/census rather than be silently placed inside 8 MiB. The existing 64 MiB closure proposal can be a separate planning partition after this enumeration, not a theorem about every custom handler.
4. Census must cover before-snapshot append failure, numerical failure with fallback attachments, output append failure, marker failure, stage-close failure, and between-call exception; preserve consumed slots and every torn artifact. It must verify actual maximum references/raw bytes/object/log bytes, retained filesystem bytes, failure marker outcome and unknown exit/cleanup state separately.
5. Preserve the poison boundary. Do not weaken it merely to make a second stage dump run. If a second dump is desired, use an explicitly bounded private preservation path or outside audit mechanism with no learner continuation; then re-count handlers.

RSS/runtime remain open: Python traceback frames can retain data, activations, gradients, copied arrays, raw encode buffers, full pack views and JSON buffers. The serialized 705,216-byte bound is not an RSS bound. Strict guards and failed preservation still incur real I/O and cleanup costs. No numerical/scientific acceptance or execution authority is provided by this review.

## Review resource record

The attached JSON records all shell invocations by exact source-read scope. Fourteen read/hash/control/time commands preceded this write; source output was sometimes tool-truncated, and omitted sections were not treated as inspected. All decisive passages above were subsequently read untruncated. No scalar execution or target import occurred. The tool-reported shell wall times were below one millisecond total through command 14; because those reports are implausibly fine-grained, the parent should charge the full **180-second reviewer local-command allocation as a conservative upper reservation**, including file finalization/hash. Wall timestamps are observation bounds rather than cumulative subprocess CPU. Output artifacts remain well below 128 KiB.
