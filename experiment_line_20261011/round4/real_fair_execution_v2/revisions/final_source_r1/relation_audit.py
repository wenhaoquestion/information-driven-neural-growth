"""Independent equations over real E14 observations; no learner or RNG calls.

Each API rejects incomplete witnesses. Untriggered fallback is reported as such,
never as observed coverage. Proposal factors use the separately bound audit.
"""
import math
import numpy as np
from journal_reader import need, equal

GROUPS = ('p', 'm', 'v', 'age')
KEYS = ('w', 'b', 'v', 'c')
ATOL = 1e-14
RTOL = 1e-13
MAX_TENSOR_BYTES = 345600
MAX_PACKED_BYTES = 3102 * 48 * 8


def _keys(value, names, label):
    need(type(value) is dict and set(value) == set(names), label + ' fields')


def _array(raw, value):
    if isinstance(value, np.ndarray):
        array = value
    else:
        need(raw is not None, 'array reader required')
        array = raw.array(value)
    need(isinstance(array, np.ndarray) and array.dtype in
         (np.dtype('float64'), np.dtype('int64'), np.dtype('bool'))
         and bool(np.isfinite(array).all()), 'array dtype/finite')
    return array


def _same(a, b, label, exact=False):
    need(a.shape == b.shape and a.dtype == b.dtype and np.isfinite(a).all()
         and np.isfinite(b).all(), label + ' shape/dtype/finite')
    if exact or a.dtype != np.float64:
        need(np.array_equal(a, b), label + ' exact values')
        return 0.
    need(np.allclose(a, b, rtol=RTOL, atol=ATOL), label + ' numerical values')
    return float(np.max(np.abs(a-b))) if a.size else 0.


def _scalar(actual, expected, label):
    need(math.isfinite(float(actual)) and math.isfinite(float(expected))
         and math.isclose(float(actual), float(expected), rel_tol=RTOL, abs_tol=ATOL), label)


def _state(raw, value):
    _keys(value, ('p', 'm', 'v', 'age', 'ids', 'born', 'step', 'next_id'), 'state')
    state = {g: {k: _array(raw, a) for k, a in value[g].items()} for g in GROUPS}
    state.update(ids=_array(raw, value['ids']), born=_array(raw, value['born']),
                 step=value['step'], next_id=value['next_id'])
    h = len(state['ids'])
    need(1 <= h <= 48 and type(state['step']) is int and 0 <= state['step'] <= 3000
         and type(state['next_id']) is int, 'state width/clock')
    shapes = dict(w=(36, h), b=(h,), v=(h, 6), c=(6,))
    for group in GROUPS:
        _keys(state[group], KEYS, 'state group')
        for key in KEYS:
            a = state[group][key]
            need(a.shape == shapes[key] and a.dtype == (np.int64 if group == 'age' else np.float64),
                 'state field geometry')
            if group == 'age':
                need(bool(((a >= 0) & (a <= state['step'])).all()), 'coordinate age bounds')
            if group == 'v':
                need(bool((a >= 0).all()), 'second moment nonnegative')
    for key in ('ids', 'born'):
        need(state[key].dtype == np.int64 and state[key].shape == (h,), 'identity geometry')
    need(len(set(map(int, state['ids']))) == h and bool((state['ids'] >= 0).all())
         and state['next_id'] > int(state['ids'].max()), 'stable identities')
    need(bool(((state['born'] >= 0) & (state['born'] <= 24)).all()), 'birth clocks')
    return state


def _exact_state(a, b, label):
    for group in GROUPS:
        for key in KEYS:
            _same(a[group][key], b[group][key], label + '/' + group + '/' + key, exact=True)
    for key in ('ids', 'born'):
        _same(a[key], b[key], label + '/' + key, exact=True)
    equal([a['step'], a['next_id']], [b['step'], b['next_id']])


def _rows(x, y):
    need(isinstance(x, np.ndarray) and isinstance(y, np.ndarray)
         and x.dtype == np.float64 and y.dtype == np.int64 and x.ndim == 2
         and x.shape[1] == 36 and y.shape == (len(x),) and 1 <= len(y) <= 3102
         and np.isfinite(x).all() and bool(((y >= 0) & (y < 6)).all()), 'actual row geometry')


