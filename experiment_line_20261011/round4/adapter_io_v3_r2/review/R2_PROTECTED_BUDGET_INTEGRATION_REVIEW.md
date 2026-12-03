# R2 protected budget and integration source review

Status: no unresolved source blocker in the reviewed integration. This is source inspection, not execution admission, runtime validation, or scientific acceptance. The reviewer implemented `io_bounds.py` and `finite_bytes.py`; their resource correspondence is separately reviewed by the resource owner. This independent integration check covers the root-owned changes in `run_checks.py`, `attempts.py`, and `evidence.py` only. The outside wrapper is reviewed by the root, not re-reviewed here.

## Resolved findings and exact boundaries

- The certificate map limit and physical file inventory are different quantities. Reusing `MAX_FILES=440` for both was not justified by a byte-only package bound. The adopted source input cap is now 64 initial package files; the resource schedule bounds the finite complete physical inventory at `64 + 299 + 41 + 16 + 5 + 2 = 427`. `finite_preflight` rejects an original inventory above 64 files. The existing 440-entry certificate cap remains separate in meaning.
- The root identified a failed counter temporary risk across fresh budget instances. `AggregateBudget._reject_counter_temporaries` now runs under the same flock before initial counter creation and each `_load`. It rejects the actual `..aggregate_counter.json.` temporary prefix produced by `_durable_replace`. The existing old-plus-one-temporary 8,192-byte allowance is not silently extended. No counter fault experiment was run.
- `before_write` transfers a protected write's complete additional reservation from `remaining_protection` into `reserved` in the same persisted transaction. Settlement never refunds protected debits. All fresh instances check the exact 13 slot names/caps and conservation `sum(protected_debits) + remaining_protection = 2,097,152`. Ordinary admission includes remaining protection; ordinary writes are at most 256 KiB. Single-publication slots cannot be reserved twice, while event/console slots have cumulative append caps. The fixed 16 KiB outside failure slot is preallocated once; later same-size emergency overwrite belongs to the outside wrapper and is not a new allocation.

## Root-owned integration examined

`run_checks.py` binds the schedule/wrapper hashes in the lease, calls the finite preflight before its worker launch and again before worker fixture imports, and compares the helper's schedule hash to the admitted hash. The initial counter inventory bounds the package; the helper deliberately adds the entire finite incremental envelope to live inventory, without subtracting already-created output. This is conservative and may refuse a later stage. The outside launcher separately calls the same preflight before parent launch.

`attempts.py` gates real launch-channel registration and reap reporting on `not self._mock`. The 15 mock supervisors remain outside the real process path. An exception after actual `Popen` keeps the owned process handle and latches start failure; the runner retains its existing cleanup/reap path. Certificate construction enforces at most 440 path/hash entries, 2,048 encoded bytes per entry path, 32 KiB for the non-map certificate body, and a 1 MiB whole certificate before publication.

`evidence.py` freshly binds the outside claim and schedule. Both recorded and fresh counter checks include the same fixed protected-slot conservation and `retained + reserved + 8,192 + remaining_protection <= 16,777,216` inequality. Certificate publication and final closure remain fallible; file existence does not supply a lost acknowledgement. The inner engineering certificate remains conditional on the separate outside exit/acknowledgement boundary.

## Preserved scope and remaining evidence

The finite schedule totals 10,205,381 bytes, including the 2 MiB initial package allocation and 2 MiB protected capacity. Its incremental bound is 8,108,229 bytes. Named slot caps total 1,650,688 bytes, leaving 446,464 bytes permanently unassigned within protection. This is a logical file-byte and conservative reservation model, not a filesystem allocation or time guarantee.

The R1 fault test source is byte-identical: 19 test methods, 12 Journal fixtures, and 15 mock cases remain planned. All five scalar/model/storage-envelope helpers in `io_bounds.py` are AST-identical to R1. No target module was imported; no tests, subprocess diagnostic, compiler, learner, model/data/cache read, or numerical execution occurred. Only source parsing, source hashing, source/JSON sizing, and static arithmetic were used. Runtime behavior and the proposed 45-second outside / 30-second internal envelope remain untested and require the actual coordinator admission. This review does not repeat or claim to revalidate the earlier R1 audit.

The adjacent binding receipt fixes the reviewed bytes and reports the measured source read/hash duration only; it does not label the full manual review time as measured.
