"""E05-CR-01 cache-negative matrix; source-prepared, separately admitted.

A separately frozen plan, evidence adapter and coordinator admission are still
required. No learner or numerical kernel is imported, including when admitted.
The only prospective arrays are two-element serializer fixtures.
"""
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve().parents[1]
MATRIX_ID = 'E05-CR-01-v1'
TYPED_REF_CASES = (
    'id_nonhex', 'id_short', 'id_bool', 'id_str_subclass',
    'dtype_mismatch', 'dtype_empty', 'dtype_bool', 'dtype_str_subclass',
    'shape_mismatch', 'shape_list', 'shape_bool', 'shape_tuple_subclass',
    'shape_dim_bool', 'shape_dim_int_subclass', 'nbytes_mismatch',
    'nbytes_negative', 'nbytes_bool', 'nbytes_int_subclass', 'ref_subclass',
)
STAGE_MEMBERS = ('intent.json', 'receipt.json', 'stage_registry.json')


class CacheNegativeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not os.environ.get('ADAPTER_TEST_OUTPUT') or not os.environ.get('ADAPTER_AGGREGATE_ROOT'):
            raise RuntimeError('A distinct source-bound cache-negative admission is required')
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(HERE))
        import attempts
        import durability
        import io_bounds
        import object_pool
        import numpy
        for module in (attempts, durability, io_bounds, object_pool):
            if Path(module.__file__).resolve().parent != HERE:
                raise RuntimeError('Fresh cache-matrix worker with exact local sources required')
        session = attempts.WorkerSession.current()
        if (session.claim['spec']['mode'] != 'engineering' or
                session.claim['spec']['config'].get('cache_negative_matrix') != MATRIX_ID):
            raise RuntimeError('FAULT01 and generic worker authority do not admit this matrix')
        cls.session, cls.np = session, numpy
        cls.pool_module, cls.durability, cls.io_bounds = object_pool, durability, io_bounds
        cls.budget = io_bounds.AggregateBudget.from_environment()
        cls.output = Path(os.environ['ADAPTER_TEST_OUTPUT']).absolute()

    def setUp(self):
        self.base = self.output / 'cache_negative' / self._testMethodName
        self.assertFalse(self.base.exists(), 'held matrix fixtures are single-use')
        self.io_bounds.durable_makedirs(self.base)
        self.rows = []
        self.envelopes = {}
        self.warm_observations = []
        self.fixture_pool = None

    def record(self, case, **detail):
        self.rows.append(dict(case=case, **detail))
        document = {
            'matrix': MATRIX_ID, 'test': self.id(), 'rows': self.rows,
            'envelopes': self.envelopes, 'warm_observations': self.warm_observations,
            'pool_limits': None if self.fixture_pool is None else self.fixture_pool.limits,
            'pool_io': None if self.fixture_pool is None else dict(self.fixture_pool.io),
            'engineering_assertions_only': True, 'scientific_use': False}
        self.assertLessEqual(len(json.dumps(document, sort_keys=True, indent=2).encode()) + 1, 65536)
        self.budget.write_json(self.base / 'ASSERTIONS.json', document)

    def pool(self, **limits):
        bounded = dict(max_objects=4, max_array_bytes=64, max_blob_bytes=4096,
                       max_admission_bytes=65536, max_tree_bytes=8192,
                       max_metadata_bytes=8192, max_members=16, max_nodes=128,
                       max_depth=16, max_guard_references=32)
        bounded.update(limits)
        pool = self.pool_module.ObjectPool(self.base / 'pool', limits=bounded,
            before_write=self.budget.before_write, after_write=self.budget.after_write,
            check=lambda: self.session.current())
        pool.initialize()
        self.fixture_pool = pool
        return pool

    @staticmethod
    def raw(envelope):
        return json.dumps(envelope, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()

    def warm(self, pool, envelope):
        raw = self.raw(envelope)
        digest = hashlib.sha256(raw).hexdigest()
        initial = self.cache_counters(pool)
        first = pool.summarize_bytes(raw, expected_sha256=digest)
        before = dict(pool.io)
        second = pool.summarize_bytes(raw, expected_sha256=digest)
        self.assertIs(first, second)
        self.assertEqual(pool.io['metadata_cache_hits'] - before['metadata_cache_hits'], 1)
        self.assertEqual(pool.io['metadata_cache_parses'], before['metadata_cache_parses'])
        self.assertEqual(pool.io['snapshot_metadata_hash_bytes'] - before['snapshot_metadata_hash_bytes'], len(raw))
        self.envelopes[digest] = envelope
        self.warm_observations.append(dict(digest=digest, length=len(raw),
            before=initial, first={k: before[k] for k in initial},
            second=self.cache_counters(pool), same_summary_object=True))
        return second

    @staticmethod
    def cache_counters(pool):
        keys = ('metadata_cache_hits', 'metadata_cache_parses', 'metadata_cache_evictions',
                'metadata_cache_entries', 'metadata_cache_ref_slots',
                'snapshot_metadata_hash_bytes', 'snapshot_schema_walks')
        return {key: pool.io[key] for key in keys}

    @staticmethod
    def cache_subset(counters):
        keys = ('metadata_cache_hits', 'metadata_cache_parses', 'metadata_cache_evictions',
                'metadata_cache_entries', 'metadata_cache_ref_slots',
                'snapshot_metadata_hash_bytes', 'snapshot_schema_walks')
        return {key: counters[key] for key in keys}

    def initial(self, pool):
        view = pool.strict_guard()
        envelope = pool.encode(self.np.array([0., 1.], dtype=self.np.float64), view)
        summary = self.warm(pool, envelope)
        pool.validate_tail(view, summary.refs)
        return envelope, summary

    def test_typed_ref_invalid_fields_after_cache_hit(self):
        pool = self.pool()
        envelope, summary = self.initial(pool)
        ref = summary.refs[0]
        class Text(str):
            pass
        class Integer(int):
            pass
        class Shape(tuple):
            pass
        class Reference(self.pool_module.TypedRef):
            pass
        bad = {
            'id_nonhex': replace(ref, id='g' * 64),
            'id_short': replace(ref, id=ref.id[:-1]),
            'id_bool': replace(ref, id=True),
            'id_str_subclass': replace(ref, id=Text(ref.id)),
            'dtype_mismatch': replace(ref, dtype='<i8'),
            'dtype_empty': replace(ref, dtype=''),
            'dtype_bool': replace(ref, dtype=True),
            'dtype_str_subclass': replace(ref, dtype=Text(ref.dtype)),
            'shape_mismatch': replace(ref, shape=(3,)),
            'shape_list': replace(ref, shape=list(ref.shape)),
            'shape_bool': replace(ref, shape=True),
            'shape_tuple_subclass': replace(ref, shape=Shape(ref.shape)),
            'shape_dim_bool': replace(ref, shape=(True,)),
            'shape_dim_int_subclass': replace(ref, shape=(Integer(2),)),
            'nbytes_mismatch': replace(ref, nbytes=ref.nbytes + 1),
            'nbytes_negative': replace(ref, nbytes=-1),
            'nbytes_bool': replace(ref, nbytes=True),
            'nbytes_int_subclass': replace(ref, nbytes=Integer(ref.nbytes)),
            'ref_subclass': Reference(ref.id, ref.dtype, ref.shape, ref.nbytes),
        }
        self.assertEqual(tuple(bad), TYPED_REF_CASES)
        for case, invalid in bad.items():
            with self.subTest(case=case):
                cached = self.warm(pool, envelope)
                view = pool.strict_guard(cached.refs)
                with self.assertRaises(self.pool_module.PoolError) as caught:
                    pool.validate_references(view, (invalid,))
                # Invalid input does not replace the frozen known-good summary.
                pool.validate_references(view, cached.refs)
                self.record(case, rejected=True, warmed=True, error_class=type(caught.exception).__name__,
                            error=str(caught.exception))

    def test_warmed_dangling_reference_is_not_pool_authority(self):
        pool = self.pool()
        envelope, valid = self.initial(pool)
        dangling = json.loads(self.raw(envelope))
        identifier = valid.refs[0].id
        dangling['tree']['ref']['id'] = ('0' if identifier[0] != '0' else '1') + identifier[1:]
        summary = self.warm(pool, dangling)  # Valid syntax, intentionally absent object.
        view = pool.strict_guard(valid.refs)
        with self.assertRaisesRegex(self.pool_module.PoolReference, 'Dangling') as caught:
            pool.validate_references(view, summary.refs)
        self.record('dangling', rejected=True, warmed=True, error_class=type(caught.exception).__name__, error=str(caught.exception))

    def test_warmed_summary_does_not_hide_new_orphan(self):
        pool = self.pool()
        envelope, old = self.initial(pool)
        view = pool.strict_guard(old.refs)
        other = pool.encode(self.np.array([3., 4.], dtype=self.np.float64), view)
        other_refs = self.warm(pool, other).refs
        pool.validate_tail(view, old.refs + other_refs)
        cached = self.warm(pool, envelope)
        view = pool.strict_guard(old.refs + other_refs)
        with self.assertRaisesRegex(self.pool_module.PoolReference, 'orphan') as caught:
            pool.validate_references(view, cached.refs)
        self.record('orphan', rejected=True, warmed=True, admitted_objects=2, error_class=type(caught.exception).__name__, error=str(caught.exception))

    def test_warmed_summary_cannot_hide_outstanding_admission(self):
        pool = self.pool()
        envelope, old = self.initial(pool)
        view = pool.strict_guard(old.refs)
        fired = []
        def fail_after_blob(point, context):
            if point == 'after_blob_before_close':
                fired.append(point)
                raise RuntimeError('held fixture: open object admission')
        pool.fault_hook = fail_after_blob
        with self.assertRaisesRegex(RuntimeError, 'open object admission'):
            pool.encode(self.np.array([3., 4.], dtype=self.np.float64), view)
        pool.fault_hook = None
        self.assertEqual(fired, ['after_blob_before_close'])
        cached = self.warm(pool, envelope)
        with self.assertRaisesRegex(self.pool_module.PoolCorrupt, 'Outstanding object admission') as caught:
            pool.strict_guard(cached.refs)
        self.record('open_admission', rejected=True, warmed=True, failed_pool_retained=True, error_class=type(caught.exception).__name__, error=str(caught.exception))

    def test_warmed_duplicate_refs_still_pay_guard_reference_quota(self):
        pool = self.pool(max_guard_references=2)
        envelope, valid = self.initial(pool)
        repeated = {'version': 2, 'tree': {'t': 'list', 'v': [envelope['tree']] * 3}}
        cached = self.warm(pool, repeated)
        self.assertEqual(len(cached.refs), 3)
        view = pool.strict_guard(valid.refs)
        pool.validate_references(view, cached.refs[:2])
        with self.assertRaisesRegex(self.pool_module.PoolQuota, 'Whole-cohort reference limit') as caught:
            pool.validate_references(view, cached.refs)
        self.record('guard_overflow', rejected=True, warmed=True, limit=2, occurrences=3, error_class=type(caught.exception).__name__, error=str(caught.exception))

    def test_lru_eviction_due_to_cumulative_reference_slots(self):
        # Patch only the fixture's cache capacity before construction. This is
        # not a supported live policy mutation or a runtime cache source change.
        with patch.object(self.pool_module, 'SNAPSHOT_CACHE_MAX_ENTRIES', 20), \
                patch.object(self.pool_module, 'SNAPSHOT_CACHE_MAX_REF_SLOTS', 3):
            pool = self.pool()
            view = pool.strict_guard()
            one = pool.encode(self.np.array([0., 1.], dtype=self.np.float64), view)
            refs = self.pool_module.collect_references(one, pool.limits)
            pool.validate_tail(view, refs)
            a = {'version': 2, 'tree': {'t': 'list', 'v': [one['tree'], one['tree']]}}
            b = {'version': 2, 'tree': {'t': 'tuple', 'v': [one['tree']]}}
            c = {'version': 2, 'tree': {'t': 'dict', 'v': [['c', a['tree']]]}}
            saved_a = self.warm(pool, a)
            saved_b = self.warm(pool, b)  # A least recent; two entries, three slots.
            self.assertEqual(pool.io['metadata_cache_entries'], 2)
            self.assertEqual(pool.io['metadata_cache_ref_slots'], 3)
            before = dict(pool.io)
            self.warm(pool, c)  # Two new slots evict A, while B survives.
            self.assertEqual(pool.io['metadata_cache_evictions'] - before['metadata_cache_evictions'], 1)
            self.assertEqual(pool.io['metadata_cache_entries'], 2)
            self.assertEqual(pool.io['metadata_cache_ref_slots'], 3)
            before = dict(pool.io)
            self.assertEqual(self.warm(pool, b), saved_b)
            self.assertEqual(pool.io['metadata_cache_parses'], before['metadata_cache_parses'])
            before = dict(pool.io)
            self.assertEqual(self.warm(pool, a), saved_a)
            self.assertEqual(pool.io['metadata_cache_parses'] - before['metadata_cache_parses'], 1)
            self.assertEqual(pool.io['metadata_cache_evictions'] - before['metadata_cache_evictions'], 1)
            self.assertLess(pool.io['metadata_cache_entries'], 20)
            self.assertLessEqual(pool.io['metadata_cache_ref_slots'], 3)
            self.record('slot_pressure', entries_limit=20, slots_limit=3,
                        distinct_summaries=3, eviction_due_to_slots=True)

    def test_warmed_on_disk_stage_members_are_freshly_checked(self):
        for member in STAGE_MEMBERS:
            with self.subTest(member=member):
                name = self._testMethodName + '.' + member
                cap = self.session.trial(name, fixture=True)
                base = cap.root
                self.io_bounds.durable_makedirs(base / 'control')
                self.budget.write_json(base / 'control' / 'CONTROL.json', {'mode': 'active', 'round': 'round04'})
                source = base / 'source.py'
                self.budget.write_bytes(source, b'# held cache-negative stage fixture\n')
                journal = self.durability.Journal(base / 'cohort', execution=cap,
                    sources={str(source): hashlib.sha256(source.read_bytes()).hexdigest()},
                    config={'matrix': MATRIX_ID, 'member': member}, control_dir=base / 'control',
                    cap=1, storage_limit=1024**2, deadline_seconds=30)
                journal.begin_stage('warm', {})
                journal.call('warm/terminal', 1, {}, lambda progress: ({'value': 1}, 1))
                journal.finish_stage('warm', 'warm/terminal')
                journal.guard()
                before = dict(journal.pool.io)
                journal.guard()
                positive_guard = dict(before=self.cache_subset(before), after=self.cache_counters(journal.pool))
                self.assertGreater(journal.pool.io['metadata_cache_hits'], before['metadata_cache_hits'])
                self.assertEqual(journal.pool.io['metadata_cache_parses'], before['metadata_cache_parses'])
                stage = next((journal.root / 'stages').iterdir())
                path = journal.root / member if member == 'stage_registry.json' else stage / member
                old_stat = path.stat()
                original = path.read_bytes()
                self.assertIn(b'"warm"', original)
                changed = original.replace(b'"warm"', b'"warn"', 1)
                self.assertEqual(len(changed), len(original))
                json.loads(changed)  # Valid JSON; fresh binding must detect semantic corruption.
                self.budget.write_bytes(base / ('retained_original_' + member), original)
                self.budget.write_bytes(path, changed)
                os.utime(path, ns=(old_stat.st_atime_ns, old_stat.st_mtime_ns))
                self.assertEqual(path.stat().st_size, old_stat.st_size)
                self.assertEqual(path.stat().st_mtime_ns, old_stat.st_mtime_ns)
                expected = ('stage receipt mismatch' if member == 'receipt.json'
                            else 'stage identity/hash chain mismatch')
                # Same live instance and exact integrity failure: a later call
                # alone could be denied for lacking a live stage prefix.
                with self.assertRaises(self.durability.Blocked) as caught:
                    journal.guard()
                self.assertEqual(str(caught.exception), expected)
                self.assertEqual(cap.status()['failure'], {'type': 'Blocked', 'message': expected})
                invoked = []
                with self.assertRaises(self.durability.Blocked):
                    journal.call('later', 0, {}, lambda progress: (invoked.append(True), 0))
                self.assertEqual(invoked, [])
                self.assertTrue(journal._poisoned)
                self.assertIsNone(journal._live_stage)
                with self.assertRaises(self.durability.Blocked):
                    journal.load('warm/terminal')
                self.record(member, trial_name=name, root=str(journal.root),
                            rejected=True, warmed=True, same_size_mtime=True,
                            first_operation='same_live_journal.guard', error_class='Blocked', error=expected,
                            positive_guard=positive_guard, callback_invocations=0, poisoned=True,
                            call_denied=True, load_denied=True, live_stage_cleared=True,
                            original_sha256=hashlib.sha256(original).hexdigest(),
                            mutated_sha256=hashlib.sha256(changed).hexdigest(),
                            mutation_path=str(path.relative_to(journal.root)),
                            original_size=old_stat.st_size, original_mtime_ns=old_stat.st_mtime_ns,
                            retained_original=str(base / ('retained_original_' + member)))
