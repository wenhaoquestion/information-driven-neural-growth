# Reachable payload census

## Numerical state and lineage

`numerics.py` constructor returns `{p,m,v,age,ids,born,step,next_id}`. Each of the four groups has `{w,b,v,c}` with shapes `(5,h)`, `(h,)`, `(h,6)`, `(6,)`. Parameters and two moment groups use float64; ages use int64. IDs and birth clocks are int64 vectors of length h. There are **18 arrays**, **25 typed nodes**, and

`B(h) = 4 * 8 * (12h + 6) + 2 * 8h = 400h + 192` raw bytes.

Thus B(20)=8,192 and B(48)=19,392. The largest individual state array is 2,304 bytes. The fixture's six input/label arrays total 288 raw bytes, but the engine persists only their fixture description and digest, not the arrays themselves.

Candidate starts at width 8; only three growth opportunities add four units, so width and next ID are at most 20, IDs at most 19, and births belong to {0,4,12,20}. At most three deletions give minimum width 5. Scratch starts at the candidate's selected width, with initial IDs and birth zero. Screened width lies in [4,48]; at most 24 opportunities adding five give next ID at most 128 and IDs at most 127. Fitting step/ages are at most 120. Utility starts from selected epoch E and executes two updates per cloned trajectory, so step/ages are at most E+2 <= 122. Absolute recovery stream epochs 120/121 do not reset model ages.

## Typed values returned by numerical calls

| Source operation | Returned payload | Persisted typed values |
|---|---|---:|
| `batches` | One-element list containing an int64 permutation of two indices | 1 x 16 bytes; at most two distinct permutations over all calls |
| `train_epoch` | Tuple `(updates, clipped)` of Python integers | None; modifies the state arrays |
| `proposal` | Tuple of float64 `(k,6)` matrix and six-field metadata | 1 x 48k bytes, k<=4 candidate / <=5 screened |
| `outgoing_norms` | float64 vector `(h,)` | 1, candidate h<=20 |
| `gate` | `{losses,ce}` | 1 x float64 `(2,)`, 16 bytes |
| `shared_metrics` | Gate fields plus accuracy | 1 x float64 `(2,)`, 16 bytes |
| `rank_cached` | Scores list of `(score,index,ID)`, baseline losses, eight-field metadata | Baseline float64 `(2,)` plus possible float64 scalar tolerance, shape `()` |
| paired/penalized selector | Existing winning ten-field row | Existing row state and gate losses; no new loss object |
| screening shortlist | Continuation row and at most one structural row | Up to two states and one existing gate-loss vector |

Proposal metadata contains five singular values, scale, 64-character matrix digest, randomized/QR booleans, and event clock. Rank metadata contains event, width, eligible, path, fallback, tolerance, minimum adjacent gap (float or null), and unit chunk size. Tolerance may be a native float or a NumPy float64 typed scalar. Each of at most24 ranking returns and24 corresponding terminal event entries contributes one possible scalar reference; no other successful persisted NumPy scalar was found in the independent audit. Successful fallback's deleted states, logits, and activation matrices are local and are not returned or retained by the journal. Checkpoint evaluation losses are likewise local; its persisted record stores scalars/digest and the checkpoint state.

## Context and terminal trees

Fitting context is exactly `{current,best,alternatives}`. It contains no history, event list, or operation ledger. Each `Fitter.copy` appends its returned state to alternatives; the same state can therefore be serialized once in the return value and again through context. Candidate has at most two alternatives; screened at most five. Cloning still creates separate logical references, even where the typed pool reuses equal content.

The maximum screened output tree occurs at shortlist: seven context states plus two returned rows and one loss vector, or 163 array references. Nine width-48 states are a safe independent overestimate, not a simultaneously attainable claim: creation of both growth alternatives requires current h<=43. The actual sum of widths is at most `8h + best_width + 9 <= 401`, giving at most 162,144 raw bytes including the loss vector. Candidate's five-state sum is at most 99 (40,560 raw bytes). Utility removal has widths h,h,h-1,h-1 (31,968 bytes at h=20).

Fitting terminal returns selected state, one development loss vector, 25 checkpoint-history records, events, operations, work/selection/fixture metadata. History has seven scalar fields. Candidate events number at most six (12 fields on refusal, 14 on admission); screened events at most 24 (scalar fields, at most two survivor orders, and rank metadata or null). Operations have four scalar/string fields and number at most 321/771/267 for candidate/screened/scratch. The terminal itself is not yet in that ledger. Candidate and scratch terminals each have **19 typed references**. Screened terminal additionally retains at most24 tolerance scalars through its event list: **25 auxiliary and43 total typed references**.

Utility context is `{selected,continuation,deleted,endpoints}`. Endpoints contain at most h pairs of scalar CEs; the old deleted state is replaced, not accumulated. The returned unit table has at most h rows `{id,born,immediate_delta,recovered_delta}` and no state per row. The terminal context still has at most three states. Restored fitting history/events are local and are not embedded in utility context.

## Per-call logical states

Each pair below is `(before states, output states)`; `+A` denotes the number of nonstate output typed references. Output state counts include returned values and context aliases.

