"""Detached actual-operation witnesses; wrappers never replace learner summaries.

Only the admitted caller may execute these wrappers. No file or data loader is
provided. Epoch tensors contain the 25 actual after-states, not a replay.
"""
import numpy as np
import numerics as num

GROUPS = ('p', 'm', 'v', 'age')
KEYS = ('w', 'b', 'v', 'c')
MAX_TENSOR_BYTES = 345600
BATCHES = 25
ROWS = 3102


def _need(condition, message):
    if not condition:
        raise RuntimeError('observation: ' + message)


def _copy(value):
    if isinstance(value, np.ndarray):
        return value.copy(order='C')
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, dict):
        return {k: _copy(v) for k, v in value.items()}
    if isinstance(value, tuple):
        return tuple(_copy(v) for v in value)
    if isinstance(value, list):
        return [_copy(v) for v in value]
    return value


def _geometry(state):
    h = len(state['ids'])
    _need(1 <= h <= 48, 'width')
    shapes = dict(w=(36, h), b=(h,), v=(h, 6), c=(6,))
    _need(set(state) == {'p', 'm', 'v', 'age', 'ids', 'born', 'step', 'next_id'}, 'state fields')
    for group in GROUPS:
        _need(set(state[group]) == set(KEYS), 'state group fields')
        for key in KEYS:
            a = state[group][key]
            _need(isinstance(a, np.ndarray) and a.shape == shapes[key]
                  and a.dtype == (np.int64 if group == 'age' else np.float64), 'state tensor geometry')
    for key in ('ids', 'born'):
        _need(state[key].dtype == np.int64 and state[key].shape == (h,), 'identity geometry')
    return h


def _state_stack(states):
    """Stack already detached complete states, retaining all 18 array fields."""
    _need(bool(states), 'nonempty fallback state stack')
    return dict(fields={group: {key: np.stack([s[group][key] for s in states])
                                for key in KEYS} for group in GROUPS},
                ids=np.stack([s['ids'] for s in states]), born=np.stack([s['born'] for s in states]),
                steps=np.asarray([s['step'] for s in states], dtype=np.int64),
                next_ids=np.asarray([s['next_id'] for s in states], dtype=np.int64))


