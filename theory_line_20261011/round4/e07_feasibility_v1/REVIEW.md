# E07 complete-cohort resource review

Task: R04-T-E07-FEASIBILITY01. Scope: independent source and deterministic arithmetic only. No target imports, NumPy, model/data/test execution, compiler, benchmark, lease or certificate. E07 is the fixed reviewed baseline; concurrent E08 work is outside this result.

## Decision

The frozen development cohort is **not admitted and not yet proved resource-feasible**. The E07 executable explicitly rejects the reserved development seeds/full shape; its Stage 2 plan has no executable numerical driver. These are current source/admission obstructions, not a proof that the desired experiment is intrinsically too expensive.

Neither 12,200 possible stream chunk objects against an 8,192-object cap nor 600 GiB of illustrative repeated pack reads proves resource impossibility. Both are upper-bound calculations. No measured main-shape wall time, peak memory, complete-cohort unique-object count or complete evidence size was obtained here. A successful bound exceeding a cap means that the bound does not certify that cap; it is not a lower-bound failure proof.

There is, however, a source-proven repeated-validation cost: normal guarded public Journal operations discard the prior PoolView and freshly validate the evidence. Calls alone reread and hash before/output snapshot metadata quadratically in their count. Recommend the smaller transport correction **B, whole-epoch stream records**, first. It preserves current strict checks. The alternative **A, session-prefix reuse**, changes mutation-detection assumptions and should not be silently substituted. Neither correction grants rollout or proves all remaining caps.

## Source and derivation map

`SOURCE_PINS.json` records actual SHA256 and byte checks against the pinned E07 manifest/freeze and selected protocol sources. Source locations below refer to that immutable baseline:

| Source | Evidence used |
|---|---|
| E07 `engine.py:16–20,95–108,155–354,380–516` | Frozen schedule, calls, all branches, stage boundaries, every unit utility |
| E07 `numerics.py:204–279` | Full-state clone/edit behavior and seed/epoch batch generation |
| E07 `frozen_costs.py` | Model-work proxy and conditional conservative storage envelope |
| Trace `durability.py:374–379,570–640,655–713,997–1125` | PoolView lifetime, fresh metadata checks, progress, tail validation, loads |
| Trace `object_pool.py:38–67,700–838` | Limits, logical-array encoding, typed-content dedup, tail hashing |
| E07 `journal_reader.py:85–215,247–354` | Sealed exact inventory, raw-file residency, typed decoding and reference count |
| E07 `journal_bridge.py:20–123,394–460` | Raw reads, derived full permutations, memory/copy counters, engineering-only output |
| Trace `io_bounds.py:444–530` | 6,313-call correction and explicitly conditional future storage bounds |
| Development protocol and R1 addendum | Four seeds, three arms, full horizon, selection and all-unit obligations |

The helper `count_model.py` transcribes formulas; it does not import or simulate this code. `COUNT_RESULTS.json` is arithmetic output, not a run receipt. Independent review is retained in `INDEPENDENT_REVIEW.md`.

## Workload, exact conditional formulas

All counts in this section assume one complete, successful, failure-free cohort with four seeds, all three fitting arms, and all candidate/scratch unit utilities. Gates may fail scientifically; complete failure-free fits still receive all utility evaluation. There is no dropping unfavorable seeds, units, discarded branches or failed attempts.

The geometry is d=36, C=6, fitting n=3,102, gate g=662, development v=671; batch size 128 gives 24 full batches plus one 30-row tail. Each fit has 120 absolute epochs and 25 full checkpoints at 0,5,...,120. Thus 12 fits, 300 checkpoints, 8 utility models and 21 stages (12 fit + cohort + 8 utility) are exact. Scratch width equals the candidate selected width, not its last width.

For candidate seed s let A_s be its number of admitted contests, 0≤A_s≤6. Each refused opportunity still records a decision and trains its two ordinary epochs. Admission adds one proposal/norm, two physical copies, two extra train calls, two final gates and one selection beyond those ordinary calls. Hence

    N_candidate(s) = 268 + 6 + 8 A_s
    E_candidate(s) = 120 + 2 A_s
    G_candidate(s) = 25 + 2 A_s.

For screened event e, let g_e,d_e be the distinct legal growth/deletion alternatives after clamping/deduplication, m_e=g_e+d_e≤4, P_e=1[g_e>0], R_e=1[width>4], and u_e=1+1[m_e>0] (continuation plus at most one structural survivor). The ranking call occurs whenever width>4, even if no eligible deletion remains. Internal fallback cost is additional model proxy work, not an extra Journal call. Each event has

    7 + P_e + R_e + 3m_e + 2u_e calls,