| Position | Pair and auxiliary refs |
|---|---|
| Initialization | (0,2) |
| Initial / later checkpoint | (1,3) / (2,3) |
| Ordinary stream / training | (2,2)+1 / (2,2) |
| Candidate decision | (2,2) |
| Candidate proposal or norms | (2,2)+1 |
| Challenger / continuation copy | (2,4) / (3,5) |
| Candidate contest stream / training / gate | (4,4)+1 / (4,4) / (4,4)+1 |
| Candidate selector | (4,5)+1 |
| Screened decision / continuation copy | (2,2) / (2,4) |
| Screened proposal | (3,3)+1 |
| First / second growth copy | (3,5) / (4,6) |
| Screened ranking after growth | (5,5)+2 |
| First / second deletion copy | (5,7) / (6,8) |
| Screened stream / training / gate | (7,7)+1 / (7,7) / (7,7)+1 |
| Screened shortlist / selector | (7,9)+1 / (7,8)+1 |
| Fit restore / terminal | (2,3)+1 / (0,1)+1 candidate/scratch or +25 screened |
| Two utility streams | Each (1,1)+1 |
| Utility continuation copy / two training calls | (1,3) / each (2,2) |
| Utility continuation development | (2,2)+1 |
| First / subsequent unit removal | (2,4) / (3,4) |
| Unit immediate or recovered metric | (3,3)+1 |
| Unit recovery training, bookkeeping, terminal | (3,3) |

These maximum-position rows overapproximate missing/illegal branches by their larger legal alternatives. Refusal cannot create more retained state than admission.

## Whole-procedure aggregation

Every fit has 28 common calls: init, 25 checkpoints at 0,5,...,120, restore, and terminal. Candidate's six event blocks cost five calls on refusal or thirteen on admission, so its call count is `274 + 8a <= 322`. Screened has at most 25 calls at each of 24 events, plus 72 ordinary training epochs with stream/train pairs: 772 total. Scratch has `120*2+28=268`. Each utility has `5h+8 <=108` calls. The internal fitting certificate adds one.

| Procedure | Calls | Full-state occurrences | Auxiliary refs | Logical refs |
|---|---:|---:|---:|---:|
| Candidate | 322 | 1,566 | 146 | 28,334 |
| Screened | 772 | 8,172 | 410 | 147,506 |
| Scratch | 268 | 1,092 | 122 | 19,778 |
| Candidate utility, h<=20 | 108 | 651 | 43 | 11,761 |
| Scratch utility, h<=20 | 108 | 651 | 43 | 11,761 |
| Cohort certificate | 1 | 0 | 0 | 0 |
| Total | **1,579** | **12,132** | **764** | **219,140** |

For one utility, states=`31(h+1)`, auxiliary refs=`3+2h`, and logical refs=`561+560h`. `Journal.complete` writes metadata but is not another numerical call. `progress` rewrites an intent only; it does not create a fresh full-state snapshot.

## Distinct objects and raw bytes

A state clone, best checkpoint copy, or restore copy changes allocation but not dtype/shape/content. No new pool object is charged solely for these operations. A ranking tolerance is unchanged between its rank return and terminal event occurrence, so those two references need at most one object. Different events may produce different typed scalar bytes; no cross-event equality is assumed. Training changes at most 16 group arrays and leaves IDs/births unchanged, with raw bytes at most `384h+192` per update. Structural growth/removal changes at most 14 arrays; each group's six-element `c` array is copied exactly, so new raw bytes are at most `400 * target_width`. This is byte equality guaranteed by source, not favorable numerical equality. Extra coincidental equality can only reduce storage.

There are at most 576 update calls (132 candidate, 240 screened, 120 scratch, 84 utility), and 142 structural copies (6 candidate, 96 screened, 40 utility). Successful terminal/selectors reuse their gate/development loss arrays. There are **241** potentially distinct retained loss arrays: three restores, twelve candidate gates, 144 screened gates, 82 utility evaluations. The 75 checkpoint losses are evaluated locally and excluded from the retained-object count.

| Source of potentially new typed content | Object bound | Raw-byte expression |
|---|---:|---|
| Candidate training | 132*16 | 132*(384*20+192) |
| Screened training | 240*16 | 240*(384*48+192) |
| Scratch training | 120*16 | 120*(384*20+192) |
| Utility training | 84*16 | 84*(384*20+192) |
| Candidate structural | 6*14 | 6*400*20 |
| Screened structural | 96*14 | 96*400*48 |
| Utility removals | 40*14 | 40*400*19 |
| Three initial states | 3*18 | 2*B(8)+B(20) |
| Proposals | 27 | 3*48*4+24*48*5 |
| Candidate norms | 3 | 3*8*20 |
| Screened rank baselines | 24 | 24*16 |
| Screened tolerance scalars | 24 | 24*8 |
| Retained losses | 241 | 241*16 |
| Two-element permutations | 2 | 2*16 |
| Total | **11,579** | **9,336,208 bytes** |

This intentionally allows every unguaranteed new array to be distinct. It does not infer any numerical trajectory, selected epoch, fit quality, or actual quota exhaustion.
