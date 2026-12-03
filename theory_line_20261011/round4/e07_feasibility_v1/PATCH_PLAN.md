# Prospective evidence correction: two alternatives

No implementation or execution is made by this document. It applies to the pinned E07 source, and must be reconciled with the experiment owner's concurrent E08 fixes before any patch is frozen. Do not edit the accepted historical roots or rewrite old evidence into the new format.

## Recommendation: B, R04-EPOCH-I64-v1

Make one transport-only change first: store each epoch's complete ordered int64 permutation once per logical stream call, with explicit codec and deterministic batch size. Keep Journal/Pool v2 formats, fresh strict guards, numerical algorithms and scientific gates unchanged. Freeze a new engine/bridge stream schema and source manifest so old list-valued and new record-valued streams cannot be silently mixed.

Exact prospective logical value:

    {"batch_size":128,"codec":"R04-EPOCH-I64-v1","indices":int64[n]}

The call request still binds seed and absolute epoch; the enrolled fixture binds n and row order. Validation requires the exact key set, codec string, native expected `<i8` dtype, rank one, shape [n], and permutation identity. Slice j is indices[128j:min(128(j+1),n)]. For n=3,102 this preserves 24 full batches and the 30-row tail. No padded rows, sorted indices, sampled batches, omitted remainder or recomputed RNG sequence is allowed.

The smallest adapter can call the unchanged `num.batches(seed,epoch,n,128)` once, concatenate its already generated slices, mark the indices and resulting views non-writeable, return the record to Journal, then supply those views to the unchanged training routine. This adds one 8n-byte copy per stream plus flag/view operations. It avoids relying on incidental `.base` aliasing and introduces no additional RNG draw, floating-point operation, gradient, optimizer step or model-state copy. Source review must verify that the consumer neither modifies indices nor re-enables writing; an accidental normal array write should fail before use. Sealed readback alone cannot detect a transient mutation of live indices after persistence that changes training but leaves durable bytes unchanged. Actual-use fidelity remains a checked consumer and external operation-audit premise, as for the original bridge; non-writeable flags are not a defense against an adversarial process deliberately bypassing them.

Changes are confined to the fit/utility stream transport wrappers, bridge stream decoding/provenance, codec enrollment and independent reader/consumer dispatch. The generic typed pool can continue encoding one normal `<i8` array. The old stream codec remains available only for explicitly identified old artifacts. New output must not persist both whole-array and chunk arrays: retaining both would not fix chunk-object pressure.

### Before/after accounting

Let L=1,456 logical stream occurrences, K=488 semantic keys, n=3,102, q=25 chunks. These are fixed under the full-success assumptions in REVIEW.md.

| Cost | Existing chunk transport | Proposed whole-epoch transport |
|---|---|---|
| Numerical stream generations | L | L |
| Training batch/update order | original 128-slices | exactly same slices |
| Stream array-ref slots | qL=36,400 | L=1,456 |
| Physical stream-object upper | qK=12,200 | K=488 |
| Unique stream-payload upper | 8nK=12,110,208 | same upper |
| Encoded raw payload bytes | 8nL=36,132,096 | same |
| Additional transport concat copies | none in live emitter | 8nL=36,132,096 |
| Fresh strict guard count | N+122 | same |
| Model-work proxy | frozen cost formulas | unchanged; transport cost recorded separately |

The reduction is **between upper bounds**, not a guarantee that actual object count falls by 11,712. Different epochs can reuse chunks without reusing full permutations, so whole-epoch storage can increase actual retained raw bytes. Both versions have the same 12,110,208-byte stream-only upper. State/metric/scalar objects and logical reference quotas remain separately unresolved. Zero-copy batch views do not mean zero-cost Python view creation or validation.

For the exact tagged value trees in `count_model.py`, canonical JSON sizes are 3,416 bytes before and 250 after, a reduction of 3,166 per stream or 4,609,696 across L. This is the value subtree of the output envelope only. Additional codec enrollment/request/version fields and independent derivation manifests must be added to the total. Before/output state contexts are unchanged. Canonical encoding must be rechecked after implementation; a different schema invalidates these constants.

For stream call at ordinal i, existing snapshot rechecks multiply the output reduction by N−i+1, plus each extra guard that includes it. Thus potential metadata hash-read savings are

    3,166 × Σ_stream_calls i (N−i+1+extra_guards_after_i),

before any new metadata costs. The quadratic number of checks remains. Typed stream payload encode hashing remains 8nL; its per-object domain/header hashing changes from Σ_chunks header lengths to one full-epoch header per occurrence. Admission-log bytes become the sum of actual canonical open/close record sizes for new epoch identities; object IDs/offsets/header lengths must be counted, not assumed zero.

Current bridge joins chunks into a virtual full permutation for each occurrence. Under this codec it can read the bound whole member directly and verify its identity, removing the bridge join allocation. A bytes slice may still copy 8n per member read; expected-permutation generation and hashing remain unless separately changed. Do not subtract an assumed bridge saving before measuring the actual implementation. Independent reader raw-file residency, metadata parsing and final normalized exports retain their own limits.

### Integrity and trust

Whole-array typed hashes bind all bytes, dtype and shape; the codec and seed/epoch/fixture binding determine slice boundaries. Fresh current Journal checks still detect persistent corruption, truncation, replacement, missing/orphan objects, duplicate admissions and invalid metadata at their existing boundaries. Independent sealed readback regenerates and compares the full expected permutation, checks every exact span, and verifies all numerical witnesses and full-state references as before. Content hashes are consistency evidence, not proof of authentic data, numerical truth or freedom from a writer racing and restoring bytes between checks. Existing source/external-supervision premises remain; B adds no exemption for old-prefix mutation.

