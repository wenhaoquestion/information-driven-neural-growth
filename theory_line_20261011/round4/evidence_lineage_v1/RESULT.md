# Complete E07 evidence-lineage envelope

Task R04-T-EVIDENCE-LINEAGE01. Source-only result, one successful complete cohort in one Journal/pool. No model run, NumPy/target import, test, fake Journal, payload read, execution certificate or formal proof credit. The prior feasibility review and its950.94393491745-second charge remain immutable.

## Decision

The loose whole-journal reference obstruction is removed for the pinned success grammar: **902,472 old-codec references, or867,528 whole-epoch-codec references**, both below1,048,576. These are sound upper bounds, not actual counts.

A different obstruction is now proved: the sealed reader's **default32 MiB cumulative input cap cannot accept a complete cohort**, even after the proposed stream packing. Required state-reference JSON alone is at least34,634,304 bytes, exceeding32 MiB by1,079,872 before auxiliary references, array data, logs or any other metadata. This is a lower-bound failure proof for that particular reader limit, not a claim that the entire experiment is intrinsically infeasible.

Default physical-object, pack and admission-log caps remain **uncertified**, not proved inevitably violated. Our complete conservative whole-epoch envelopes are44,851 objects,151,303,276 raw pack bytes and28,166,428 admission-log bytes. They exceed current8,192/96 MiB/16 MiB limits as upper bounds. A source-derived prospective cap vector and conditional storage envelope are given below, but runtime, RSS, failure preservation and final driver reconciliation remain prerequisites. Tiny separately admitted smoke work need not wait for this full-cohort analysis.

## Exact formulas versus conservative maxima

`CALL_LINEAGE.md` gives every before/output context, auxiliary type, selection timing and field-version rule. `lineage_counts.py` independently evaluates the integer formulas and tagged-JSON lengths; it neither calls owner helpers nor constructs a Journal. `COUNTS.json` is arithmetic output, not an execution receipt. The only enumeration contains the small local relaxed(g,d,R) alternatives, bounded by3×3×2 possibilities. There is no search over numerical states or exponential outcome histories.

Let A_s be candidate admitted contests, and(g_e,d_e,P_e,R_e,u_e) the screened event quantities defined in the lineage table. Let H be the total selected width across all eight candidate/scratch utility models. Then5≤candidate selected width≤20 and40≤H≤160. The exact successful-cohort expressions are

    S = Σ_4[(1116+75A_s) + 1092 + Σ_24(S_event−16) + 1092]
        +31H+248,
    R(q) = 18S +1456q +648+4Σ_4 A_s
           +Σ_all screened(P+3R_e+m+2u)+8+2H.

The648 is12×54 non-event fitting auxiliary occurrences; q=25 or1. The separate R_e symbol denotes a ranking-call indicator; R(q) denotes total references. No logical reference is removed merely because its byte contents match another leaf.

The first screened event has zero eligible deletions: clock1−birth0<probation2. This reduces the per-screened-fit call/epoch bounds from772/240 to766/238, with first event177 state appearances rather than311. Combining exact formulas with conservative branch and width maxima yields:

| Quantity | Successful-cohort upper |
|---|---:|
| Candidate state appearances per fit | 1,566 |
| Screened state appearances per fit | 8,038 |
| Scratch state appearances, exact | 1,092 |
| All utility state appearances | 5,208 |
| Total full-state appearances | 47,992 |
| State reference slots | 863,856 |
| Auxiliary references excluding streams | 2,216 |
| Old stream references | 36,400 |
| Whole-epoch stream references | 1,456 |
| Total old/new references | 902,472 /867,528 |
| Journal calls, including cohort | 6,289 |
| Training epoch calls / minibatches | 2,296 /57,400 |
| Gate/development metric calls | 916 /340 |
| Normal strict guards | N+122≤6,411 |
| Semantic clone/edit operations | 1,000 |
| Published structural edits | 560 |

