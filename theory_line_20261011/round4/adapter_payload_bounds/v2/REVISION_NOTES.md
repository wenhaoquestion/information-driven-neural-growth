# Revision from the paused draft

The parent-directory drafts and `runs/attempt_001` remain byte-for-byte preserved. Their integer assertions passed, but independent source scrutiny found a missing serialized type. They are superseded evidence, not accepted capacity certificates. The STOP02 handoff records that distinction. RESUME02 authorizes this bounded correction only.

## Corrected source mapping

`rank_cached` computes tolerance with `max(native_float, numpy_expression)` and does not cast the selected result to native float. Pool encoding checks `np.ndarray`/`np.generic` before native atoms. The result is therefore a union: either native float atom or an empty-shape float64 typed scalar. A typed instance can add one object per ranking event; the same metadata also appears once in the screened terminal event list. Context and progress do not retain extra copies of events.

The correction permits24 additional distinct objects,192 raw bytes and48 additional logical references. It makes the screened terminal's auxiliary count25 and total typed-reference count43. It uses no incidental equality between different tolerances. A scalar with empty shape is not the same typed object as the two-element rank baseline even if some raw bytes happen to coincide.

The first proposed correction also needed a union-accounting repair: modeling every tolerance as a typed scalar with zero residual would not independently bound the native-float branch's residual. The final abstract node keeps size<=130, auxiliary refs<=1, and native residual<=49 simultaneously. These componentwise bounds may double-count bytes, which is safe. They no longer pretend a single branch attains every component at once.

## Other clarified premises

- Default cap equals10^15; strict inequalities describe accumulated natural work/reservations.
- Actual persisted Journal snapshots use ASCII escaping, whereas pool canonical checking uses UTF-8; payload ASCII makes the lengths coincide.
- Ordinary numeric-length premises include signed I/O deltas. Public APIs do not make an arbitrary caller's counters finite from the numerical roster alone.
- Path bounds apply to derived pool paths, and the exact canonical FORMAT size is bounded explicitly.
- Completion lists required terminal call names; they are not merely stage names.
- R1 numerical and serializer identities carry forward, but nine source paths, execution identity and external supervision prevent automatic reuse of the complete v1 file ledger.

`NUMERICAL_SCHEMA_REVIEW.md` and `POOL_REVIEW.md` record independent exact-source scrutiny. The new arithmetic attempt supplements those reviews; it cannot replace them. No target module, NumPy, model/data/test payload, training, numerical kernel, test runner or compiler is used.
