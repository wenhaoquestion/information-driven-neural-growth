# Actual durable bridge and limits

The parser is independent stdlib code for the existing v2 bytes, not a normalized
fixture reader disguised as a Journal. It checks sealed exact files and directories,
root/config/source/plan hashes, contiguous calls/stages, reservation/commit prefix
sums, before/output file hashes, receipt/closed-intent links, exact completion
receipt inventory and exact stage-terminal list. Pool headers and open/close
admissions bind each byte span; unsupported dtype/tag, duplicate object, orphan,
partial or unindexed span rejects. Journal JSON hashing uses ASCII escaping;
Pool/outer attempt hashing uses UTF-8, as their actual sources require.

`attempt_reader` reads actual claim/start/consumed-start/child-report/exit/trial/
Journal binding/certificate formats and checks the irreversible ID-claim bytes
against the supplied expected spec. It rejects poison/orphans/duplicates and
engineering/mock/fixture promotion. It is a **byte crosscheck**, not a live grant:
external source-freeze/plan/resource file authenticity, historical nonce/parent
ownership, enforced elapsed interval, and certificate acknowledgement are not
established by its report. It explicitly reports those limitations. A certificate
whose schema/kind/claim/plan/mock/root scope differs is rejected. The old system
is not imported and no capability object is constructed.

`Bridge.fit` consumes every source-ordered callback: ordinary epochs, admitted
candidate alternatives and declined edits, all screened midpoint/discarded and
survivor states, earliest checkpoint ties, terminal tail and restored development.
It reconciles retained history/events/operations/work, CE/accuracy, proposal-to-
growth rows, ranking identity/ordering/fallback trigger, selector statistics and
scores. The complete raw p/m/v/age/IDs/born/step/next_id state is preserved across
physical copies/slices and age increments. Initialization distributions, the
actual forward/gradient/Adam result, SVD/QR directions, cached/fallback ranking
values and cancellation tolerance require the external numerical audit; merely
hashing their outputs does not prove those computations.

`Bridge.utility` consumes both absolute streams, common continuation, every unit
in selected physical order and two epochs120/121 per deletion, then reconciles
all scalar endpoints/deltas/work. It never conditions unit coverage on feasibility.
`normalized_engineering_draft` connects the resulting fits/utilities to every v2
field and derives metric placement records; it preserves kind=engineering and
cannot pass scientific admission. Prior-attempt inventory and process observation
must be supplied independently; they are not inferred from successful inner logs.
`prior_work.quarantine` retains the exact failed/unknown census and reported
completed/reserved/lower-bound values, plus unresolved parses. It returns
accounting_complete=False and no accepted prefix. External discovery/history
completeness must still be established before aggregation; unknown is not zero.

## Copy, storage and I/O accounting

Emitter details and numerical delta are in SOURCE_DELTA.md. Added arithmetic
proxy is zero; the already computed bool vector is retained without int64
conversion. Existing rejected screened branches and all recovery families remain.
The full-cohort added raw/metadata/log upper is2,340,556bytes under its stated
assumptions; filesystem allocation and process RSS are separate.

Parser source performs one bounded, hashed OS read of each supplied file and
retains the bytes during validation. The returned Pool retains the pack; decoded
snapshots and member metadata coexist with input bytes during parsing. This is
not an RSS guarantee. `max_bytes` limits durable input bytes, not Python object
expansion; depth/node/ref-slot limits bound each envelope and whole-journal refs.
Raw.array uses a NumPy view over a bytes slice: each Pool member read is charged
as up to nbytes copied, even if Python optimizes a full-span slice. Bridge report
includes member-read count/bytes/copy upper, maximum member size, input file bytes
and derived stream retained bytes. Reductions, equality scans, masks, subtraction,
std and state-digest passes are validation work, not learner work; runtime and
RSS must be measured by the future outside observer.

For each stream, chunk bytes are read in recorded order, concatenated (n×8bytes),
and typed-hashed. This virtual member is explicitly derived and records all
source chunk refs and its call identity. Permutation comparison retains a fresh
n×8 array and its n×8 byte serialization; transient chunk slices can add another
n×8. A conservative array-byte-only transient allowance is4n×8 per stream before
allocator/JSON overhead. `transport_bytes` counts repeated concatenations; the
virtual dictionary retains unique identifiers. No learner/RNG call is inserted
into the emitter. This is a validation RNG reconstruction, after execution only.

Fixture utility snapshots have at most three live full states selected/common/
deleted plus12 scalar endpoint pairs. Selected state3856bytes; width11 state3552;
each state has18array refs, so the context has at most54refs per snapshot
(common/deleted can be null early), before additional output value references.
These logical reference counts are not an exact RAM bound. Snapshot schema
walks count occurrences, Pool admits byte-identical objects once. Actual fixture
file bytes and process memory remain unmeasured until separate admission.

## Unexecuted coverage

Static AST parsing and source comparison are the only checks performed in E07.
The prepared fake batch checks actual durable bytes and the full all-unit utility
bridge. Accepted-edit/tie/screen/refusal fragment checks are not full Bridge.fit
integration. Full120-epoch fit grammar, actual nonempty outer trial binding,
reconciliation certificate edge cases, and all negative source paths require
separately admitted tests. These are explicit coverage limits, not reported passes.