This improves accepted earlier conservative bounds without changing a scientific protocol. The later screened branch-count maximum is structurally compatible with repeatedly choosing continuation at width8; maximum width48 and two growth alternatives are incompatible. The helper deliberately overbounds weighted bytes by combining separate positive maxima. It does not claim an attained global maximum, proxy-budget admission, or actual numerical selection. Exact physical maximization would additionally need deletion-ID/birth histories, checkpoint winners, fallback flags, trained values and byte equalities; those unresolved dimensions are explicit rather than guessed.

## Why default readback must fail

Each fitting arm has at least the baseline1,092 state appearances; screened events only increase this, and candidate's six decisions add24. Each utility model has at least selected width5, hence at least31×5+31=186 appearances. Thus

    S_min =12×1092+4×24+8×186=14,688,
    R_state_min=18S_min=264,384.

The smallest possible state-array reference node under the pinned Pool v2 canonical grammar is131 ASCII bytes, for a one-dimensional four-element8-byte array with a64-character hash. The dtype strings `<f8`/`<i8` contain three characters. All actual state leaves have at least this length; commas, state keys, scalar counters and enclosing containers are additional.

Therefore before/output files alone contain at least264,384×131=34,634,304 bytes. `FrozenFiles` sums actual file sizes before admitting them under its default33,554,432-byte cap. It cannot finish reading this complete cohort. Content dedup only shrinks the pack; reference nodes remain repeated in JSON. Both codecs leave these state nodes intact. A caller may prospectively set a larger reader `max_bytes`; using40 MiB merely clears this necessary lower bound and does not certify the full upper envelope or RSS.

## Physical object and raw-byte envelope

State arrays occupy S_array(h)=1392h+192 bytes. Python scalar counters are metadata; the old+16-byte scalar proxy is not Python memory measurement. Clones/checkpoints/restores preserve all typed contents. Training changes at most16 fields; edits change at most14 and preserve four output-bias blocks. Initialization has at most11 distinct typed objects and1032h+96 raw union bytes, not18 physically new arrays. Candidate/screened initialization equality gives at most eight distinct(seed,width) keys.

Using I≤8, T≤2296 and J≤560, and replacing age[c]'s I+T hypothetical versions by its at most123 step-indexed versions:

    U_state≤10I+15T+14J+123=42,483.

For raw bytes, apply the same subtraction **before maximizing**, preserving nonnegative coefficients:

    B_state≤Σ_keys(1032h+48)
       +Σ_epochs(1376h+144)+Σ_edits1392h_target+123×48
       ≤129,899,408.

Candidate/scratch states use h≤20; screened uses h≤48. Utility continuations use h≤20 and deleted models h−1≤19. The candidate and screened initialization keys at width8 are counted once per seed. This accounts for every saved checkpoint, branch and selected state, although many appearances point to the same field versions.

The auxiliary physical union is bounded by:

| Auxiliary category | Potentially new typed objects | Raw upper bytes formula |
|---|---:|---|
| All gate losses | 916 | 916×8g |
| Checkpoint correctness | 300 | 300g |
| Development losses | 340 | 340×8v |
| Development correctness | 12 | 12v |
| Candidate proposal/norm outputs | 24 | 24×192 |
| Screened proposal outputs | 96 | 96×240 |
| Ranking base arrays and tolerance scalars | 192 | 96×(8n+8) |
| Total excluding streams | 1,880 | 9,293,660 |

Selector/shortlist losses, fit-terminal development arrays and terminal tolerance values are repeats of these contents. SVD singular values are Python lists, not retained ndarray objects. Ranking fallback deleted states/losses/deltas are transient internal allocations on success, not separate Journal state outputs; their work is still charged by the frozen model-cost functions.

The same semantic streams appear across arms/utilities. Whole-epoch stream objects≤488 and raw bytes≤12,110,208. Hence U_total≤44,851 and B_pack≤151,303,276. Old chunks instead permit56,563 total objects, with the same raw upper. Actual whole-epoch raw bytes can exceed actual chunk raw bytes when partial chunks share across distinct permutations. These are union upper bounds; cross-category equality can reduce them further.

The open/close typed-admission grammar needs at most628 bytes per object under the deliberately conservative signed-int64 sequence/offset and overlarge two-dimensional header used by the helper. It gives28,166,428 bytes for whole epochs or35,521,564 for chunks. No per-object filesystem file is created: typed objects live in a pack and admission log.

