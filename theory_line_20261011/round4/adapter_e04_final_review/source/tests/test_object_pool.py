"""Isolated pool assertions; run only under the root's bounded synthetic lease."""
from pathlib import Path
import copy
import hashlib
import json
import os
import sys
import tempfile
import time
import unittest

import numpy as np

ADAPTER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ADAPTER))
from object_pool import ObjectPool, PoolError, PoolQuota, PoolCorrupt, PoolReference, collect_references
from io_bounds import AggregateBudget


class ObjectPoolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = os.environ.get('ADAPTER_TEST_OUTPUT')
        if not root:
            raise RuntimeError('Root synthetic lease must supply ADAPTER_TEST_OUTPUT')
        cls.output = Path(root)
        cls.output.mkdir(parents=True, exist_ok=True)
        cls.budget = AggregateBudget.from_environment()
        cls.started = time.perf_counter()
        cls.cpu_started = time.process_time()

    @classmethod
    def tearDownClass(cls):
        record = {'suite': cls.__name__, 'wall_seconds': time.perf_counter() - cls.started,
                  'cpu_seconds': time.process_time() - cls.cpu_started,
                  'scope': 'tiny generated typed-array pool fixtures; no learner or real data',
                  'automatic_cleanup': False}
        payload = json.dumps(record, sort_keys=True).encode()
        path = cls.output / ('pool_suite_resources_' + str(time.time_ns()) + '.json')
        if cls.budget:
            cls.budget.write_bytes(path, payload)
        else:
            path.write_bytes(payload)

    def setUp(self):
        self.base = Path(tempfile.mkdtemp(prefix=self._testMethodName + '_', dir=self.output))

    def pool(self, name='objects', **kwargs):
        if self.budget:
            kwargs.setdefault('before_write', self.budget.before_write)
            kwargs.setdefault('after_write', self.budget.after_write)
        p = ObjectPool(self.base / name, **kwargs)
        p.initialize()
        return p

    def write(self, path, raw):
        raw = bytes(raw)
        if self.budget:
            self.budget.write_bytes(path, raw)
        else:
            path.write_bytes(raw)

    def append(self, path, raw):
        if self.budget:
            self.budget.append_bytes(path, raw)
        else:
            with path.open('ab') as handle:
                handle.write(raw)

    def retained(self, p):
        return {name: (p.directory / name).read_bytes()
                for name in ('FORMAT.json', 'admissions.jsonl', 'objects.pack')}

    def encoded(self, p, value):
        view = p.strict_guard([])
        envelope = p.encode(value, view)
        refs = collect_references(envelope)
        p.validate_tail(view, refs)
        return envelope, refs, view

    def test_roundtrip_detached_arrays_and_metadata(self):
        p = self.pool()
        a = np.arange(6, dtype=np.float64).reshape(2, 3)
        value = {'aliases': [a, a], 'tuple': (np.int32(2), True, None), 'tag': 'fixture'}
        envelope, refs, _ = self.encoded(p, value)
        view = p.strict_guard(refs)
        result = p.decode(envelope, view)
        self.assertIsInstance(result['tuple'], tuple)
        self.assertIsInstance(result['tuple'][0], np.int32)
        np.testing.assert_array_equal(result['aliases'][0], a)
        self.assertFalse(np.shares_memory(*result['aliases']))
        result['aliases'][0][0, 0] = 70
        a[0, 0] = 90
        self.assertEqual(result['aliases'][1][0, 0], 0)
        self.assertEqual(p.decode(envelope, view)['aliases'][0][0, 0], 0)
        self.assertEqual(view.object_count, 2)

    def test_dtype_shape_and_scalar_tag_distinct(self):
        p = self.pool()
        value = [np.array([1, 2], dtype='<i8'), np.array([1, 2], dtype='<i8').reshape(1, 2),
                 np.array([1, 2], dtype='<u8'), np.array(3, dtype=np.int64), np.int64(3)]
        envelope, refs, view = self.encoded(p, value)
        self.assertEqual(len({r['id'] for r in refs}), 4)
        result = p.decode(envelope, view)
        self.assertIsInstance(result[3], np.ndarray)
        self.assertIsInstance(result[4], np.int64)
        self.assertEqual(result[1].shape, (1, 2))

    def test_empty_arrays_noncontiguous_endian_and_nonfinite_bits(self):
        p = self.pool()
        bits = np.array([0x7ff8000000000007, 0x8000000000000000], dtype=np.uint64)
        value = [np.empty((0, 2)), np.empty((0, 3)),
                 np.arange(12, dtype='>i4').reshape(3, 4)[:, ::2], bits.view(np.float64),
                 float('nan'), float('inf'), float('-inf')]
        envelope, refs, view = self.encoded(p, value)
        result = p.decode(envelope, view)
        self.assertNotEqual(refs[0]['id'], refs[1]['id'])
        self.assertEqual(result[0].shape, (0, 2))
        self.assertEqual(result[1].shape, (0, 3))
        self.assertEqual(result[2].dtype.str, '>i4')
        np.testing.assert_array_equal(result[2], value[2])
        np.testing.assert_array_equal(result[3].view(np.uint64), bits)
        self.assertTrue(np.isnan(result[4]))
        self.assertEqual(result[5:], [float('inf'), float('-inf')])

    def test_unchanged_reuse_and_no_hash_reuse_across_guards(self):
        p = self.pool()
        envelope, refs, _ = self.encoded(p, [np.arange(4), np.arange(4)])
        retained = self.retained(p)
        before = p.io['unique_objects_hashed']
        view = p.strict_guard(refs)
        self.assertEqual(p.io['unique_objects_hashed'] - before, 1)
        env2 = p.encode([np.arange(4)], view)
        self.assertEqual(self.retained(p), retained)
        p.validate_tail(view, refs + collect_references(env2))
        before = p.io['unique_objects_hashed']
        p.strict_guard(refs)
        self.assertEqual(p.io['unique_objects_hashed'] - before, 1)
        with self.assertRaises(PoolCorrupt):
            p.decode(envelope, view)

    def test_same_size_restored_mtime_pack_mutation_blocks(self):
        p = self.pool()
        _, refs, _ = self.encoded(p, np.arange(5))
        path = p.directory / 'objects.pack'
        info = path.stat()
        raw = bytearray(path.read_bytes())
        raw[0] ^= 1
        self.write(path, raw)
        os.utime(path, ns=(info.st_atime_ns, info.st_mtime_ns))
        self.assertEqual(path.stat().st_size, info.st_size)
        self.assertEqual(path.stat().st_mtime_ns, info.st_mtime_ns)
        with self.assertRaises(PoolCorrupt):
            p.strict_guard(refs)

    def test_repeatable_tail_rechecks_original_new_bytes(self):
        p = self.pool()
        view = p.strict_guard([])
        first = p.encode(np.arange(3), view)
        refs = collect_references(first)
        p.validate_tail(view, refs)
        second = p.encode(np.arange(4), view)
        refs += collect_references(second)
        p.validate_tail(view, refs)
        raw = bytearray((p.directory / 'objects.pack').read_bytes())
        raw[0] ^= 1
        self.write(p.directory / 'objects.pack', raw)
        with self.assertRaises(PoolCorrupt):
            p.validate_tail(view, refs)

    def test_no_orphan_or_dangling_or_changed_type(self):
        p = self.pool()
        _, refs, view = self.encoded(p, np.arange(3, dtype=np.int64))
        with self.assertRaises(PoolReference):
            p.validate_references(view, [])
        changed = copy.deepcopy(refs)
        changed[0]['id'] = '0' * 64
        with self.assertRaises(PoolReference):
            p.validate_references(view, changed)
        changed = copy.deepcopy(refs)
        changed[0]['dtype'] = '<u8'
        with self.assertRaises(PoolReference):
            p.validate_references(view, changed)
        changed = copy.deepcopy(refs)
        changed[0]['shape'] = [1, 3]
        with self.assertRaises(PoolReference):
            p.validate_references(view, changed)

    def test_open_admission_unindexed_tail_and_extra_file_block(self):
        for kind in ('open', 'tail', 'extra', 'missing'):
            with self.subTest(kind=kind):
                p = self.pool(kind)
                _, refs, _ = self.encoded(p, np.arange(3))
                path = p.directory / 'admissions.jsonl'
                if kind == 'open':
                    self.write(path, path.read_bytes().splitlines(keepends=True)[0])
                elif kind == 'tail':
                    self.append(p.directory / 'objects.pack', b'x')
                elif kind == 'extra':
                    self.write(p.directory / 'orphan.tmp', b'x')
                else:
                    (p.directory / 'objects.pack').unlink()
                with self.assertRaises(PoolError):
                    p.strict_guard(refs)

    def test_torn_noncanonical_and_modified_chain_records_block(self):
        for kind in ('torn', 'noncanonical', 'chain'):
            with self.subTest(kind=kind):
                p = self.pool(kind)
                _, refs, _ = self.encoded(p, np.arange(3))
                path = p.directory / 'admissions.jsonl'
                lines = path.read_bytes().splitlines(keepends=True)
                if kind == 'torn':
                    raw = b''.join(lines)[:-1]
                elif kind == 'noncanonical':
                    raw = b' ' + b''.join(lines)
                else:
                    entry = json.loads(lines[0])
                    entry['previous_record_sha256'] = '0' * 64
                    raw = json.dumps(entry, sort_keys=True, separators=(',', ':')).encode() + b'\n' + lines[1]
                self.write(path, raw)
                with self.assertRaises(PoolError):
                    p.strict_guard(refs)

    def test_preflight_member_metadata_object_and_byte_quotas_leave_pool_unchanged(self):
        cases = [({'max_members': 1}, [np.arange(2), np.arange(3)]),
                 ({'max_objects': 1}, [np.arange(2), np.arange(3)]),
                 ({'max_array_bytes': 8}, np.arange(3, dtype=np.int64)),
                 ({'max_blob_bytes': 16}, [np.arange(2), np.arange(3)]),
                 ({'max_tree_bytes': 80}, {'large': np.arange(2)}),
                 ({'max_metadata_bytes': 80}, {'large': np.arange(2)}),
                 ({'max_key_utf8_bytes': 2}, {'long': np.arange(2)}),
                 ({'max_admission_bytes': 10}, np.arange(2))]
        for index, (limits, value) in enumerate(cases):
            with self.subTest(limits=limits):
                p = self.pool(str(index), limits=limits)
                view = p.strict_guard([])
                before = self.retained(p)
                with self.assertRaises(PoolQuota):
                    p.encode(value, view)
                self.assertEqual(self.retained(p), before)
                p.strict_guard([])

    def test_unsupported_array_python_cycle_and_metadata_cycle_rejected_before_writes(self):
        p = self.pool()
        view = p.strict_guard([])
        original = self.retained(p)
        cycle = []
        cycle.append(cycle)
        for value in (np.array([object()], dtype=object), np.zeros(2, dtype=[('x', 'i4')]), cycle, object()):
            with self.assertRaises(PoolError):
                p.encode(value, view)
        self.assertEqual(self.retained(p), original)
        tree = {'t': 'list', 'v': []}
        tree['v'].append(tree)
        with self.assertRaises(PoolError):
            collect_references({'version': 2, 'tree': tree})

    def test_fault_admission_boundaries_preserve_evidence(self):
        points = ('before_open_admission', 'after_open_admission', 'mid_blob_append',
                  'after_blob_before_close', 'after_close_before_reference')
        for point in points:
            with self.subTest(point=point):
                def hook(name, context):
                    if name == point:
                        raise RuntimeError(point)
                p = self.pool(point, fault_hook=hook)
                view = p.strict_guard([])
                before = self.retained(p)
                with self.assertRaisesRegex(RuntimeError, point):
                    p.encode(np.arange(5), view)
                if point == 'before_open_admission':
                    self.assertEqual(self.retained(p), before)
                    p.strict_guard([])
                else:
                    self.assertNotEqual(self.retained(p), before)
                    with self.assertRaises(PoolError):
                        p.strict_guard([])
                with self.assertRaises(PoolCorrupt):
                    p.encode(np.arange(2), view)

    def test_callbacks_actual_bytes_and_no_normal_temporary(self):
        reservations, actual = [], []
        def before(path, count):
            reservations.append((path.name, count))
            if self.budget:
                self.budget.before_write(path, count)
        def after(path, count):
            actual.append((path.name, count))
            if self.budget:
                self.budget.after_write(path, count)
        p = self.pool(before_write=before, after_write=after)
        self.encoded(p, np.arange(4))
        self.assertEqual(reservations, actual)
        self.assertEqual(sum(n for _, n in actual), sum(len(b) for b in self.retained(p).values()))
        self.assertEqual(p.io['written_bytes'], sum(n for _, n in actual))
        self.assertEqual(p.io['temporary_peak_bytes'], 0)
        self.assertEqual(set(x.name for x in p.directory.iterdir()), {'FORMAT.json', 'objects.pack', 'admissions.jsonl'})

    def test_pool_identity_limits_and_old_view_are_bound(self):
        p = self.pool()
        _, refs, view = self.encoded(p, np.arange(3))
        copied = self.base / 'other'
        copied.mkdir()
        for name, raw in self.retained(p).items():
            self.write(copied / name, raw)
        with self.assertRaises(PoolCorrupt):
            ObjectPool(copied).strict_guard(refs)
        with self.assertRaises(PoolCorrupt):
            ObjectPool(p.directory, limits={'max_objects': 7}).strict_guard(refs)
        p.strict_guard(refs)
        with self.assertRaises(PoolCorrupt):
            p.validate_references(view, refs)

    def test_symlink_and_hardlink_members_are_rejected(self):
        for kind in ('symlink', 'hardlink'):
            with self.subTest(kind=kind):
                p = self.pool(kind)
                _, refs, _ = self.encoded(p, np.arange(3))
                pack = p.directory / 'objects.pack'
                outside = self.base / (kind + '_outside')
                if kind == 'symlink':
                    pack.rename(outside)
                    marker = self.base / 'symlink-allocation-reservation'
                    link_bytes = len(os.fsencode(outside))
                    if self.budget:
                        self.budget.before_write(marker, link_bytes)
                    pack.symlink_to(outside)
                    if self.budget:
                        self.budget.after_write(marker, pack.lstat().st_size)
                else:
                    if self.budget:
                        self.budget.before_write(outside, pack.stat().st_size)
                    os.link(pack, outside)
                    if self.budget:
                        self.budget.after_write(outside, outside.stat().st_size)
                with self.assertRaises(PoolCorrupt):
                    p.strict_guard(refs)

    def test_read_guard_does_not_invoke_write_environment_callback(self):
        calls = []
        p = self.pool(check=lambda: calls.append('check'))
        envelope, refs, _ = self.encoded(p, np.arange(2))
        def stopped():
            raise RuntimeError('fixture STOP')
        p._check = stopped
        view = p.strict_guard(refs)
        self.assertEqual(p.decode(envelope, view).shape, (2,))
        with self.assertRaisesRegex(RuntimeError, 'fixture STOP'):
            p.encode(np.arange(3), view)

    def test_remaining_reference_budget_rejected_before_any_writes(self):
        p = self.pool()
        view = p.strict_guard([])
        before = self.retained(p)
        value = [np.arange(2), np.arange(2)]
        for budget in (1, -1, True):
            with self.assertRaises(PoolQuota):
                p.encode(value, view, reference_budget=budget)
            self.assertEqual(self.retained(p), before)
        envelope = p.encode(value, view, reference_budget=2)
        self.assertEqual(len(collect_references(envelope)), 2)
        p.validate_tail(view, collect_references(envelope))

    def test_reset_io_retains_current_byte_gauge(self):
        p = self.pool()
        _, refs, _ = self.encoded(p, np.arange(3))
        retained = p.io['retained_bytes']
        p.reset_io()
        self.assertEqual(p.io['retained_bytes'], retained)
        self.assertEqual(p.io['unique_objects_hashed'], 0)
        p.strict_guard(refs)
        self.assertEqual(p.io['unique_objects_hashed'], 1)
        self.assertEqual(p.io['retained_bytes'], retained)
