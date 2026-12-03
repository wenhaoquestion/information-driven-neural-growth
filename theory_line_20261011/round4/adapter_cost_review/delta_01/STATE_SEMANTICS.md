# R04-E03 checked numerical state and operation semantics

This is an implementation contract for `numerics.py`, not a numerical rollout clearance. No data loader exists in this module. Inputs are caller-owned synthetic arrays during R04-E03; the engine must prevent real-data calls without a separate authorization. Every mutable or numerical public call belongs inside a durable pre-call reservation. Exceptions propagate with the actual mutable partial state and must block the cohort; a rejected challenger is not an exception recovery mechanism.

At this document's initial save, tests have been written but not run. The root's serialized batch receipt, rather than this source note, will establish which synthetic checks pass. Reference source hashes are declared in `SOURCE_BINDINGS`; `verify_source_bindings()` checks only those source files and NumPy **2.3.5**. It imports no learner and reads no data or saved arrays. The synthetic tests alone import the hash-checked historical controller, suppressing bytecode writes during that import. No original source is edited.

## State and public interface

`p`, `m` and `v` have the four float64 arrays `w[d,h]`, `b[h]`, `v[h,c]`, `c[c]`. The separate `age` group has identically shaped int64 arrays. `ids[h]` and `born[h]` are int64; `next_id` and `step` are integer scalars. Parameter, first-moment and second-moment finiteness, nonnegative second moments, `0 <= age <= step`, nonnegative distinct IDs, nonnegative birth clocks and `next_id > max(ids)` are checked. No failed value is repaired. Width validation accepts any positive width, including the h=3 physical unit deletion endpoint of an h=4 model. The engine separately enforces structural bounds and the six-class geometry.

| Function | Behavior/result |
|---|---|
| `init(seed,h,d,c=6)` | Same `[seed,1,h]` initialization stream as the old controller; new complete state. |
| `clone(s)` | Checks the source then deep-copies all arrays and scalars; branches never share model arrays. |
| `grow(s,outgoing,event)` | New state, zero incoming weights/biases, provided outgoing directions, zero newborn moments/ages, fresh monotonically increasing IDs and absolute five-epoch birth clock. |
| `remove(s,indices)` | New state with matching physical coordinates removed from all four groups and IDs/births; no renumbering. |
| `validate_state(s,d=None,c=6)` | Returns the checked original state object; makes no copy or adjustment. |
| `batches(seed,epoch,n,batch=128)` | List of absolute `[seed,2,epoch]` permutation slices, including the short final batch. |
| `train_epoch(s,x,y,batches,lr=.003,clip=5.,progress=None)` | Mutates s and returns `(updates, clipped)`; invokes `progress(batch_size)` after each successful complete batch. |
| `gate(s,x,y)` | One forward followed by original stable-logit CE; returns `losses,ce` with no accuracy computation. |
| `shared_metrics(s,x,y)` | Same loss calculation plus accuracy from the same forward's logits; returns `losses,ce,accuracy`. |
| `proposal(s,x,y,k,event,seed)` | Original residual/SVD directions, original outgoing scale, and the retained unused random draw/QR; returns `(out,metadata)`. |
| `norms(s)` | Every current outgoing-row squared norm in stored float64 order, checked before any eligibility filtering. |
| `select_pair(continuation_row,challenger_row)` | R1 single-pair rule, using already charged independent gate means; returns the selected original row/state. |
| `select_screened(rows)` | Original full selector with continuation self-statistics and repeated independent CE reductions; returns the selected original row/state. |
| `rank_cached(s,x,y,event,cfg)` | `(ranked,base,metadata)`, where ranked entries are `(mean_CE_increase,physical_index,stable_ID)`; metadata identifies actual near-tie fallback. |

Growth/deletion preserve every output-bias parameter/moment/age, global step, and persistent identity scalar. Old coordinate ages are retained; newborn ages are zero. One shared gradient norm includes newborn gradients before the old blocks are clipped. Thus zero incoming contribution preserves the represented function at creation, not the subsequent training path. BLAS shape changes can change final rounding when zero columns are added; the tests distinguish full-state identity against the original transition from a numerical function-preservation check.