def _losses(logits, y):
    shifted = logits - logits.max(axis=1, keepdims=True)
    exponents = np.exp(shifted)
    totals = exponents.sum(axis=1, keepdims=True)
    need(np.isfinite(totals).all() and bool((totals > 0).all()), 'independent softmax denominator')
    losses = np.log(totals[:, 0]) - shifted[np.arange(len(y)), y]
    need(np.isfinite(losses).all(), 'independent losses finite')
    return exponents/totals, losses


def _forward(state, x, y):
    _rows(x, y)
    hidden = np.tanh(x @ state['p']['w'] + state['p']['b'])
    logits = hidden @ state['p']['v'] + state['p']['c']
    probabilities, losses = _losses(logits, y)
    return hidden, logits, probabilities, losses, logits.argmax(axis=1) == y


def check_metric(raw, state, metric, x, y, correctness=False):
    """Reconstruct an actual forward and its full retained metric vectors."""
    s = _state(raw, state)
    _keys(metric, ('losses', 'ce', 'correct', 'accuracy') if correctness else ('losses', 'ce'), 'metric')
    _, _, _, expected, correct = _forward(s, x, y)
    losses = _array(raw, metric['losses'])
    error = _same(losses, expected, 'metric forward losses')
    _scalar(metric['ce'], float(losses.mean()), 'metric loss reduction')
    if correctness:
        observed = _array(raw, metric['correct'])
        need(observed.shape == correct.shape and observed.dtype == np.bool_, 'metric correctness dtype/shape')
        _same(observed, correct, 'metric forward correctness', exact=True)
        _scalar(metric['accuracy'], float(observed.mean()), 'metric accuracy reduction')
    return dict(metric_forward_checks=1, rows=len(y), width=len(s['ids']),
                max_abs_error=error, tolerance=dict(rtol=RTOL, atol=ATOL))


def _update(before, after, x, y, ids, lr, clip):
    hidden, _, residual, _, _ = _forward(before, x[ids], y[ids])
    residual[np.arange(len(ids)), y[ids]] -= 1
    residual /= len(ids)
    dh = (residual @ before['p']['v'].T) * (1-hidden*hidden)
    gradients = dict(w=x[ids].T @ dh, b=dh.sum(0), v=hidden.T @ residual, c=residual.sum(0))
    norm = float(np.sqrt(sum(np.sum(gradients[k]*gradients[k]) for k in KEYS)))
    need(math.isfinite(norm), 'gradient norm finite')
    multiplier = min(1., clip/max(norm, 1e-300))
    error = 0.
    for k in KEYS:
        grad = gradients[k]*multiplier
        m = .9*before['m'][k] + .1*grad
        v = .999*before['v'][k] + (.001*grad)*grad
        age = before['age'][k]+1
        p = before['p'][k] - (lr*(m/(1-.9**age)))/(np.sqrt(v/(1-.999**age))+1e-8)
        for group, expected in (('p', p), ('m', m), ('v', v), ('age', age)):
            error = max(error, _same(after[group][k], expected, 'batch '+group+'/'+k, exact=group=='age'))
    for key in ('ids', 'born'):
        _same(after[key], before[key], 'batch '+key, exact=True)
    equal([after['step'], after['next_id']], [before['step']+1, before['next_id']])
    return dict(clipped=int(multiplier < 1.), gradient_norm=norm, multiplier=multiplier, max_abs_error=error)


