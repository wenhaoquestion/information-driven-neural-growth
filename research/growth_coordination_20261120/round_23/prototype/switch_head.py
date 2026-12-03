"""Switch the fixed Round 22 split rule at an original effective issue."""
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import resource
import struct
import sys
from time import perf_counter

import numpy as np

if not (Path(__file__).resolve().parent / 'gate_head.py').is_file():
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'round_22/prototype'))
import gate_head as fixed

RULES = ('guarded', 'unguarded')
PHASES = ('warm', 'cut_work', 'scored')


def _json(value):
    def scalar(v):
        if isinstance(v, np.generic):
            return v.item()
        raise TypeError(f'non-JSON value {type(v).__name__}')
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False, default=scalar).encode()


def forecast_digest(panel):
    h = hashlib.sha256(b'forecast\0' + struct.pack('<i', panel.block_id))
    for a in (panel.probabilities, panel.a_probabilities):
        h.update(np.ascontiguousarray(a, dtype='<f8').view(np.uint8))
    return h.hexdigest()


def search_digest(panel):
    return hashlib.sha256(b'search\0' + struct.pack('<i', panel.block_id) + _json(panel.ranking)).hexdigest()


def path_digest(hex_digests):
    h = hashlib.sha256()
    for digest in hex_digests:
        h.update(bytes.fromhex(digest))
    return h.hexdigest()


class SwitchHead(fixed.GateHead):
    def __init__(self, width, mode, delay, warm_blocks, *, allowed_predicates=None):
        if mode not in RULES:
            raise ValueError('expected guarded or unguarded')
        super().__init__(width, mode, delay, warm_blocks, allowed_predicates=allowed_predicates)

    def set_rule(self, mode):
        if mode not in RULES:
            raise ValueError('expected guarded or unguarded')
        self.mode = mode
        self._engine.policy = mode

    def clone(self):
        other = object.__new__(type(self))
        other.mode = self.mode
        other._engine = deepcopy(self._engine)
        return other

    def learning_digest(self):
        e = self._engine
        h = hashlib.sha256(b'R23-operational-v1\0')

        def put(raw):
            h.update(struct.pack('<Q', len(raw)))
            h.update(raw)

        def array(a):
            if a is None:
                put(b'none')
            else:
                v = np.ascontiguousarray(a, dtype=a.dtype.newbyteorder('<'))
                put(_json([v.dtype.str, v.shape]))
                put(memoryview(v.reshape(-1)).cast('B'))

        put(_json([e.width, e.delay, e.warm_blocks, e.predicates, e.tree, e._next, e._next_release, e._terminal,
                   e.commission_receipt is not None, e._arrived, e._review]))
        for queue in (e._archive, e._history):
            put(_json([b[0] for b in queue]))
            for _, qm, x, y in queue:
                for v in (qm, x, y):
                    array(v)
        put(_json(list(e._pending)))
        for item in e._pending.values():
            put(_json([item['rows'], item['origin'], item['index']]))
            array(item['q'])
            array(item['x'])
            active = e._review is not None and e._review['origin'] == item['origin']
            if active:
                for name in ('a', 'sa', 'pa'):
                    array(item[name])
        return h.hexdigest()


@dataclass(frozen=True, slots=True)
class Block:
    q: object
    features: object
    labels: object
    m: object = None


def _phases(head):
    return dict(warm=head._warm, cut_work=head._cut, scored=head._scored)


def _call(head, phases, func, *args, **kwargs):
    counters = _phases(head)
    before = {k: counters[k].copy() for k in phases}
    result = func(*args, **kwargs)
    work = {}
    for k in phases:
        diff = counters[k] - before[k]
        if diff:
            work[k] = dict(diff)
    return result, work


def _add_work(total, delta):
    for phase, counts in delta.items():
        counter = total.setdefault(phase, {})
        for name, value in counts.items():
            counter[name] = counter.get(name, 0) + value


