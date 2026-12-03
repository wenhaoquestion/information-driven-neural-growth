# R04-E03 resource reservation derivation

This is a source/shape reservation for the **unchanged contingent future cohort**, not approval to execute it and not a prediction of its realized work. Numerical constants will be bound to the final checked-call `Costs` version and emitted by the coordinated scalar test batch. No numerical or scalar batch has been run by this cost subtask at this draft point.

There are exactly four screened fits, four candidate fits and four fresh scratch fits at the candidate-selected width. Candidate starts at width8 and has at most three grow4 events, so every candidate state/challenger and matched scratch is at most width20. Screened may reach width48. Failed/partial calls retain their outstanding reservation; there is no automatic retry or extra seed.

Let E be a whole checked epoch (including entry validation), U the shared epoch stream, Q a checked checkpoint, O the selected-state restore/development call, I initialization/input validation, B a checked full-state construction, L a final checked gate, Pg a checked proposal, Rc cached rank, Rf complete fallback, T opportunity metadata/budget work, Fs full screened selector, and Ss screened shortlist sorting.

For the source q=1 screened arm, an intentionally conservative width48 envelope for one five-epoch block is:

`10 E(48) + 5 B(48,48) + Pg(48,5)`

`+ Rc(48,48) + Rf(48,48) + 6 L(48) + Fs(2) + Ss(4) + T(48)`.

Ten epoch-equivalents consist of three ordinary epochs, first refit for all five possible branches, and second refit for two survivors. Five constructions cover continuation, two growth amounts and two deletion amounts. Six gates cover four structural midpoints and two finals. The shape envelope permits mutually incompatible maxima together deliberately: a full-width parent cannot actually grow further, but using max-width arithmetic with maximal proposal/branch counts bounds all legal lower-width events. Cached work and full fallback are summed at **every** one of 24 events; no presumed rarity of fallback enters the bound.

One screened fit is bounded by initialization at width8, 120 shared streams, 24 such blocks, 25 checkpoints at width48, and output at width48. Candidate fits use their causally enforced full-fit cap `floor(115*fixed(16)/100)` under the final common checked formula; scratch uses `fixed(20)`. Therefore the entire twelve-fit request is bounded by

`4*screened_fit_bound() + 4*candidate_fit_bound() + 4*fixed(20)`.

The requested ceiling is 200,000,000,000 declared fitting/selection units. Executable `cohort_bounds()` must compare the expression to that ceiling and return a concrete request-needed flag if it exceeds it; the implementation must not silently narrow the science or omit guarded operations to force a pass.

For each width-h utility model, the exact specified branch structure has one initial selected clone, one common continuation clone, two shared streams, two continuation epochs and its CE-only development endpoint, plus h physical deletions each followed by immediate CE-only development, two recovery epochs and a second CE-only development endpoint. There is no new baseline evaluation because the source state and its completed-fit development receipt are bound together. Endpoint subtraction/finite checks and the reported per-model summary must be included in `utility(h)`.

At most eight models require diagnostics, all at width<=20, so `8*utility(20)` is the conservative complete utility reservation. The requested ceiling is 20,000,000,000 units. No unit is dropped because its fit or utility outcome is unfavorable. Partial/failed fit cohorts do not automatically trigger utility work; an interrupted utility stage remains incomplete with its charges retained.

The 300-second/fit, 30-minute/batch and 1-GiB future-artifact limits are **not proved by this operation-count derivation**. Wall-time guards and recorded synthetic timings are necessary engineering evidence, not a guarantee of real-data runtime. Storage depends on journal granularity and durable receipt/full-state retention, and must be bounded against the actual engine/durability implementation; counting only final checkpoints would omit most journal work. If those source/runtime bounds are not established within their requested limits, the future rollout remains unapproved and requires a concrete resource correction. No data training is authorized to discover whether a requested budget suffices.

Read/write/source-review/orchestration overhead is unknown, not zero. This cost subtask executes no numerical diagnostics until the root grants the single-batch lease. Prior frozen results, R1 formulas and manifests remain untouched; any new formula is versioned in the adapter only.