replacing four ordinary calls for two epochs. Therefore

    N_screened = 268 + Σ_24 (3 + P_e + R_e + 3m_e + 2u_e) ≤ 772
    E_screened = 120 + Σ_24 (m_e + u_e − 1) ≤ 240
    G_screened = 25 + Σ_24 (m_e + u_e) ≤ 169.

These maxima are conservative; joint attainability of every worst case is not asserted. Scratch has exactly N=268, E=120 and G=25: initialization + 120 streams + 120 train calls + 25 checkpoints + restore/development + completion.

For each utility model of selected width h, all h physical deletions, immediate endpoints, two recovery epochs and recovered endpoints remain, together with a full-model continuation:

    N_utility(h) = 8 + 5h
    E_utility(h) = 2(1+h)
    development metric calls = 1+2h.

The candidate has only three growth opportunities, each adding at most four units, so every candidate selected width is ≤20. Let H be the sum of the eight candidate/scratch selected widths; matching implies H=2Σ_4 h_s≤160. The candidate/scratch bound is tighter than the generic maximum width 48, which still applies to screened states.

| Quantity | Formula | Conditional upper |
|---|---|---:|
| Fitting calls | Σ_s(N_candidate+N_screened+268) | 5,448 |
| Utility calls | 64+5H | 864 |
| All Journal calls | fitting + utilities + **one cohort completion call** | 6,313 |
| Training epoch calls | Σ_s(120+2A_s+E_screened+120)+16+2H | 2,304 |
| Completed Adam minibatches | 25 × epoch calls | 57,600 |
| Gate metric calls | 300+2ΣA_s+Σ_screened(m_e+u_e) | 924 |
| Development metric calls | 12+8+2H | 340 |

The old 6,312 subtotal omits the cohort receipt; trace `io_bounds.py` already adds it. There are 87 call slots below max_calls=6,400, and 11 stage slots below max_stages=32. Guards, source checks and independent readback consume real work even though they are not Journal model calls. More orchestration calls, retries or diagnostics invalidate the exact public-guard schedule below.

## Streams: appearances, semantic identity and physical deduplication

Every fit requests each absolute epoch stream once; alternatives reuse the same returned stream. Utilities each request epochs 120 and 121 once and reuse them for all units. Exact successful-cohort stream occurrences are

    L = 12×120 + 8×2 = 1,456;
    semantic (seed,epoch) keys K = 4×122 = 488;
    logical chunk references = 25L = 36,400.

Same seed/epoch generates identical ordered bytes across arms and utility models (`SeedSequence([seed,2,epoch])`), so the pool necessarily reuses equal dtype/shape/content objects. Thus U_stream≤25K=12,200. This is an upper bound after known semantic deduplication, not 12,200 mandatory physical objects. Different seed/epoch keys may still have equal chunks. Within one permutation the 24 full chunks are disjoint and distinct, and the final chunk has a different shape, proving 25 distinct stream objects for that epoch. We do not assert a stronger cohort-wide uniqueness lower bound from source alone. Cross-category array coincidences can also reduce total physical union size.

Exactly 8nL=36,132,096 stream payload bytes are passed through `tobytes` and encoded across occurrences. Unique retained stream bytes are at most 8nK=12,110,208. Total physical objects are the **union** of stream, state, proposal, metric and scalar identities; summing category sizes is only an upper bound when identities may overlap. The 8,192 object limit is not the number of physical files: all objects share a pack plus admission log.

The E07 bridge separately concatenates every stream occurrence and hashes the whole-epoch derived member. It therefore copies 36,132,096 bytes and retains at most 12,110,208 virtual full-epoch bytes (one entry per distinct whole-epoch hash). Those virtual bytes are in reader memory; they do not remove the original pool chunks. If exported to another normalized store, that store's bytes and hashes must be counted separately. They are not an invisible change to the original pack.

## States, witnesses and copies

At width h, P(h)=43h+6 parameters. A full state has four groups of four arrays (parameters, first/second moments, ages), plus IDs and birth indices: 18 typed arrays. Their raw payload is

    S_array(h)=32P(h)+16h=1,392h+192 bytes.

The cost proxy adds 16 bytes for two int64 scalar counters: S_proxy(h)=1,392h+208. Python integer/object overhead is not 16 bytes; that is a proxy convention. At h=48 arrays occupy 67,008 bytes and the proxy is 67,024; at h=20 these are 28,032 and 28,048.