def _release(head, source, tape, terminal=False):
    if source < 0:
        return None, {}
    phase = 'warm' if source < head.warm_blocks else 'scored'
    r, work = _call(head, (phase,), head.release, source, tape[source].labels, terminal=terminal)
    return {k: r[k] for k in ('block_id', 'terminal', 'known_a_count', 'progress', 'review')}, work


def _issue(head, t, tape):
    phases = ('warm',) if t < head.warm_blocks else ('scored', 'cut_work') if t == head.warm_blocks else ('scored',)
    b = tape[t]
    return _call(head, phases, head.issue, t, b.q, b.features, m=b.m)


def _empty():
    return dict(issue_ids=[], issue_hashes=[], search_hashes=[], trees=[], metrics={}, releases=[],
                issue_work=[], release_work=[], warm_work={}, terminal_work=[], terminal_releases=[], terminal_reviews=[])


def _record(trace, t, panel, assessment, release, issue_work, release_work):
    metrics = {} if assessment is None else {k: float(v) for k, v in assessment(t, panel).items()}
    if any(not isinstance(k, str) or not np.isfinite(v) for k, v in metrics.items()):
        raise ValueError('assessment must have string keys and finite scalar values')
    if trace['issue_ids'] and metrics.keys() != trace['metrics'].keys():
        raise ValueError('assessment metric names changed within a scored path')
    for k, v in metrics.items():
        trace['metrics'].setdefault(k, []).append(v)
    trace['issue_ids'].append(t)
    trace['issue_hashes'].append(forecast_digest(panel))
    trace['search_hashes'].append(search_digest(panel))
    trace['trees'].append(panel.tree)
    trace['releases'].append(release)
    trace['issue_work'].append(issue_work)
    trace['release_work'].append(release_work)


def _drain(head, tape, trace):
    for source in range(head._next_release, len(tape)):
        r, w = _release(head, source, tape, terminal=True)
        trace['terminal_releases'].append(r)
        trace['terminal_work'].append(w)
        if r['review'] is not None:
            trace['terminal_reviews'].append(r['review'])


class _Work:
    def __init__(self):
        self.data = Counter()
        self.saved = 0

    def copy(self, head):
        self.data['head_clones'] += 1
        self.data['cloned_numeric_payload_bytes'] += head._engine._state()
        return head.clone()

    def observe(self, *heads):
        live = self.saved + sum(head._engine._state() for head in heads)
        self.data['peak_live_head_numeric_bytes'] = max(self.data['peak_live_head_numeric_bytes'], live)

    def save(self, head):
        self.saved += head._engine._state()
        self.data['peak_saved_head_numeric_bytes'] = max(self.data['peak_saved_head_numeric_bytes'], self.saved)


