# R04-E03 resource reservation derivation

This is a source/shape reservation for the **unchanged contingent future cohort**, not approval to execute it and not a prediction of its realized work. Constants are defined by `Costs`, version `R04-E03-checked-operations-v1`, and emitted in the coordinated test receipt `AMENDED_SCALAR64.json`. No numerical or scalar batch was independently run by this cost subtask; root coordinates the one batch and its measured resource ledger.

There are exactly four screened fits, four candidate fits and four fresh scratch fits at the candidate-selected width. Candidate starts at width8 and has at most three grow4 events, so every candidate state/challenger and matched scratch is at most width20. Screened may reach width48. Failed/partial calls retain their outstanding reservation; there is no automatic retry or extra seed.

Let E be a whole checked epoch (including entry validation), U the shared epoch stream, Q a checked checkpoint, O the selected-state restore/development call, I initialization/input validation, Bmax the conservative construction bound for any source/destination widths up to its argument, L a final checked gate, Pg a checked proposal, Rc cached rank, Rf complete fallback, T opportunity metadata/budget work, Fs full screened selector, and Ss screened shortlist sorting. `copy_bound(H)` deliberately includes both source/destination validation, even though the same-width `clone` path only needs source validation; using `copy_state(H,H)` as the bound for every edit would omit work.

For the source q=1 screened arm, an intentionally conservative width48 envelope for one five-epoch block is:

`10 E(48) + 5 Bmax(48) + Pg(48,5)`

`+ Rc(48,48) + Rf(48,48) + 6 L(48) + Fs(2) + Ss(4) + T(48)`.

Ten epoch-equivalents consist of three ordinary epochs, first refit for all five possible branches, and second refit for two survivors. Five constructions cover continuation, two growth amounts and two deletion amounts. Six gates cover four structural midpoints and two finals. The shape envelope permits mutually incompatible maxima together deliberately: a full-width parent cannot actually grow further, but using max-width arithmetic with maximal proposal/branch counts bounds all legal lower-width events. Cached work and full fallback are summed at **every** one of 24 events; no presumed rarity of fallback enters the bound.

One screened fit is bounded by initialization at width8, 120 shared streams, 24 such blocks, 25 checkpoints at width48, and output at width48. Candidate fits use their causally enforced full-fit cap `floor(115*fixed(16)/100)` under the final common checked formula; scratch uses `fixed(20)`. Therefore the entire twelve-fit request is bounded by

`4*screened_fit_bound() + 4*candidate_fit_bound() + 4*fixed(20)`.

The requested ceiling is 200,000,000,000 declared fitting/selection units. Executable `cohort_bounds()` must compare the expression to that ceiling and return a concrete request-needed flag if it exceeds it; the implementation must not silently narrow the science or omit guarded operations to force a pass.

The root-coordinated unit receipt `check_runs/attempt_1791875988662826000/AMENDED_SCALAR64.json` (SHA256 `5f1658cd99e2d8b82873a80688875a7b121167e2f061e2ff1e443c651d261b05`) emitted:

| Quantity | Declared proxy upper/cap |
|---|---:|
| One screened fit, including full ranking fallback at every event | 29,898,058,047 |
| One candidate fit, checked fixed16-based cap | 2,274,498,564 |
| One matched-scratch fit, maximum width20 | 2,446,746,411 |
| **All12 fits** | **138,477,212,088** |
| Requested fitting ceiling | 200,000,000,000 |

This source envelope fits the requested arithmetic ceiling; it supplies no fit execution approval and no wall-time guarantee.

For each width-h utility model, the canonical selected-state receipt load is I/O. The numerical branch structure has one common continuation clone, two shared streams, two continuation epochs and its CE-only development endpoint, plus h physical deletions each followed by immediate CE-only development, two recovery epochs and a second CE-only development endpoint. There is no new baseline evaluation because the source state and its completed-fit development receipt are bound together. Endpoint subtraction/finite checks and the fixed record/reservation bookkeeping are charged by `utility_bookkeeping(h)=16h+64`. Extra future distribution/quantile analysis is not silently covered by this small endpoint allowance.

At most eight models require diagnostics, all at width<=20, so `8*utility(20)` is the conservative complete utility reservation. The requested ceiling is 20,000,000,000 units. No unit is dropped because its fit or utility outcome is unfavorable. Partial/failed fit cohorts do not automatically trigger utility work; an interrupted utility stage remains incomplete with its charges retained.

The same coordinated scalar receipt gives860,182,345 units per maximum-width model and **6,881,458,760** for all eight models. This is below the requested20,000,000,000 diagnostic ceiling, while preserving every unit and both endpoints. The receipt is a shape computation, not eight fitted models or completed numerical utility interventions.

## Durable storage: concrete correction request

The existing1-GiB request is **not source-certified** by the actual journal design. Request a **16-GiB cumulative future-development artifact ceiling**, with the same scientific cohort, numerical endpoints, failure retention and no-retry rules. This is a request only; neither this file nor `storage_bounds()` changes the active storage guard or supplies rollout authorization. Keep the separate current synthetic-task256-MiB ceiling.