Successful calls write exactly 2N before/output envelopes. Let s_i be the number of full-state appearances across both envelopes of call i, and a_i the additional typed array/scalar reference count. Then

    R = Σ_i (18s_i+a_i),
    E = Σ_i [Σ_state appearances S_array(h) + Σ_aux appearances nbytes].

The context has at most current+best+five alternatives; before and after give at most 14 appearances, and a shortlist value at most two more. Thus s_i≤16 is a coarse bound, not a measured count. At N=6,313 it permits 101,008 full-state appearances, 1,818,144 state reference slots and 6,768,344,064 bytes of state `tobytes` traffic before auxiliary arrays. Exceeding max_guard_references=1,048,576 with this loose bound is not a failure proof. Physical deduplication reduces unique retained bytes but not R or E. We leave auxiliary references explicit: a stream alone has 25, so a casual ≤8 auxiliary-array-per-call assertion is unsafe without joint context analysis.

Every checkpoint clones a complete state, including non-winning checkpoints. Counting semantic clone/edit operations gives

    300 checkpoints +12 restores +2ΣA_s
      +Σ_screened(1+m_e) +8+H ≤1,008.

This is neither the number of distinct retained states nor the allocator's copy total. Growth/removal internally clone, concatenate or slice arrays; decoding Journal.load creates detached arrays for every logical occurrence; initialization, validation temporaries, proposal matrices and metric vectors add allocations. Equal state aliases still encode repeatedly. Exact physical-copy bytes require recording each allocation path and lifetime, not multiplying the number of accepted models by final width.

E07's added witnesses were independently recalculated: raw unique bytes ≤1,795,452; encoded bytes ≤1,803,504; typed objects ≤612; logical references 624; added output JSON ≤94,728 bytes; retained request labels ≤70,636; admission log ≤379,740; combined conditional retained delta ≤2,340,556. Request labels appear in three successful zero-progress intent writes, so their cumulative write contribution is ≤211,908 bytes. The delta is not the total evidence footprint. Signed-int64 offset/sequence and source metadata assumptions from E07 remain necessary. No extra numerical forward/reduction/RNG/Adam work is introduced by retaining these already computed witnesses, but copying/hashing/serialization is real work.

## Strict guards, cumulative I/O and final readback

Under the normal successful single-live-Journal schedule, engine methods add 120 strict guards beyond the N calls: 72 from fit guard/status/prefix/begin/end/finish, 4 scratch loads, 16 cohort certification operations, and 28 utility operations. Journal initialization and one enrollment add two. Thus G=N+122≤6,435. External preflight, reopen, diagnostic loads and extra guards must be added separately.

Let B_g be current pack bytes at strict guard g, E the logical bytes encoded above, and ΔB_i the newly admitted bytes of call i. With no failures or extra pool operations, **raw typed payload hashing** is

    H_raw = Σ_g B_g + E + 2Σ_i ΔB_i.

The two tail hashes come from pre-receipt and close validation; entry watermarks deliberately do not advance. Add typed headers/domain bytes, admission log hashes, metadata, sources and seal hashes to obtain total hashing. Pack disk-read bytes include the strict reads and both tail reads; encode hashing reads live memory. These are different counters.

For before/output sizes q_j=b_j+o_j, calls alone read/hash their snapshot metadata

    I_snapshot = Σ_(j=1..N) (N−j+1) q_j.

Each new pair is checked once at close and once at every later call entry. The number of `_verify_bundle` invocations is exactly N(N+1), up to 39,860,282 at the call upper bound. Every extra public guard adds the current prefix's q_j sum. A cached parsed summary avoids repeated schema parsing; it does not avoid fresh metadata reading/hashing or reference validation. Registry/intents/receipts/stages/control/source reads are additional.

The arithmetic 6,400×96 MiB=600 GiB is a full-pack-at-every-guard ceiling illustration. Using the actual guard upper gives 603.28125 GiB for that pack component alone. Neither is a lower bound, elapsed time, or measured total I/O. Smaller prefixes reduce this component; other reads increase total I/O. No throughput is assumed.

Each completed minibatch progress callback rewrites its intent and rereads/hashes all enrolled sources. Thus Q=25E_train such callbacks (≤57,600) add at least Q×S_src source bytes, plus fixed entry/before/after/close source checks. Terminal receipts stop their I/O counters before their own write/close checks; the completion counter also excludes later independent validation. An outside final observation is required to close the accounting gap.