## Metadata envelope and its premises

The helper computes tagged-tree lengths without array payloads. It uses the source's exact field/key/container structure, replaces state/reference children by separately charged lengths, and upperbounds finite float text, integer atoms and fixed ASCII names. Source-fixed operation names≤80/category≤48, steps≤3050, next IDs≤128,25 history entries,24 events and at most765 operation entries suffice. Candidate terminal lists are smaller than the screened list used for the bound.

Important bounds are:

| Component | Bytes |
|---|---:|
| One full-state tree, width20/48 | 2,725 /2,733 |
| Ordinary fit-call non-state/non-array metadata, before+output | 5,776 |
| Fit-completion non-state/non-array metadata | 375,683 |
| Utility-call non-state/non-array metadata | 10,169 |
| All before/output JSON, whole-epoch codec | 176,093,338 |
| All before/output JSON, old chunks | 180,880,666 |
| Conservative maximum single output | 381,978 |

The per-output bound stays below512 KiB. It overcounts in places, including null alternatives and unused maximum terminal fields, so the difference between old/new upper bounds is not an exact realized saving. The prior codec-specific4,609,696-byte subtree reduction remains a separate exact schema calculation.

Per-snapshot member pressure is also small: a screened shortlist output has at most nine state appearances plus one loss,163 array references; before contexts have at most126. A fit-completion output has one state, two development arrays and at most24 tolerance scalars,44 references. These are well below4096. The fixed trees are shallow; the largest source list is the operations list. Depth and node quotas must still be checked against the final emitter, especially if metadata is added during E08 reconciliation.

For non-snapshot call records, a conservative **conditional** envelope uses4 KiB per closed intent and32 KiB per receipt, assuming each request≤1024 ASCII bytes, each of two I/O maps≤64 keys and its integer counter text≤256 bits. The source's fixed request fields and counter dictionaries fit these premises; the future census must verify them instead of inheriting an unbounded custom request or observer record. Plan/source/config paths retain their existing individual quotas.

Adding21 pairs of stage records, bounded root metadata/indices and one8 MiB atomic-file overlap yields a49,283,072-byte global/stage envelope. With pack, admission log, snapshots and per-call records, the whole-epoch **successful retained/atomic-overlap file upper is636,683,810 bytes**. This conditional envelope excludes failed-attempt roots, driver logs, manifests, external observations, final normalized exports, filesystem allocation overhead and reader RSS. Those cannot be silently included in a1 GiB claim.

## Transient work, loads and repeated validation

The tightened raw serialization/encode-hash envelope is2,645,111,024 bytes:2,598,468,096 state bytes plus46,642,928 auxiliary bytes. Physical dedup does not remove this work. The whole-epoch adapter adds36,132,096 bytes of concatenation copies across1,456 stream calls; the bridge's eventual join removal is not subtracted before implementation measurement.

Source-visible semantic state copies are at most1,000, but that count is not total copied bytes. Exact clone/checkpoint/restore raw copies cost S_array(h). Growth first deep-copies S_array(h), then allocates/concatenates12 expanded w/b/v blocks plus IDs/born; removal deep-copies S_array(h), creates indexed slices and explicit copies for12 blocks, then slices IDs/born. For target width h', the expanded/edit field raw footprint is1392h'; removal's12 explicit double slice/copy blocks alone involve2×1376h', plus16h' IDs/birth data. Extra zero fills, masks, RNG, library scratch and source validation are additional allocation/work. Do not interpret these source-visible sums as a measured peak or an exact NumPy allocator audit.

There are24 complete-fit loads (four scratch matching,12 cohort certification, eight utility initialization), plus one cohort scalar-record load. Decoding detaches every referenced array occurrence. The loaded selected state and development loss/correctness arrays are additional runtime copies, with screened rank scalar metadata where applicable. These loads append no new persisted references. Fallback ranking may perform Σ f_e×eligible_e further internal physical deletions and evaluations, bounded by96×48 such deletions; those temporary states do not become successful pool objects merely because they were allocated.

