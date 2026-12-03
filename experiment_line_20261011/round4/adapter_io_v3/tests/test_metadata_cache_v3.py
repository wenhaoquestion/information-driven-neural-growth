"""Unexecuted E05 regression source; only a source-bound batch may run it.

Generated serializer state only. No learner, old model, or data-cache import.
"""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve().parents[1]


def summarize(pool, raw):
    return pool.summarize_bytes(raw, expected_sha256=hashlib.sha256(raw).hexdigest())


class MetadataCacheTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        output = os.environ.get('ADAPTER_TEST_OUTPUT')
        if not output or not os.environ.get('ADAPTER_AGGREGATE_ROOT'):
            raise RuntimeError('A coordinator-admitted v3 batch must supply retained output and budget')
        sys.path.insert(0, str(HERE))
        import durability
        import object_pool
        import numpy
        from io_bounds import AggregateBudget
        if Path(durability.__file__).resolve().parent != HERE:
            raise RuntimeError('Fresh v3 process required; wrong Journal module')
        cls.durability, cls.pool_module, cls.np = durability, object_pool, numpy
        cls.Journal, cls.Blocked = durability.Journal, durability.Blocked
        cls.PoolError = object_pool.PoolError
        cls.output = Path(output)
        cls.budget = AggregateBudget.from_environment()

    def setUp(self):
        self.base = Path(tempfile.mkdtemp(prefix=self._testMethodName + '_', dir=self.output))
        self.control = self.base / 'control'
        self.control.mkdir()
        self.budget.write_json(self.control / 'CONTROL.json', {'mode': 'active', 'round': 'round04'})
        self.source = self.base / 'source.py'
        self.budget.write_bytes(self.source, b'# cache fixture source A\n')
        self.kw = dict(sources={str(self.source): hashlib.sha256(self.source.read_bytes()).hexdigest()},
                       config={'synthetic_serializer_only': True}, control_dir=self.control,
                       cap=20, storage_limit=2 * 1024**2, deadline_seconds=30)

    def journal(self, name='cohort', **changes):
        return self.Journal(self.base / name, **(self.kw | changes))

    def pool(self, name='pool', **changes):
        return self.pool_module.ObjectPool(self.base / name,
            before_write=self.budget.before_write, after_write=self.budget.after_write, **changes)

    @staticmethod
    def encoded(value):
        return json.dumps({'version': 2, 'tree': value}, sort_keys=True, separators=(',', ':')).encode()

    @staticmethod
    def call_dir(j, index=0):
        return sorted((j.root / 'calls').iterdir())[index]

    @staticmethod
    def read(path):
        return json.loads(path.read_bytes())

    @staticmethod
    def mutate_same_stat(path):
        info = path.stat()
        payload = bytearray(path.read_bytes())
        if not payload:
            raise AssertionError('mutation needs nonempty bytes')
        payload[len(payload) // 2] ^= 1
        path.write_bytes(payload)  # Deliberately size-neutral corruption.
        os.utime(path, ns=(info.st_atime_ns, info.st_mtime_ns))
        if path.stat().st_size != info.st_size or path.stat().st_mtime_ns != info.st_mtime_ns:
            raise AssertionError('fixture did not preserve size/mtime')

    def success(self, j, name='fit/a'):
        a = self.np.arange(6, dtype=self.np.float64).reshape(2, 3)
        state = {'p': {'w': a}, 'ids': self.np.array([7, 9, 11], dtype=self.np.int64), 'step': 1}
        return j.call(name, 2, {}, lambda progress: ({'aliases': [a, a], 'tag': ('v3', True)}, 2), lambda: state)

    def test_cold_warm_summary_hashes_bytes_on_every_use(self):
        pool = self.pool()
        raw = self.encoded({'t': 'dict', 'v': [['state', {'t': 'atom', 'v': 1}], ['value', {'t': 'atom', 'v': 2}]]})
        digest = hashlib.sha256(raw).hexdigest()
        first = pool.summarize_bytes(raw, expected_sha256=digest)
        before = dict(pool.io)
        second = pool.summarize_bytes(raw, expected_sha256=digest)
        self.assertEqual(first, second)
        self.assertEqual(second.digest, digest)
        self.assertEqual(second.root_kind, 'dict')
        self.assertEqual(second.root_keys, ('state', 'value'))
        self.assertIsInstance(second.refs, tuple)
        self.assertEqual(pool.io['metadata_cache_hits'] - before['metadata_cache_hits'], 1)
        self.assertEqual(pool.io['metadata_cache_parses'] - before['metadata_cache_parses'], 0)
        self.assertEqual(pool.io['snapshot_metadata_hash_bytes'] - before['snapshot_metadata_hash_bytes'], len(raw))

    def test_expected_hash_mismatch_precedes_lookup_and_changed_digest_reparses(self):
        pool = self.pool()
        raw = self.encoded({'t': 'atom', 'v': 1})
        summarize(pool, raw)
        before = dict(pool.io)
        with self.assertRaises(self.PoolError):
            pool.summarize_bytes(raw, expected_sha256='0' * 64)
        with self.assertRaises(self.PoolError):
            pool.summarize_bytes(raw, expected_sha256=None)
        for key in ('metadata_cache_hits', 'metadata_cache_misses', 'metadata_cache_entries',
                    'metadata_cache_ref_slots', 'metadata_cache_parses'):
            self.assertEqual(pool.io[key], before[key])
        changed = raw.replace(b'"v":1', b'"v":2')
        self.assertNotEqual(changed, raw)
        self.assertEqual(len(changed), len(raw))
        summary = summarize(pool, changed)
        self.assertEqual(summary.digest, hashlib.sha256(changed).hexdigest())
        self.assertEqual(pool.io['metadata_cache_parses'] - before['metadata_cache_parses'], 1)

    def test_malformed_duplicate_and_nonfinite_metadata_never_cache_success(self):
        pool = self.pool()
        bad_values = (b'{', b'{"version":2,"version":2,"tree":{"t":"atom","v":1}}',
                      b'{"version":2,"tree":{"t":"atom","v":NaN}}',
                      self.encoded({'t': 'dict', 'v': [['a', {'t': 'atom', 'v': 1}], ['a', {'t': 'atom', 'v': 2}]]}))
        for raw in bad_values:
            for _ in range(2):
                before = dict(pool.io)
                with self.assertRaises(self.PoolError):
                    summarize(pool, raw)
                self.assertEqual(pool.io['metadata_cache_entries'], before['metadata_cache_entries'])
                self.assertEqual(pool.io['metadata_cache_hits'], before['metadata_cache_hits'])

    def test_summary_and_typed_reference_are_deeply_immutable(self):
        pool = self.pool()
        raw = self.encoded({'t': 'array', 'ref': {'id': '1' * 64, 'dtype': '<f8', 'shape': [2, 3], 'nbytes': 48}})
        summary = summarize(pool, raw)
        self.assertIsInstance(summary.refs, tuple)
        self.assertIsInstance(summary.refs[0].shape, tuple)
        self.assertIsInstance(summary.limits_key, tuple)
        with self.assertRaises((AttributeError, TypeError)):
            summary.digest = 'changed'
        with self.assertRaises((AttributeError, TypeError)):
            summary.refs[0].shape = (99,)
        with self.assertRaises(TypeError):
            summary.refs[0].shape[0] = 99
        self.assertEqual(summarize(pool, raw), summary)

    def test_effective_limits_and_domain_bind_interpretation(self):
        loose = self.pool('loose')
        strict = self.pool('strict', limits={'max_string_utf8_bytes': 3})
        raw = self.encoded({'t': 'atom', 'v': 'longer'})
        a = summarize(loose, raw)
        with self.assertRaises(self.PoolError):
            summarize(strict, raw)
        valid = self.encoded({'t': 'atom', 'v': 'ok'})
        b, c = summarize(loose, valid), summarize(strict, valid)
        self.assertNotEqual(b.limits_key, c.limits_key)
        self.assertEqual(a.domain, 'R04-E05-SNAPSHOT-SUMMARY-v1')
        self.assertEqual(strict.io['metadata_cache_hits'], 0)

    def test_small_lru_eviction_changes_work_only_and_clear_discards_summaries(self):
        with patch.object(self.pool_module, 'SNAPSHOT_CACHE_MAX_ENTRIES', 2):
            pool = self.pool()
            raws = [self.encoded({'t': 'atom', 'v': i}) for i in range(3)]
            a = summarize(pool, raws[0])
            summarize(pool, raws[1])
            self.assertEqual(summarize(pool, raws[0]), a)  # LRU touch.
            summarize(pool, raws[2])
            self.assertEqual(pool.io['metadata_cache_entries'], 2)
            self.assertEqual(pool.io['metadata_cache_evictions'], 1)
            before = dict(pool.io)
            self.assertEqual(summarize(pool, raws[0]), a)
            self.assertEqual(pool.io['metadata_cache_parses'], before['metadata_cache_parses'])
            summarize(pool, raws[1])
            self.assertEqual(pool.io['metadata_cache_parses'] - before['metadata_cache_parses'], 1)
            before_clear = dict(pool.io)
            pool.clear_metadata_cache()
            self.assertEqual(pool.io['metadata_cache_entries'], 0)
            self.assertEqual(pool.io['metadata_cache_ref_slots'], 0)
            self.assertEqual(pool.io['metadata_cache_parses'], before_clear['metadata_cache_parses'])
            self.assertEqual(summarize(pool, raws[0]), a)
            self.assertEqual(pool.io['metadata_cache_parses'] - before_clear['metadata_cache_parses'], 1)

    def test_oversize_summary_is_valid_but_not_cached(self):
        ref = {'id': '1' * 64, 'dtype': '<f8', 'shape': [1], 'nbytes': 8}
        raw = self.encoded({'t': 'list', 'v': [{'t': 'array', 'ref': ref}, {'t': 'array', 'ref': ref}]})
        with patch.object(self.pool_module, 'SNAPSHOT_CACHE_MAX_REF_SLOTS', 1):
            pool = self.pool()
            one = summarize(pool, raw)
            two = summarize(pool, raw)
            self.assertEqual(one, two)
            self.assertEqual(len(one.refs), 2)
            self.assertEqual(pool.io['metadata_cache_entries'], 0)
            self.assertEqual(pool.io['metadata_cache_ref_slots'], 0)
            self.assertEqual(pool.io['metadata_cache_parses'], 2)
            self.assertEqual(pool.io['metadata_cache_oversize'], 2)

    def test_reset_counters_preserves_cache_but_not_fresh_hash_obligation(self):
        pool = self.pool()
        raw = self.encoded({'t': 'atom', 'v': 'ok'})
        expected = summarize(pool, raw)
        pool.reset_io()
        self.assertEqual(pool.io['metadata_cache_entries'], 1)
        self.assertEqual(summarize(pool, raw), expected)
        self.assertEqual(pool.io['metadata_cache_hits'], 1)
        self.assertEqual(pool.io['metadata_cache_parses'], 0)
        self.assertEqual(pool.io['snapshot_metadata_hash_bytes'], len(raw))

    def test_warm_public_guards_rehash_pool_and_snapshot_bytes_without_reparse(self):
        j = self.journal()
        self.success(j)
        j.guard()
        before = dict(j.pool.io)
        raw_lengths = sum((self.call_dir(j) / name).stat().st_size for name in ('before.json', 'output.json'))
        for _ in range(2):
            j.guard()
            now = dict(j.pool.io)
            self.assertEqual(now['metadata_cache_parses'], before['metadata_cache_parses'])
            self.assertEqual(now['metadata_cache_hits'] - before['metadata_cache_hits'], 2)
            self.assertEqual(now['snapshot_metadata_hash_bytes'] - before['snapshot_metadata_hash_bytes'], raw_lengths)
            # This guard creates no tail: combined entry/tail metric is entry-only here.
            self.assertEqual(now['unique_objects_hashed'] - before['unique_objects_hashed'], 2)
            self.assertGreater(now['read_bytes'], before['read_bytes'])
            before = now

    def test_warm_same_stat_metadata_mutations_block_before_callback(self):
        for stem in ('before', 'output', 'intent', 'receipt'):
            with self.subTest(stem=stem):
                j = self.journal(stem)
                self.success(j)
                j.guard()
                self.mutate_same_stat(self.call_dir(j) / (stem + '.json'))
                invoked = []
                with self.assertRaises(self.Blocked):
                    j.call('later', 0, {}, lambda p: (invoked.append(1), 0))
                self.assertEqual(invoked, [])
                with self.assertRaises(self.Blocked):
                    self.Journal(j.root, **self.kw)

    def test_warm_summary_does_not_certify_current_pool_or_view(self):
        j = self.journal()
        self.success(j)
        raw = (self.call_dir(j) / 'output.json').read_bytes()
        summary = summarize(j.pool, raw)
        old = j.pool.strict_guard()
        new = j.pool.strict_guard()
        with self.assertRaises(self.PoolError):
            j.pool.validate_references(old, summary.refs)
        j.pool.validate_references(new, summary.refs)
        self.mutate_same_stat(j.root / 'objects/objects.pack')
        with self.assertRaises(self.Blocked):
            j.load('fit/a')
        with self.assertRaises(self.Blocked):
            j.complete(['fit/a'])

    def test_detached_load_and_cold_restart_preserve_exact_values(self):
        j = self.journal()
        returned = self.success(j)
        j.guard()
        first = j.load('fit/a')
        left, right = first['value']['aliases']
        self.assertFalse(self.np.shares_memory(left, right))
        self.assertFalse(self.np.shares_memory(left, first['state']['p']['w']))
        left[0, 0] = 90
        returned['aliases'][0][0, 0] = 91
        second = j.load('fit/a')
        self.np.testing.assert_array_equal(second['value']['aliases'][0], self.np.arange(6).reshape(2, 3))
        restarted = self.Journal(j.root, **self.kw)
        self.assertEqual(restarted.pool.io['metadata_cache_hits'], 0)
        self.assertEqual(restarted.pool.io['metadata_cache_parses'], 2)
        self.assertEqual(restarted.total, 2)
        self.assertEqual(restarted.load('fit/a')['value']['tag'], ('v3', True))

    def test_closed_stage_summary_detaches_and_new_failure_still_blocks(self):
        j = self.journal()
        j.begin_stage('fit/a', {'nested': {'seed': 17}})
        self.success(j, 'fit/a/complete')
        j.finish_stage('fit/a', 'fit/a/complete')
        exposed = j.completed_stages
        exposed['fit/a']['request']['nested']['seed'] = 999
        self.assertEqual(j.completed_stages['fit/a']['request']['nested']['seed'], 17)
        j.begin_stage('utility/a', {})
        j.fail_stage(RuntimeError('between callbacks'), lambda: {'p': self.np.ones(2)})
        for action in (j.guard, lambda: j.load('fit/a/complete'), lambda: j.complete(),
                       lambda: self.Journal(j.root, **self.kw)):
            with self.assertRaises(self.Blocked):
                action()

    def test_warm_source_identity_and_open_stage_restart_remain_blocked(self):
        j = self.journal()
        self.success(j)
        j.guard()
        info = self.source.stat()
        self.source.write_bytes(b'# cache fixture source B\n')
        os.utime(self.source, ns=(info.st_atime_ns, info.st_mtime_ns))
        with self.assertRaises(self.Blocked):
            j.guard()
        j2 = self.journal('open_stage', sources={str(self.source): hashlib.sha256(self.source.read_bytes()).hexdigest()})
        j2.begin_stage('fit/a', {})
        self.success(j2, 'fit/a/train')
        j2.guard()
        with self.assertRaises(self.Blocked):
            self.Journal(j2.root, **(self.kw | {'sources': j2.sources}))

    def test_new_output_corruption_and_unknown_failure_residual_are_not_cached_success(self):
        def hook(point, context):
            if point == 'before_receipt':
                self.mutate_same_stat(self.call_dir(j) / 'output.json')
        j = self.journal(fault_hook=hook)
        with self.assertRaises(self.Blocked):
            self.success(j)
        marker = self.read(self.call_dir(j) / 'failure.json')
        self.assertEqual(marker['conservative_call_charge'], 2)
        self.assertEqual(marker['unknown_inflight_residual_upper'], 0)
        with self.assertRaises(self.Blocked):
            j.guard()
        def fail(progress):
            progress(1)
            raise RuntimeError('unfinished synthetic call')
        j2 = self.journal('partial')
        with self.assertRaises(self.Blocked):
            j2.call('fit/a', 5, {}, fail, lambda: {'p': self.np.ones(2)})
        marker = self.read(self.call_dir(j2) / 'failure.json')
        self.assertEqual(marker['completed_lower_bound'], 1)
        self.assertEqual(marker['unknown_inflight_residual_upper'], 4)
        with self.assertRaises(self.Blocked):
            j2.guard()

    def test_z_known_blocker_failed_begin_stage_must_revoke_live_ownership(self):
        """Prospective regression: inherited v2/v3 source is expected to fail."""
        j = self.journal()
        original_validate = j._validate
        def stop_at_exit(*args, **kwargs):
            if kwargs.get('prefix') is not None:
                self.budget.write_json(self.control / 'STOP.json', {'fixture_timing': 'stage_admission_exit'})
            return original_validate(*args, **kwargs)
        with patch.object(j, '_validate', side_effect=stop_at_exit):
            with self.assertRaises(self.durability.Stop):
                j.begin_stage('fit/a', {})
        (self.control / 'STOP.json').rename(self.base / 'retained_admission_STOP.json')
        invoked = []
        with self.assertRaises(self.Blocked):
            j.call('fit/a/after_failed_admission', 0, {}, lambda p: (invoked.append(1), 0))
        self.assertEqual(invoked, [])
        with self.assertRaises(self.Blocked):
            self.Journal(j.root, **self.kw)

    def test_z_known_blocker_closed_publication_and_failed_marker_must_block_restart(self):
        """Source-only two-fault regression; no runtime admission or expectedFailure."""
        for mode in ('call', 'stage'):
            with self.subTest(mode=mode):
                j = self.journal(mode)
                terminal = 'fit/a'
                if mode == 'stage':
                    j.begin_stage('fit/a', {})
                    terminal = 'fit/a/complete'
                    self.success(j, terminal)
                original_atomic = j._atomic
                original_replace = os.replace
                injected = []
                def refuse_marker(path, payload, **kwargs):
                    if Path(path).name == 'failure.json':
                        raise OSError('injected failure marker write failure')
                    return original_atomic(path, payload, **kwargs)
                def fail_after_closed_replace(source, destination):
                    result = original_replace(source, destination)
                    path = Path(destination)
                    parent_kind = 'calls' if mode == 'call' else 'stages'
                    if (path.name == 'intent.json' and path.parent.parent == j.root / parent_kind
                            and self.read(path).get('phase') == 'closed'):
                        injected.append(str(path))
                        raise OSError('injected post-closed-replacement synchronization failure')
                    return result
                with patch.object(j, '_atomic', side_effect=refuse_marker), patch.object(os, 'replace', side_effect=fail_after_closed_replace):
                    if mode == 'call':
                        with self.assertRaises(self.Blocked):
                            self.success(j, terminal)
                    else:
                        with self.assertRaises(OSError):
                            j.finish_stage('fit/a', terminal)
                self.assertEqual(len(injected), 1)
                # These checks deliberately require the claimed durable failure
                # boundary. Current source can accept the closed root instead.
                for label, action in (
                    ('guard', j.guard), ('load', lambda: j.load(terminal)),
                    ('restart', lambda: self.Journal(j.root, **self.kw)),
                    ('new_admission', lambda: j.begin_stage('after_failure', {})),
                ):
                    with self.subTest(surface=label), self.assertRaises(self.Blocked):
                        action()
