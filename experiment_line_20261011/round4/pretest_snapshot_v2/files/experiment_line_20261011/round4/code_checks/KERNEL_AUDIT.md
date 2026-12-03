# R04 fair training kernel: implementation and synthetic audit

Scope: `round4/code/kernel.py` and this directory only. No real dataset was loaded, no predictive method outcome was used to choose settings, and no prior-round source was edited. The saved synthetic report is `synthetic_smoke.json`; its kernel hash identifies the checked implementation. This is an implementation check, not independent scientific clearance or a real-data performance result.

## API and state semantics

```python
result, selected_state, arrays = kernel.run(
    seed, arm, lr, schedule, x, y, xgate, ygate,
    initial_width=8, epochs=120)
```

Arms are `cached`, `screened`, `grow_only`, and `fixed`. Schedules are `constant` and `cosine` (`cosine120` is an equivalent spelling). Inputs are float64 feature matrices, integer label vectors in `[0,5]`, matching feature dimensions of at least five, and at least two examples per partition. The public signature has no outer-development or test input. Output dimension is explicitly six even when a synthetic label vector lacks class 5.

`result['width']`, `params`, `step`, `nonzero_params`, `final_model_sha256`, and `final_state_sha256` describe the returned gate-selected model. `selected_epoch`, `selected_gate_ce`, and `selected` describe the selection. `terminal_epoch`, `terminal_width`, `terminal_model_sha256`, `terminal_state_sha256`, and `terminal` describe the full-horizon state. Synthetic checks exercise a selected width of eight with a terminal width of four, demonstrating why these must not be conflated.

All checkpoint states contain every parameter, Adam first and second moment, coordinate age, unit ID, birth event, next ID and step. Arrays use `e{epoch}_{p,m,v,age}_{w,b,v,c}` plus `e{epoch}_{ids,born,next_id,step}`. `load_checkpoint(arrays, epoch)` restores an independent full state. `flatten_state` exports the same representation with any supplied prefix. Every zero-based epoch also has `stream_e{epoch}_ids`; the result records corresponding batch lengths and hashes.

Gate checkpoints occur at epochs 0, 5, ..., 120 for every arm. The learner runs the full horizon and then restores minimum checkpoint gate CE; exact ties choose the earlier epoch. Gate accuracy is descriptive and has no selection role. No stopping decision uses outer development.

## Prospective six-class adaptation and chronology

The initial implementation request capped nominal growth `[4,8]` at six classes. Before any real training or protocol freeze, review noted that softmax residual class sums vanish, so `rank(R.T @ X) <= C-1 = 5`. The implementation and synthetic expectations were therefore corrected to `[4,5]`, with clipping by width headroom and duplicate removal. This is a dimensional upper bound, not a claim that the observed matrix always has rank five. Older provenance notes are historical and were not silently rewritten.

The immutable round2 helper supplies the exact inherited birth recipe: zero incoming weights and hidden biases; top SVD output directions scaled by the inherited rule; zero new optimizer moments and ages; persistent old state and fresh IDs. The original numerical helper still calculates and charges its unused random-QR work. Width limits, deletion amounts `[1,4]`, probation, eligibility margins, standard-error multiplier, width penalty, clipping and Adam behavior are inherited unchanged. Source hashes are recorded in every result.

Each dynamic block has three ordinary epochs and two candidate refit epochs. Cached and grow-only branches receive both refit epochs. Screened q1 evaluates every candidate after the first refit epoch, preserves continuation plus the best one structural candidate by the inherited penalized-CE ordering, and runs the second refit epoch only for those survivors. No shadow completion occurs. Candidate histories include per-example initial/midpoint/final gate losses, actual birth/deletion amounts, identity state, selected order, model/full-state hashes, update counts and charged fit work.

Absolute epoch learning rates are `lr0` or `lr0 * (0.1 + 0.9 * (1 + cos(pi*epoch/119))/2)`. Each of the two candidate epochs uses its own rate. All arms and branches use the same seed/absolute-epoch minibatch permutation. Independent fixed-arm replays verify exact full-state equality at all 25 checkpoints over 120 epochs for both schedules.

