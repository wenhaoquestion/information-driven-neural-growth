# E07 emitter and exact-schema source delta

This is source preparation only. No target module, NumPy, engine, validator,
emitter, bridge, fixture, or test was imported or executed during this work.
Only stdlib source reading, SHA-256, JSON serialization, AST parsing, and file
editing were used. No scientific acceptance, grant, certificate, or runtime
admission follows. Every old package remains unchanged.

## Exact source parents

| New file | Pinned parent | Parent SHA-256 |
|---|---|---|
| `numerics.py` | `adapter_trace_v1/numerics.py` | `1842400e32cb01fd341d08b8682bd57125fb148bd34c6df101b672f032c12512` |
| `engine.py` | `adapter_trace_v1/engine.py` | `4d5efad0cac77638d7e8fd3c00646f9d62790301b5e33bb2b29c18a3936ddf1b` |
| `scientific_validator.py` | `adapter_scientific_v1/revision2/scientific_validator.py` | `39b23245b4758dc56616be3b866da2b95d3b8b810a20ebc037b52a9bf9a1cc89` |
| `frozen_costs.py` | `adapter_scientific_v1/revision2/frozen_costs.py` | `9d9937ad65040445759157437625d884444642223420253ca3df269ecae342b3` |

Only these four source files were copied. The pure shape-cost source remains
byte-identical. Engine dependencies remain at the pinned trace package rather
than being copied with its artifacts. A future admitted launcher must resolve
this new directory before the pinned trace dependency directory. The engine
does not mutate `sys.path`; its source-binding check rejects already loaded
same-name modules whose files differ from the declared paths. It binds local
engine/numerics/frozen-costs and the trace durability, synthetic, object-pool,
I/O-bounds, attempts, and evidence modules. Its task label is now
`R04-E07-witness-synthetic-only`. The original real-data/seed refusal remains.

## Numerical delta

`shared_metrics` previously evaluated
`float((logits.argmax(1) == y).mean())`. It now names the already computed Boolean
array `correct`, applies the same `float(correct.mean())` reduction, and retains
the array in its returned dictionary. The forward call, argmax, equality,
Boolean mean, CE vector and CE mean occur once in the same order. No integer
conversion, copy of the model state, extra forward, RNG draw, optimizer update,
or learner selection was added. `correct` naturally has canonical NumPy Boolean
dtype `|b1`; the object pool already accepts this primitive dtype.

Checkpoint output is now exactly
`{record, checkpoint, gate_losses, gate_correct}`. The two new values alias the
arrays just returned by `shared_metrics`; the old full checkpoint copy and old
scalar `record` are preserved. Development output already retains the complete
metrics dictionary, so it now retains `correct` automatically. Its terminal fit
payload retains that same metrics dictionary as before.

Checkpoint and branch-gate intents now record `partition="gate"` and
`row_order="fixture_native_order"`. Restore/development and utility continuation,
immediate-deletion and recovered endpoints record the corresponding development
partition. These strings add no model computation. The immutable journal
configuration already binds the fixture's complete ordered array digest.
Actual partition/row identity and the correspondence between these labels and
the recorded arrays still require the independent bridge/provenance audit;
the labels alone are not authority.

All candidate/screened gate calls already retained their per-row loss vectors,
including screened branches discarded at the midpoint. All utility immediate,
common-continuation and recovered gates already retained their loss vectors.
Their numerical output and array count are unchanged. They receive only the
new intent labels. No branch, rejection, recovery family, or discarded tail is
removed to pay for witness retention.

## E06-FID-01 and E06-FID-02

The normalized schema is versioned as `scientific-evidence-v2`.
`validate_normalized_schema` guards every JSON object, array and item before
metric/binding traversal: root, admission, fits, checkpoint records, events,
branches, complete states and typed members, stream records, utilities,
continuation/recovery lists, unit records, operation receipts, prior-attempt
receipts, observation records and metric bindings.

Each normalized record has an exact required field set. Retained scalar
`ce`, `accuracy`, `work`, `immediate_delta`, `recovered_delta`, additional
selection summaries or any other unsupported field cause `Rejected`; none is
silently dropped or used. The read-only Journal bridge must independently
reconcile original scalar records against raw-derived values before producing
this scalar-free normalized projection. Exact schema rejection is the chosen
FID-01 remedy at the normalization boundary, not a claim that original source
summaries have already been reconciled by this module.

Missing/null/non-object members and non-array collections reject explicitly.
Strict integer guards exclude Boolean aliases. A defense-in-depth public
wrapper translates expected malformed-structure/read failures, including
`AttributeError` and `RecursionError`, into documented `Rejected` without
returning partial findings. Process termination exceptions remain uncaught.

