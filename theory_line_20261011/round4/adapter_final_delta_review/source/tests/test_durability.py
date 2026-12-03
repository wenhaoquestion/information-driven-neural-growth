"""Synthetic only; run in the root-owned serialized numerical test lease.

All fixtures, including faults and successful outputs, are retained beneath
ADAPTER_TEST_OUTPUT (default: adapter/check_runs/attempt_durability_<time_ns>).
No real data, old model arrays, study imports, or prediction caches are opened.
"""
from pathlib import Path
import hashlib
import json
import os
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


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True))


class JournalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        selected = os.environ.get('ADAPTER_TEST_OUTPUT')
        cls.output = Path(selected) if selected else ADAPTER / 'check_runs' / ('attempt_durability_' + str(time.time_ns()))
        cls.output.mkdir(parents=True, exist_ok=True)
        cls.started = time.perf_counter()

    @classmethod
    def tearDownClass(cls):
        write(cls.output / ('durability_resource_' + str(time.time_ns()) + '.json'), {
            'suite': cls.__name__, 'elapsed_seconds': time.perf_counter() - cls.started,
            'scope': 'retained tiny synthetic arrays/control/source fixtures only; no learner, real data, model or test cache',
            'fixture_array_shapes': ['(2,3)', '(3,)', '()', '(0,2)', 'storage-only larger vector'],
            'artifact_bytes_before_this_receipt': sum(p.stat().st_size for p in cls.output.rglob('*') if p.is_file()),
            'automatic_cleanup': False,
        })

    def setUp(self):
        self.base = Path(tempfile.mkdtemp(prefix=self._testMethodName + '_', dir=self.output))
        self.control = self.base / 'control'
        self.control.mkdir()
        write(self.control / 'CONTROL.json', {'mode': 'active', 'round': 'round04'})
        self.source = self.base / 'synthetic_source.py'
        self.source.write_text('# synthetic source binding A\n')
        self.sources = {str(self.source): hashlib.sha256(self.source.read_bytes()).hexdigest()}
        self.config = {'synthetic': True, 'expected_fits': ['fit/a', 'fit/b']}
        self.kw = {'sources': self.sources, 'config': self.config, 'control_dir': self.control,
                   'cap': 100, 'storage_limit': 4 * 1024**2, 'deadline_seconds': 300}

    def journal(self, name='cohort', **overrides):
        return Journal(self.base / name, **(self.kw | overrides))

    @staticmethod
    def call_dir(journal, sequence=1):
        return sorted((journal.root / 'calls').iterdir())[sequence - 1]

    def successful(self, journal, name='fit/a', charge=3):
        state = {'p': {'W': np.arange(6, dtype=np.float64).reshape(2, 3)},
                 'age': np.array([2, 3, 4], dtype=np.int64), 'step': 4, 'ids': [7, 9, 11]}
        def fn(progress):
            state['p']['W'][0, 0] = 8.0
            progress(charge)
            return {'width': np.int64(3), 'value': [np.array([0.25]), ('tag', True)]}, charge
        return journal.call(name, charge, {'seed': 1}, fn, lambda: state)

    def assert_blocked_everywhere(self, journal):
        with self.assertRaises(Blocked):
            journal.guard()
        with self.assertRaises(Blocked):
            _ = journal.total
        with self.assertRaises(Blocked):
            journal.call('utility/new_name', 0, {}, lambda progress: ({}, 0))
        with self.assertRaises(Blocked):
            journal.load('fit/a')
        with self.assertRaises(Blocked):
            Journal(journal.root, **self.kw)

    def test_roundtrip_full_state_and_alias_isolation(self):
        j = self.journal()
        result = self.successful(j)
        saved = j.load('fit/a')
        np.testing.assert_array_equal(saved['state']['p']['W'], [[8, 1, 2], [3, 4, 5]])
        self.assertEqual(saved['state']['age'].dtype, np.dtype('int64'))
        self.assertIsInstance(saved['value']['width'], np.int64)
        self.assertIsInstance(saved['value']['value'][1], tuple)
        result['value'][0][0] = 99
        saved['state']['p']['W'][0, 0] = -99
        fresh = j.load('fit/a')
        self.assertEqual(fresh['state']['p']['W'][0, 0], 8)
        self.assertEqual(fresh['value']['value'][0][0], 0.25)
        directory = self.call_dir(j)
        with np.load(directory / 'before.npz', allow_pickle=False) as archive:
            self.assertTrue(all(not archive[key].dtype.hasobject for key in archive.files))
        self.assertEqual(j.total, 3)

    def test_dynamic_names_sequence_hash_chain_and_completion(self):
        j = self.journal()
        j.enroll({'stages': ['fit', 'utility'], 'units_known_only_after_fit': True})
        self.successful(j, 'fit/a/e003/train')
        self.successful(j, 'fit/b/dependent_width_3')
        j.call('utility/fit_a/unit_7', 0, {}, lambda progress: ('declined', 0))
        self.assertEqual(j.total, 6)
        first = self.call_dir(j) / 'intent.json'
        second = read(self.call_dir(j, 2) / 'intent.json')
        self.assertEqual(second['core']['previous_closed_intent_sha256'], hashlib.sha256(first.read_bytes()).hexdigest())
        with self.assertRaises(Blocked):
            j.complete(['nonexistent/terminal'])
        completion = j.complete(['fit/a/e003/train', 'utility/fit_a/unit_7'])
        self.assertEqual(completion['total'], 6)
        self.assertTrue(j.guard()['complete'])
        with self.assertRaises(Blocked):
            j.call('late/new_stage', 0, {}, lambda p: ({}, 0))
        self.assertEqual(self.journal().total, 6)

    def test_restart_validates_and_never_retries_complete_name(self):
        j = self.journal()
        self.successful(j)
        restarted = self.journal()
        self.assertEqual(restarted.total, 3)
        with self.assertRaises(Blocked):
            self.successful(restarted)
        self.successful(restarted, 'fit/b')
        self.assertEqual(restarted.total, 6)

    def test_zero_exact_cap_and_refusal_never_runs_fn(self):
        j = self.journal(cap=3)
        self.assertEqual(j.call('zero', 0, {}, lambda p: ('zero', 0)), 'zero')
        self.successful(j)
        invoked = []
        with self.assertRaises(BudgetExceeded):
            j.call('too_expensive', 1, {}, lambda p: (invoked.append(1), 1))
        self.assertEqual(invoked, [])
        self.assertEqual(j.total, 3)
        self.assertEqual(len(read(j.root / 'registry.json')['entries']), 2)

    def test_progress_lower_bound_failure_residual(self):
        j = self.journal()
        def fn(progress):
            progress(4)
            progress(3)
        with self.assertRaises(Blocked):
            j.call('fit/a', 9, {}, fn)
        marker = read(self.call_dir(j) / 'failure.json')
        self.assertEqual(marker['completed_lower_bound'], 4)
        self.assertEqual(marker['unknown_inflight_residual_upper'], 5)
        self.assertEqual(marker['conservative_call_charge'], 9)
        self.assert_blocked_everywhere(j)

    def test_invalid_actual_cost_never_becomes_complete(self):
        for index, actual in enumerate((2, 6, -1, float('nan'), True)):
            with self.subTest(actual=actual):
                j = self.journal('invalid' + str(index))
                def fn(progress):
                    progress(3)
                    return {'result': 1}, actual
                with self.assertRaises(Blocked):
                    j.call('fit/a', 5, {}, fn)
                self.assertNotEqual(read(self.call_dir(j) / 'intent.json')['phase'], 'closed')
                self.assert_blocked_everywhere(j)

    def test_all_primary_fault_points_preserve_intent_and_partial(self):
        points = ['before_call', 'mid_call', 'after_call_before_output',
                  'before_receipt', 'after_receipt_before_close']
        for index, point in enumerate(points):
            with self.subTest(point=point):
                def hook(where, context):
                    if where == point:
                        context['name'] = 'poisoned-hook-copy'
                        raise RuntimeError('injected ' + point)
                j = self.journal('fault' + str(index), fault_hook=hook)
                state = {'p': np.zeros((2, 3)), 'step': 0}
                def fn(progress):
                    state['p'][0, 0] = 1
                    state['step'] = 1
                    progress(3)
                    return 'returned', 5
                with self.assertRaises(CallFailed):
                    j.call('fit/a', 8, {}, fn, lambda: state)
                directory = self.call_dir(j)
                intent = read(directory / 'intent.json')
                self.assertEqual(intent['core']['name'], 'fit/a')
                self.assertEqual(intent['phase'], 'open')
                self.assertTrue((directory / 'partial.npz').exists())
                self.assertEqual((directory / 'receipt.json').exists(), point == 'after_receipt_before_close')
                self.assert_blocked_everywhere(j)

    def test_failure_dump_secondary_faults_leave_original_intent(self):
        for index, secondary in enumerate(('failure_before_marker', 'failure_before_state', 'failure_after_state')):
            def hook(point, context):
                if point in ('mid_call', secondary):
                    raise RuntimeError('secondary fault ' + point)
            j = self.journal('secondary' + str(index), fault_hook=hook)
            with self.assertRaises(CallFailed):
                j.call('fit/a', 8, {}, lambda progress: progress(3))
            self.assertTrue((self.call_dir(j) / 'intent.json').exists())
            self.assertEqual(read(self.call_dir(j) / 'intent.json')['completed_lower_bound'], 3)
            self.assert_blocked_everywhere(j)

    def test_failure_state_serialization_failure_keeps_marker_and_intent(self):
        j = self.journal()
        state = {'a': np.zeros((2, 3))}
        def fn(progress):
            progress(2)
            state['unserializable'] = object()
            raise ValueError('original numerical failure')
        with self.assertRaisesRegex(CallFailed, 'original numerical failure'):
            j.call('fit/a', 6, {}, fn, lambda: state)
        self.assertTrue((self.call_dir(j) / 'failure.json').exists())
        self.assertTrue((self.call_dir(j) / 'intent.json').exists())
        self.assert_blocked_everywhere(j)

    def test_nonfinite_numerical_failure_retains_exact_bad_partial(self):
        j = self.journal()
        state = {'p': np.ones((2, 3))}
        def fn(progress):
            state['p'][0, 1] = float('nan')
            progress(2)
            if not np.isfinite(state['p']).all():
                raise FloatingPointError('caller finite check')
        with self.assertRaises(CallFailed):
            j.call('fit/a', 7, {}, fn, lambda: state)
        with np.load(self.call_dir(j) / 'partial.npz', allow_pickle=False) as archive:
            self.assertTrue(any(np.isnan(archive[key]).any() for key in archive.files))
        self.assert_blocked_everywhere(j)

    def test_receipt_missing_corrupt_or_unmatched_blocks_all_stages(self):
        for index, mode in enumerate(('missing', 'corrupt', 'wrong_name', 'wrong_charge')):
            j = self.journal('receipt' + str(index))
            self.successful(j)
            path = self.call_dir(j) / 'receipt.json'
            if mode == 'missing':
                path.rename(self.base / ('retained_deleted_receipt' + str(index) + '.json'))
            elif mode == 'corrupt':
                path.write_bytes(b'{')
            else:
                record = read(path)
                record['name' if mode == 'wrong_name' else 'actual_charge'] = 'other' if mode == 'wrong_name' else 99
                write(path, record)
            self.assert_blocked_everywhere(j)

    def test_fresh_output_npz_hash_checked_after_same_stat_mutation(self):
        j = self.journal()
        self.successful(j)
        path = self.call_dir(j) / 'output.npz'
        old_stat = path.stat()
        payload = bytearray(path.read_bytes())
        payload[len(payload) // 2] ^= 1
        path.write_bytes(payload)
        os.utime(path, ns=(old_stat.st_atime_ns, old_stat.st_mtime_ns))
        self.assert_blocked_everywhere(j)

    def test_orphans_and_temporary_files_are_global_blockers(self):
        for index, mode in enumerate(('root', 'partial', 'temp', 'output', 'directory')):
            j = self.journal('orphan' + str(index))
            self.successful(j)
            if mode == 'root':
                (j.root / 'unexpected.json').write_text('{}')
            elif mode == 'directory':
                (j.root / 'calls' / '00000002_orphan').mkdir()
            else:
                name = {'partial': 'partial.npz', 'temp': '.intent.json.dead.tmp', 'output': 'unknown.npz'}[mode]
                (self.call_dir(j) / name).write_bytes(b'orphan')
            self.assert_blocked_everywhere(j)

    def test_missing_entire_last_call_detected_by_admission_registry(self):
        j = self.journal()
        self.successful(j)
        self.call_dir(j).rename(self.base / 'retained_missing_call')
        self.assert_blocked_everywhere(j)

    def test_sources_fresh_bytes_and_restart_identity_mismatch(self):
        j = self.journal()
        self.successful(j)
        stat = self.source.stat()
        self.source.write_text('# synthetic source binding B\n')
        os.utime(self.source, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        self.assert_blocked_everywhere(j)
        changed = {str(self.source): hashlib.sha256(self.source.read_bytes()).hexdigest()}
        with self.assertRaises(Blocked):
            self.journal(sources=changed)

    def test_config_resources_plan_and_completion_are_immutable(self):
        j = self.journal()
        j.enroll({'stages': ['fit']})
        with self.assertRaises(Blocked):
            j.enroll({'stages': ['utility']})
        for override in ({'config': {'different': True}}, {'cap': 101},
                         {'storage_limit': 4 * 1024**2 + 1}, {'deadline_seconds': 301}):
            with self.subTest(override=override), self.assertRaises(Blocked):
                self.journal(**override)
        self.successful(j)
        with self.assertRaises(Blocked):
            j.enroll({'stages': ['fit']})
        j.complete(['fit/a'])
        with self.assertRaises(Blocked):
            j.complete([])

    def test_stop_before_fn_records_zero_started_admission_context(self):
        j = self.journal()
        (self.control / 'STOP.json').write_text('{}')
        invoked = []
        with self.assertRaises(Stop):
            j.call('fit/a', 7, {}, lambda progress: (invoked.append(1), 1))
        self.assertEqual(invoked, [])
        marker = read(j.root / 'admission_failure.json')
        self.assertFalse(marker['numerical_work_started'])
        self.assertEqual(marker['unknown_inflight_residual_upper'], 0)
        (self.control / 'STOP.json').rename(self.base / 'retained_STOP.json')
        self.assert_blocked_everywhere(j)

    def test_stop_during_fn_preserves_partial_under_stop(self):
        j = self.journal()
        state = {'p': np.zeros((2, 3))}
        def fn(progress):
            state['p'][0, 0] = 5
            progress(2)
            (self.control / 'STOP.json').write_text('{}')
            progress(3)
            return None, 3
        with self.assertRaises(Stop):
            j.call('fit/a', 8, {}, fn, lambda: state)
        self.assertTrue((self.call_dir(j) / 'partial.npz').exists())
        self.assertEqual(read(self.call_dir(j) / 'failure.json')['completed_lower_bound'], 3)
        (self.control / 'STOP.json').rename(self.base / 'retained_STOP.json')
        self.assert_blocked_everywhere(j)

    def test_deadline_guard_and_restart_do_not_reset_clock(self):
        j = self.journal()
        with patch('durability.time.time', return_value=j._deadline_at + 1):
            with self.assertRaises(Deadline):
                self.journal()
            with self.assertRaises(Deadline):
                j.call('fit/a', 5, {}, lambda progress: ('not run', 0))
        self.assertTrue((j.root / 'admission_failure.json').exists())
        self.assert_blocked_everywhere(j)

    def test_paused_or_missing_control_fails_closed(self):
        for index, mode in enumerate(('paused', 'missing', 'corrupt')):
            j = self.journal('control' + str(index))
            path = self.control / 'CONTROL.json'
            if mode == 'paused':
                write(path, {'mode': 'paused', 'round': 'round04'})
            elif mode == 'missing':
                path.rename(self.base / 'retained_CONTROL.json')
            else:
                path.write_text('{')
            with self.assertRaises(Stop):
                j.call('fit/a', 0, {}, lambda p: ({}, 0))
            write(path, {'mode': 'active', 'round': 'round04'})
            self.assert_blocked_everywhere(j)

    def test_storage_preflight_and_output_overflow(self):
        j = self.journal(storage_limit=64 * 1024)
        invoked = []
        with self.assertRaises(StorageExceeded):
            j.call('too_large_before', 0, {}, lambda p: (invoked.append(1), 0),
                   lambda: {'p': np.zeros(16384, dtype=np.float64)})
        self.assertEqual(invoked, [])
        self.assertEqual(j.total, 0)
        with self.assertRaises(StorageExceeded):
            j.call('fit/a', 3, {}, lambda p: (np.zeros(16384, dtype=np.float64), 3))
        self.assertTrue((self.call_dir(j) / 'intent.json').exists())
        self.assertLessEqual(sum(p.stat().st_size for p in j.root.rglob('*') if p.is_file()), 64 * 1024)
        with self.assertRaises(Blocked):
            j.guard()

    def test_object_output_is_never_pickled(self):
        j = self.journal()
        with self.assertRaises(SerializationError):
            j.call('fit/a', 1, {}, lambda progress: (np.array([object()], dtype=object), 1))
        self.assertFalse((self.call_dir(j) / 'receipt.json').exists())
        self.assert_blocked_everywhere(j)

    def test_atomic_replace_failure_retains_temporary_and_registry(self):
        j = self.journal()
        real_replace = os.replace
        def replace(src, dst):
            if str(dst).endswith('output.json'):
                raise OSError('synthetic fsync/replace boundary')
            return real_replace(src, dst)
        with patch('durability.os.replace', side_effect=replace), self.assertRaises(CallFailed):
            self.successful(j)
        self.assertTrue(list(self.call_dir(j).glob('.*.tmp')))
        self.assertTrue((self.call_dir(j) / 'intent.json').exists())
        self.assert_blocked_everywhere(j)

    def test_nested_cohort_and_reentrant_call_blocked(self):
        j = self.journal()
        with self.assertRaises(Blocked):
            Journal(j.root / 'utility_other_root', **self.kw)
        with self.assertRaises(Blocked):
            j.call('fit/a', 1, {}, lambda p: (j.call('nested', 0, {}, lambda q: ({}, 0)), 1))
        self.assert_blocked_everywhere(j)

    def test_open_fit_between_calls_blocks_restart_and_other_stage(self):
        j = self.journal()
        j.begin_stage('fit/candidate/17', {'seed': 17, 'arm': 'candidate'})
        self.successful(j, 'fit/candidate/17/e003/train')
        # All numerical intents are closed, but the enclosing fit is not.
        self.assertEqual(j.total, 3)
        self.assertEqual(j.completed_stages, {})
        with self.assertRaises(Blocked):
            self.journal()
        with self.assertRaises(Blocked):
            j.begin_stage('fit/scratch/17', {})
        with self.assertRaises(Blocked):
            j.call('utility/new_name', 0, {}, lambda p: ({}, 0))
        with self.assertRaises(Blocked):
            j.complete()
        with self.assertRaises(Blocked):
            j.enroll({'late': True})
        j.call('fit/candidate/17/complete', 0, {}, lambda p: ({'selected_epoch': 5}, 0))
        j.finish_stage('fit/candidate/17', 'fit/candidate/17/complete')
        self.assertEqual(set(j.completed_stages), {'fit/candidate/17'})
        j.completed_stages['fit/candidate/17']['request']['seed'] = -1
        self.assertEqual(j.completed_stages['fit/candidate/17']['request']['seed'], 17)
        restarted = self.journal()
        self.assertEqual(restarted.completed_stages['fit/candidate/17']['actual_charge'], 3)
        with self.assertRaises(Blocked):
            restarted.call('unstaged/utility', 0, {}, lambda p: ({}, 0))
        restarted.begin_stage('utility/candidate/17', {'conditioned_on': 'fit/candidate/17'})
        restarted.call('utility/candidate/17/complete', 0, {}, lambda p: ({}, 0))
        restarted.finish_stage('utility/candidate/17', 'utility/candidate/17/complete')
        self.assertEqual(len(restarted.completed_stages), 2)

    def test_missing_corrupt_stage_receipt_or_whole_stage_is_blocker(self):
        for index, mode in enumerate(('missing_receipt', 'corrupt_receipt', 'whole_stage')):
            j = self.journal('stage' + str(index))
            j.begin_stage('fit/a', {'seed': 1})
            self.successful(j, 'fit/a/complete')
            j.finish_stage('fit/a', 'fit/a/complete')
            directory = sorted((j.root / 'stages').iterdir())[0]
            if mode == 'missing_receipt':
                (directory / 'receipt.json').rename(self.base / ('retained_stage_receipt' + str(index)))
            elif mode == 'corrupt_receipt':
                (directory / 'receipt.json').write_bytes(b'{')
            else:
                directory.rename(self.base / ('retained_stage_directory' + str(index)))
            self.assert_blocked_everywhere(j)

    def test_stage_exception_between_calls_and_secondary_failure_dump(self):
        for index, secondary in enumerate((False, True)):
            def hook(point, context):
                if secondary and point == 'stage_failure_before_marker':
                    raise RuntimeError('secondary stage dump failure')
            j = self.journal('stagefailure' + str(index), fault_hook=hook)
            j.begin_stage('fit/a', {'seed': 1})
            self.successful(j, 'fit/a/train')
            # Engine outer except must latch errors that happen outside call().
            j.fail_stage(ValueError('between numerical calls'), lambda: {'p': np.ones((2, 3))})
            stage_directory = sorted((j.root / 'stages').iterdir())[0]
            self.assertEqual(read(stage_directory / 'intent.json')['phase'], 'open')
            self.assertEqual((stage_directory / 'failure.json').exists(), not secondary)
            self.assert_blocked_everywhere(j)

    def test_stage_terminal_must_be_last_and_same_stage(self):
        j = self.journal()
        j.begin_stage('fit/a', {})
        self.successful(j, 'fit/a/train')
        j.call('fit/a/complete', 0, {}, lambda p: ({}, 0))
        with self.assertRaises(Blocked):
            j.finish_stage('fit/a', 'fit/a/train')
        with self.assertRaises(Blocked):
            j.finish_stage('fit/b', 'fit/a/complete')
        j.finish_stage('fit/a', 'fit/a/complete')
        with self.assertRaises(Blocked):
            j.begin_stage('fit/a', {})
        j.complete(['fit/a/complete'])

    def test_numerical_local_partials_retained_if_engine_provider_fails(self):
        j = self.journal()
        provider_calls = []
        def provider():
            provider_calls.append(1)
            if len(provider_calls) > 1:
                raise RuntimeError('engine provider unavailable')
            return {'p': np.zeros((2, 3))}
        def fn(progress):
            progress(2)
            exc = FloatingPointError('partly allocated growth')
            exc.numerical_partial_states = [{'operation': 'grow', 'state': {'p': np.array([float('nan'), 7.0])}}]
            raise exc
        with self.assertRaises(CallFailed):
            j.call('fit/a', 7, {}, fn, provider)
        directory = self.call_dir(j)
        self.assertTrue((directory / 'partial.json').exists())
        self.assertIn('state_provider_error_class', (directory / 'partial.json').read_text())
        with np.load(directory / 'partial.npz', allow_pickle=False) as archive:
            self.assertTrue(any(np.array_equal(archive[key], [float('nan'), 7.0], equal_nan=True) for key in archive.files))
        self.assert_blocked_everywhere(j)

    def test_stage_close_fault_revokes_same_instance_privilege(self):
        for index, point in enumerate(('before_stage_receipt', 'after_stage_receipt_before_close')):
            def hook(where, context):
                if where == point:
                    raise RuntimeError('stage close crash gap')
            j = self.journal('stageclose' + str(index), fault_hook=hook)
            j.begin_stage('fit/a', {})
            self.successful(j, 'fit/a/complete')
            with self.assertRaises(RuntimeError):
                j.finish_stage('fit/a', 'fit/a/complete')
            self.assert_blocked_everywhere(j)

    def test_schema_cache_skips_decode_but_never_byte_hash_or_load(self):
        j = self.journal()
        self.successful(j)
        before = j.io['hashed_bytes']
        with patch('durability._unpack', wraps=durability._unpack) as decoder:
            j.guard()
            j.guard()
            self.assertEqual(decoder.call_count, 0)
            self.assertGreater(j.io['hashed_bytes'], before)
            j.load('fit/a')
            self.assertEqual(decoder.call_count, 1)
        self.assertTrue(all(isinstance(k, tuple) and all(isinstance(x, str) for x in k)
                            and isinstance(v, tuple) and isinstance(v[0], str) and isinstance(v[1], bool)
                            for k, v in j._bundle_schema_cache.items()))
        # Fresh-byte hash rejection must precede any cache lookup.
        path = self.call_dir(j) / 'output.npz'
        stat = path.stat()
        payload = bytearray(path.read_bytes())
        payload[-1] ^= 1
        path.write_bytes(payload)
        os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        with self.assertRaises(Blocked):
            j.guard()

    def test_external_growth_between_operations_refreshes_storage(self):
        j = self.journal(storage_limit=64 * 1024)
        self.successful(j)
        # The lock file is enrolled but has no content hash. Growing it isolates
        # fresh storage accounting from the separate corrupt/orphan checks.
        with (j.root / '.journal.lock').open('ab') as handle:
            handle.write(b'x' * (64 * 1024))
        invoked = []
        with self.assertRaises(StorageExceeded):
            j.call('fit/b', 0, {}, lambda p: (invoked.append(1), 0))
        self.assertEqual(invoked, [])
        with self.assertRaises(StorageExceeded):
            j.guard()

    def test_atomic_replacement_peak_not_only_final_size(self):
        j = self.journal(storage_limit=64 * 1024)
        baseline = sum(p.stat().st_size for p in j.root.rglob('*') if p.is_file())
        amount = (j.storage_limit - baseline) // 2 + 1
        target = j.root / 'atomic_primitive_fixture.bin'
        target.write_bytes(b'a' * amount)
        # Isolated private IO primitive fixture: retained as an intentional orphan.
        # Final replacement would fit; old target + complete temp do not fit.
        self.assertLessEqual(baseline + amount, j.storage_limit)
        self.assertGreater(baseline + 2 * amount, j.storage_limit)
        with j._locked(), self.assertRaises(StorageExceeded):
            j._atomic(target, b'b' * amount)
        self.assertEqual(target.read_bytes(), b'a' * amount)
        self.assertFalse(list(j.root.glob('.atomic_primitive_fixture.bin.*.tmp')))

    def test_exact_atomic_peak_and_own_size_map_match_disk(self):
        j = self.journal(storage_limit=64 * 1024)
        baseline = sum(p.stat().st_size for p in j.root.rglob('*') if p.is_file())
        remaining = j.storage_limit - baseline
        old_amount = remaining // 2
        new_amount = remaining - old_amount
        target = j.root / 'atomic_primitive_fixture.bin'
        target.write_bytes(b'a' * old_amount)
        original_replace = os.replace
        peaks = []
        def observe_replace(source, destination):
            peaks.append(sum(p.stat().st_size for p in j.root.rglob('*') if p.is_file()))
            return original_replace(source, destination)
        with j._locked(), patch('durability.os.replace', side_effect=observe_replace):
            j._atomic(target, b'b' * new_amount)
            self.assertEqual(j._size(), baseline + new_amount)
        self.assertEqual(peaks, [j.storage_limit])
        self.assertEqual(target.read_bytes(), b'b' * new_amount)

    def test_one_fresh_size_scan_per_successful_public_call(self):
        j = self.journal()
        with patch.object(j, '_refresh_size', wraps=j._refresh_size) as scan:
            self.successful(j)
            self.assertEqual(scan.call_count, 1)
        # A new guard cannot reuse sizes from the previous exclusive operation.
        with patch.object(j, '_refresh_size', wraps=j._refresh_size) as scan:
            j.guard()
            self.assertEqual(scan.call_count, 1)


if __name__ == '__main__':
    unittest.main()
