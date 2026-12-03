"""Six predeclared strict-journal I/O traces; no numerical learner calls."""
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

from durability import Journal
from io_bounds import (AggregateBudget, TRACE_LENGTHS, TRACE_MODES,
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


def execute_trace(journal_kwargs, state, length, mode, expected):
    j = Journal(**journal_kwargs)
    j.begin_stage('trace', {'synthetic_trace': True, 'length': length, 'mode': mode})
    entry_unique = j.pool.io['unique_objects_hashed']
    for index in range(length):
        def change(progress, index=index):
            if mode == 'one_array':
                state['p']['w'] = state['p']['w'] + 1
            elif mode == 'all_new':
                for parent, key, array in list(array_items(state)):
                    parent[key] = array + 1
            state['step'] = index + 1
            return state, 0
        j.call(f'trace/{index:03d}', 0, {'index': index, 'mode': mode}, change, lambda: state)
    after_calls = j.observed_io()
    if j.pool.io['new_objects'] != expected['unique_objects']:
        raise AssertionError('unexpected unique-object count')
    previous = dict(j.pool.io)
    for _ in range(2):
        j.guard()
        current = dict(j.pool.io)
        if current['strict_guards'] - previous['strict_guards'] != 1:
            raise AssertionError('guard count')
        if current['unique_objects_hashed'] - previous['unique_objects_hashed'] != expected['unique_objects']:
            raise AssertionError('every later guard must hash every unique object freshly')
        previous = current
    j.finish_stage('trace', f'trace/{length - 1:03d}')
    j.complete([f'trace/{length - 1:03d}'])
    return j, after_calls, entry_unique


class TraceBenchTests(unittest.TestCase):
    def test_predeclared_32_128_three_change_modes(self):
        output = os.environ.get('ADAPTER_TEST_OUTPUT')
        if not output:
            raise RuntimeError('tracebench requires root lease')
        budget = AggregateBudget.from_environment()
        root = Path(output) / 'tracebench'
        root.mkdir()
        budget.write_json(root / 'DESIGN.json', {
            'lengths': list(TRACE_LENGTHS), 'modes': list(TRACE_MODES),
            'geometry': {'d': 5, 'h': 4, 'c': 6, 'arrays': 18},
            'callbacks': 'synthetic array additions only; no learner/optimizer/forward',
            'old_baseline': 'source scalar array-retention/hash-pass model; old code never executed'})
        results = []
        for length in TRACE_LENGTHS:
            for mode in TRACE_MODES:
                label = f'{length}_{mode}'
                fixture = root / label
                control = fixture / 'control'
                control.mkdir(parents=True)
                budget.write_json(control / 'CONTROL.json', {'mode': 'active', 'round': 'round04'})
                source = fixture / 'source.py'
                budget.write_bytes(source, b'# fixed synthetic trace source\n')
                state = tiny_full_state()
                array_bytes = sum(a.nbytes for _, _, a in array_items(state))
                self.assertEqual(array_bytes, full_state_bytes(5, 4, 6) - 16)
                expected = trace_object_model(length, mode)
                budget.write_json(fixture / 'ADMISSION.json', expected)
                start = time.perf_counter()
                kwargs = dict(root=fixture / 'cohort',
                    sources={str(source): hashlib.sha256(source.read_bytes()).hexdigest()},
                    config={'trace': label, 'learner': False}, control_dir=control,
                    cap=0, storage_limit=8 * 1024**2, deadline_seconds=100,
                    max_calls=128)
                with counted_io_apis() as io_instrumentation:
                    j, after_calls, entry_unique = execute_trace(kwargs, state, length, mode, expected)
                elapsed = time.perf_counter() - start
                pool_sizes = {p.name: p.stat().st_size for p in (j.root / 'objects').iterdir() if p.is_file()}
                expected_pack = array_bytes
                if mode == 'one_array':
                    expected_pack += length * 5 * 4 * 8
                elif mode == 'all_new':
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
                row = dict(label=label, elapsed_seconds=elapsed, expected=expected,
                    **io_instrumentation,
                    api_counter_scope='exact named Python API calls during construction/stage lifecycle/calls/two guards/completion, including aggregate instrumentation; not OS syscall counts; DirEntry cache behavior separate',
                    after_calls_io=after_calls, final_io=j.observed_io(),
                    pool_io=dict(j.pool.io), pool_file_sizes=pool_sizes,
                    retained_metadata_bytes_by_kind=metadata_sizes,
                    stage_count=1, closed_stages=1, completion_records=1,
                    failure_records=0, failure_retained_bytes=0,
                    physical_inventory=inventory(fixture, exclude_counter=False),
                    array_bytes_per_state=array_bytes, old_source_model=old_model,
                    initial_entry_unique_counter=entry_unique,
                    timed_scope='construction + stage lifecycle + calls + two explicit fresh guards + completion; excludes inventory/report serialization',
                    full_pipeline=False, model_quality_evidence=False)
                budget.write_json(fixture / 'RESULT.json', row)
                results.append(row)
                budget.write_json(root / 'TRACE_RESULTS.json', {
                    'complete_traces': len(results), 'planned_traces': 6, 'results': results,
                    'all_new_limitation': 'fresh strict guards retain quadratic prefix reads when unique bytes grow'})