Strict guards remain N+122≤6,411. Raw typed-payload hashing still has the exact successful-run decomposition Σ_g B_g+E+2Σ_iΔB_i, plus headers, logs, source and metadata hashing. Calls alone perform N(N+1) snapshot checks. Packing and tighter accounting do not turn these costs into free work or establish wall-time feasibility. Final sealed readback holds raw files, decoded metadata and bridge virtual/permutation data; peak RSS can greatly exceed raw-file bytes and remains unmeasured.

## Failure and partial-attempt reserve

The successful formulas cannot be applied to a failed root as if its tail disappeared. Preserve every closed prefix, open intent, partial state, torn pack/log tail, temporary file, failure marker and failed preservation outcome. Charge the completed lower bound plus the unknown reserved residual, as well as real I/O/cleanup work. Each independent attempt/root adds its own costs; no cross-root dedup is assumed. There is no unlimited retry allowance.

For one primary failure followed by the engine's bounded call/stage handlers, a conservative **reference reserve** is four full4096-member snapshot allowances (before, output and up to two preservation snapshots),16,384 additional slots. Adding that entire allowance to the successful upper remains below the current cap:883,912 slots for the new codec. This is intentionally redundant and does not promise that every preservation write succeeds. The actual handler may be blocked by poison, STOP, OOM, space or serialization error; it must preserve the original unresolved evidence and reject acceptance.

Raw failure preservation needs an independently checked reserve. In the pinned numerical exception paths, retained extras arise from copy/grow/remove and fallback annotations; a bare finite-value failure in forward/Adam does not attach all temporary activation matrices. The context has at most seven full states; fallback may add old/partial deleted states, copied fragments and at most base/loss/delta vectors. A prospective8 MiB raw-tail reserve is comfortably larger than the source-visible small-state/vector cases, but its **complete exception-path proof, object-count counterpart and fault-hook exclusion are outstanding census prerequisites**, not certified by the successful object formula. Do not claim an exact all-failure footprint from the physical-state success count.

Similarly reserve marker/partial/atomic-write and outside-log bytes before launch. A suggested64 MiB total failure/closure allowance is a planning allocation to be reconciled against a concrete driver, not a derived guarantee against arbitrary error strings or fault hooks. Quotas may prevent full preservation under actual disk/OOM failure; retain what exists and mark the root incomplete. Do not erase failed evidence to meet a success envelope.

## Prospective resource decision

A usable candidate for **source review and a separately admitted storage census** is:65,536 objects;192 MiB pack;32 MiB admission log; existing1,048,576 references and512 KiB per snapshot;1 GiB aggregate Journal/reader raw-file ceiling. The successful derived bounds fit that vector. The log/object/failure allowances must be recalculated together if the census adds metadata or captures different exceptional paths. A1 GiB file ceiling is not1 GiB RSS, an approved allocation, or a promise that runtime fits the existing deadline.

The proven necessary amendment is the reader default. Object/pack/log increases are conservative proposals supported by upper envelopes, not proof that their old limits fail on the actual trajectory. No cap may be increased retroactively after a run hits it. Full driver/observer/log/failure readback accounting and actual RSS/wall measurements are needed before selecting final limits. `CENSUS_SPEC.md` makes that next action concrete while preserving the frozen scientific schedule, costs, thresholds, all units and strict validation.

## Frozen E08 reconciliation

E08 became stably frozen during this review. The relevant manifest/freeze/bridge/config/source-delta pins were rechecked; see SOURCE_PINS.json and E08_RECONCILIATION.md. Its full-cohort engine, numerics, reader, durability and pool remain pinned to the same sources. Added configuration checks and explicit engineering-fragment restrictions create no additional Journal state/reference calls, so the present conditional full-cohort envelope is unchanged. Whole-epoch packing remains deferred; all new-codec numbers here remain prospective.

The E08 tiny numerical plan is a separate51-call,102-snapshot,18-training-epoch engineering scope with d=2 and n=4. Those are planned counts, not observed results. Its startup/supervisor/observer/audit overhead is outside the present Journal file envelope. This package neither admits that smoke nor blocks its separate review.