The sealed E07 reader is a separate cost center: `FrozenFiles` reads and holds all inventoried raw files, hashing each once; `Pool` hashes every typed payload again. Bridge member access slices bytes in memory rather than invoking fresh Journal.load guards. It also reparses metadata, deep-copies reference trees, validates arrays and reconstructs permutations. Baseline raw residency is F_sealed plus virtual stream bytes, before Python object trees, array views/copies and NumPy allocations. The default reader max_bytes=32 MiB bounds input raw bytes, not RSS, and differs from the 96 MiB pool and 256 MiB Journal defaults. No RSS bound follows merely from those byte limits.

## Retained, allocated and written bytes

Exact current retained logical file bytes are

    F = B_pack + L_admissions + Σ_i(b_i+o_i+intent_i+receipt_i)
        + stage files + registry/plan/identity/completion + failure/partial files.

Filesystem allocation is separately Σ st_blocks×512 (plus unreported filesystem overhead); transient atomic replacement files, process logs and supervisor outputs also require reservation. Cumulative written bytes sum every progress intent rewrite, registry rewrite, temporary write and final output, rather than just current file lengths. Peak live memory is the maximum sum of simultaneously live model, pool, source, serialization, detached decode, bridge and reader allocations; neither F nor E equals RSS.

Quota assessment must cover max_objects=8,192, max_blob_bytes=96 MiB, max_admission_bytes=16 MiB, max_guard_references=1,048,576, per-tree/member/depth limits, Journal aggregate storage/deadline, reader raw bytes/files, process RSS and outside output. Loose 16 GiB storage envelopes in earlier source are conditional proposals, not resource grants. The 300-second/256-MiB make_journal defaults are software defaults, not measured cohort requirements or coordinator approval.

The protocol separately proposes 200 billion fitting/selection proxy units and 20 billion unit-diagnostic proxy units, 300 seconds per fit, 30 minutes per approved batch, at most two compute threads and 1 GiB new artifacts. These remain requests, not grants or observed costs. The model ledger is the sum of frozen per-call actual charges plus all prior/partial attempts; candidate reservations additionally enforce the 115% fixed-width-16 total and 15% extra-work rules. Storage packing does not relax these. Real resource accounting must add analysis, instrumentation, source checks, transport, validation, final readback and supervisor work separately; it must not relabel those costs as free because the historical proxy omits them.

## Refusal, partial work and prior attempts

Candidate non-admission is an ordinary retained decision; its two continuation epochs still count. Screened discarded branches retain their first-epoch state, midpoint witnesses and work; all attempted branches precede selection. A budget refusal before an operation invokes no model function, but still consumes guard/admission work and may leave a blocking record.

If failure occurs after k closed calls, use the actual closed prefix, the open-call reservation r, monotone completed lower bound l and unknown residual upper r−l. The model-work interval is [Σclosed actual+l, Σclosed actual+r] unless stronger evidence exists. Real wall/I/O/copies may occur before progress and are not bounded by l. Retain the open intent, partial dump or its failed write, pool tails/orphans, original exception, stage failure, observer logs and cleanup outcome. Failed preservation must remain a blocker, not become an accepted empty attempt.

Across attempts a, all totals sum over a, including abandoned or incomplete roots. Without an admitted maximum number of attempts and per-attempt envelope, there is no finite global total derived from the successful-cohort count. No implicit retry, seed replacement, deletion of failed roots or reset of previous work is allowed. Partial progress cannot launch a selected subset of utility work or become a scientific result. A future one-use engineering measurement must be registered before launch, bounded through final readback and reap, and retain its failures.

## What would resolve the remaining uncertainty

The immediate quantitative discriminator is a separately admitted **storage-only lineage census** under the prospective codec: enumerate all 488 stream identities and prescribed complete branch/checkpoint/utility object lineages with labeled synthetic bytes, recording both deduplicating and deliberately unique state cases. A stream-only census establishes its actual contribution; it cannot settle state uniqueness, final quality or numerical runtime. A conservative complete all-new fixture can certify storage if it fits; if it does not, actual failure is still not proved. Tighten the lineage envelope or make a justified prospective cap request before a full cohort.

Record per-prefix physical objects/bytes, logical references, metadata/file allocation, full guards and byte-hash/read counters; include final standalone reader and peak RSS. Measure guard service time as a function of prefix size on this machine, with wall/CPU/fsync/source costs separated. A tiny or fake TRACE01 sample cannot extrapolate all model costs. Actual model runtime remains unknown until the owner supplies the corrected, bounded numerical-smoke driver and independent admission; do not insert real-data work into the storage census.

`PATCH_PLAN.md` specifies the two versioned alternatives, exact before/after formulas, future acceptance tests and stop conditions. This review establishes no scientific advantage, original formal proof, successful cohort, or execution authority. Both global research and full-formal-coverage gates remain unmet.