The Adam expressions retain the original order: ordered four-block squared norm; one multiplier; `m *= .9; m += .1*a; v *= .999; v += (.001*a)*a`; coordinate age increment; and `lr*(m/(1-.9**age))/(sqrt(v/(1-.999**age))+1e-8)` before parameter subtraction. Naming temporary arrays does not reassociate these expressions. Powers, denominators, corrected moments, update values and final state are all checked. Integer step overflow is rejected before the update. A callback failure occurs after a successful mutated batch; the durable engine must retain that completed work and state.

The engine, not these primitives, owns metadata legality, budget admission, common two-epoch stream assignment, structural midpoint selection, full 120-epoch completion, checkpoint0/5/.../120, earliest CE ties, full-state selected restoration and separate unit-recovery clocks120/121. There is no early-stop, cap truncation, cohort retry or checkpoint selection hidden in a numerical helper. In particular, `norms` and `proposal` are post-admission calls only.

Structural-call failure retention uses `exception.numerical_partial_states`, a list of records containing `operation`, `state`, `available_partial_arrays` and optional index metadata. References point to the actual partially built objects; incomplete shapes, nonfinite entries and inconsistent metadata are deliberately preserved without another numerical scan, copy or repair. `grow`/`remove` attach the partial target and any available pending allocation/slice. Explicit deepcopy memos retain completed partial arrays if a later deepcopy allocation fails; arrays already reachable from the partial root are not repeated in the same record. This also applies to `clone`. Cached ranking's physical-deletion fallback attaches its current edited state and available baseline/loss/difference arrays if a later deletion or gate fails. Earlier deleted states that have already been discarded are not recreated. Parent/caller input arrays are not copied into these records.

The durability serializer consumes the exception list alongside the ordinary externally visible engine state. Failure annotation is best effort: if allocation fails even while attaching a record, the original exception and unresolved durable intent still survive. The engine must never infer zero work or a resolved operation from an absent partial payload. Metadata/reference bookkeeping adds no model arithmetic or successful-path array copies/scans; failure serialization/storage is measured by the journal and remains separate from exact paid numerical work. Three additional synthetic fault tests cover partial growth, deepcopy/deletion capture and edited-state retention during ranking fallback; they await the same serialized batch lease.

## Selection and ranking details

Rows carry `kind,width,order,state,losses,ce`. Losses must be float64 vectors on identically ordered gate rows with at least two entries. The engine binds row identity and configured gate size. The helper cannot infer row identities from an array. A row's CE must be the scalar from its same gate call; the single-pair function deliberately does not repeat that reduction. Both row states are validated and their widths checked.

Paired eligibility uses `gain = base-loss`, `float(gain.mean())`, and `float(gain.std(ddof=1)/np.sqrt(len(gain)))` in the inherited NumPy order. Growth remains strict `mean > .002+.5*SE`, deletion remains inclusive `-mean <= .002`. Scores are independently computed CE plus `.001*width`, then width and original order. Every actually computed gain, paired scalar and penalized score must be finite; SE must be nonnegative. Scores are checked even when eligibility is false. Pair orders are fixed0/1; the continuation self-statistics are constants rather than unexecuted reductions. Screened selection genuinely executes those reductions for every row, including continuation, and genuinely recomputes each independent CE mean.

Cached ranking retains the original score/index/ID sorting and cancellation envelope. Its tie order is different from the candidate's outgoing-norm/stable-ID choice. Near-tie ambiguity executes the entire original physical-deletion ranking, including another baseline gate, all eligible deep-copy/slice operations and all deleted-model gates. Both cache and fallback work are charged. Invalid cached intermediates or ranking quantities fail the call instead of becoming a routine fallback. The historical dtype fallback is unreachable under this adapter's strict float64 input contract; unsupported dtypes fail before numerical work. This and new finite checks intentionally change failure timing, so whole-program exception equivalence is not claimed.

## Exact added-check inventory for the cost map

Below `F(z)` is one finite scan/reduction/failure decision over z values. Positive/nonnegative/range predicate scans are separate operations. A conservative scalar proxy such as `2*z+1` per scan can cover its test/reduction/branch, but is not a hardware FLOP or interpreter timing claim. `P=(d+1+c)h+c`, `n` is the current row count, and `r=min(c,d)`. Metadata/set/dictionary/shape checks, copying, core arithmetic and random generation are additional to these scan sizes. All calls below execute in every applicable arm; the operation-map owner must price the actual call graph, including nested repetitions.

