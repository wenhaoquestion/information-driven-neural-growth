# Bounded failure retention and its limits

This note adopts the independently inspected source result in reviews/FAILURE_AUDIT.md. It applies to d=36, C=6, n=3102, width<=48, the pinned engine/numerics dictionaries, fault_hook=None, no foreign callback/exception attributes, and one propagating primary failure per root. It is a capacity bound on reachable serialized evidence; it is not a guarantee that failed hardware, storage or memory permits a dump.

The fitting context contains at most seven full states. A partial numerical annotation contributes at most two more states, two pending width-48 w-sized arrays, one width-48 bool mask and three n-sized float64 vectors. This deliberately combines mutually exclusive cases. One partial tree is bounded by 168 array occurrences and

    9*(1392*48+192) + 2*(36*48*8) +48 +3*(3102*8)
    =705,216 raw bytes.

The source-specific partial tree has at most512 tagged nodes and depth5. Deepcopy memo arrays already reachable from the incomplete state are excluded by identity; fallback can retain an older deleted state alongside a failed next deletion. Ordinary finite-value checks do not attach every activation/gradient array, although traceback frames may retain them in RAM.

Four redundant tail snapshot attempts (before, output and two hypothetical preservation trees) require at most672 possible fresh objects and4MiB raw; round to1,024 extra objects and8MiB raw pack. Keep16,384 extra reference slots and643,072 admission bytes (=1,024*628). Adding these to the successful envelope gives:

| Capacity | Success + rounded failure reserve | Proposed cap |
|---|---:|---:|
| Objects |45,875 |65,536 |
| Pack bytes |159,691,884 |201,326,592 |
| Admission bytes |28,809,500 |33,554,432 |
| References |883,912 |1,048,576 |

The proposed64MiB per-root closure partition is now explicitly subdivided:8MiB raw tail,1MiB admission tail,4MiB for four snapshot records plus possible atomic counterparts,8MiB for up to eight ordinary marker/intent/receipt/failure writes including their atomic overlap,16MiB for two8MiB index/registry temporary overlaps, and27MiB for bounded forensic/closure slack. The last item is retained headroom, not measured work. Sum=64MiB. The already counted successful envelope is charged in full even when the run ends at a prefix; these reserves do not replace prior writes. The driver must count every attempted path and temporary before write, enforce no retries after any failure, and fit every diagnostic into a bounded partition. The reserve does not license arbitrary additional files.

The actual handler chain is tighter than four attempts: Journal.call poisons the journal before its private failure dump; poison clears the live stage and rejects the engine's later public fail_stage call. A previously unpoisoned between-call failure can reach one stage dump. Stage-close failure has a marker-only path. Before-snapshot or pre-admission failures may have pool evidence without a call intent. Do not weaken poison to obtain a second dump. A failed pool view may reject even the first partial snapshot. All unresolved/open/torn evidence remains an acceptance blocker.

The remaining implementation repair is concrete: error markers currently materialize arbitrary str(exc) before the metadata quota and CallFailed formats it again. Use fixed finite error codes plus bounded, explicitly labelled optional diagnostic text; do not call arbitrary __str__ in the emergency path. A diagnostic too large or unsafe to obtain must have `diagnostic_complete=false`, not be silently represented as fully preserved. This changes diagnostic completeness, not the numerical state bytes or the rule that every failed root is incomplete. Reject unexpected state/exception fields before encoding; retaining the original unresolved intent/pool prefix remains mandatory if schema rejection prevents a dump. Arbitrary fault hooks, custom callbacks, external mutation and repeated catches cannot inherit these bounds.

Intentional fault coverage is a later separately bounded task. At minimum its source plan should enumerate pre-intent pool append failure, partial numerical/fallback state, output append failure, marker failure, stage close and between-call failure. It must use explicit one-use roots, frozen bounded injections and added all-root budgets. This two-success-root census spec does not authorize those executions, retries or real model failures.
