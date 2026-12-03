"""Unexecuted E05 two-trace source; requires a new source-bound admission.

Adapted from the frozen E04 fixture, never importing or replaying old runtime.
"""
import hashlib
import builtins
from contextlib import contextmanager, ExitStack
import io
import json
import os
from pathlib import Path
import time
import unittest
from unittest.mock import patch

import numpy as np

from attempts import WorkerSession
from durability import Journal
from io_bounds import (AggregateBudget,
                       full_state_bytes, inventory, trace_object_model)


def tiny_full_state():
    """d5,h4,c6: all 18 typed arrays deliberately have distinct initial bytes."""
    shapes = {'w': (5, 4), 'b': (4,), 'v': (4, 6), 'bo': (6,)}
    value = {}
    serial = 1
    for group in ('p', 'm', 'v', 'age'):
        value[group] = {}
        for name, shape in shapes.items():
            dtype = np.int64 if group == 'age' else np.float64
            size = 1
            for dim in shape:
                size *= dim
            value[group][name] = (np.arange(size, dtype=dtype).reshape(shape) + serial * 100000)
            serial += 1
    value['ids'] = np.arange(4, dtype=np.int64) + 1700000
    value['born'] = np.arange(4, dtype=np.int64) + 1800000
    value['step'] = 0
    value['next_id'] = 1800004
    return value


def array_items(state):
    for group in ('p', 'm', 'v', 'age'):
        for name, array in state[group].items():
            yield state[group], name, array
    yield state, 'ids', state['ids']
    yield state, 'born', state['born']


@contextmanager
def counted_io_apis():
    """Exact invocation counts for named Python APIs, never kernel syscalls.

    Nested Python API calls are intentionally separate categories. DirEntry
    metadata can be served by platform caches and is not inferable from these
    wrappers; the pool/Journal's explicit DirEntry counts remain separate.
    The scope also sees aggregate-counter I/O executed inside Journal methods.
    """
    counts = {}
    atomic = {'attempts': 0, 'completed': 0, 'payload_bytes': 0,
              'peak_cohort_bytes_during_atomic': 0, 'by_artifact_name': {}}
    with ExitStack() as stack:
        for module, names in ((os, ('open', 'stat', 'lstat', 'fstat', 'scandir',
                                  'fsync', 'replace', 'read', 'write')),
                              (io, ('open',)), (builtins, ('open',))):
            for name in names:
                label = module.__name__ + '.' + name
                counts[label] = 0
                original = getattr(module, name)
                def counted(*args, _original=original, _label=label, **kwargs):
                    counts[_label] += 1
                    return _original(*args, **kwargs)
                stack.enter_context(patch.object(module, name, counted))
        original_atomic = Journal._atomic
        def record_atomic(journal, path, payload, **kwargs):
            atomic['attempts'] += 1
            atomic['payload_bytes'] += len(payload)
            known = journal._known_size_bytes
            if known is not None:
                atomic['peak_cohort_bytes_during_atomic'] = max(
                    atomic['peak_cohort_bytes_during_atomic'], known + len(payload))
            row = atomic['by_artifact_name'].setdefault(Path(path).name,
                {'attempts': 0, 'completed': 0, 'payload_bytes': 0})
            row['attempts'] += 1; row['payload_bytes'] += len(payload)
            result = original_atomic(journal, path, payload, **kwargs)
            row['completed'] += 1; atomic['completed'] += 1
            return result
        stack.enter_context(patch.object(Journal, '_atomic', record_atomic))
        yield {'python_api_invocations': counts, 'journal_atomic_writes': atomic}


def bounded_json(budget, path, value, maximum):
    raw = json.dumps(value, sort_keys=True, separators=(',', ':'),
                     ensure_ascii=False, allow_nan=False).encode('utf-8')
    if len(raw) > maximum:
        raise AssertionError('trace publication exceeds frozen byte cap')
    budget.write_bytes(path, raw)


def execute_trace(journal_kwargs, state, length, mode, expected):
    if length != 32 or mode not in ('unchanged', 'all_new'):
        raise ValueError('Only the two proposed E05 traces are in scope')
    j = Journal(**journal_kwargs)
    initial_io = j.observed_io()
    initial_pool_io = dict(j.pool.io)
    j.begin_stage('trace', {'synthetic_trace': True, 'length': length, 'mode': mode})
    entry_unique = j.pool.io['unique_objects_hashed']
    entry_pool_io = dict(j.pool.io)
    for index in range(length):
        def change(progress, index=index):
            if mode == 'all_new':
                for parent, key, array in list(array_items(state)):
                    parent[key] = array + 1
            state['step'] = index + 1
            return state, 0
        j.call(f'trace/{index:03d}', 0, {'index': index, 'mode': mode}, change, lambda: state)
    after_calls = j.observed_io()
    if j.pool.io['new_objects'] != expected['unique_objects']:
        raise AssertionError('unexpected unique-object count')
    previous = dict(j.pool.io)
    explicit_guards = []
    for _ in range(2):
        j.guard()
        current = dict(j.pool.io)
        if current['strict_guards'] - previous['strict_guards'] != 1:
            raise AssertionError('guard count')
        if current['unique_objects_hashed'] - previous['unique_objects_hashed'] != expected['unique_objects']:
            raise AssertionError('every later guard must hash every unique object freshly')
        explicit_guards.append({'before': previous, 'after': current})
        previous = current
    j.finish_stage('trace', f'trace/{length - 1:03d}')
    j.complete([f'trace/{length - 1:03d}'])
    return j, after_calls, entry_unique, dict(initial_io=initial_io,
        initial_pool_io=initial_pool_io, entry_pool_io=entry_pool_io,
        explicit_guards=explicit_guards)