def check_epoch(raw, before, after, wrapper, data, expected_batches, lr=.003, clip=5.):
    """Check all 25 actual updates, including the final 30-row batch."""
    _keys(wrapper, ('summary', 'batch_witness'), 'epoch wrapper')
    witness = wrapper['batch_witness']
    _keys(witness, ('schema', 'complete', 'count', 'fields', 'ids', 'born', 'steps', 'next_ids',
                    'batch_ids', 'batch_offsets', 'clipped_cumulative'), 'epoch witness')
    need(witness['schema'] == 'E14-epoch-batch-witness-v1' and witness['complete'] is True
         and type(witness['count']) is int and witness['count'] == 25, 'complete 25-batch observation')
    _rows(data.x, data.y)
    need(len(data.y) == 3102 and isinstance(expected_batches, (tuple, list)) and len(expected_batches) == 25,
         'full real epoch and actual stream')
    need(math.isfinite(lr) and math.isfinite(clip) and lr > 0 and clip > 0, 'audit optimizer scalars')
    old, terminal = _state(raw, before), _state(raw, after)
    h = len(old['ids'])
    fields = {g: {k: _array(raw, a) for k, a in witness['fields'][g].items()} for g in GROUPS}
    _keys(witness['fields'], GROUPS, 'epoch field groups')
    for group in GROUPS:
        _keys(fields[group], KEYS, 'epoch group')
        for key in KEYS:
            a = fields[group][key]
            need(a.shape == (25,)+old[group][key].shape and a.dtype == old[group][key].dtype
                 and a.nbytes <= MAX_TENSOR_BYTES, 'stacked epoch field geometry')
    identity = {k: _array(raw, witness[k]) for k in ('ids', 'born', 'steps', 'next_ids', 'clipped_cumulative')}
    for key, a in identity.items():
        need(a.dtype == np.int64 and a.shape == ((25, h) if key in ('ids', 'born') else (25,)),
             'epoch identity/counter geometry')
    ids, offsets = _array(raw, witness['batch_ids']), _array(raw, witness['batch_offsets'])
    need(ids.dtype == offsets.dtype == np.int64 and ids.shape == (3102,) and offsets.shape == (26,),
         'epoch batch encoding')
    _same(offsets, np.asarray(list(range(0, 3073, 128))+[3102], dtype=np.int64), 'actual batch offsets', exact=True)
    _same(np.sort(ids), np.arange(3102, dtype=np.int64), 'full actual epoch permutation', exact=True)
    clipped = 0
    max_error = max_norm = 0.
    for i in range(25):
        actual_ids = ids[offsets[i]:offsets[i+1]]
        _same(actual_ids, _array(raw, expected_batches[i]), 'actual paired batch stream', exact=True)
        current = dict({g: {k: fields[g][k][i] for k in KEYS} for g in GROUPS},
            ids=identity['ids'][i], born=identity['born'][i],
            step=int(identity['steps'][i]), next_id=int(identity['next_ids'][i]))
        current = _state(None, current)
        result = _update(old, current, data.x, data.y, actual_ids, lr, clip)
        clipped += result['clipped']
        need(int(identity['clipped_cumulative'][i]) == clipped, 'actual cumulative clipping count')
        max_error, max_norm = max(max_error, result['max_abs_error']), max(max_norm, result['gradient_norm'])
        old = current
    _exact_state(old, terminal, 'last actual batch equals durable after-state')
    equal(wrapper['summary'], [25, clipped])
    return dict(independent_gradient_adam_checks=25, rows=3102, batches=25, final_batch_rows=30,
        parameter_updates=25*(43*h+6), clipped_batches=clipped, maximum_gradient_norm=max_norm,
        max_abs_error=max_error, complete_batch_coverage=True, tolerance=dict(rtol=RTOL, atol=ATOL))


