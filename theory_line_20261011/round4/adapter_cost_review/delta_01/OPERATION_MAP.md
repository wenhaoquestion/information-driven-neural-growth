# R04-E03 numerical-call cost map

This source map binds the concrete checked call graph in `numerics.py` to `costs.py`, version `R04-E03-checked-operations-v1`. Synthetic tests are separately coordinated and had not been run by this cost subtask when this map was written. No real-data rollout is authorized. Frozen R1 files remain unchanged. The cost unit is the declared arithmetic/scan/copy proxy, not hardware FLOPs or an upper bound on runtime.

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
| Candidate final paired decision | `selection_pair(h,hp)` | Complete actual single-challenger caller, including both full-state validations and all input/statistic/score guards |
| Screened final decision on retained widths | `selection_screened(widths)` | Original row loop, including each full-state validation, continuation self-statistics, independent CE reductions and all extra guards |
| Screened structural shortlist on m rows | `screen_sort(m)` | Penalized-score arithmetic, validity and deterministic sort; continuation is retained separately |
| Cached ranking | `rank_cached(h,e)` | Cache path including e eligible deletions, cancellation/tie envelope and actual guards |
| Ranking fallback | `rank_fallback(h,e)` | Entire checked physical-deletion fallback, paid **in addition** when executed |
| Complete scratch fit | `fixed(h)` | All epochs/streams, epoch-0 and later checkpoints, and selected output |
| Candidate conservative remaining tail | `candidate_tail(h,after,largest)` | Continuation-only full tail, all remaining checkpoints, future opportunity checks and widest possible selected output |
| Candidate extra contest | `contest_extra(h,hp,kind)` | Two challenger epochs, both branch constructions, proposal/norm, both final gates and final pair selection; continuation epochs remain ordinary work |

All finite scans count elementwise tests **and** Boolean reductions/failure decisions. The actual adapter checks more intermediates than R1's original aggregate formulas. Such costs must be explicitly versioned in `costs.py`; there is no permission to use the R1 single-caller headroom for arbitrary extra input scans or full screened selection. Any common correction applies identically to every applicable candidate, screened and scratch call. The R16 caps use the same unchanged 1.15/.15 fractions of the symmetrically amended fixed16 cost. This is not a claim about returned-width ratios or quality.

## Concrete scan and arithmetic amendment

For a predicate on z entries, `scan(z)=2z+1` pays the entries, reduction and failure decision. For several separately executed scans totalling z entries over a calls, the bound is `2z+a`; even an empty gap-vector check remains a paid call. These scalar proxies do not count Python interpreter instructions as hardware FLOPs.

The actual numerical owner independently reviewed the following scan totals against source without executing tests. The reviewed numerical source SHA256 is `6d50b72ab276f4c2ab47e01f6abeab26fb9568b31dacf41f4f810693e46aef11`; later changes require a source-map recheck.

| Source call | Scanned entries / calls |
|---|---|
| Full state | p/m/v finite 3P/12; second moment nonnegative P/4; age nonnegative P/4; age<=step P/4; ID/birth nonnegative 2h/2 |
| Input data | x finite nd/1; labels lower/upper range 2n/2 |
| Forward | z, hidden, logits, shift, exponential, denominator, probabilities finite plus denominator positive: n(2h+4c+2)/8 |
| Stable CE | shift, exponential, denominator, log denominator, losses finite plus denominator positive: n(2c+4)/6 |
| Gradients beyond forward | two residual arrays, four nh arrays, four gradient blocks: n(2c+4h)+P over10 calls |
| Adam global norm | four gradient-square arrays, four block sums, total/norm/multiplier: P+7 over11 calls |
| Adam coordinate operations | 19 full-parameter finite passes and three positive denominator passes:22P over88 calls; followed by full state check |
| Epoch entry | full state + input data + four finite/positive scalar scans for LR/clip |
| Batch entry | two size-m index range scans plus scalar index/step/type checks |
| Growth proposal beyond forward | finite sizes nc,cd,cd,cr,r,rd,ck,ck,k²,h,1,1,kc over13 calls, r=min(c,d) |
| Norm rule | full state, squared entries hc finite, all h row sums finite and nonnegative |