Old discarded branches, checkpoints and every unit utility remain represented by the same logical calls, state snapshots and metric witnesses. Partial faults while assembling or encoding the new array retain their open intent/partial state and pool tails. A new encoding failure is a failed attempt, not permission to rerun silently. Prior trial discovery and complete-attempt inventory are mandatory.

### Acceptance checks, only after separate admission

1. **Source review first:** reconcile E08 algorithm/config and execution controls; pin new sources and exact codec dispatch. Prove wrappers consume the original generated permutation once and preserve call ordering, seeds, absolute epochs, row order, all scientific thresholds and all model proxy charges. Read all failed-branch and utility paths.
2. **One bounded engineering codec batch:** compare reconstructed slices byte-for-byte with old slices for n=1,127,128,129 and 3,102, each tail boundary, shared seed/epoch reuse and distinct keys. Confirm the unchanged training consumer sees the exact same batch sequences; no numerical training is needed for this codec test. Use synthetic identities and explicit resource/admission boundaries; do not invoke the reserved real-data path.
3. **Adversarial integrity cases:** wrong codec/batch size/shape/dtype, permutation reordering/duplicates/missing tail, seed/epoch swap, durable bitflip, truncated/open object, stale hash, symlink/hardlink/orphan, illegal mixed old/new encoding and persistent between-operation mutation reject. A closed valid object with a wrong semantic permutation must also reject. Verify normal writes through indices/views fail and inspect the actual consumer for no writes/re-enabled flags. Do not claim that readback detects a transient live-only modification. Independent readback starts fresh, with no writer/cache reuse.
4. **Lifecycle cases:** interrupt after intent, within array/pack write, before receipt, at progress and before final seal; preserve and discover the complete failed attempt. Reopening must not silently resume or transform it into accepted evidence. Include a failed preservation write and bounded cleanup outcome.
5. **Quota/accounting checks:** verify 25→1 stream slots and exact codec JSON sizes; separately record physical dedup, admitted raw/log bytes, all references, cumulative copies/read/hash/write counts, temporary storage, allocated blocks, source checks, wall/CPU/fsync and reader peak RSS. Confirm counters include final audit or disclose the outside-observer delta. Verify cap refusal is prospective before the next write.
6. **Whole-lineage admission analysis:** include all 12 fits, 8 complete all-unit utilities, all 300 checkpoints, discarded candidates, failure reserve, full prefix verification and final independent readback. A stream-only or tiny passing batch does not authorize this cohort. Decide each binding cap from an explicit source-bound envelope and the admitted measurements; cap changes require a fresh version and resource decision.

### Resource prerequisites and stop conditions

The experiment owner must provide a concrete driver, exact commands, source pins, artifact roots and outer supervision. Fix a one-use attempt count, cumulative deadline through cleanup/reap, CPU/thread count, RSS, total logical/allocated artifact bytes including logs, hash-read I/O envelope and final-readback reserve. Account for all historical attempts and apply the same codec/audit policy to candidate and both baselines. Future numerical runtime measurements require their own authority; the current review grants none.

Stop and preserve evidence on STOP/control change, source/config/codec drift, missing independent observer, deadline/reserve exhaustion, next-write/storage/object/reference/RSS limit, invalid or incomplete witness, any mismatched reconstruction, unaccounted process, incomplete prior-attempt inventory, unresolved cleanup or failed final readback. Do not choose a favorable subset, reduce epochs/units/witnesses, increase a cap after hitting it, or replace a seed to complete the batch. Any cap amendment is prospective and separately admitted.

## Alternative A: R04-SESSION-PREFIX-v1, deferred

A bounded exclusive writer session could retain the validated prefix and PoolView, validate/hash append tails, keep a hash-chain/watermark for each committed call, and perform a fresh full scan at session entry, stage boundaries and final closed seal. Control/deadline, sources, pre-write quotas, progress accounting, poison/failure behavior and complete raw evidence remain per-operation. A final standalone reader must validate the sealed inventory and every object without trusting cached summaries. Historical Journal v2 strict behavior remains a separate version.

With boundary full scans indexed b and all newly appended bytes ΔB_i, existing raw object hashing is

    Σ_g B_g + E + 2Σ_iΔB_i.

If the new version retains both current tail passes and one fresh final typed scan, its analogous live-session expression is

    Σ_boundaries b B_b + E + 2Σ_iΔB_i,

plus the separately inventoried final reader/seal cost. Do not count the same final scan twice if it is explicitly one of the boundaries. Existing snapshot rereading Σ_j(N−j+1)q_j becomes new-pair checks plus boundary prefix sums, potentially linear in new bytes between boundaries. Source checks and numerical work do not disappear. Session state, prefix hashes, reference sets, commit logs and new crash-recovery code add memory and metadata costs.

This is **not equivalent to current detection timing**. Appended corrupt tails, source drift, inconsistent references and detected truncation/replacement are checked at their specified boundaries. An uncooperative process can modify previously validated same-size bytes during a session; size/inode/stat checks or advisory flock cannot prove that the old prefix stayed immutable. A boundary/final scan catches a persistent change but not an adversary that mutates and restores it before the scan. Current per-operation rescanning is also not a continuous adversarial monitor, but shortening its coverage to session boundaries is an explicit change.

To claim the same between-operation guarantee, A needs an enforceable immutable-prefix mechanism or independently trusted mediation over all writers, not merely a private Python cache or advisory lock. Such infrastructure is larger than the recommended transport patch. Otherwise document a trusted single-writer/no-uncooperative-mutation premise and obtain explicit policy acceptance before use. Test crash and concurrent replacement/truncation/rollback at every boundary, cache poisoning, torn append, final-seal races and writer-exit verification. No acceptance may precede fresh sealed readback. A does not solve the object cap; B does not solve repeated full scans.