## Accounting and retained evidence

Work is an explicit arithmetic proxy, not measured hardware FLOPs. It inherits round2 numerical formulas and adds the following declared allowances:

- Per epoch batch-stream setup: `5*n + 1` for constant or `5*n + 12` for cosine.
- Gate CE reduction: `ngate + 1`; checkpoint accuracy adds `ngate*(C+1)+2`. CE loss evaluation and the separate accuracy forward are both charged.
- Candidate final comparison: `m*(6*ngate+14) + 3*max(0,m-1)`.
- Screening score/order: `3*m + 6*m*ceil(log2(max(2,m)))` over structural candidates.
- Every full checkpoint and restored selected state: inherited conservative copy allowance plus 16 for the two scalar state entries. Structural copies receive the same scalar supplement. Every checkpoint comparison is charged two units.

`cost['total_work']` covers the entire horizon, all discarded branches, all checkpoints and selected-state restoration. `gate_queries` distinguishes logical calls/rows from actual forward calls/rows, by checkpoint, candidate-initial, screening-midpoint and candidate-final purpose. All arms have the same checkpoint opportunities; dynamic methods intentionally make additional, recorded gate queries for structural selection. This is comparable opportunity accounting, not a claim of identical adaptive information use.

`peak_branch_state_bytes` covers the current state plus simultaneous branch states, including scalar entries. Rejected state references are released after the event. `checkpoint_state_bytes` and `archived_stream_bytes` report separately retained state/stream archives; the inherited rank-workspace upper bound is also reported. These values are not peak RSS. Hashing, state-summary diagnostics, logging and serialization are instrumentation, excluded from the proxy but included in learner wall time where executed. The parent's outer-development evaluation and file serialization must be accounted for separately.

## Stop and failure behavior

CONTROL must specify both `mode: active` and `round: round04`; any `STOP.json` blocks execution. Guards run before the trial and every five-epoch block. Elapsed runtime is checked before each actual training epoch and on completion against the 300-second limit.

Any exception is re-raised with `round4_partial` and `round4_partial_arrays`. Metadata retains the actual accumulated ledger, checkpoint history, event history, epoch streams, gate query counters, last completed checkpoint, provisional checkpoint selection, current-state metadata and live candidate metadata. Arrays retain prior checkpoints, current full state, and every live candidate full state. The partial ledger explicitly has `cost_lower_bound: true` and `failed_inflight_work_unknown: true`: a failed batch may mutate state before receiving a charge. The caller must save both artifacts, record failure and avoid automatic reruns.

The synthetic interruption fixture forces an exception after completed checkpoint 5, inside a candidate update. `forced_interruption.json` and `.npz` preserve that evidence; the original exception is retained and no additional prediction is made during failure serialization. The separate `control_fixture` files are test inputs only; they never replace or edit actual research controls.

## Check outcome and limits

The synthetic suite passed 1,258 assertions in approximately 0.21 seconds. It checks all four arms, both schedules, exact full fixed-arm replay, checkpoint minimum and tie selection, full-state restoration and non-aliasing, finite states, zero-incoming birth preservation, optimizer/age/ID behavior, headroom clipping and deduplication, q1 shortlist and final selection reconstruction, equal epoch streams, query and work ledgers, input preservation, controls, and interrupted-run evidence.

One initial test-harness failure is retained in `synthetic_smoke_failure_1791863832723293000.json`: the audit reconstruction passed serialized Python loss lists into the inherited NumPy selector. The harness was corrected to convert those saved lists to arrays. This failure did not reveal or change a kernel trajectory. Subsequent full checks passed.

Synthetic coverage does not establish numerical performance on Satellite, a useful empirical advantage, a valid statistical premise for the screening theory, or independent review clearance. The parent orchestration owns real-data execution, outer-development costs, frozen signatures, test-access locks, failed-trial persistence and final archival manifests.