Correctness witnesses accept `|b1` and the E06 software-fixture `<i8>` form.
Boolean bytes must each be exactly 0 or 1 before decoding; noncanonical bytes,
wrong shape/byte count, floating correctness, and nonbinary integers reject.
Fresh typed hashes include the actual dtype and byte count, so a Boolean-to-int
conversion cannot be silently asserted. The unchanged state/stream/loss members
still require their original int64/float64 types.

Required negatives include unsupported scalar summaries at checkpoint,
development, utility-unit and fit levels; `fits=[null]`; null/non-list fits,
utilities, branches, checkpoints, units and recovery states; non-dict admitted
member inventory; null typed references; Boolean integer aliases; and a Boolean
correctness member containing a raw byte other than 0 or 1. These are planned
tests, not executed results.

## Count-derived storage and transport delta

`SOURCE_DELTA_COUNTS.json` records stdlib serialization/count arithmetic, not a
target run. For 12 fits, 25 checkpoints each, G=662 gate rows and V=671 development
rows:

| Increment | Upper/exact count under the stated source path |
|---|---:|
| Newly retained unique raw bytes | `300*(8G+G)+12V = 1,795,452` upper |
| Raw bytes passed through newly added `tobytes` occurrences | `300*(8G+G)+24V = 1,803,504` upper |
| Newly unique typed objects | 612 upper |
| Additional typed-reference occurrences | 624 |
| Added output-snapshot JSON bytes | 94,728 |
| Added retained intent request bytes | 70,636 upper |
| Added object open/close log bytes | 379,740 upper |
| Combined logical retained delta | 2,340,556 bytes upper |

The development correctness vector occurs in both restore output and terminal
fit output, hence 24 encodings but at most 12 unique raw objects. Each checkpoint
adds two references. Deduplication may reduce raw-object/log retention; it does
not remove the encode/hash work or added references. The metadata bounds use
the actual canonical object-pool grammar and conservative signed-int64 sequence
and offset widths. Filesystem allocation, Python object overhead, source-map
enrollment changes and failure-marker metadata require separate admission
allowances; they are not represented as zero bytes.

The request-label upper count is 300 checkpoints, 48 candidate final gates,
192 screened final gates, 384 screened midpoint gates, 12 restore endpoints and
328 utility endpoints. The utility bound uses at most 20 selected candidate
units, with width-matched scratch, across eight models. Source scalar metadata
and raw loss arrays already present on rejected/midpoint/recovery branches are
not counted again as new witness bytes.

The raw-array plus `tobytes` lifetime extension at one checkpoint is bounded by
`2*(8G+G)=11,916` bytes, before metadata/object overhead. Loading all eight utility
fit records adds at most `8V=5,368` bytes of Boolean-array payload to those records.
No int64 transport conversion is performed. On the successful evaluation path,
the new intent fields occur in three intent writes (initial, completed-progress,
closed), so their additional write-byte bound is 211,908. Failed/unknown paths
remain quarantined and retain actual partial writes and reservations separately.

The frozen declared arithmetic/scan/copy proxy is unchanged: added model
forwards, CE means, accuracy means, RNG calls and optimizer calls are all zero.
This does **not** make serialization, hashing, retention or wall time free.
Existing journal I/O counters and outside resource supervision must account for
them. At 6,400 fresh full-pool guards, even just the additional raw witness bytes
have a conservative read/hash upper bound of 11,490,892,800 bytes. New log and
metadata rereads add further work. Repeated fresh prefix validation is therefore
a concrete full-cohort I/O bottleneck, not a runtime theorem or permission to
weaken raw-evidence checks. A measured synthetic numerical smoke and an outside
deadline are still required before a full-cohort estimate becomes credible.

## Durable parser scalar detail

The actual `rank_cached` metadata `tolerance` can be a NumPy float64 scalar:
the second argument of `max(1e-12, 128*np.finfo(float64).eps*(d+h+c+1)*scale)`
retains NumPy scalar type when it wins. For the frozen d=36,h=8,c=6 shape and
minimum scale 1, it already exceeds `1e-12`. The object pool consequently emits
`t="scalar"` with dtype `<f8>`, shape `[]`, eight raw bytes. A parser that rejects
all scalar tags would reject ordinary full-shape screened evidence. It should
decode only explicitly supported canonical finite scalar types and reconcile
that original metadata. Proposal singular values use `.tolist()`, proposal
scale uses `float`, ranking score/index/ID tuples use `float/int`, and training
counts are Python integers in the inspected successful source paths.

## Proof and execution limits

AST parsing verifies syntax only. No training equivalence, correct numerical
trajectory, raw witness truth, actual journal readability, accepted-edit test,
resource compliance, or bridge integration has been executed here. Independent
review must inspect the actual emitter, exact-schema validator and parent-owned
bridge and fixture plan. A future software fixture cannot establish a numerical
trajectory; a future numerical smoke cannot establish the complete four-seed
development result. Existing source-bound numerical audit, one-use lifecycle,
external exit/reap observation, durable outcome certificate and release authority
remain separate premises. Both global gates remain unmet.
