# Failure evidence and historical read scope

## Failure payloads are a separate obligation

The main theorem applies to successful frozen E05v1 payloads. Source exceptions can attach `numerical_partial_states` before Journal attempts emergency serialization. These partially assembled objects do not necessarily have the complete-state schema. Under a fresh natural exception rather than an injected/reused exception object, manual shape bounds are:

| Numerical operation | Partial typed objects/raw-byte bound |
|---|---|
| Complete-state clone/deep copy | <=18 arrays, B(h) |
| Growth in progress | <=20 arrays, B(H)+48H+48k |
| Removal in progress | <=20 arrays, B(h)+h+48(h-1), including a boolean keep mask |
| Nested physical-deletion fallback failure | <=41 arrays and40736 raw bytes at h48, including previous deleted state and three loss vectors |

These are local partial bounds and must be added to the live context rather than substituted for it. The fitter context can separately contain seven state occurrences. The utility context has at most three. In-place numerical failure may leave nonfinite array bytes without increasing shape, but the state itself need not satisfy the successful semantic checks.

This table does not complete a failure-root capacity theorem. Error messages, exception class names supplied by external hooks, tracebacks, arbitrary reused exception attachments, interruption points in admission/pack writes, orphan temporary files and new supervisor records need explicit bounds. Emergency writes are attempted best-effort; a disk or fsync error can prevent them. Therefore neither256MiB nor a suggested64MiB wrapper reserve is asserted to guarantee preservation under arbitrary failure. The reserve is only a planning item pending a separate frozen-source inventory. No failure fixture or fault test was run here.

## Historical validation cannot be removed by the byte bound

Let R_i be the relevant persisted history before/after call i. The frozen journal validates earlier evidence at boundaries and freshly checks historical typed bytes according to its pool contract. Any path that traverses all earlier call records at each admission has a record-visit sum proportional to `sum(i, i=1..N)=N(N+1)/2`, and bounded per-call additions give a quadratic worst-case history-read envelope. Equality of byte contents saves retained pool storage, not the required revalidation of already admitted objects.

The arithmetic output records N(N+1)/2 as an **append-prefix record-visit envelope**, not as a complete syscall counter. For at most10000 additional public operations, `(N+10000+2)*R_final_bound` is a deliberately coarse **single-scan-equivalent byte envelope**. It covers one complete retained-file scan per counted boundary under that explicit convention. Multiple hashes, repeated decoding/serialization, source-file reads, validation before and after calls, locks/stats, and stage/load/completion guards may multiply or add to it; it is not a bound on total process read bytes or elapsed time.

For an exact unavoidable read amount, one would need the concrete prefix object sets, sizes and validation schedule. Without numerical execution we cannot identify the actual seed's distinct-content history. The present proof neither assumes it nor optimizes away strict historical validation. It gives no wall-time estimate. The source API also allows arbitrarily many external validations, so an invocation bound is indispensable to any finite global read or ordinary-counter theorem.