| Helper | Finite scans | Other array predicates / nested calls |
|---|---|---|
| `validate_state` | p/m/v: 3P values in12 calls | Second-moment >=0: P/4 calls; age>=0: P/4; age<=step: P/4; IDs/birth>=0: 2h/2; ID set/list and max, scalar/shape checks. |
| `_data` | nd/1 call | Label>=0 and label<c, each n/1 call. |
| `_hidden_logits` | nh, nh, nc | Called by forward and cache ranking. |
| `_forward` total | nh, nh, nc, nc, nc, n, nc | Positive softmax denominator n/1 call. Max selects from already finite logits. |
| `_stable_ce` | nc, nc, n, n, n | Positive CE denominator n/1 call. Retains stable-logit CE computation, not `-log(probability)`. |
| `_gradients` beyond forward | nc twice; nh four times; four parameter blocks totaling P | No nested state/data validation. |
| `_adam` before coordinate loop | Four squared-gradient arrays totaling P; four scalar block sums, total, norm and multiplier | Original ordered sum; seven scalar finite checks total. |
| `_adam` coordinate loop | **19 passes per coordinate**, totaling19P in76 calls | Three positive-denominator passes, totaling3P in12 calls; then one complete `validate_state`. |
| `train_epoch` entry | lr and clip, one scalar check each | One state check and one data check; positive lr/clip. Each batch also checks lower/upper index bounds over its batch size and step overflow. |
| `gate` | Mean CE scalar | One state check + data check + forward + stable CE. |
| `shared_metrics` | Mean CE and accuracy scalar | Same nested calls as gate, plus accuracy arithmetic, no second forward. |
| `proposal` beyond forward | nc, cd, cd, cr, r, rd, ck, ck, k², h, 1, 1, kc | One state+data check. SVD's right factor and retained QR factors are checked even though outgoing uses only U. |
| `norms` | hc then h | One state check and nonnegative h-row norm predicate. Extra square-array scan is a versioned addition beyond R1's scalar norm interface. |
| `_selection_row` | Gate vector G and supplied CE scalar | One state check, matching width, kind/order/shape checks. |
| `_paired` | Gain vector G, mean scalar, SE scalar | Nonnegative SE. NumPy std keeps its separate internal mean and ddof1 reduction; not replaced by the earlier paired mean. |
| `select_pair` | Two finite scores | Two row checks and one paired pass. No continuation self-statistics or repeated CE mean. |
| `select_screened` per row | Recomputed CE scalar, score scalar | Row check and paired pass, including continuation self-statistics. |
| Cache ranking entry | Hidden/logit scans, baseline stable CE | One state+data check; birth/eligibility metadata scan. |
| Cache ranking per eligible unit | Contribution nc, deleted logits nc, CE scans, difference n, mean scalar | Score sorting uses source tuples. |
| Cache envelope | nh, hc, nc, nc, scale scalar, tolerance scalar, max(e−1,0) gaps | Abs operands, abs-bound matmul and ambiguity comparison/reduction. |
| Physical-deletion fallback | Per unit: difference n, mean scalar | One public gate(parent); each unit one public remove(parent) and public gate(deleted). All nested checks, unused gate means and copies remain charged. |

`clone` checks its source once, then copies. `init` checks its output once. `grow` checks its source, its kc outgoing block and its output. `remove` checks source and output, including h=3 utility models. These extra scans are not asserted to fit the frozen v1 allowance. They require the explicit versioned accounting produced with this adapter. Hashing, logs, serialization, Python object management and wall time are reported separately from the declared arithmetic proxy; they are not called zero.

## Synthetic evidence design and limits

`tests/test_numerics.py` uses only small generated arrays (up to13 rows,6 features,6 classes, and small hidden widths), never reserved development seeds or data. It compares original initialization, streams, complete Adam updates, proposal matrices, structural state transitions, cached ranking/fallback and selector outputs. It also checks branch isolation, coordinate ages, newborn-induced global clipping, one-forward metrics, the exact two-value paired boundary, strict/inclusive thresholds, independent CE and tie ordering, nonfinite whole-call failure, invalid computed norms and post-batch callback interruption. The original controller import is safe source reuse; no runner/data API is imported. The exact retained implementation hashes and test command/runtime belong in the root batch receipt.

This evidence does not reconstruct an old real model or gate, establish a universal floating-point equivalence theorem, validate real data, or approve the twelve contingent fits. Durability, full-horizon/budget/checkpoint behavior and utility orchestration are owned and tested by the engine/durability modules, not duplicated here.
