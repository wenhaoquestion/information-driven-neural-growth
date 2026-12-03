# R04-E03 numerical-call cost map

This map is being completed against the concrete `numerics.py` implementation before synthetic execution/freeze. No real-data rollout is authorized. Frozen R1 files remain unchanged. The cost unit is the declared arithmetic/scan/copy proxy, not hardware FLOPs or an upper bound on runtime.

The original numerical sources are `round2/code/controller.py` (forward/gradient/Adam, physical state edits, residual SVD and original paired selector), `round2/stage_a/code/cached_rank.py` (cached ablation with full legacy fallback), and `round4/code/kernel.py` (absolute streams, q=1 screened selection and complete-state checkpoint return). The candidate's paired interface and norm validation domain are the frozen `cost_contract/revisions/r1/` correction. Existing screened retains **one structural survivor plus continuation**, as `round4/code/kernel.py` uses `ranking[:1]`. There is no q=2 change.

## Categories and ownership

Every numerical primitive is covered by a durable pre-call reservation before execution. Each successful public call is paid once under its category. Internal state/data checks are included by the corresponding primitive; the engine must not also add an unlabelled `A(h)` around it. Failed calls preserve completed progress and unknown residual under the full outstanding reservation. These allowances do not authorize a retry or omission of the training tail.

| Public numerical action | Cost method | Scope |
|---|---|---|
| Initial state and common fit/gate/development input validation | `init(h)` | Initialization plus actual state/input checks; no data fitting in this task |
| Deep clone, physical growth or deletion | `copy_state(h,hp)` | Inherited complete-state copy/resize allowance plus source/destination checks and edit-specific validity allowance |
| One absolute-epoch stream | `stream()` | Shared permutation, slices and LR/control setup, paid once across all branches using that epoch |
| Entry validation before a fit epoch | `epoch_preamble(h)` | State and fit-input checks performed once by the public epoch entrypoint |
| One completed batch of actual size m | `train_batch(h,m)` | Forward/gradient/Adam arithmetic and all actual intermediate/gradient/state checks |
| Complete fit epoch | `epoch(h)` | Preamble plus full batches and the smaller last batch; progress charges must not duplicate the preamble |
| Final candidate gate CE | `gate(h)` | One forward, stable CE and mean, state/input/intermediate/loss/statistic checks |
| Generic evaluation on r rows | `evaluate(h,r,accuracy)` | CE-only or shared-forward CE/accuracy; there is no second accuracy forward |
| Checkpoint | `checkpoint(h)` | Gate CE/accuracy, full-state snapshot copy and two checkpoint-selection metadata units |
| Selected output | `output(h)` | Full-state restore plus development CE/accuracy; selected width, not terminal width |
| Structural opportunity | `decision(h)` | Metadata legality/probation and budget arithmetic, even if it declines |
| Residual-SVD growth directions | `proposal(h,k)` | Actual checked forward/residual/SVD/QR/scale work; unused source QR remains paid |
| Candidate norm deletion | `norm(h)` | All h rows computed/checked before eligibility filter and stable-ID linear minimum |
| Candidate final paired decision | `selection_pair()` | Complete actual single-challenger caller, including all executed input/statistic/score guards |
| Screened final decision on m retained rows | `selection_screened(m)` | Original row loop, including continuation self-statistics, independent CE reductions and all extra guards |
| Screened structural shortlist on m rows | `screen_sort(m)` | Penalized-score arithmetic, validity and deterministic sort; continuation is retained separately |
| Cached ranking | `rank_cached(h,e)` | Cache path including e eligible deletions, cancellation/tie envelope and actual guards |
| Ranking fallback | `rank_fallback(h,e)` | Entire checked physical-deletion fallback, paid **in addition** when executed |
| Complete scratch fit | `fixed(h)` | All epochs/streams, epoch-0 and later checkpoints, and selected output |
| Candidate conservative remaining tail | `candidate_tail(h,after,largest)` | Continuation-only full tail, all remaining checkpoints, future opportunity checks and widest possible selected output |
| Candidate extra contest | `contest_extra(h,hp,kind)` | Two challenger epochs, both branch constructions, proposal/norm, both final gates and final pair selection; continuation epochs remain ordinary work |

All finite scans count elementwise tests **and** Boolean reductions/failure decisions. The actual adapter checks more intermediates than R1's original aggregate formulas. Such costs must be explicitly versioned in `costs.py`; there is no permission to use the R1 single-caller headroom for arbitrary extra input scans or full screened selection. Any common correction applies identically to every applicable candidate, screened and scratch call. The R16 caps use the same unchanged 1.15/.15 fractions of the symmetrically amended fixed16 cost. This is not a claim about returned-width ratios or quality.

## Screened and utility boundaries

At each screened five-epoch block, three ordinary epochs precede one first refit epoch for continuation and every structural alternative. Every structural midpoint is evaluated; continuation midpoint and all candidate-initial diagnostics are omitted. Keep q=1, perform the second refit epoch on continuation and the one structural survivor, evaluate both final gates, then execute the full original final selector. The cached-rank fallback cannot be omitted from the reservation because a near tie is unlikely; reserve cache plus full fallback, pay both if executed.

Every complete failure-free future cohort gets the predefined all-unit utility work, even if feasibility fails. For each selected candidate and matched scratch model, the utility path uses one initial selected-state clone, one common continuation clone, one physical removal per unit, immediate CE-only development evaluation, two recovery epochs on each branch using absolute streams120/121, and recovered CE-only development evaluation. The complete-fit baseline CE is reused from its bound receipt; no new baseline evaluation or survivor reselection is performed. Common streams are prepared once per model, not per unit. Every unit and both endpoint deltas are paid. Utilities use a separate complete reservation and the same global unresolved-intent/failure blockers.

Hashing, source/input identity hashes, durable serialization, journal filesystem copies, state compression, retained partial evidence, source review, test overhead and orchestration are instrumentation outside this arithmetic proxy. Their measured wall time/storage is retained separately and is not zero. This map does not claim that the operation proxy bounds those resources.