State scan cost alone is `12P+4h+26`. A separate **declared metadata bound** `8h+256` covers dimensions, 18 shape/dtype predicates, four fixed group-key sets, scalar type/range checks, the ID list/set/maximum and fixed control bookkeeping. Thus `A(h)=12P+12h+282`. This is explicitly a macro allowance for the concrete metadata checks, not a claim about Python set worst-case hardware timing. Data entry adds32 units for its geometry/dtype/type predicates. Clone validates the source only; growth validates source, outgoing block and destination; deletion validates source and destination plus index/mask predicates. These differences are explicit in `copy_state`, not hidden behind an extra engine-level A charge.

The inherited training arithmetic `3F+30P+4m` remains unchanged. Added batch checks are two index scans, checked forward/gradients, all Adam scans and post-update state; epoch entry is separately paid once. This changes the main-shape batch formula to `m(279h+174)+3882h+971`, and the full epoch to `963036h+800192`. These expansions were derived by hand and are independently checked by the coordinated scalar tests before freeze.

The main-shape complete fixed expression is now `S(h)=117230393h+102138551`, with constant LR and full120epochs. Therefore fixed16 is1,977,824,839; its prospective 115% total cap is2,274,498,564 and15% extra cap296,673,725, both rounded down. These figures must be verified by the coordinated test receipt. They supersede the R1 fit proxy **only in this new adapter**; no old record is rewritten. The shape/acceptance-history calculation must be rerun under this explicitly amended formula if it is reported as an adapter cost forecast. Scientific thresholds and the original historical ledger stay unchanged.

The paired selector now executes input-vector scans and two full-state validations absent from the R1 5331 bound. Its complete bound is `max(7975,12g+200+A(h)+A(hp))` at the main gate size. The additional constant200 explicitly covers two64-unit row metadata allowances, the paired arithmetic constant4, all supplied/gain/SE/score scalar scans, score arithmetic and40 units for kind/order/eligibility/final bookkeeping. There is no continuation self-statistic in this interface. The screened selector actually computes each row's paired statistics (including continuation) **and** repeats its CE mean, then checks it; its bound is `sum_rows(11g+112+A(width))+5(m−1)+16`. These are different executed programs and cannot share the R1 omission. Count-only selector calls reserve width48 explicitly; actual-width calls are preferred.

Cached rank retains its source cache/update/sort/envelope arithmetic and adds every concrete entry/hidden/CE/deleted-logit/difference/score/envelope scan. The full fallback is composed from the actual checked `gate(parent)`, and per-unit checked `remove` + `gate(deleted)` + differences/mean/finite guards + sorting. Its otherwise unused gate means remain paid. The reserve is the **sum** of both paths; a finite near tie can require both. Dtype fallback is unreachable because the adapter's float64 input contract rejects other dtypes, while invalid numerical intermediates fail the entire trial.

## Screened and utility boundaries

At each screened five-epoch block, three ordinary epochs precede one first refit epoch for continuation and every structural alternative. Every structural midpoint is evaluated; continuation midpoint and all candidate-initial diagnostics are omitted. Keep q=1, perform the second refit epoch on continuation and the one structural survivor, evaluate both final gates, then execute the full original final selector. The cached-rank fallback cannot be omitted from the reservation because a near tie is unlikely; reserve cache plus full fallback, pay both if executed.

Every complete failure-free future cohort gets the predefined all-unit utility work, even if feasibility fails. The canonical selected-state load is journal I/O, not a numerical clone. For each selected candidate and matched scratch model, the numerical utility path uses one common continuation clone, one physical removal per unit, immediate CE-only development evaluation, two recovery epochs on each branch using absolute streams120/121, and recovered CE-only development evaluation. The complete-fit baseline CE is reused from its bound receipt; no new baseline evaluation or survivor reselection is performed. Common streams are prepared once per model, not per unit. Every unit and both endpoint deltas are paid. `utility_bookkeeping(h)=16h+64` charges two scalar differences/unit, their finite validation, endpoint metadata and fixed reservation/record work; it does not claim that arbitrary future distribution/quantile analysis is free. Utilities use a separate complete reservation and the same global unresolved-intent/failure blockers.

Hashing, source/input identity hashes, durable serialization, journal filesystem copies, state compression, retained partial evidence, source review, test overhead and orchestration are instrumentation outside this arithmetic proxy. Their measured wall time/storage is retained separately and is not zero. This map does not claim that the operation proxy bounds those resources.
