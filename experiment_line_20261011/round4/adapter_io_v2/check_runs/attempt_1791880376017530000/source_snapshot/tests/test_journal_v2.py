"""Small retained CAS/journal fixtures; execute only in the root's batch lease.

No learner imports, real arrays, prior check_runs, or experiment execution.
"""
from pathlib import Path
import hashlib
import json
import os
import signal
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import numpy as np

ADAPTER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ADAPTER))
import durability
from durability import (Journal, Blocked, Stop, Deadline, BudgetExceeded,
                        StorageExceeded, SerializationError, CallFailed)
from io_bounds import AggregateBudget
from object_pool import PoolError

if Path(durability.__file__).resolve().parent != ADAPTER:
    raise RuntimeError("Tests must load the v2 journal in a fresh process")


def read(path):
    return json.loads(Path(path).read_text())


_AGGREGATE = None


def aggregate():
    global _AGGREGATE
    if _AGGREGATE is None:
        _AGGREGATE = AggregateBudget.from_environment()
    return _AGGREGATE


def write_bytes(path, payload):
    budget = aggregate()
    if budget:
        budget.write_bytes(path, payload)
    else:
        Path(path).write_bytes(payload)


def write_text(path, payload):
    write_bytes(path, payload.encode('utf-8'))


def write(path, value):
    write_text(path, json.dumps(value, sort_keys=True))


def append_bytes(path, payload):
    budget = aggregate()
    if budget:
        budget.append_bytes(path, payload)
    else:
        with Path(path).open('ab') as handle:
            handle.write(payload)


def retained_bytes(root):
    return sum(p.stat().st_size for p in Path(root).rglob('*') if p.is_file())


def references(value):
    """Extract the documented full refs without depending on envelope tags."""
    out = []
    if isinstance(value, dict):
        if {'id', 'dtype', 'shape', 'nbytes'} <= set(value):
            out.append({key: value[key] for key in ('id', 'dtype', 'shape', 'nbytes')})
        else:
            for child in value.values():
                out.extend(references(child))
    elif isinstance(value, list):
        for child in value:
            out.extend(references(child))
    return out