class TraceBenchTests(unittest.TestCase):
    def test_predeclared_two_32_call_traces(self):
        output = os.environ.get('ADAPTER_TEST_OUTPUT')
        if not output or not os.environ.get('ADAPTER_AGGREGATE_ROOT'):
            raise RuntimeError('tracebench requires coordinator source-bound lease')
        budget = AggregateBudget.from_environment()
        root = Path(output) / 'tracebench_v3'
        root.mkdir()
        bounded_json(budget, root / 'DESIGN.json', {
            'lengths': [32], 'modes': ['unchanged', 'all_new'],
            'geometry': {'d': 5, 'h': 4, 'c': 6, 'arrays': 18},
            'callbacks': 'synthetic array additions only; no learner/optimizer/forward',
            'old_baseline': 'frozen v2 RESULTS.json and source model only; old code never executed',
            'v2_results_sha256': '59c8e816e783641425be0203ff6a4fac6e7a01e1af5c5d09f792443890af090c',
            'minimum_schema_walk_reduction_factor': 2,
            'authorization': 'source-bound single-use coordinator admission required'}, 8192)
        results = []
        for length in (32,):
            for mode in ('unchanged', 'all_new'):
                label = f'{length}_{mode}'
                trial_name = 'tracebench_v3.' + label
                capability = WorkerSession.current().trial(trial_name, fixture=True)
                fixture = capability.root
                control = fixture / 'control'
                control.mkdir(parents=True)
                budget.write_json(control / 'CONTROL.json', {'mode': 'active', 'round': 'round04'})
                source = fixture / 'source.py'
                budget.write_bytes(source, b'# fixed synthetic trace source\n')
                state = tiny_full_state()
                array_bytes = sum(a.nbytes for _, _, a in array_items(state))
                self.assertEqual(array_bytes, full_state_bytes(5, 4, 6) - 16)
                expected = trace_object_model(length, mode)
                bounded_json(budget, fixture / 'ADMISSION.json', expected, 4096)
                start = time.perf_counter()
                kwargs = dict(root=fixture / 'cohort', execution=capability,
                    sources={str(source): hashlib.sha256(source.read_bytes()).hexdigest()},
                    config={'trace': label, 'learner': False}, control_dir=control,
                    cap=0, storage_limit=8 * 1024**2, deadline_seconds=25,
                    max_calls=32)
                with counted_io_apis() as io_instrumentation:
                    j, after_calls, entry_unique, boundaries = execute_trace(kwargs, state, length, mode, expected)
                elapsed = time.perf_counter() - start
                timed_final_io = j.observed_io()
                timed_pool_io = dict(j.pool.io)
                pool_sizes = {p.name: p.stat().st_size for p in (j.root / 'objects').iterdir() if p.is_file()}
                expected_pack = array_bytes
                if mode == 'all_new':
                    expected_pack += length * array_bytes
                self.assertEqual(pool_sizes['objects.pack'], expected_pack)
                # Uncompressed raw-array terms only. NPZ/metadata overhead is
                # deliberately separate, so a bound is not presented as a timing measurement.
                old_model = dict(raw_array_bytes_retained=3 * length * array_bytes,
                    two_full_guard_historical_array_bytes=3 * array_bytes * length * length,
                    npz_member_allowance_upper=3 * 18 * 1024 * length,
                    npz_archive_allowance_upper=2 * 4096 * length,
                    historical_snapshot_opens=4 * length * length,
                    metadata_registry_and_sources='additional, not included in raw-array subtotal')
                metadata_sizes = {}
                for path in j.root.rglob('*'):
                    if path.is_file() and 'objects' not in path.relative_to(j.root).parts:
                        category = 'call_records' if 'calls' in path.relative_to(j.root).parts else (
                            'stage_records' if 'stages' in path.relative_to(j.root).parts else path.name)
                        metadata_sizes[category] = metadata_sizes.get(category, 0) + path.stat().st_size
                changed = 0 if mode == 'unchanged' else 18
                combined_expected = expected['entry_guard_object_hash_visits'] + 2 * (18 + changed * length)
                self.assertEqual(after_calls['pool_unique_objects_hashed'] - entry_unique, combined_expected)
                old_guard_snapshot_walks = 2 * length * (length + 1)
                new_guard_snapshot_walks = after_calls['pool_snapshot_schema_walks']
                mechanism = dict(v2_guard_schema_walks_source_model=old_guard_snapshot_walks,
                    v3_guard_schema_walks_observed=new_guard_snapshot_walks,
                    minimum_reduction_factor=2,
                    meets_frozen_mechanism_target=2 * new_guard_snapshot_walks <= old_guard_snapshot_walks,
                    scope='guard snapshot schema walks only; encode/decode/admission parsing excluded',
                    combined_entry_and_tail_object_verifications_expected=combined_expected,
                    v2_elapsed_seconds_rounded={'unchanged': 2.269, 'all_new': 4.334}[mode],
                    runtime_comparison='finite old saved timing, not a rerun or guaranteed bound')
                expected_state = tiny_full_state()
                if mode == 'all_new':
                    for parent, key, array in list(array_items(expected_state)):
                        parent[key] = array + length
                expected_state['step'] = length
                # Same live TrialCapability, before WorkerSession.finish.
                # Only returned arrays are detached; this is not a certified
                # detached Journal or scientific result release.
                loaded = j.load(f'trace/{length - 1:03d}')
                for side in ('state', 'value'):
                    pairs = []
                    for group in ('p', 'm', 'v', 'age'):
                        self.assertEqual(set(loaded[side][group]), set(expected_state[group]))
                        pairs.extend((loaded[side][group][key], wanted) for key, wanted in expected_state[group].items())
                    pairs.extend((loaded[side][key], expected_state[key]) for key in ('ids', 'born'))
                    for actual, wanted in pairs:
                        self.assertEqual(actual.dtype, wanted.dtype)
                        self.assertEqual(actual.shape, wanted.shape)
                        self.assertEqual(actual.tobytes(), wanted.tobytes())
                    self.assertEqual(loaded[side]['step'], expected_state['step'])
                    self.assertEqual(loaded[side]['next_id'], expected_state['next_id'])
                row = dict(label=label, trial_name=trial_name, root=str(j.root),
                    elapsed_seconds=elapsed, expected=expected,
                    **io_instrumentation,
                    api_counter_scope='exact named Python API calls during construction/stage lifecycle/calls/two guards/completion, including aggregate instrumentation; not OS syscall counts; DirEntry cache behavior separate',
                    after_calls_io=after_calls, final_io=timed_final_io,
                    pool_io=timed_pool_io, pool_file_sizes=pool_sizes,
                    retained_metadata_bytes_by_kind=metadata_sizes,
                    stage_count=1, closed_stages=1, completion_records=1,
                    failure_records=0, failure_retained_bytes=0,
                    physical_inventory=inventory(fixture, exclude_counter=False),
                    array_bytes_per_state=array_bytes, old_source_model=old_model,
                    metadata_cache_mechanism=mechanism, final_state_and_value_exact=True,
                    post_timer_load_io=j.observed_io(), timer_boundaries=boundaries,
                    initial_entry_unique_counter=entry_unique,
                    timed_scope='construction + stage lifecycle + calls + two explicit fresh guards + completion; excludes fixture/trial admission, same-live detached-array load/inventory/report serialization',
                    full_pipeline=False, model_quality_evidence=False)
                assertion = dict(matrix='E05-TR-01-v1', label=label, trial_name=trial_name,
                    root=str(j.root), calls_completed=32, stage_closed=True, cohort_complete=True,
                    exact_final_state_and_value=True, final_step=32, final_next_id=1800004,
                    unique_objects=expected['unique_objects'], pack_bytes=expected_pack,
                    combined_guard_object_visits=combined_expected,
                    schema_walks=new_guard_snapshot_walks, schema_walk_target_met=mechanism['meets_frozen_mechanism_target'],
                    initial_entry_unique_counter=entry_unique, boundaries=boundaries,
                    post_timer_live_load=True, scientific_release=False)
                bounded_json(budget, fixture / 'ASSERTIONS.json', assertion, 65536)
                bounded_json(budget, fixture / 'RESULT.json', row, 65536)
                results.append(row)
                bounded_json(budget, root / 'TRACE_RESULTS.json', {
                    'complete_traces': len(results), 'planned_traces': 2, 'results': results,
                    'pair_success': len(results) == 2 and all(r['metadata_cache_mechanism']['meets_frozen_mechanism_target'] for r in results),
                    'scientific_release': False,
                    'all_new_limitation': 'fresh strict guards retain quadratic prefix reads when unique bytes grow'}, 131072)
                self.assertTrue(mechanism['meets_frozen_mechanism_target'], 'metadata repair missed predeclared mechanism target')