def _prefix(rule, other, tape, width, warm, delay, allowed, assess, meter):
    head = SwitchHead(width, rule, delay, warm, allowed_predicates=allowed)
    trace = _empty()
    switches, checkpoints = [], {}
    for t in range(len(tape)):
        source = t-delay
        if t < warm:
            _, rw = _release(head, source, tape)
            _, iw = _issue(head, t, tape)
            _add_work(trace['warm_work'], rw)
            _add_work(trace['warm_work'], iw)
            meter.data['native_warm_issues'] += 1
            meter.data['native_ordinary_releases'] += int(source >= 0)
            meter.observe(head)
            continue
        before = head.learning_digest()
        alternate = meter.copy(head)
        alternate.set_rule(other)
        release, rw = _release(head, source, tape)
        alt, aw = _release(alternate, source, tape)
        digests = {rule: head.learning_digest(), other: alternate.learning_digest()}
        trees = {rule: head.tree, other: alternate.tree}
        roles = {name: rec['review']['decision_role'] if rec and rec['review'] else None
                 for name, rec in ((rule, release), (other, alt))}
        changed = digests[rule] != digests[other]
        # A common original transition changes learning only at a different
        # effective split choice. The separate digests also check pending work.
        if changed != (trees[rule] != trees[other]) or (changed and roles[rule] == roles[other]):
            raise AssertionError('unexpected operational difference between same-origin releases')
        meter.observe(head, alternate)
        if changed:
            clone = meter.copy(head)
            checkpoints[t] = clone
            meter.save(clone)
            meter.observe(head, alternate)
        del alternate
        meter.data['post_release_state_comparisons'] += 1
        meter.data['learning_digests'] += 3
        meter.data['changed_switches' if changed else 'equal_switches'] += 1
        meter.data['native_ordinary_releases'] += int(source >= 0)
        meter.data['alternative_ordinary_releases'] += int(source >= 0)
        meter.data['native_scored_issues'] += 1
        switches.append(dict(issue_id=t, k=t-warm+1, changed=changed, before_state_sha256=before,
                             g_state_sha256=digests['guarded'], u_state_sha256=digests['unguarded'],
                             g_tree=trees['guarded'], u_tree=trees['unguarded'], g_role=roles['guarded'],
                             u_role=roles['unguarded'], release=release, alternative_release=alt, alternative_release_work=aw))
        panel, iw = _issue(head, t, tape)
        _record(trace, t, panel, assess, release, iw, rw)
        meter.observe(head)
    _drain(head, tape, trace)
    meter.data['native_terminal_releases'] += len(trace['terminal_releases'])
    trace['accounting'] = head.accounting()
    trace['path_sha256'] = path_digest(trace['issue_hashes'])
    trace['search_sha256'] = path_digest(trace['search_hashes'])
    return trace, switches, checkpoints


def _suffix(head, rule, t, tape, assess, meter):
    head.set_rule(rule)
    trace = _empty()
    for j in range(t, len(tape)):
        if j == t:
            release, rw = None, {}
        else:
            release, rw = _release(head, j-head.delay, tape)
            meter.data['suffix_ordinary_releases'] += int(release is not None)
        panel, iw = _issue(head, j, tape)
        _record(trace, j, panel, assess, release, iw, rw)
        meter.data['suffix_issues'] += 1
        meter.observe(head)
    _drain(head, tape, trace)
    meter.data['suffix_terminal_releases'] += len(trace['terminal_releases'])
    return trace