def _packed(array):
    """Lossless ordered axis-zero shards, each within the literal tensor cap."""
    _need(isinstance(array, np.ndarray) and array.ndim >= 1
          and array.dtype in (np.dtype('float64'), np.dtype('int64'), np.dtype('bool')), 'packed array type')
    row_bytes = int(np.prod(array.shape[1:], dtype=np.int64)) * array.dtype.itemsize
    _need(0 < row_bytes <= MAX_TENSOR_BYTES, 'packed row bound')
    stride = max(1, MAX_TENSOR_BYTES // row_bytes)
    offsets = list(range(0, len(array), stride)) + [len(array)]
    chunks = [array[a:b].copy(order='C') for a, b in zip(offsets, offsets[1:])]
    _need(all(chunk.nbytes <= MAX_TENSOR_BYTES for chunk in chunks), 'packed chunk byte bound')
    return dict(dtype=array.dtype.str, shape=list(array.shape), row_offsets=offsets, chunks=chunks)


def _pack_tree(value):
    if isinstance(value, np.ndarray):
        return _packed(value)
    if isinstance(value, dict):
        return {k: _pack_tree(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_pack_tree(v) for v in value]
    return value


class EpochObservation:
    def __init__(self, state, batches):
        h = _geometry(state)
        _need(isinstance(batches, (tuple, list)) and len(batches) == BATCHES, '25 actual batches required')
        self.h = h
        self.count = self.used = 0
        self.fields = {group: {key: np.empty((BATCHES,) + state[group][key].shape,
                                            dtype=state[group][key].dtype) for key in KEYS}
                       for group in GROUPS}
        self.ids = np.empty((BATCHES, h), dtype=np.int64)
        self.born = np.empty((BATCHES, h), dtype=np.int64)
        self.steps = np.empty(BATCHES, dtype=np.int64)
        self.next_ids = np.empty(BATCHES, dtype=np.int64)
        self.batch_ids = np.empty(ROWS, dtype=np.int64)
        self.offsets = np.empty(BATCHES + 1, dtype=np.int64)
        self.offsets[0] = 0
        self.clipped = np.empty(BATCHES, dtype=np.int64)

    def __call__(self, state, actual_ids, cumulative_clipped):
        _need(self.count < BATCHES and _geometry(state) == self.h, 'epoch callback state/count')
        _need(isinstance(actual_ids, np.ndarray) and actual_ids.dtype == np.int64
              and actual_ids.ndim == 1 and 1 <= len(actual_ids) <= 128
              and self.used + len(actual_ids) <= ROWS, 'actual batch indices')
        slot, end = self.count, self.used + len(actual_ids)
        for group in GROUPS:
            for key in KEYS:
                self.fields[group][key][slot] = state[group][key]
        self.ids[slot], self.born[slot] = state['ids'], state['born']
        self.steps[slot], self.next_ids[slot] = state['step'], state['next_id']
        self.batch_ids[self.used:end] = actual_ids
        self.clipped[slot] = cumulative_clipped
        self.offsets[slot+1] = end
        # Publish a completed observation only after every actual field copied.
        self.used, self.count = end, slot+1

    def export(self, complete=False):
        n = self.count
        if complete:
            _need(n == BATCHES and self.used == ROWS, 'incomplete successful epoch observation')
        take = lambda a: a[:n].copy(order='C')
        result = dict(schema='E14-epoch-batch-witness-v1', complete=bool(complete), count=n,
            fields={group: {key: take(self.fields[group][key]) for key in KEYS} for group in GROUPS},
            ids=take(self.ids), born=take(self.born), steps=take(self.steps), next_ids=take(self.next_ids),
            batch_ids=self.batch_ids[:self.used].copy(), batch_offsets=self.offsets[:n+1].copy(),
            clipped_cumulative=take(self.clipped))
        _need(all(a.nbytes <= MAX_TENSOR_BYTES for fields in result['fields'].values() for a in fields.values()),
              'epoch tensor byte bound')
        return result


class RankObservation:
    def __init__(self):
        self.start = self.finish = self.final = self.fallback_base = None
        self.cached = []
        self.fallback = []

    def __call__(self, kind, actual):
        if kind == 'cached_start':
            _need(self.start is None, 'duplicate cached start')
            self.start = _copy(actual)
        elif kind == 'cached_unit':
            _need(self.start is not None and self.finish is None and len(self.cached) < 48, 'cached observation order')
            self.cached.append(_copy(actual))
        elif kind == 'cached_finish':
            _need(self.start is not None and self.finish is None, 'cached finish order')
            self.finish = _copy(actual)
        elif kind == 'fallback_start':
            _need(self.finish is not None and self.finish['ambiguous'] and self.fallback_base is None,
                  'fallback requires actual cached ambiguity')
            self.fallback_base = _copy(actual['base'])
        elif kind == 'fallback_unit':
            _need(self.fallback_base is not None and self.final is None and len(self.fallback) < 48,
                  'fallback observation order')
            _geometry(actual['state'])
            self.fallback.append(_copy(actual))
        elif kind == 'rank_finish':
            _need(self.finish is not None and self.final is None, 'rank finish order')
            self.final = _copy(actual)
        else:
            raise RuntimeError('unknown rank observation kind')

    def export(self, complete=False):
        if complete:
            _need(self.start is not None and self.finish is not None and self.final is not None,
                  'missing successful rank phases')
            e = len(self.start['eligible'])
            _need(len(self.cached) == e, 'missing cached unit observation')
            _need((self.finish['ambiguous'] and self.fallback_base is not None and len(self.fallback) == e)
                  or (not self.finish['ambiguous'] and self.fallback_base is None and not self.fallback),
                  'missing or extraneous fallback observation')
        unit_rows = lambda rows: [dict(physical_index=r['physical_index'], stable_id=r['stable_id'],
                                     score=r['score']) for r in rows]
        losses = lambda rows: np.stack([r['losses'] for r in rows]) if rows else np.empty((0, ROWS), dtype=np.float64)
        value = dict(schema='E14-rank-witness-v1', complete=bool(complete), cached_start=self.start,
            cached_finish=self.finish, rank_finish=self.final,
            cached_units=unit_rows(self.cached), cached_losses=losses(self.cached),
            fallback_base=self.fallback_base, fallback_units=unit_rows(self.fallback),
            fallback_losses=losses(self.fallback),
            fallback_states=_state_stack([r['state'] for r in self.fallback]) if self.fallback else None)
        return _pack_tree(value)


def _retain(exc, operation, state, collector):
    try:
        prefix = collector.export(complete=False) if collector is not None else None
        num._retain_partial(exc, operation, state, observation_prefix=prefix,
                            observation_complete=False)
    except BaseException:
        # Keep the original exception and real live state even if prefix packing
        # itself cannot allocate. Existing nested numerical partials remain.
        try:
            num._retain_partial(exc, operation, state, observation_complete=False,
                                observation_prefix_unavailable=True)
        except BaseException:
            pass


def observe_epoch(state, x, y, batches, *, lr=.003, clip=5., progress=None):
    collector = None
    try:
        _need(x.shape == (ROWS, 36) and y.shape == (ROWS,), 'real epoch shape')
        collector = EpochObservation(state, batches)
        summary = num.train_epoch(state, x, y, batches, lr=lr, clip=clip,
                                  progress=progress, observer=collector)
        witness = collector.export(complete=True)
        _need(summary[0] == witness['count'] and summary[1] == int(witness['clipped_cumulative'][-1]),
              'epoch summary differs from actual callbacks')
        return dict(summary=summary, batch_witness=witness)
    except BaseException as exc:
        _retain(exc, 'observation.train_epoch', state, collector)
        raise


def observe_rank(state, x, y, event, cfg):
    collector = None
    try:
        _need(x.shape == (ROWS, 36) and y.shape == (ROWS,), 'real ranking shape')
        collector = RankObservation()
        summary = num.rank_cached(state, x, y, event, cfg, observer=collector)
        return dict(summary=summary, rank_witness=collector.export(complete=True))
    except BaseException as exc:
        _retain(exc, 'observation.rank_cached', state, collector)
        raise