The durability owner confirms that each successful numerical call retains `before.json`/`before.npz`, combined `output.json`/`output.npz` containing both return value and post-call state, retained closed `intent.json`, and `receipt.json`. NPZ is uncompressed. Arrays are serialized separately per appearance, so aliases in current/best/alternatives are not free. Failure also retains its partial snapshot and outstanding intent. Atomic replacement temporarily retains the old file while its replacement is written.

The source call-count envelope is:

| Procedure | Maximum retained numerical/completion calls | Count basis |
|---|---:|---|
| One screened fit | 772 | init1, streams120, training240, checkpoints25, output1, decisions24, copies120, proposals24, ranks24, gates144, sorts24, selectors24, terminal1 |
| One candidate fit | 322 | init1, streams120, training132, checkpoints25, output1, decisions6, copies12, proposal/norm6, gates12, selectors6, terminal1 |
| One scratch fit | 268 | init1, streams120, training120, checkpoints25, output1, terminal1 |
| One h=20 utility model | 108 | streams2, continuation clone1/train2/evaluation1;20*(remove1/immediate1/recovery2/evaluation1); bookkeeping1 and terminal1 |
| Twelve fits plus eight utilities | 6312 | 4*(772+322+268)+8*108 |
| All-record reservation | 6400 | Adds88 enrollment/stage/cohort/control records |

For a conservative envelope use width48 for **all** these calls, even the candidate/scratch/utility calls whose actual bound is20. A full state has18 array members and at most67,024 raw bytes including a conservative16-byte allowance for two scalar metadata fields. The engine provider has at most seven simultaneous states (current, best, five alternatives); a shortlist return can add two state appearances. Before plus after plus returned value therefore has at most16 serialized state appearances. This intentionally does not deduplicate aliases.

Use the following explicit storage quotas for the prospective frozen package:

- At most1,024 bytes of NPZ/NPY overhead per array member and4,096 fixed bytes per archive. Native int64/float64, short `a0`, `a1`, ... member names and fixed two-dimensional shapes are well inside these bounds; object/structured dtypes remain rejected.
- At most32 extra auxiliary array members and one maximum-row eight-byte vector per call beyond the16 state appearances. This covers returned streams/loss vectors at the bound shape.
- At most512KiB of all per-call JSON metadata combined. This includes tagged state trees, fixed request/source identity strings, intent/receipt and the largest terminal fit record containing up to772 operation summaries. Bind request/path lengths and this metadata quota in the prospective exact rollout package, or enforce it before writes; an unbounded extra user-supplied metadata field invalidates this envelope.
- Reserve128MiB beyond the call totals for active registries, atomic temporary replacements, stage/cohort metadata and the one fail-closed partial dump. This is not permission for repeated failures/retries.

Thus the per-call envelope is

`16*(67024+18*1024) + 8*3102 + 32*1024 + 2*4096 + 512*1024`

`= 1,957,360 bytes`,

and the conditional peak is

`6400*1,957,360 + 128*1024*1024 = 12,661,321,728 bytes`.

The requested16GiB is17,179,869,184 bytes, leaving slack above this already loose envelope. `Costs.storage_bounds()` returns the exact quantities and the prerequisite that these metadata/member/record bounds be bound or enforced before rollout. This is a conservative source-envelope request, not a measured forecast or a claim the journal will actually consume12.66GB. Merely enforcing a cumulative ceiling does not prove that all required retention fits a lower limit; the unchanged1GiB could instead fail partway and block completion.

The 300-second/fit and30-minute/batch limits are also **not proved** by arithmetic work. Whole-journal validation re-reads/hashes retained history, so runtime can grow with ledger volume. Wall-time guards and bounded synthetic timing are engineering evidence only. The future request needs an independent runtime feasibility review of the exact journal/engine and declared history volume, without running real data as a trial. If it cannot be bounded under the requested limits, return a concrete resource correction before fitting. No present source formula grants a longer timeout or real-data access.

This runtime limitation has concrete synthetic evidence. The first root integration attempt `check_runs/attempt_1791876017870383000/` was retained and stopped through its private fixture STOP after177.50837875000434 seconds, before the first candidate fit completed. Its `ROOT_STOP_REASON.json` identifies repeated full-directory scans on atomic writes as the reason for an early bounded stop; this was not a scientific rejection or replacement of a development seed. Its receipt records exit1,12,702,845 artifact bytes before receipt and cumulative measured task time180.1247349170153 seconds including the earlier unit batch. No complete cohort or utility/quality conclusion follows from this attempt. The durability owner is addressing I/O bookkeeping separately while retaining fresh byte-hash guards; that work must obtain its own verification receipt. The cost formulas/unit tests remain unchanged.

Bindings for this retained attempt: `resource_receipt.json` SHA256 `eb6206786b7a7bf27d90c4c4d4f17849b9ae7b32b500048c72a5894add85a510`; `ROOT_STOP_REASON.json` SHA256 `a48cebd436d2cb58f3f6aa5c5c132beaf646e017917f27554bd19a5c27841c18`. These are part of the root's cumulative resource ledger, not another execution to be added by this cost review.

Read/write/source-review/orchestration overhead is unknown, not zero. This cost subtask executes no numerical diagnostics until the root grants the single-batch lease. Prior frozen results, R1 formulas and manifests remain untouched; any new formula is versioned in the adapter only.