class JournalV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        selected = os.environ.get('ADAPTER_TEST_OUTPUT')
        if not selected:
            raise RuntimeError('Root lease must supply ADAPTER_TEST_OUTPUT')
        cls.output = Path(selected)
        cls.output.mkdir(parents=True, exist_ok=True)
        cls.wall_start, cls.cpu_start = time.perf_counter(), time.process_time()

    @classmethod
    def tearDownClass(cls):
        write(cls.output / ('journal_v2_suite_resources_' + str(time.time_ns()) + '.json'), {
            'suite': cls.__name__, 'wall_seconds': time.perf_counter() - cls.wall_start,
            'cpu_seconds_parent_only': time.process_time() - cls.cpu_start,
            'artifact_bytes_before_this_receipt': retained_bytes(cls.output),
            'scope': 'tiny generated serializer/journal fixtures; no learner or real data',
            'all_fixture_execution_in_worker_process': True, 'automatic_cleanup': False,
        })

    def setUp(self):
        self.base = Path(tempfile.mkdtemp(prefix=self._testMethodName + '_', dir=self.output))
        self.control = self.base / 'control'
        self.control.mkdir()
        write(self.control / 'CONTROL.json', {'mode': 'active', 'round': 'round04'})
        self.source = self.base / 'synthetic_source.py'
        write_text(self.source, '# v2 synthetic source A\n')
        self.kw = dict(sources={str(self.source): hashlib.sha256(self.source.read_bytes()).hexdigest()},
                       config={'synthetic_only': True}, control_dir=self.control,
                       cap=100, storage_limit=4 * 1024**2, deadline_seconds=45)

    def journal(self, name='cohort', **changes):
        return Journal(self.base / name, **(self.kw | changes))

    @staticmethod
    def call_dir(j, index=0):
        return sorted((j.root / 'calls').iterdir())[index]

    @staticmethod
    def all_refs(j):
        refs = []
        for directory in (j.root / 'calls').iterdir():
            for stem in ('before', 'output', 'partial'):
                path = directory / (stem + '.json')
                if path.exists():
                    refs.extend(references(read(path)))
        return refs

    def success(self, j, name='fit/a', charge=3, value=None):
        array = np.arange(6, dtype=np.float64).reshape(2, 3)
        state = {'p': {'w': array}, 'm': {'w': np.zeros((2, 3))},
                 'v': {'w': np.zeros((2, 3))}, 'age': {'w': np.zeros((2, 3), dtype=np.int64)},
                 'ids': np.array([7, 9, 11], dtype=np.int64), 'born': np.zeros(3, dtype=np.int64),
                 'step': 0, 'next_id': 12}
        if value is None:
            value = {'aliases': [array, array], 'width': np.int64(3), 'tag': ('tuple', True)}
        return j.call(name, charge, {'fixture': name}, lambda p: (value, charge), lambda: state)

    def blocked_everywhere(self, j, **restart_changes):
        actions = (j.guard, lambda: j.total, lambda: j.load('fit/a'),
                   lambda: j.call('new/no_retry', 0, {}, lambda p: ({}, 0)),
                   lambda: j.begin_stage('utility/retry', {}),
                   lambda: j.complete(['fit/a']),
                   lambda: Journal(j.root, **(self.kw | restart_changes)))
        for action in actions:
            with self.assertRaises(Blocked):
                action()

    @staticmethod
    def mutate_same_stat(path):
        stat = path.stat()
        raw = bytearray(path.read_bytes())
        if not raw:
            raise AssertionError('corruption fixture needs nonempty bytes')
        raw[len(raw) // 2] ^= 1
        path.write_bytes(raw)
        os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        if path.stat().st_size != stat.st_size or path.stat().st_mtime_ns != stat.st_mtime_ns:
            raise AssertionError('same-stat corruption fixture changed size or mtime')

    def test_exact_values_detached_logical_aliases_and_no_npz_snapshots(self):
        j = self.journal()
        returned = self.success(j)
        loaded = j.load('fit/a')
        np.testing.assert_array_equal(loaded['state']['p']['w'], np.arange(6).reshape(2, 3))
        self.assertEqual(loaded['state']['age']['w'].dtype, np.dtype('int64'))
        self.assertIsInstance(loaded['value']['width'], np.int64)
        self.assertIsInstance(loaded['value']['tag'], tuple)
        left, right = loaded['value']['aliases']
        self.assertFalse(np.shares_memory(left, right))
        self.assertFalse(np.shares_memory(left, loaded['state']['p']['w']))
        left[0, 0] = 91
        returned['aliases'][0][0, 0] = 92
        self.assertEqual(right[0, 0], 0)
        self.assertEqual(j.load('fit/a')['value']['aliases'][0][0, 0], 0)
        self.assertFalse(list(self.call_dir(j).glob('*.npz')))
        self.assertEqual(set(p.name for p in (j.root / 'objects').iterdir()),
                         {'FORMAT.json', 'objects.pack', 'admissions.jsonl'})

    def test_dtype_shape_empty_scalar_and_nonfinite_payloads_are_exact(self):
        j = self.journal()
        payload_bits = np.array([0x7ff8000000000007, 0x8000000000000000], dtype=np.uint64)
        payload = {'float_bits': payload_bits.view(np.float64), 'integer_bits': payload_bits,
                   'shape_a': np.empty((0, 2)), 'shape_b': np.empty((0, 3)),
                   'zero_dim_array': np.array(7, dtype=np.int64), 'numpy_scalar': np.int64(7)}
        self.success(j, value=payload)
        result = j.load('fit/a')['value']
        np.testing.assert_array_equal(result['float_bits'].view(np.uint64), payload_bits)
        np.testing.assert_array_equal(result['integer_bits'], payload_bits)
        self.assertEqual(result['shape_a'].shape, (0, 2))
        self.assertEqual(result['shape_b'].shape, (0, 3))
        self.assertIsInstance(result['zero_dim_array'], np.ndarray)
        self.assertEqual(result['zero_dim_array'].shape, ())
        self.assertIsInstance(result['numpy_scalar'], np.int64)
        refs = self.all_refs(j)
        float_ref = next(r for r in refs if r['dtype'] == '<f8' and r['shape'] == [2])
        int_ref = next(r for r in refs if r['dtype'] == '<u8' and r['shape'] == [2])
        self.assertNotEqual(float_ref['id'], int_ref['id'])

    def test_equal_objects_deduplicate_but_each_guard_rehashes_uniques(self):
        j = self.journal()
        self.success(j)
        size = (j.root / 'objects/objects.pack').stat().st_size
        self.success(j, 'fit/b')
        self.assertEqual((j.root / 'objects/objects.pack').stat().st_size, size)
        unique = len({ref['id'] for ref in self.all_refs(j)})
        self.assertGreater(unique, 0)
        for _ in range(2):
            before = j.pool.io['unique_objects_hashed']
            j.guard()
            self.assertEqual(j.pool.io['unique_objects_hashed'] - before, unique)

    def test_normal_path_has_three_fsynced_appends_per_new_object(self):
        j = self.journal()
        self.assertIsNone(j.pool.fault_hook)
        before = dict(j.pool.io)
        value = {'one_array': np.array([1., 2.])}
        j.call('fit/a', 1, {}, lambda p: (value, 1))
        self.assertEqual(j.pool.io['new_objects'] - before['new_objects'], 1)
        self.assertEqual(j.pool.io['fsync_calls'] - before['fsync_calls'], 3)
        before = dict(j.pool.io)
        j.call('fit/b', 1, {}, lambda p: (value, 1))
        self.assertEqual(j.pool.io['new_objects'] - before['new_objects'], 0)
        self.assertEqual(j.pool.io['fsync_calls'] - before['fsync_calls'], 0)

    def test_same_stat_blob_corruption_independently_blocks_each_public_entry(self):
        for entry in ('guard', 'total', 'load', 'call', 'begin_stage', 'finish_stage', 'complete', 'restart'):
            with self.subTest(entry=entry):
                j = self.journal('entry_' + entry)
                if entry == 'finish_stage':
                    j.begin_stage('fit/a', {})
                    self.success(j, 'fit/a/complete')
                else:
                    self.success(j)
                j.guard()  # Warm every permitted schema/decode cache first.
                self.mutate_same_stat(j.root / 'objects/objects.pack')
                invoked = []
                actions = {'guard': j.guard, 'total': lambda: j.total,
                           'load': lambda: j.load('fit/a'),
                           'call': lambda: j.call('later', 0, {}, lambda p: (invoked.append(1), 0)),
                           'begin_stage': lambda: j.begin_stage('utility/a', {}),
                           'finish_stage': lambda: j.finish_stage('fit/a', 'fit/a/complete'),
                           'complete': lambda: j.complete(['fit/a']),
                           'restart': lambda: Journal(j.root, **self.kw)}
                with self.assertRaises(Blocked):
                    actions[entry]()
                self.assertEqual(invoked, [])

    def test_missing_blob_orphan_pack_tail_and_open_admission_block_globally(self):
        for mode in ('missing_pack', 'trailing_pack', 'missing_close', 'pool_orphan_file'):
            with self.subTest(mode=mode):
                j = self.journal(mode)
                self.success(j)
                pool = j.root / 'objects'
                if mode == 'missing_pack':
                    (pool / 'objects.pack').rename(self.base / ('retained_' + mode))
                elif mode == 'trailing_pack':
                    append_bytes(pool / 'objects.pack', b'x')
                elif mode == 'missing_close':
                    path = pool / 'admissions.jsonl'
                    lines = path.read_bytes().splitlines(keepends=True)
                    self.assertEqual(json.loads(lines[-1])['event'], 'close')
                    write_bytes(self.base / 'retained_removed_close.jsonl', lines[-1])
                    write_bytes(path, b''.join(lines[:-1]))
                else:
                    write_bytes(pool / 'unexpected.blob', b'orphan')
                self.blocked_everywhere(j)

    def test_typed_dangling_and_unreferenced_objects_rejected_by_pool_itself(self):
        j = self.journal()
        self.success(j)
        refs = self.all_refs(j)
        view = j.pool.strict_guard(refs)
        self.assertIsNotNone(view)
        for field, value in (('id', '0' * 64), ('dtype', '<i4'), ('shape', [99]), ('nbytes', 999)):
            bad = [dict(ref) for ref in refs]
            bad[0][field] = value
            with self.subTest(field=field), self.assertRaises(PoolError):
                j.pool.validate_references(view, bad)
        with self.assertRaises(PoolError):
            j.pool.validate_references(view, [])

    def test_interrupted_initial_pool_admissions_block_without_a_call_receipt(self):
        points = ('after_open_admission', 'mid_blob_append',
                  'after_blob_before_close', 'after_close_before_reference')
        for point in points:
            with self.subTest(point=point):
                def hook(where, context, point=point):
                    if where == point:
                        raise RuntimeError('injected pool publication: ' + point)
                j = self.journal(point, fault_hook=hook)
                invoked = []
                with self.assertRaisesRegex(RuntimeError, 'injected pool publication'):
                    j.call('fit/a', 1, {}, lambda p: (invoked.append(1), 1),
                           lambda: {'p': np.arange(6, dtype=np.float64)})
                self.assertEqual(invoked, [])
                self.assertEqual(list((j.root / 'calls').iterdir()), [])
                self.assertGreater((j.root / 'objects/admissions.jsonl').stat().st_size, 0)
                self.blocked_everywhere(j)

    def test_earlier_prefix_and_entire_admitted_call_tamper(self):
        for mode in ('prefix_receipt', 'prefix_snapshot', 'missing_last_call'):
            j = self.journal(mode)
            self.success(j)
            self.success(j, 'fit/b')
            j.guard()
            if mode == 'missing_last_call':
                self.call_dir(j, 1).rename(self.base / 'retained_missing_call')
            else:
                stem = 'receipt' if mode == 'prefix_receipt' else 'output'
                self.mutate_same_stat(self.call_dir(j) / (stem + '.json'))
            self.blocked_everywhere(j)

    def test_new_tail_corrupt_publication_cannot_close(self):
        def fault(point, context):
            if point == 'before_receipt':
                self.mutate_same_stat(self.call_dir(j) / 'output.json')
        j = self.journal(fault_hook=fault)
        with self.assertRaises(Blocked):
            self.success(j)
        directory = self.call_dir(j)
        self.assertTrue((directory / 'intent.json').exists())
        self.assertTrue((directory / 'failure.json').exists())
        self.blocked_everywhere(j)

    def test_interrupted_calls_keep_unknown_residual_and_no_retry(self):
        for point in ('before_call', 'mid_call', 'after_call_before_output', 'before_receipt', 'after_receipt_before_close'):
            def hook(where, context, point=point):
                if where == point:
                    raise RuntimeError('injected ' + point)
            j = self.journal(point, fault_hook=hook)
            state = {'p': np.zeros((2, 3)), 'step': 0}
            def fn(progress):
                state['p'][0, 0] = 7
                state['step'] = 1
                progress(2)
                return state, 5
            with self.assertRaises(CallFailed):
                j.call('fit/a', 8, {}, fn, lambda: state)
            directory = self.call_dir(j)
            marker = read(directory / 'failure.json')
            self.assertEqual(marker['conservative_call_charge'], 8)
            self.assertEqual(marker['unknown_inflight_residual_upper'], 8 - marker['completed_lower_bound'])
            self.assertEqual(read(directory / 'intent.json')['phase'], 'open')
            self.assertTrue((directory / 'partial.json').exists())
            self.blocked_everywhere(j)

    def test_secondary_failure_dump_and_partial_provider_error_preserve_intent(self):
        for mode in ('unserializable', 'provider', 'before_marker'):
            def hook(where, context, mode=mode):
                if mode == 'before_marker' and where == 'failure_before_marker':
                    raise OSError('secondary failure dump error')
            j = self.journal(mode, fault_hook=hook)
            state = {'p': np.ones(3)}
            provider_calls = []
            def provider():
                provider_calls.append(1)
                if mode == 'provider' and len(provider_calls) > 1:
                    raise RuntimeError('lost outer provider')
                return state
            def fn(progress):
                progress(2)
                if mode == 'unserializable':
                    state['unsupported'] = object()
                error = FloatingPointError('original synthetic failure')
                error.numerical_partial_states = [{'operation': 'grow', 'state': {'p': np.array([np.nan, 7.])}}]
                raise error
            with self.assertRaisesRegex(CallFailed, 'original synthetic failure'):
                j.call('fit/a', 7, {}, fn, provider)
            directory = self.call_dir(j)
            self.assertTrue((directory / 'intent.json').exists())
            self.assertEqual(read(directory / 'intent.json')['completed_lower_bound'], 2)
            if mode == 'provider':
                text = (directory / 'partial.json').read_text()
                self.assertIn('state_provider_error_class', text)
                self.assertTrue(references(json.loads(text)))
            self.blocked_everywhere(j)

    def test_stage_open_close_and_between_call_failure_semantics(self):
        j = self.journal()
        j.begin_stage('fit/a', {'seed': 17})
        self.success(j, 'fit/a/train')
        with self.assertRaises(Blocked):
            Journal(j.root, **self.kw)
        with self.assertRaises(Blocked):
            j.begin_stage('utility/a', {})
        with self.assertRaises(Blocked):
            j.complete()
        j.call('fit/a/complete', 0, {}, lambda p: ({'complete': True}, 0))
        j.finish_stage('fit/a', 'fit/a/complete')
        self.assertEqual(self.journal().completed_stages['fit/a']['actual_charge'], 3)
        j.begin_stage('utility/a', {})
        j.fail_stage(ValueError('between calls'), lambda: {'p': np.ones(3)})
        self.blocked_everywhere(j)

    def test_stage_close_failure_and_missing_stage_are_global_blockers(self):
        for mode in ('before_stage_receipt', 'after_stage_receipt_before_close', 'missing_stage'):
            def hook(where, context, mode=mode):
                if where == mode:
                    raise RuntimeError('stage publication failure')
            j = self.journal(mode, fault_hook=hook)
            j.begin_stage('fit/a', {})
            self.success(j, 'fit/a/complete')
            if mode == 'missing_stage':
                j.finish_stage('fit/a', 'fit/a/complete')
                next((j.root / 'stages').iterdir()).rename(self.base / 'retained_missing_stage')
            else:
                with self.assertRaises(RuntimeError):
                    j.finish_stage('fit/a', 'fit/a/complete')
            self.blocked_everywhere(j)

    def test_source_config_limits_plan_and_duplicate_names_remain_bound(self):
        j = self.journal()
        j.enroll({'stages': ['fit', 'utility']})
        self.success(j)
        for change in ({'config': {'changed': True}}, {'cap': 101}, {'metadata_limit': 512 * 1024 - 1},
                       {'max_calls': 6399}, {'max_stages': 31}):
            with self.subTest(change=change), self.assertRaises(Blocked):
                self.journal(**change)
        with self.assertRaises(Blocked):
            self.success(j)
        stat = self.source.stat()
        self.source.write_text('# v2 synthetic source B\n')
        os.utime(self.source, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        self.blocked_everywhere(j)

    def test_stop_progress_and_zero_exact_budget(self):
        j = self.journal(cap=3)
        j.call('zero', 0, {}, lambda p: ({}, 0))
        self.success(j)
        invoked = []
        with self.assertRaises(BudgetExceeded):
            j.call('unaffordable', 1, {}, lambda p: (invoked.append(1), 1))
        self.assertEqual(invoked, [])
        self.assertEqual(j.total, 3)
        j2 = self.journal('stopped')
        def fn(progress):
            progress(2)
            write(self.control / 'STOP.json', {})
            progress(3)
        with self.assertRaises(Stop):
            j2.call('fit/a', 8, {}, fn, lambda: {'p': np.ones(3)})
        marker = read(self.call_dir(j2) / 'failure.json')
        self.assertEqual(marker['completed_lower_bound'], 3)
        (self.control / 'STOP.json').rename(self.base / 'retained_STOP.json')
        self.blocked_everywhere(j2)

    def test_stop_and_expired_deadline_save_partial_arrays_in_preservation_mode(self):
        for mode in ('STOP', 'deadline'):
            with self.subTest(mode=mode):
                j = self.journal(mode)
                state = {'p': np.zeros(3), 'step': 0}
                clock_patch = patch.object(durability.time, 'time', return_value=j._deadline_at + 1)
                def fn(progress):
                    state['p'][1] = 9.
                    state['step'] = 1
                    progress(1)
                    if mode == 'STOP':
                        write(self.control / 'STOP.json', {})
                    else:
                        clock_patch.start()
                    progress(2)
                try:
                    with self.assertRaises(Stop if mode == 'STOP' else Deadline):
                        j.call('fit/a', 7, {}, fn, lambda: state)
                finally:
                    if mode == 'deadline':
                        clock_patch.stop()
                directory = self.call_dir(j)
                marker = read(directory / 'failure.json')
                self.assertEqual(marker['completed_lower_bound'], 2)
                self.assertEqual(marker['unknown_inflight_residual_upper'], 5)
                self.assertFalse(j._pool_emergency)
                self.assertTrue((directory / 'partial.json').is_file())
                if mode == 'STOP':
                    (self.control / 'STOP.json').rename(self.base / 'retained_preservation_STOP.json')
                view = j.pool.strict_guard(self.all_refs(j))
                partial = j.pool.decode(read(directory / 'partial.json'), view)
                np.testing.assert_array_equal(partial['state']['p'], np.array([0., 9., 0.]))
                self.assertEqual(partial['state']['step'], 1)
                self.blocked_everywhere(j)

    def test_metadata_and_record_quotas_reject_before_callback(self):
        j = self.journal(metadata_limit=4096, max_calls=1, max_stages=1)
        invoked = []
        with self.assertRaises(Blocked):
            j.call('oversized', 0, {'text': 'x' * 4096}, lambda p: (invoked.append(1), 0))
        self.assertEqual(invoked, [])

        # Names are logical identifiers, not paths, and are independently bounded.
        with self.assertRaises(Blocked):
            j.call('n' * 513, 0, {}, lambda p: (invoked.append(1), 0))
        with self.assertRaises(Blocked):
            j.begin_stage('s' * 513, {})
        self.assertEqual(invoked, [])
        j.begin_stage('fit/a', {})
        j.call('fit/a/complete', 0, {}, lambda p: ({'ok': True}, 0))
        j.finish_stage('fit/a', 'fit/a/complete')
        with self.assertRaises(Blocked):
            j.begin_stage('utility/a', {})
        with self.assertRaises(Blocked):
            j.call('extra', 0, {}, lambda p: (invoked.append(1), 0))
        self.assertEqual(invoked, [])

    def test_snapshot_preflight_quotas_publish_no_pool_or_call_bytes(self):
        fixtures = (
            ('members', {'max_members': 2}, {'a': np.array([1.]), 'b': np.array([2.]), 'c': np.array([3.])}),
            ('key', {'max_key_utf8_bytes': 4}, {'longer': 1}),
            ('depth', {'max_depth': 2}, {'a': {'b': {'c': {'d': 1}}}}),
            ('array', {'max_array_bytes': 8}, {'a': np.arange(2, dtype=np.float64)}),
            ('tree', {'max_tree_bytes': 256}, {'a': 'x' * 500}),
            ('objects', {'max_objects': 1}, {'a': np.array([1.]), 'b': np.array([2.])}),
        )
        for name, limits, state in fixtures:
            with self.subTest(name=name):
                j = self.journal(name, snapshot_limits=limits)
                invoked = []
                with self.assertRaises(SerializationError):
                    j.call('fit/a', 1, {}, lambda p: (invoked.append(1), 1), lambda: state)
                self.assertEqual(invoked, [])
                self.assertEqual((j.root / 'objects/objects.pack').stat().st_size, 0)
                self.assertEqual((j.root / 'objects/admissions.jsonl').stat().st_size, 0)
                self.assertEqual(list((j.root / 'calls').iterdir()), [])
                # This was metadata preflight, before numerical admission/work.
                self.assertEqual(j.guard()['total'], 0)

    def test_atomic_peak_exact_and_one_byte_over(self):
        for exact in (False, True):
            j = self.journal('peak_' + str(exact), storage_limit=64 * 1024)
            baseline = retained_bytes(j.root)
            remaining = j.storage_limit - baseline
            old_n = remaining // 2
            new_n = remaining - old_n + (0 if exact else 1)
            target = j.root / 'atomic_peak_only_fixture.bin'
            write_bytes(target, b'a' * old_n)
            replace = os.replace
            peaks = []
            def observed(source, dest):
                # os is shared by aggregate accounting; count only this target.
                if Path(dest) == target:
                    peaks.append(retained_bytes(j.root))
                return replace(source, dest)
            # Deliberate orphan belongs to this isolated private-IO fixture.
            with j._locked(), patch.object(durability.os, 'replace', side_effect=observed):
                if exact:
                    j._atomic(target, b'b' * new_n)
                    self.assertEqual(peaks, [j.storage_limit])
                    self.assertEqual(j._size(), baseline + new_n)
                else:
                    with self.assertRaises(StorageExceeded):
                        j._atomic(target, b'b' * new_n)
                    self.assertEqual(target.read_bytes(), b'a' * old_n)
                    self.assertFalse(peaks)
                    self.assertFalse(list(j.root.glob('.atomic_peak_only_fixture.bin.*.tmp')))

    def test_real_sigterm_uses_worker_handler_and_preserves_partial_state(self):
        handler = signal.getsignal(signal.SIGTERM)
        self.assertTrue(callable(handler), 'Root worker must install its SIGTERM handler')
        self.assertEqual(getattr(handler, '__name__', None), 'terminate')
        j = self.journal()
        j.begin_stage('fit/a', {'signal_fixture': True})
        state = {'p': np.zeros(3), 'step': 0}
        sent = []
        def fn(progress):
            state['p'][0] = 7.
            state['step'] = 1
            progress(2)
            sent.append(time.monotonic())
            os.kill(os.getpid(), signal.SIGTERM)
            raise AssertionError('worker SIGTERM handler did not raise')
        started = time.perf_counter()
        with self.assertRaisesRegex(CallFailed, 'TimeoutError'):
            j.call('fit/a/train', 7, {}, fn, lambda: state)
        directory = self.call_dir(j)
        marker = read(directory / 'failure.json')
        write(self.base / 'SIGNAL_RECEIPT.json', {
            'signal_sent': 'SIGTERM', 'handler_name': handler.__name__,
            'same_worker_process': True, 'handler_exception_class': marker['failure_class'],
            'actual_process_exit_claimed': False, 'hard_kill_or_external_writer_tested': False,
            'elapsed_wall_seconds': time.perf_counter() - started,
            'graceful_partial_written': (directory / 'partial.json').is_file(),
        })
        self.assertEqual(len(sent), 1)
        self.assertEqual(marker['failure_class'], 'TimeoutError')
        self.assertEqual(marker['completed_lower_bound'], 2)
        self.assertEqual(marker['unknown_inflight_residual_upper'], 5)
        self.assertEqual(read(directory / 'intent.json')['phase'], 'open')
        envelope = read(directory / 'partial.json')
        # Inspect retained failure data directly; public load remains blocked.
        view = j.pool.strict_guard(self.all_refs(j))
        partial = j.pool.decode(envelope, view)
        self.assertEqual(partial['state']['step'], 1)
        np.testing.assert_array_equal(partial['state']['p'], np.array([7., 0., 0.]))
        self.blocked_everywhere(j)


if __name__ == '__main__':
    unittest.main()