def _unpack(raw, packed):
    _keys(packed, ('dtype', 'shape', 'row_offsets', 'chunks'), 'packed array')
    shape, offsets, chunks = packed['shape'], packed['row_offsets'], packed['chunks']
    need(type(shape) is list and 1 <= len(shape) <= 3 and all(type(x) is int and x >= 0 for x in shape)
         and packed['dtype'] in ('<f8', '<i8', '|b1'), 'packed array geometry')
    dtype = np.dtype(packed['dtype'])
    row_bytes = math.prod(shape[1:])*dtype.itemsize
    need(0 < row_bytes <= MAX_TENSOR_BYTES and math.prod(shape)*dtype.itemsize <= MAX_PACKED_BYTES,
         'packed allocation bound')
    stride = max(1, MAX_TENSOR_BYTES//row_bytes)
    expected_offsets = list(range(0, shape[0], stride))+[shape[0]]
    equal(offsets, expected_offsets)
    need(type(chunks) is list and len(chunks) == len(offsets)-1 <= 64, 'packed chunk count')
    arrays = []
    for a, b, ref in zip(offsets, offsets[1:], chunks):
        value = _array(raw, ref)
        need(value.dtype == dtype and value.shape == (b-a,)+tuple(shape[1:])
             and value.nbytes <= MAX_TENSOR_BYTES, 'packed chunk shape/bytes')
        arrays.append(value)
    return np.concatenate(arrays, axis=0) if arrays else np.empty(tuple(shape), dtype=dtype)


def _unpack_tree(raw, value):
    if type(value) is dict:
        if set(value) == {'dtype', 'shape', 'row_offsets', 'chunks'}:
            return _unpack(raw, value)
        return {k: _unpack_tree(raw, v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_unpack_tree(raw, v) for v in value]
    return value


def check_rank(raw, state, wrapper, x, y, event, cfg):
    """Check cached operands/trigger and every actually executed fallback unit."""
    _keys(wrapper, ('summary', 'rank_witness'), 'rank wrapper')
    witness = _unpack_tree(raw, wrapper['rank_witness'])
    _keys(witness, ('schema', 'complete', 'cached_start', 'cached_finish', 'rank_finish', 'cached_units',
                    'cached_losses', 'fallback_base', 'fallback_units', 'fallback_losses', 'fallback_states'), 'rank witness')
    need(witness['schema'] == 'E14-rank-witness-v1' and witness['complete'] is True, 'complete rank observation')
    s = _state(raw, state)
    _rows(x, y)
    need(len(y) == 3102 and type(event) is int and 1 <= event <= 24, 'ranking rows/event')
    probation = cfg.get('probation', 2)
    need(type(probation) is int and probation >= 0, 'ranking probation')
    eligible = np.flatnonzero(event-s['born'] >= probation)
    e, h = len(eligible), len(s['ids'])
    start, finish, final = witness['cached_start'], witness['cached_finish'], witness['rank_finish']
    _keys(start, ('eligible', 'hidden', 'logits', 'base', 'event', 'probation'), 'cached start')
    _keys(finish, ('scores', 'absolute_bound', 'scale', 'tolerance', 'gaps', 'ambiguous', 'metadata'), 'cached finish')
    _keys(final, ('scores', 'base', 'metadata'), 'rank finish')
    equal([start['event'], start['probation']], [event, probation])
    _same(start['eligible'], eligible, 'actual eligible physical indices', exact=True)
    hidden, logits, _, losses, _ = _forward(s, x, y)
    error = max(_same(start['hidden'], hidden, 'cached actual hidden'),
                _same(start['logits'], logits, 'cached actual logits'),
                _same(start['base'], losses, 'cached actual base losses'))
    cached_units, cached_losses = witness['cached_units'], witness['cached_losses']
    need(type(cached_units) is list and len(cached_units) == e and cached_losses.shape == (e, len(y))
         and cached_losses.dtype == np.float64, 'all eligible cached units observed')
    cached_scores = []
    for position, j in enumerate(eligible):
        row = cached_units[position]
        _keys(row, ('physical_index', 'stable_id', 'score'), 'cached unit')
        equal([row['physical_index'], row['stable_id']], [int(j), int(s['ids'][j])])
        deleted_logits = start['logits'] - start['hidden'][:, j, None]*s['p']['v'][j, None, :]
        _, expected = _losses(deleted_logits, y)
        error = max(error, _same(cached_losses[position], expected, 'cached per-unit actual losses'))
        _scalar(row['score'], float((cached_losses[position]-start['base']).mean()), 'cached score relation')
        cached_scores.append((row['score'], int(j), int(s['ids'][j])))
    cached_scores.sort()
    equal(finish['scores'], cached_scores)
    bound = np.abs(start['hidden']) @ np.abs(s['p']['v'])
    error = max(error, _same(finish['absolute_bound'], bound, 'actual cancellation bound'))
    scale = max(1., float(np.max(np.abs(start['logits']))), float(np.max(finish['absolute_bound'])))
    _scalar(finish['scale'], scale, 'actual cancellation scale')
    tolerance = max(1e-12, 128*np.finfo(np.float64).eps*(36+h+6+1)*scale)
    _scalar(finish['tolerance'], tolerance, 'cached cancellation tolerance')
    gaps = np.diff([r[0] for r in cached_scores])
    error = max(error, _same(finish['gaps'], gaps, 'actual cached adjacent gaps'))
    ambiguous = bool(np.any(gaps <= 2*tolerance))
    need(type(finish['ambiguous']) is bool and finish['ambiguous'] == ambiguous, 'actual fallback trigger')
    metadata = dict(event=event, width=h, eligible=e, path='cached', fallback=False,
        tolerance=finish['tolerance'], minimum_adjacent_gap=float(gaps.min()) if len(gaps) else None, unit_chunk_size=1)
    equal(finish['metadata'], metadata)
    fallback_units, fallback_losses = witness['fallback_units'], witness['fallback_losses']
    need(type(fallback_units) is list and fallback_losses.dtype == np.float64, 'fallback observation arrays')
    metric_forwards = 1
    if ambiguous:
        need(witness['fallback_base'] is not None and len(fallback_units) == e
             and fallback_losses.shape == (e, len(y)) and witness['fallback_states'] is not None,
             'triggered fallback must retain every actual state/loss')
        _, _, _, baseline, _ = _forward(s, x, y)
        metric_forwards += 1
        error = max(error, _same(witness['fallback_base'], baseline, 'actual fallback baseline'))
        stack = witness['fallback_states']
        _keys(stack, ('fields', 'ids', 'born', 'steps', 'next_ids'), 'fallback states')
        _keys(stack['fields'], GROUPS, 'fallback state groups')
        for group in GROUPS:
            _keys(stack['fields'][group], KEYS, 'fallback state fields')
            for key in KEYS:
                shape = s[group][key].shape
                shape = ((36, h-1) if key == 'w' else (h-1, 6) if key == 'v'
                         else (h-1,) if key == 'b' else shape)
                a = stack['fields'][group][key]
                need(a.shape == (e,)+shape and a.dtype == s[group][key].dtype, 'fallback stacked state geometry')
        for key in ('ids', 'born', 'steps', 'next_ids'):
            a = stack[key]
            need(a.dtype == np.int64 and a.shape == ((e, h-1) if key in ('ids', 'born') else (e,)),
                 'fallback identities/clocks')
        result_scores = []
        for position, j in enumerate(eligible):
            row = fallback_units[position]
            _keys(row, ('physical_index', 'stable_id', 'score'), 'fallback unit')
            equal([row['physical_index'], row['stable_id']], [int(j), int(s['ids'][j])])
            current = dict({g: {k: stack['fields'][g][k][position] for k in KEYS} for g in GROUPS},
                ids=stack['ids'][position], born=stack['born'][position],
                step=int(stack['steps'][position]), next_id=int(stack['next_ids'][position]))
            current = _state(None, current)
            keep = [i for i in range(h) if i != int(j)]
            expected = {k: ({q: np.take(a, keep, axis=1 if q == 'w' else 0) if q != 'c' else a
                for q, a in v.items()} if k in GROUPS else np.take(v, keep) if k in ('ids', 'born') else v)
                for k, v in s.items()}
            _exact_state(current, expected, 'actual physical fallback deletion')
            _, _, _, expected_losses, _ = _forward(current, x, y)
            metric_forwards += 1
            error = max(error, _same(fallback_losses[position], expected_losses, 'actual fallback unit losses'))
            _scalar(row['score'], float((fallback_losses[position]-witness['fallback_base']).mean()), 'fallback score relation')
            result_scores.append((row['score'], int(j), int(s['ids'][j])))
        result_scores.sort()
        expected_base = witness['fallback_base']
        metadata.update(path='tie_fallback', fallback=True)
    else:
        need(witness['fallback_base'] is None and not fallback_units
             and fallback_losses.shape == (0, len(y)) and witness['fallback_states'] is None,
             'untriggered fallback has no fabricated observations')
        result_scores, expected_base = cached_scores, start['base']
    equal(final['scores'], result_scores)
    _same(final['base'], expected_base, 'actual rank final baseline', exact=True)
    equal(final['metadata'], metadata)
    summary = wrapper['summary']
    need(isinstance(summary, (tuple, list)) and len(summary) == 3, 'unaltered rank summary')
    equal(summary[0], result_scores)
    _same(_array(raw, summary[1]), expected_base, 'learner rank summary baseline', exact=True)
    equal(summary[2], metadata)
    return dict(cached_units_checked=e, fallback_triggered=ambiguous,
        fallback_units_checked=e if ambiguous else 0,
        fallback_coverage='actual_all_eligible_units' if ambiguous else 'not_triggered',
        ranking_forward_checks=metric_forwards, cached_deleted_logits_checks=e,
        max_abs_error=error, complete_executed_branch_coverage=True,
        tolerance=dict(rtol=RTOL, atol=ATOL))
