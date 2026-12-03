"""Six-class training kernel with common epoch schedules and gate checkpoints.

Only fit and gate arrays enter run(); outer development/test data are absent.
Numerical operations come from immutable round2 helpers. The schedule changes
at absolute epoch boundaries, including inside candidate refits. Every arm
finishes the requested horizon, then restores the lowest-gate-CE full state
(earliest checkpoint on an exact tie). Costs are declared work proxies, not
hardware FLOPs. Logging, hashing and serialization are instrumentation; model
and checkpoint copies used by the learner are explicitly charged.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

LINE = Path(__file__).resolve().parents[2]
PROJECT = LINE.parent
CONTROL_DIR = PROJECT / 'research/continuous_20261012'
SOURCE = LINE / 'round2/code/controller.py'
_old_bytecode = sys.dont_write_bytecode
sys.dont_write_bytecode = True
try:
    _spec = importlib.util.spec_from_file_location('round4_immutable_round2_helpers', SOURCE)
    legacy = importlib.util.module_from_spec(_spec)
    sys.modules[_spec.name] = legacy
    _spec.loader.exec_module(legacy)
finally:
    sys.dont_write_bytecode = _old_bytecode

NUM_CLASSES = 6
DEFAULT = copy.deepcopy(legacy.DEFAULT)
DEFAULT.update(epochs=120, classes=NUM_CLASSES, growth=[4, 5],
               nominal_growth=[4, 8], runtime_limit_seconds=300)
ARMS = ('cached', 'screened', 'grow_only', 'fixed')
metrics = legacy.metrics
losses = legacy.losses
forward = legacy.forward
model_digest = legacy.model_digest
state_bytes = legacy.state_bytes
params = legacy.params
width = legacy.width
SOURCE_SHA256 = {
    str(p.relative_to(LINE)): hashlib.sha256(p.read_bytes()).hexdigest()
    for p in [SOURCE, LINE/'round2/stage_a/code/cached_rank.py',
              LINE/'round2/stage_a/code/adaptive_original.py']
}


class ResearchStopped(RuntimeError):
    """A human stop or inactive control prevents starting another block."""


def check_control():
    """Fail closed; callers must persist a failed/paused trial themselves."""
    if (CONTROL_DIR/'STOP.json').exists():
        raise ResearchStopped('STOP.json exists; no new research block is permitted.')
    control = json.loads((CONTROL_DIR/'CONTROL.json').read_text())
    if control.get('mode') != 'active' or control.get('round') != 'round04':
        raise ResearchStopped('Research control mode must be active and round must be round04.')


def epoch_learning_rate(lr, schedule, epoch):
    """Absolute zero-based epoch, fixed 120-epoch cosine even for smoke runs."""
    if schedule == 'constant':
        return float(lr)
    if schedule in ('cosine', 'cosine120'):
        return float(lr * (.1 + .9 * (1 + math.cos(math.pi * epoch / 119)) / 2))
    raise ValueError('schedule must be constant, cosine, or cosine120')


def full_state_digest(state):
    digest = hashlib.sha256()
    for group in ('p', 'm', 'v', 'age'):
        for key in sorted(state[group]):
            digest.update(np.ascontiguousarray(state[group][key]).tobytes())
    for key in ('ids', 'born'):
        digest.update(np.ascontiguousarray(state[key]).tobytes())
    for key in ('next_id', 'step'):
        digest.update(np.asarray(state[key], dtype=np.int64).tobytes())
    return digest.hexdigest()


def flatten_state(state, prefix=''):
    """Independent arrays for all model, optimizer, age, and identity state."""
    result = {f'{prefix}{g}_{k}': a.copy()
              for g in ('p', 'm', 'v', 'age') for k, a in state[g].items()}
    result.update({f'{prefix}{k}': state[k].copy() for k in ('ids', 'born')})
    result.update({f'{prefix}{k}': np.array(state[k], dtype=np.int64)
                   for k in ('next_id', 'step')})
    return result


def load_checkpoint(arrays, epoch):
    """Restore a full independent state from the returned checkpoint arrays."""
    prefix = f'e{int(epoch)}_'
    result = {g: {k: np.array(arrays[f'{prefix}{g}_{k}'], copy=True)
                  for k in ('w', 'b', 'v', 'c')}
              for g in ('p', 'm', 'v', 'age')}
    result.update({k: np.array(arrays[prefix+k], copy=True) for k in ('ids', 'born')})
    result.update({k: int(arrays[prefix+k]) for k in ('next_id', 'step')})
    return result


def _state_copy_work(state):
    # The inherited conservative copy proxy, plus both scalar state entries.
    return legacy.copy_work(state, state) + 16


def _candidate_selection_work(n, m):
    # Per row: paired differences, means, variance/reduction, scalar eligibility
    # and score arithmetic; then a three-component minimum comparison proxy.
    return int(m * (6*n + 14) + 3*max(0, m-1))


def _metadata(state):
    return dict(width=width(state), params=params(state), step=int(state['step']),
                nonzero_params=sum(int(np.count_nonzero(v)) for v in state['p'].values()),
                model_sha256=model_digest(state), state_sha256=full_state_digest(state),
                state_bytes=state_bytes(state)+16, unit_ids=state['ids'].tolist(),
                unit_birth_events=state['born'].tolist(), next_id=int(state['next_id']))


def _validate(seed, arm, lr, schedule, x, y, xgate, ygate, h, epochs):
    if arm not in ARMS:
        raise ValueError(f'Unknown arm: {arm}')
    if not isinstance(seed, (int, np.integer)) or seed < 0:
        raise ValueError('seed must be a nonnegative integer')
    if not np.isfinite(lr) or lr <= 0:
        raise ValueError('lr must be finite and positive')
    epoch_learning_rate(lr, schedule, 0)
    if not isinstance(epochs, (int, np.integer)) or not 5 <= epochs <= 120 or epochs % 5:
        raise ValueError('epochs must be a multiple of five between 5 and 120')
    if not isinstance(h, (int, np.integer)) or not DEFAULT['min_width'] <= h <= DEFAULT['max_width']:
        raise ValueError('initial_width must be an integer in [4,48]')
    for features, labels, name in ((x, y, 'fit'), (xgate, ygate, 'gate')):
        if not isinstance(features, np.ndarray) or features.ndim != 2 or features.dtype != np.float64:
            raise ValueError(f'{name} features must be a float64 matrix')
        if not isinstance(labels, np.ndarray) or labels.ndim != 1 or not np.issubdtype(labels.dtype, np.integer):
            raise ValueError(f'{name} labels must be an integer vector')
        if len(features) != len(labels) or len(labels) < 2:
            raise ValueError(f'{name} features and labels must have >=2 matching rows')
        if not np.isfinite(features).all() or np.any(labels < 0) or np.any(labels >= NUM_CLASSES):
            raise ValueError(f'{name} values invalid; labels must lie in [0,5]')
    # Softmax residual rows sum to zero, so task-related proposal rank is at
    # most c-1. The prospective six-class adaptation is therefore [4,5].
    if x.shape[1] != xgate.shape[1] or x.shape[1] < NUM_CLASSES-1:
        raise ValueError('fit/gate dimensions must match and d>=5 for the inherited SVD birth recipe')


def run(seed, arm, lr, schedule, x, y, xgate, ygate, initial_width=8, epochs=120):
    """Return (result, selected_state, arrays); exceptions retain partial evidence.

    A failed run raises its original exception with `round4_partial` (JSON
    metadata) and `round4_partial_arrays` (NPZ-ready arrays) attached. Recorded
    work is a lower bound: an interrupted numerical operation may have mutated
    state before its work charge. The caller must persist both and fail closed.
    """
    context = dict(started=time.perf_counter(), state=None, alternatives=[],
                   ledger=None, history=[], events=[], arrays={}, epoch_streams=[],
                   gate_queries={}, inflight=None)
    try:
        return _run(seed, arm, lr, schedule, x, y, xgate, ygate,
                    initial_width, epochs, context)
    except BaseException as exc:
        # References stay live during unwinding, including partially updated
        # candidates. Do not repeat a gate query or make a fresh prediction.
        arrays = dict(context['arrays'])
        current = context['state']
        current_meta = _metadata(current) if current is not None else None
        if current is not None:
            arrays.update(flatten_state(current, 'partial_current_'))
        candidates = []
        for order, (kind, state, changed, amount) in enumerate(context['alternatives']):
            prefix = f'partial_candidate{order}_'
            arrays.update(flatten_state(state, prefix))
            candidates.append(dict(order=order, kind=kind, changed_ids=changed,
                                   amount=amount, array_prefix=prefix, **_metadata(state)))
        history = context['history']
        provisional = min(history, key=lambda row:(row['ce'],row['epoch'])) if history else None
        ledger = context['ledger']
        exc.round4_partial = dict(
            status='failed_partial', exception_type=type(exc).__name__, error=str(exc),
            request=dict(seed=int(seed), arm=arm, lr=float(lr), schedule=schedule,
                         initial_width=int(initial_width), epochs=int(epochs)),
            elapsed_seconds=time.perf_counter()-context['started'],
            cost=ledger.record() if ledger is not None else legacy.Ledger().record(),
            cost_lower_bound=True, failed_inflight_work_unknown=True,
            inflight=context['inflight'], history=history, events=context['events'],
            epoch_streams=context['epoch_streams'], gate_queries=context['gate_queries'],
            last_completed_checkpoint=history[-1]['epoch'] if history else None,
            provisional_selected_epoch=provisional['epoch'] if provisional else None,
            provisional_selected=provisional, provisional_terminal=current_meta,
            live_candidates=candidates, source_sha256=SOURCE_SHA256,
            outer_development_access=False, test_access=False,
            accounting_note='Completed ledger charges are retained. Failed/in-flight numerical or bookkeeping work may be missing; do not treat the partial total as exact or silently rerun.')
        exc.round4_partial_arrays = arrays
        raise


def _run(seed, arm, lr, schedule, x, y, xgate, ygate, initial_width, epochs, context):
    """Run a full-horizon learner and return (result, selected_state, arrays).

    `width`, `params`, `step`, and `final_model_sha256` in result refer to the
    gate-selected returned model. Explicit `selected` and `terminal` metadata
    distinguish its checkpoint from the final training state. `cost` charges
    the entire requested horizon, including subsequently rejected checkpoints.
    `arrays` contains e{epoch}_{p,m,v,age}_{w,b,v,c}, identity/scalar state, and
    stream_e{zero_based_epoch}_ids for exact minibatch reconstruction.
    """
    check_control()
    _validate(seed, arm, lr, schedule, x, y, xgate, ygate, initial_width, epochs)
    started = time.perf_counter()
    cfg = copy.deepcopy(DEFAULT)
    cfg.update(epochs=int(epochs), initial_width=int(initial_width),
               rank_mode='cached', screen_keep=1 if arm == 'screened' else 0)
    ledger = legacy.Ledger()
    state = legacy.init(seed, initial_width, d=x.shape[1], c=NUM_CLASSES)
    ledger.add('initialization', 8*params(state))
    history, events, epoch_streams, rank_diagnostics = [], [], [], []
    arrays = {}
    gate_queries = dict(calls=0, rows=0, forward_calls=0, forward_rows=0, by_purpose={})
    peak_branch_bytes = state_bytes(state)+16
    checkpoint_bytes = 0
    stream_bytes = 0
    gate_seconds = 0.
    best_epoch, best_ce = None, math.inf
    context.update(state=state, ledger=ledger, history=history, events=events,
                   arrays=arrays, epoch_streams=epoch_streams, gate_queries=gate_queries)

    def deadline():
        if time.perf_counter()-started > cfg['runtime_limit_seconds']:
            raise TimeoutError('Trial exceeded the 300-second elapsed runtime guard')

    def gate_query(model, purpose, accuracy=False):
        nonlocal gate_seconds
        tic = time.perf_counter()
        vec = legacy.losses(model, xgate, ygate)
        if not np.isfinite(vec).all():
            raise FloatingPointError('Nonfinite gate losses')
        work = legacy.loss_work(model, len(ygate))
        forwards = 1
        acc = None
        if accuracy:
            acc = float((legacy.forward(model, xgate)[0].argmax(axis=1) == ygate).mean())
            work += legacy.forward_work(model, len(ygate))
            forwards += 1
        category = 'checkpoint_gate' if purpose == 'checkpoint' else (
            'candidate_screen' if purpose == 'screen_midpoint' else 'validation')
        ledger.add(category, work, forwards*len(ygate))
        # Mean CE; optional argmax, equality and accuracy reduction allowance.
        ledger.add('checkpoint_arithmetic' if accuracy else 'gate_loss_reduction',
                   len(ygate)+1+(len(ygate)*(NUM_CLASSES+1)+2 if accuracy else 0))
        record = gate_queries['by_purpose'].setdefault(
            purpose, dict(calls=0, rows=0, forward_calls=0, forward_rows=0))
        for k, value in dict(calls=1, rows=len(ygate), forward_calls=forwards,
                             forward_rows=forwards*len(ygate)).items():
            gate_queries[k] += value
            record[k] += value
        gate_seconds += time.perf_counter()-tic
        return vec, float(vec.mean()), acc

    def checkpoint(epoch):
        nonlocal checkpoint_bytes, best_epoch, best_ce
        vec, ce, acc = gate_query(state, 'checkpoint', accuracy=True)
        arrays.update(flatten_state(state, f'e{epoch}_'))
        checkpoint_bytes += state_bytes(state)+16
        ledger.add('checkpoint_copy', _state_copy_work(state))
        ledger.add('checkpoint_selection', 2)
        improved = ce < best_ce
        if improved:
            best_ce, best_epoch = ce, epoch
        history.append(dict(epoch=int(epoch), ce=ce, accuracy=acc,
            gate_losses=vec.tolist(), is_new_best=bool(improved),
            best_epoch_so_far=int(best_epoch), total_work=ledger.total,
            elapsed_seconds=time.perf_counter()-started, **_metadata(state)))

    def prepare_stream(epoch):
        nonlocal stream_bytes
        ids = legacy.batches(seed, epoch, len(y), cfg['batch'])
        ordered = np.concatenate(ids)
        arrays[f'stream_e{epoch}_ids'] = ordered.copy()
        stream_bytes += ordered.nbytes
        rate = epoch_learning_rate(lr, schedule, epoch)
        ledger.add('epoch_stream_setup', 5*len(y)+(1 if schedule == 'constant' else 12))
        record = dict(epoch=int(epoch), learning_rate=rate,
                      minibatch_sha256=legacy.digest(ordered),
                      batch_lengths=[len(b) for b in ids], batches=len(ids))
        epoch_streams.append(record)
        return ids, record

    def fit_epoch(model, batches, record, category):
        deadline()
        context['inflight'] = dict(operation='train_epoch', category=category,
                                    epoch=record['epoch'], learning_rate=record['learning_rate'],
                                    state_sha256_before=full_state_digest(model))
        before = ledger.total
        updates, clipped = legacy.train(model, x, y, batches, record['learning_rate'],
                                        cfg, ledger, category)
        context['inflight'] = None
        return updates, clipped, ledger.total-before

    def public_candidate(row):
        return {k: v.tolist() if isinstance(v, np.ndarray) else v
                for k, v in row.items() if k != 'state'}

    checkpoint(0)
    for begin in range(0, epochs, cfg['period']):
        check_control()
        deadline()
        event = begin//cfg['period']+1
        streams = {e: prepare_stream(e) for e in range(begin, begin+cfg['period'])}
        if arm == 'fixed':
            for e in range(begin, begin+cfg['period']):
                fit_epoch(state, *streams[e], 'fit')
            checkpoint(begin+cfg['period'])
            continue

        for e in range(begin, begin+3):
            fit_epoch(state, *streams[e], 'fit')
        start_meta = _metadata(state)
        alternatives = [('continue', copy.deepcopy(state), [], 0)]
        context['alternatives'] = alternatives
        ledger.add('structure_copy', legacy.copy_work(state, state)+16)
        amounts = sorted({min(k, NUM_CLASSES-1, cfg['max_width']-width(state))
                          for k in cfg['nominal_growth']} - {0})
        proposal_info, ranked = None, []
        if amounts:
            outgoing, proposal_info = legacy.proposal(
                state, x, y, max(amounts), event, seed, False, ledger)
            if outgoing.shape != (max(amounts), NUM_CLASSES):
                raise AssertionError('Proposal dimension differs from requested birth amount')
            proposal_info.update(amounts=amounts, outgoing_directions=outgoing.tolist())
            for k in amounts:
                candidate = legacy.grow(state, outgoing[:k], event)
                if width(candidate)-width(state) != k:
                    raise AssertionError('Physical birth amount differs from requested amount')
                alternatives.append(('grow', candidate, candidate['ids'][-k:].tolist(), k))
                ledger.add('structure_copy', legacy.copy_work(state, candidate)+16)
        if arm in ('cached', 'screened') and width(state) > cfg['min_width']:
            ranked, _ = legacy.rank_units_cached(state, x, y, event, cfg, ledger, rank_diagnostics)
            counts = sorted({min(k, len(ranked), width(state)-cfg['min_width'])
                             for k in cfg['deletion']} - {0})
            for k in counts:
                indices = [r[1] for r in ranked[:k]]
                candidate = legacy.remove(state, indices)
                alternatives.append(('delete', candidate, state['ids'][indices].tolist(), -k))
                ledger.add('structure_copy', legacy.copy_work(state, candidate)+16)
        peak_branch_bytes = max(peak_branch_bytes, state_bytes(state)+16+
                                sum(state_bytes(t)+16 for _, t, _, _ in alternatives))
        rows = []
        for order, (kind, candidate, changed, amount) in enumerate(alternatives):
            initial_losses, initial_ce, _ = gate_query(candidate, 'candidate_initial')
            update_count, clips, work = fit_epoch(candidate, *streams[begin+3], 'branch_'+kind)
            refit_epochs = [begin+3]
            if arm != 'screened':
                updates, extra_clips, extra_work = fit_epoch(candidate, *streams[begin+4], 'branch_'+kind)
                update_count += updates
                clips += extra_clips
                work += extra_work
                refit_epochs.append(begin+4)
            vec, ce, _ = gate_query(candidate, 'screen_midpoint' if arm == 'screened' else 'candidate_final')
            rows.append(dict(order=order, kind=kind, state=candidate, width=width(candidate),
                params=params(candidate), changed_ids=changed, amount=amount,
                unit_ids=candidate['ids'].tolist(), unit_birth_events=candidate['born'].tolist(),
                initial_ce=initial_ce, initial_losses=initial_losses, losses=vec, ce=ce,
                updates=update_count, clipped=clips, fit_work=work,
                refit_epochs=refit_epochs,
                learning_rates=[streams[e][1]['learning_rate'] for e in refit_epochs],
                epoch_minibatch_sha256=[streams[e][1]['minibatch_sha256'] for e in refit_epochs],
                model_sha256=model_digest(candidate), state_sha256=full_state_digest(candidate)))
        screen_record = None
        if arm == 'screened':
            ranking = sorted(rows[1:], key=lambda r: (r['ce']+cfg['width_penalty']*r['width'],
                                                     r['width'], r['order']))
            m = len(ranking)
            ledger.add('screening_selection', 3*m+6*m*math.ceil(math.log2(max(2, m))))
            survivor_orders = [0]+[r['order'] for r in ranking[:1]]
            screen_record = dict(keep=1, survivor_orders=survivor_orders,
                ranking_orders=[r['order'] for r in ranking],
                screened_out_orders=[r['order'] for r in ranking[1:]],
                midpoint=[public_candidate(r) for r in rows])
            rows = [r for r in rows if r['order'] in survivor_orders]
            for row in rows:
                updates, clips, work = fit_epoch(row['state'], *streams[begin+4], 'branch_'+row['kind'])
                row['updates'] += updates
                row['clipped'] += clips
                row['fit_work'] += work
                vec, ce, _ = gate_query(row['state'], 'candidate_final')
                row.update(losses=vec, ce=ce, refit_epochs=[begin+3, begin+4],
                    learning_rates=[streams[e][1]['learning_rate'] for e in (begin+3, begin+4)],
                    epoch_minibatch_sha256=[streams[e][1]['minibatch_sha256'] for e in (begin+3, begin+4)],
                    model_sha256=model_digest(row['state']), state_sha256=full_state_digest(row['state']))
        chosen = legacy.select_candidate(rows, cfg)
        ledger.add('candidate_selection', _candidate_selection_work(len(ygate), len(rows)))
        state = chosen['state']
        context['state'] = state
        events.append(dict(event=event, epoch=begin+5, action=chosen['kind'],
            selected_order=chosen['order'], width_before=start_meta['width'], width_after=width(state),
            start_model_sha256=start_meta['model_sha256'], start_state_sha256=start_meta['state_sha256'],
            start_step=start_meta['step'], end_step=int(state['step']),
            start_unit_ids=start_meta['unit_ids'], end_unit_ids=state['ids'].tolist(),
            proposal=proposal_info, ablation_ranking=[dict(gain=a, index=b, id=c) for a,b,c in ranked],
            screen=screen_record, candidates=[public_candidate(r) for r in rows],
            refit_epoch_streams=[streams[e][1] for e in (begin+3, begin+4)],
            cost_cumulative=ledger.record()))
        # Rejects have no role in later blocks. Release model/optimizer arrays;
        # all retained event evidence above is plain scalars/lists.
        if arm == 'screened':
            del ranking, row
        del alternatives, rows, chosen, candidate
        context['alternatives'] = []
        checkpoint(begin+5)

    terminal_meta = _metadata(state)
    selected = load_checkpoint(arrays, best_epoch)
    ledger.add('selected_restore_copy', _state_copy_work(selected))
    selected_meta = _metadata(selected)
    if selected_meta['state_sha256'] != next(r['state_sha256'] for r in history if r['epoch'] == best_epoch):
        raise AssertionError('Restored selected checkpoint differs from recorded full state')
    nonstructural = {'fit', 'initialization', 'checkpoint_gate', 'checkpoint_arithmetic',
                     'checkpoint_copy', 'checkpoint_selection', 'selected_restore_copy', 'epoch_stream_setup'}
    result = dict(seed=int(seed), arm=arm, lr=float(lr), schedule=schedule,
        config=cfg, history=history, events=events, epoch_streams=epoch_streams,
        cost=ledger.record(), structural_work=sum(v for k,v in ledger.work.items() if k not in nonstructural),
        gate_queries=gate_queries, rank_diagnostics=rank_diagnostics,
        learner_seconds=time.perf_counter()-started, gate_evaluation_seconds=gate_seconds,
        selected_epoch=int(best_epoch), selected_gate_ce=best_ce, selected=selected_meta,
        terminal_epoch=int(epochs), terminal=terminal_meta, terminal_width=terminal_meta['width'],
        terminal_model_sha256=terminal_meta['model_sha256'], terminal_state_sha256=terminal_meta['state_sha256'],
        width=selected_meta['width'], params=selected_meta['params'], step=selected_meta['step'],
        nonzero_params=selected_meta['nonzero_params'], final_model_sha256=selected_meta['model_sha256'],
        final_state_sha256=selected_meta['state_sha256'], final_state_bytes=selected_meta['state_bytes'],
        dense_forward_work_per_example=legacy.forward_work(selected, 1),
        peak_branch_state_bytes=int(peak_branch_bytes), checkpoint_state_bytes=int(checkpoint_bytes),
        archived_stream_bytes=int(stream_bytes),
        rank_working_array_upper_bytes=max((r.get('working_array_upper_bytes',0) for r in rank_diagnostics), default=0),
        source_sha256=SOURCE_SHA256,
        selection_policy='Lowest gate CE over epochs0,5,...horizon; exact ties select earliest; full horizon is charged.',
        cost_basis='Inherited round2 Stage B formulas plus declared epoch-stream, gate-reduction, candidate-selection, checkpoint-selection/full-state-copy work. Hashing/logging/serialization are instrumentation, included in learner wall time where executed but not proxy work.',
        output_classes=NUM_CLASSES, outer_development_access=False, test_access=False,
        shadows=False)
    deadline()
    return result, selected, arrays