def _order(rule, other, native, switches, checkpoints, tape, assess, meter):
    beginning, ending = native[other], native[rule]
    last = {k: beginning[k] for k in ('issue_hashes', 'search_hashes', 'metrics', 'path_sha256', 'search_sha256')}
    sign = 1 if rule == 'guarded' else -1
    contributions = {k: [] for k in beginning['metrics']}
    for j, event in enumerate(switches):
        t = event['issue_id']
        if (last['issue_hashes'][:j] != ending['issue_hashes'][:j] or
                last['search_hashes'][:j] != ending['search_hashes'][:j]):
            raise AssertionError('hybrid and native prefix differ before switch')
        size = len(tape)-t
        meter.data['possible_suffix_issues'] += size
        delta = {}
        if event['changed']:
            head = checkpoints.pop(t)
            meter.saved -= head._engine._state()
            out = _suffix(head, other, t, tape, assess, meter)
            if (out['issue_hashes'][0] != ending['issue_hashes'][j] or
                    out['search_hashes'][0] != ending['search_hashes'][j]):
                raise AssertionError('effective issue did not reproduce the chosen native prefix')
            if out['metrics'].keys() != last['metrics'].keys():
                raise ValueError('assessment metric names differ between hybrid paths')
            for k, vals in out['metrics'].items():
                d = [sign*(a-b) for a, b in zip(last['metrics'][k][j:], vals, strict=True)]
                delta[k] = d
                contributions[k].append(math.fsum(d))
            merged = {k: last[k][:j]+out[k] for k in ('issue_hashes', 'search_hashes')}
            merged['metrics'] = {k: last['metrics'][k][:j]+v for k, v in out['metrics'].items()}
            merged['path_sha256'] = path_digest(merged['issue_hashes'])
            merged['search_sha256'] = path_digest(merged['search_hashes'])
            last = merged
            del head
        else:
            out = _empty()
            meter.data['skipped_suffix_issues'] += size
        for name in ('issue_hashes', 'search_hashes', 'trees', 'issue_work', 'release_work', 'releases'):
            event['suffix_'+name] = out[name]
        event.update(terminal_work=out['terminal_work'], terminal_releases=out['terminal_releases'],
                     terminal_reviews=out['terminal_reviews'], metric_delta=delta,
                     hybrid_sha256=last['path_sha256'], hybrid_search_sha256=last['search_sha256'])
    if (last['issue_hashes'] != ending['issue_hashes'] or last['search_hashes'] != ending['search_hashes']
            or last['metrics'] != ending['metrics']):
        raise AssertionError('last hybrid did not reproduce native endpoint')
    sums = {k: math.fsum(v) for k, v in contributions.items()}
    for k, actual in sums.items():
        exact = math.fsum(sign*(a-b) for a, b in zip(beginning['metrics'][k], ending['metrics'][k], strict=True))
        magnitude = math.fsum(abs(z) for z in beginning['metrics'][k]) + math.fsum(abs(z) for z in ending['metrics'][k])
        if abs(actual-exact) > 128*sys.float_info.epsilon*max(1., magnitude, abs(actual)):
            raise AssertionError(f'switch contributions do not telescope for {k}')
    return dict(prefix_rule=rule, continuation_rule=other, baseline_sha256=beginning['path_sha256'],
                baseline_search_sha256=beginning['search_sha256'], switches=switches, metric_sum=sums)


def decompose(blocks, warm_blocks, delay, *, allowed_predicates=None, assess=None):
    started = perf_counter()
    usage = resource.getrusage(resource.RUSAGE_SELF)
    tape = tuple(blocks)
    if not tape or not fixed.old._int(warm_blocks) or not 0 <= warm_blocks <= len(tape):
        raise ValueError('provide a nonempty block tape and a warm cut within the tape')
    x = np.asarray(tape[0].features)
    if x.ndim != 2:
        raise ValueError('expected a two-dimensional feature panel')
    allowed = tuple(allowed_predicates) if allowed_predicates is not None else None
    native, orders, seeds = {}, {}, {}
    meter = _Work()
    for i, rule in enumerate(RULES):
        original, rows, states = _prefix(rule, RULES[1-i], tape, x.shape[1], warm_blocks, delay, allowed, assess, meter)
        native[rule] = original
        seeds[rule] = rows, states
    for i, rule in enumerate(RULES):
        rows, states = seeds.pop(rule)
        orders[('G_prefix','U_prefix')[i]] = _order(rule, RULES[1-i], native, rows, states, tape, assess, meter)
        assert not states
    assert meter.saved == 0
    work = meter.data
    for key in ('native_warm_issues','native_scored_issues','native_ordinary_releases','native_terminal_releases',
                'alternative_ordinary_releases','post_release_state_comparisons','changed_switches','equal_switches',
                'suffix_issues','suffix_ordinary_releases','suffix_terminal_releases','skipped_suffix_issues','possible_suffix_issues',
                'head_clones','cloned_numeric_payload_bytes','peak_live_head_numeric_bytes','peak_saved_head_numeric_bytes','learning_digests'):
        work.setdefault(key,0)
    assert work['possible_suffix_issues'] == work['suffix_issues'] + work['skipped_suffix_issues']
    end = resource.getrusage(resource.RUSAGE_SELF)
    timing = dict(wall_seconds=perf_counter()-started, user_cpu_seconds=end.ru_utime-usage.ru_utime,
                  system_cpu_seconds=end.ru_stime-usage.ru_stime)
    return dict(native=native, orders=orders, work=dict(work), timing=timing)
