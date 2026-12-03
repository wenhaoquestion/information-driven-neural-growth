"""SOURCE-ONLY R1 finite outcome-policy regression plan; never self-admits.

Only a separately admitted engineering WorkerSession may discover this suite.
No learner/numerics/engine import, old array/data read, or benchmark loop.
Expected failures quarantine distinct logical fixtures, not the test worker.
Mocked process observations, if exercised, are engineering assertions only.
"""
from contextlib import contextmanager, ExitStack
import hashlib
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve().parents[1]
ENGINEERING_ASSERTIONS_ONLY = True
# Static finite inventory for the independent engineering-output validator.
# Each tuple: test method, case suffix, expected fixture disposition.
JOURNAL_CASES = (
    ('test_begin_stop_after_live_ownership', 'main', 'audit_reject'),
    ('test_call_closed_replace_and_failed_marker', 'main', 'audit_reject'),
    ('test_stage_closed_replace_and_failed_marker', 'main', 'quarantined_audit_valid'),
    ('test_complete_publication_error', 'main', 'quarantined_audit_valid'),
    ('test_lock_entry_error', 'main', 'quarantined_audit_valid'),
    ('test_lock_exit_error', 'main', 'quarantined_audit_valid'),
    ('test_primary_survives_secondary_lock_close', 'main', 'quarantined_audit_valid'),
    ('test_reentrant_failure_caught_by_callback_still_poisoned', 'main', 'audit_reject'),
    ('test_argument_precheck_error', 'main', 'quarantined_audit_valid'),
    ('test_fresh_source_prevalidation_error', 'main', 'audit_reject'),
    ('test_constructor_bad_identity_consumes_capability', 'main', 'pre_journal_failure'),
    ('test_live_internal_load_detached_and_no_new_instance', 'main', 'complete'),
)
MOCK_CASES = (
    ('test_parent_preparation_and_start_claim_fail_closed', 'reserve_after_claim'),
    ('test_parent_preparation_and_start_claim_fail_closed', 'start_after_claim'),
    ('test_parent_preparation_and_start_claim_fail_closed', 'spawn_after_popen'),
    ('test_parent_unknown_or_failed_child_cannot_certify', 'unknown'),
    ('test_parent_unknown_or_failed_child_cannot_certify', 'nonzero'),
    ('test_certificate_faults_never_return_a_grant', 'certificate_before_write'),
    ('test_certificate_faults_never_return_a_grant', 'certificate_after_replace'),
    ('test_certificate_faults_never_return_a_grant', 'certificate_after_dirsync'),
    ('test_certificate_faults_never_return_a_grant', 'certificate_before_ack'),
    ('test_certificate_write_replace_and_dirsync_failures', 'write'),
    ('test_certificate_write_replace_and_dirsync_failures', 'file_fsync'),
    ('test_certificate_write_replace_and_dirsync_failures', 'replace'),
    ('test_certificate_write_replace_and_dirsync_failures', 'dirsync'),
    ('test_mock_certificate_releases_no_roots_and_unbound_audit_denied', 'main'),
    ('test_explicit_fresh_certificate_failure_remains_unresolved', 'main'),
)


def mock_evidence_validator(*, attempt_root, supervisor, audit_grant):
    """Engineering seam assertions ONLY: no observed process or result roots."""
    spec = supervisor['spec']
    if not spec.get('mock_process_fixture'):
        raise RuntimeError('mock validator cannot certify a real attempt')
    files = {str(Path(attempt_root) / n) for n in
             ('claim.json', 'start.json', 'child_started.json', 'child_report.json', 'exit.json')}
    files.update(spec['sources'])
    files.update((spec['plan_path'], spec['resource_receipt_path'], spec['source_freeze_path']))
    id_path = Path(spec['aggregate_root']) / 'outer_attempt_ids' / (
        hashlib.sha256(spec['attempt_id'].encode()).hexdigest() + '.json')
    canonical = json.dumps(spec, sort_keys=True, separators=(',', ':'),
                           ensure_ascii=False, allow_nan=False).encode()
    expected_id = dict(schema='R04-E05-R1-attempt-v1', attempt_id=spec['attempt_id'],
                       root=str(attempt_root), spec_sha256=hashlib.sha256(canonical).hexdigest())
    if json.loads(id_path.read_bytes()) != expected_id:
        raise RuntimeError('mock fixture global ID claim mismatch')
    files.add(str(id_path))
    hashes = {p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files}
    return dict(schema='R04-E05-R1-evidence-v1', accepted=True, kind='engineering',
                attempt_claim_sha256=supervisor['claim_sha256'],
                plan_sha256=spec['plan_sha256'], evidence_files=hashes,
                validated_trial_roots=[], mock_process_fixture=True,
                scientific_acceptance=False,
                resource_summary={'engineering_mock_assertion_only': True})


class MockProcess:
    """No process is started; may only be passed to Supervisor.fixture."""
    def __init__(self, *args, returncode=0, **kwargs):
        self.pid, self.returncode = 987654321, returncode

    def poll(self):
        return self.returncode


class OutcomePolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not os.environ.get('ADAPTER_TEST_OUTPUT') or not os.environ.get('ADAPTER_AGGREGATE_ROOT'):
            raise RuntimeError('A new source-bound R1 execution admission is required')
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(HERE))
        import attempts
        import durability
        import io_bounds
        for module in (attempts, durability, io_bounds):
            if Path(module.__file__).resolve().parent != HERE:
                raise RuntimeError('Fresh R1 worker required; wrong local module')
        cls.attempts, cls.durability, cls.io_bounds = attempts, durability, io_bounds
        cls.Journal = durability.Journal
        cls.session = attempts.WorkerSession.current()
        cls.output = Path(os.environ['ADAPTER_TEST_OUTPUT']).resolve()
        cls.budget = io_bounds.AggregateBudget.from_environment()
        cls.fixture_rows = []
        cls.mock_rows = []

    @classmethod
    def tearDownClass(cls):
        # This is assertion evidence, not a source of scientific result roots.
        cls.budget.write_json(cls.output / 'outcome_fixture_assertions.json', {
            'engineering_assertions_only': True,
            'scientific_fixture_data_used': False,
            'rows': cls.fixture_rows,
            'mock_supervisor_rows': cls.mock_rows,
            'expected_quarantined': [r['trial_name'] for r in cls.fixture_rows
                                     if r['outcome'] != 'complete'],
        })

    def fixture(self, case='main', *, construct=True, **kwargs):
        name = self._testMethodName + '.' + case
        cap = self.session.trial(name, fixture=True)
        base = cap.root
        self.assertFalse((base / 'cohort').exists(), 'fixture cohort must never be reused')
        self.io_bounds.durable_makedirs(base / 'control')
        self.budget.write_json(base / 'control' / 'CONTROL.json', {'mode': 'active', 'round': 'round04'})
        self.budget.write_bytes(base / 'source.py', b'# outcome fixture source A\n')
        sources = {str(base / 'source.py'): hashlib.sha256((base / 'source.py').read_bytes()).hexdigest()}
        options = dict(sources=sources, config={'engineering_serializer_fixture': name},
                       control_dir=base / 'control', cap=20, storage_limit=1024**2,
                       deadline_seconds=30)
        options.update(kwargs)
        f = {'name': name, 'base': base, 'root': base / 'cohort', 'cap': cap,
             'options': options, 'j': None}
        if construct:
            f['j'] = self.Journal(f['root'], execution=cap, **options)
        return f

    def record(self, f, outcome, calls=(), stages=(), charge=0):
        self.fixture_rows.append(dict(trial_name=f['name'], root=str(f['root']), outcome=outcome,
                                      calls=list(calls), stages=list(stages), charge=charge,
                                      engineering_assertions_only=True,
                                      scientific_data_use=False))

    def mock_supervisor(self, case='main', *, fault_hook=None, returncode=0, reserve=True):
        name = self._testMethodName + '.' + case
        base = self.output / 'mock_outcomes' / name
        self.assertFalse(base.exists())
        self.io_bounds.durable_makedirs(base)
        for filename, value in (('plan.json', {'engineering_mock_assertion_only': name}),
                                ('resource.json', {'engineering_mock_assertion_only': True}),
                                ('freeze.json', {'engineering_mock_assertion_only': True})):
            self.budget.write_json(base / filename, value)
        source = str(Path(__file__).resolve())
        digest = hashlib.sha256(Path(source).read_bytes()).hexdigest()
        spec = dict(attempt_id=name, mode='engineering', sources={source: digest}, config={},
                    aggregate_root=str(self.budget.root),
                    plan_path=str(base / 'plan.json'),
                    plan_sha256=hashlib.sha256((base / 'plan.json').read_bytes()).hexdigest(),
                    resource_limits={'seconds': 30, 'aggregate_bytes': 16 * 1024**2, 'threads': 1},
                    resource_receipt_path=str(base / 'resource.json'), output_root=str(base / 'output'),
                    source_freeze_path=str(base / 'freeze.json'),
                    source_freeze_sha256=hashlib.sha256((base / 'freeze.json').read_bytes()).hexdigest(),
                    command=['engineering-mock-command'], validator={
                        'path': source, 'sha256': digest, 'entrypoint': 'mock_evidence_validator'})
        invoked = []
        def factory(*args, **kwargs):
            invoked.append(True)
            return MockProcess(*args, returncode=returncode, **kwargs)
        row = dict(name=name, outer_root=str(base / 'outer'), mock_process_fixture=True,
                   scientific_acceptance=False, validated_trial_roots=[], asserted=False)
        self.mock_rows.append(row)
        f = dict(base=base, root=base / 'outer', spec=spec, invoked=invoked,
                 factory=factory, fault=fault_hook, row=row)
        if reserve:
            f['s'] = self.reserve_mock(f)
        return f

    def reserve_mock(self, f):
        return self.attempts.Supervisor.fixture(owner=self.session, root=f['root'], spec=f['spec'],
                    budget=self.budget, process_factory=f['factory'], fault_hook=f['fault'])

    @staticmethod
    def ready_mock(f):
        s = f['s']
        s.spawn(f['spec']['command'])
        s.record_mock_child({'success': True, 'engineering_assertions_only': True})
        s.observe_exit()

    def assert_no_retry(self, f):
        with self.assertRaises(Exception):
            self.reserve_mock(f)
        if 's' in f:
            with self.assertRaises(Exception):
                f['s'].spawn(f['spec']['command'])

    def assert_poisoned(self, f):
        j = f['j']
        self.assertTrue(j._poisoned)
        self.assertIsNone(j._live_stage)
        first_failure = f['cap'].status()['failure']
        invoked = []
        with self.assertRaises(Exception):
            j.call('later', 0, {}, lambda p: (invoked.append(True), 0))
        self.assertEqual(invoked, [])
        for operation in (j.guard, lambda: j.load('fit/terminal'),
                          lambda: j.begin_stage('later', {}), lambda: j.complete()):
            with self.assertRaises(Exception):
                operation()
        with self.assertRaises(Exception):
            self.Journal(f['root'], execution=f['cap'], **f['options'])
        with self.assertRaises(Exception):
            self.Journal(f['root'], **f['options'])
        self.assertEqual(f['cap'].status()['failure'], first_failure,
                         'later denied operations must not replace the primary cause')

    @staticmethod
    def terminal(j):
        j.begin_stage('fit', {})
        value = {'nested': [1, {'v': 2}]}
        j.call('fit/terminal', 1, {}, lambda p: (value, 1), lambda: {'step': 1})
        j.finish_stage('fit', 'fit/terminal')

    @staticmethod
    def cause_contains(exc, text):
        seen = set()
        while exc is not None and id(exc) not in seen:
            seen.add(id(exc))
            if text in str(exc):
                return True
            exc = exc.__cause__ or exc.__context__
        return False

    def test_begin_stop_after_live_ownership(self):
        f = self.fixture()
        j = f['j']
        real = j._validate
        fired = []
        def fail_final(**kwargs):
            if kwargs.get('prefix') is not None and not fired:
                self.assertIsNotNone(j._live_stage)
                fired.append(True)
                self.budget.write_json(f['base'] / 'control' / 'STOP.json', {'fixture': True})
            return real(**kwargs)
        with patch.object(j, '_validate', fail_final):
            with self.assertRaises(self.durability.Stop):
                j.begin_stage('fit', {})
        self.assertEqual(fired, [True])
        # Retire only this synthetic STOP; retain its bytes as failure evidence.
        os.replace(f['base'] / 'control' / 'STOP.json', f['base'] / 'control' / 'RETAINED_STOP.json')
        self.io_bounds.fsync_directory(f['base'] / 'control')
        self.assert_poisoned(f)
        self.record(f, 'audit_reject')

    def closed_publication_fault(self, mode):
        f = self.fixture()
        j = f['j']
        j.begin_stage('fit', {})
        if mode == 'stage':
            j.call('fit/terminal', 1, {}, lambda p: ({'v': 1}, 1))
        real_atomic = j._atomic
        real_replace = self.durability.os.replace
        fired = []
        def faulty_atomic(path, payload, **kwargs):
            path = Path(path)
            if path.name == 'failure.json':
                raise OSError('secondary emergency marker failure')
            return real_atomic(path, payload, **kwargs)
        def faulty_replace(source, destination):
            real_replace(source, destination)
            path = Path(destination)
            if (path.name == 'intent.json' and path.parent.parent.name == ('calls' if mode == 'call' else 'stages')
                    and json.loads(path.read_bytes()).get('phase') == 'closed' and not fired):
                fired.append(str(path))
                raise OSError('primary post-closed-replace failure')
        with patch.object(j, '_atomic', faulty_atomic), patch.object(self.durability.os, 'replace', faulty_replace):
            with self.assertRaises(Exception) as raised:
                if mode == 'call':
                    j.call('fit/terminal', 1, {}, lambda p: ({'v': 1}, 1))
                else:
                    j.finish_stage('fit', 'fit/terminal')
        self.assertTrue(self.cause_contains(raised.exception, 'primary post-closed-replace'))
        self.assertEqual(len(fired), 1)
        self.assertEqual(json.loads(Path(fired[0]).read_bytes())['phase'], 'closed')
        self.assertFalse(list((f['root'] / ('calls' if mode == 'call' else 'stages')).glob('*/failure.json')))
        self.assert_poisoned(f)
        self.record(f, 'audit_reject' if mode == 'call' else 'quarantined_audit_valid',
                    calls=('fit/terminal',), stages=() if mode == 'call' else ('fit',), charge=1)

    def test_call_closed_replace_and_failed_marker(self):
        self.closed_publication_fault('call')

    def test_stage_closed_replace_and_failed_marker(self):
        self.closed_publication_fault('stage')

    def test_complete_publication_error(self):
        f = self.fixture()
        j = f['j']
        self.terminal(j)
        real = j._atomic
        def fail_complete(path, payload, **kwargs):
            real(path, payload, **kwargs)
            if Path(path).name == 'completion.json':
                raise OSError('primary completion publication')
        with patch.object(j, '_atomic', fail_complete):
            with self.assertRaisesRegex(OSError, 'primary completion publication'):
                j.complete(['fit/terminal'])
        self.assertTrue((j.root / 'completion.json').exists())
        self.assert_poisoned(f)
        self.record(f, 'quarantined_audit_valid', calls=('fit/terminal',), stages=('fit',), charge=1)

    def test_lock_entry_error(self):
        f = self.fixture()
        @contextmanager
        def failed_lock():
            raise OSError('primary lock entry')
            yield
        with patch.object(f['j'], '_locked', failed_lock):
            with self.assertRaisesRegex(OSError, 'primary lock entry'):
                f['j'].begin_stage('fit', {})
        self.assert_poisoned(f)
        self.record(f, 'quarantined_audit_valid')

    def test_lock_exit_error(self):
        f = self.fixture()
        real = f['j']._locked
        @contextmanager
        def failed_exit():
            with real():
                yield
            raise OSError('primary lock exit')
        with patch.object(f['j'], '_locked', failed_exit):
            with self.assertRaisesRegex(OSError, 'primary lock exit'):
                f['j'].enroll({'fixture': True})
        self.assert_poisoned(f)
        self.record(f, 'quarantined_audit_valid')

    def test_primary_survives_secondary_lock_close(self):
        f = self.fixture()
        j = f['j']
        real_open = self.durability.os.open
        real_close = self.durability.os.close
        lock_fds, injected = set(), []
        def track_open(path, *args, **kwargs):
            fd = real_open(path, *args, **kwargs)
            if Path(path) == j.root / '.journal.lock':
                lock_fds.add(fd)
            return fd
        def fail_after_close(fd):
            is_journal_lock = fd in lock_fds
            lock_fds.discard(fd)
            real_close(fd)
            if is_journal_lock:
                injected.append(True)
                raise OSError('secondary lock close')
        with patch.object(j, '_validate', side_effect=ValueError('primary validation error')):
            with patch.object(self.durability.os, 'open', track_open), patch.object(self.durability.os, 'close', fail_after_close):
                with self.assertRaisesRegex(ValueError, 'primary validation error'):
                    j.guard()
        self.assertEqual(injected, [True])
        self.assert_poisoned(f)
        self.record(f, 'quarantined_audit_valid')

    def test_reentrant_failure_caught_by_callback_still_poisoned(self):
        f = self.fixture()
        j = f['j']
        caught = []
        def callback(progress):
            try:
                j.guard()
            except self.durability.Blocked:
                caught.append(True)
            return {'ignored_nested_error': True}, 0
        with self.assertRaises(Exception):
            j.call('nested', 0, {}, callback)
        self.assertEqual(caught, [True])
        self.assert_poisoned(f)
        self.record(f, 'audit_reject')

    def test_argument_precheck_error(self):
        f = self.fixture()
        with self.assertRaises(self.durability.Blocked):
            f['j'].begin_stage('', {})
        self.assert_poisoned(f)
        self.record(f, 'quarantined_audit_valid')

    def test_fresh_source_prevalidation_error(self):
        f = self.fixture()
        source = f['base'] / 'source.py'
        stat = source.stat()
        source.write_bytes(source.read_bytes().replace(b'source A', b'source B'))
        os.utime(source, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        self.assertEqual(source.stat().st_size, stat.st_size)
        self.assertEqual(source.stat().st_mtime_ns, stat.st_mtime_ns)
        with self.assertRaises(self.durability.Blocked):
            f['j'].guard()
        self.assert_poisoned(f)
        self.record(f, 'audit_reject')

    def test_constructor_bad_identity_consumes_capability(self):
        f = self.fixture(construct=False)
        with self.assertRaises(self.durability.Blocked):
            self.Journal(f['root'], execution=f['cap'], **(f['options'] | {'cap': True}))
        with self.assertRaises(Exception):
            self.Journal(f['root'], execution=f['cap'], **f['options'])
        with self.assertRaises(Exception):
            self.session.trial(f['name'], fixture=True)
        self.record(f, 'pre_journal_failure')

    def test_live_internal_load_detached_and_no_new_instance(self):
        f = self.fixture()
        j = f['j']
        self.terminal(j)
        first = j.load('fit/terminal')
        first['value']['nested'][1]['v'] = 999
        self.assertEqual(j.load('fit/terminal')['value']['nested'][1]['v'], 2)
        j.complete(['fit/terminal'])
        # No attempted reuse of the *same* live capability here: a failed reuse
        # must poison it. This successful fixture tests outside no-cap restart.
        with self.assertRaises(self.durability.Blocked):
            self.Journal(f['root'], **f['options'])
        self.record(f, 'complete', calls=('fit/terminal',), stages=('fit',), charge=1)

    def test_parent_preparation_and_start_claim_fail_closed(self):
        for point in ('reserve_after_claim', 'start_after_claim', 'spawn_after_popen'):
            with self.subTest(point=point):
                def fail(where, context):
                    if where == point:
                        raise OSError('primary ' + point)
                f = self.mock_supervisor(point, fault_hook=fail, reserve=False)
                if point == 'reserve_after_claim':
                    with self.assertRaisesRegex(OSError, 'primary ' + point):
                        self.reserve_mock(f)
                else:
                    f['s'] = self.reserve_mock(f)
                    with self.assertRaisesRegex(OSError, 'primary ' + point):
                        f['s'].spawn(f['spec']['command'])
                self.assertTrue((f['root'] / 'claim.json').exists())
                if point == 'spawn_after_popen':
                    self.assertEqual(f['invoked'], [True])
                    self.assertIsInstance(f['s'].process, MockProcess)
                    self.assertEqual(f['s'].process.pid, 987654321)
                    with self.assertRaisesRegex(self.attempts.CertificationError, 'failed parent start path'):
                        f['s'].certify(mock_evidence_validator)
                else:
                    self.assertEqual(f['invoked'], [])
                self.assert_no_retry(f)
                f['row']['asserted'] = True

    def test_parent_unknown_or_failed_child_cannot_certify(self):
        for case, code in (('unknown', None), ('nonzero', 7)):
            with self.subTest(case=case):
                f = self.mock_supervisor(case, returncode=code)
                f['s'].spawn(f['spec']['command'])
                if code is None:
                    with self.assertRaises(self.attempts.AttemptUnresolved):
                        f['s'].observe_exit()
                else:
                    self.assertEqual(f['s'].observe_exit()['exit_code'], code)
                with self.assertRaises(Exception):
                    f['s'].certify(mock_evidence_validator)
                self.assertFalse((f['root'] / 'certificate.json').exists())
                self.assert_no_retry(f)
                f['row']['asserted'] = True

    def test_direct_worker_environment_replay_without_pipe_rejected(self):
        # No child is spawned. Simulate the fresh-process local singleton only;
        # copying every ordinary environment credential still supplies no pipe.
        with patch.object(self.attempts, '_CURRENT', None):
            with patch.dict(os.environ, {}, clear=False):
                os.environ.pop('ADAPTER_ATTEMPT_FD', None)
                with self.assertRaisesRegex(self.attempts.AttemptBlocked, 'handoff absent'):
                    self.attempts.WorkerSession.from_handoff(budget=self.budget)
                self.assertIsNone(self.attempts._CURRENT)
        self.assertIs(self.attempts.WorkerSession.current(), self.session)

    def test_certificate_faults_never_return_a_grant(self):
        points = ('certificate_before_write', 'certificate_after_replace',
                  'certificate_after_dirsync', 'certificate_before_ack')
        for point in points:
            with self.subTest(point=point):
                fired = []
                def fail(where, context):
                    if where == point:
                        fired.append(True)
                        raise OSError('primary ' + point)
                f = self.mock_supervisor(point, fault_hook=fail)
                self.ready_mock(f)
                with self.assertRaisesRegex(OSError, 'primary ' + point):
                    f['s'].certify(mock_evidence_validator)
                self.assertEqual(fired, [True])
                self.assertEqual((f['root'] / 'certificate.json').exists(), point != 'certificate_before_write')
                # Same-object retry and a new supervisor are both forbidden;
                # a surviving certificate is not converted into a read grant.
                with self.assertRaises(self.attempts.CertificationError):
                    f['s'].certify(mock_evidence_validator)
                self.assert_no_retry(f)
                f['row']['asserted'] = True

    def test_mock_certificate_releases_no_roots_and_unbound_audit_denied(self):
        f = self.mock_supervisor()
        self.ready_mock(f)
        grant = f['s'].certify(mock_evidence_validator)
        certificate = json.loads((f['root'] / 'certificate.json').read_bytes())
        self.assertTrue(certificate['mock_process_fixture'])
        self.assertEqual(certificate['evidence']['validated_trial_roots'], [])
        self.assertFalse(certificate['evidence']['scientific_acceptance'])
        # No registered trial in this mocked supervisor: neither grant can be
        # used to open a real fixture or create a replacement execution Journal.
        missing = f['base'] / 'not-a-trial'
        opts = dict(sources=f['spec']['sources'], config={}, cap=1, control_dir=f['base'])
        with self.assertRaises(Exception):
            self.Journal.open_results(missing, authority=grant, **opts)
        with self.assertRaises(Exception):
            self.Journal.open_audit(missing, authority=f['s'].audit(), **opts)
        self.assertFalse(missing.exists())
        self.assert_no_retry(f)
        f['row']['asserted'] = True

    def test_certificate_write_replace_and_dirsync_failures(self):
        for point in ('write', 'file_fsync', 'replace', 'dirsync'):
            with self.subTest(point=point):
                f = self.mock_supervisor(point)
                self.ready_mock(f)
                fired = []
                real_temp = self.attempts.tempfile.NamedTemporaryFile
                real_replace = self.attempts.os.replace
                real_sync = self.attempts._sync_dirs
                real_fsync = self.attempts.os.fsync
                certificate_fds = {}
                class PartialWrite:
                    def __init__(self, handle):
                        self.handle = handle
                    def __getattr__(self, name):
                        return getattr(self.handle, name)
                    def write(self, raw):
                        self.handle.write(raw[:1])
                        fired.append('write')
                        raise OSError('primary certificate write')
                def temp(*args, **kwargs):
                    handle = real_temp(*args, **kwargs)
                    if Path(kwargs['dir']) == f['root'] and kwargs.get('prefix') == '.certificate.json.':
                        info = os.fstat(handle.fileno())
                        certificate_fds[handle.fileno()] = (info.st_dev, info.st_ino)
                        if point == 'write':
                            return PartialWrite(handle)
                    return handle
                def fsync(fd):
                    if fd in certificate_fds:
                        info = os.fstat(fd)
                        if certificate_fds[fd] == (info.st_dev, info.st_ino):
                            fired.append('file_fsync')
                            raise OSError('primary certificate file_fsync')
                    return real_fsync(fd)
                def replace(source, target):
                    if Path(target) == f['root'] / 'certificate.json':
                        fired.append('replace')
                        raise OSError('primary certificate replace')
                    return real_replace(source, target)
                def sync(directory, stop):
                    if Path(directory) == f['root'] and (f['root'] / 'certificate.json').exists():
                        fired.append('dirsync')
                        raise OSError('primary certificate dirsync')
                    return real_sync(directory, stop)
                with ExitStack() as stack:
                    if point in ('write', 'file_fsync'):
                        stack.enter_context(patch.object(self.attempts.tempfile, 'NamedTemporaryFile', temp))
                        if point == 'file_fsync':
                            stack.enter_context(patch.object(self.attempts.os, 'fsync', fsync))
                    elif point == 'replace':
                        stack.enter_context(patch.object(self.attempts.os, 'replace', replace))
                    else:
                        stack.enter_context(patch.object(self.attempts, '_sync_dirs', sync))
                    with self.assertRaisesRegex(OSError, 'primary certificate ' + point):
                        f['s'].certify(mock_evidence_validator)
                self.assertEqual(fired, [point])
                self.assertEqual((f['root'] / 'certificate.json').exists(), point == 'dirsync')
                with self.assertRaises(self.attempts.CertificationError):
                    f['s'].certify(mock_evidence_validator)
                self.assert_no_retry(f)
                f['row']['asserted'] = True

    def test_explicit_fresh_certificate_failure_remains_unresolved(self):
        # Exact engineering reconciliation seam is installed by attempts owner;
        # this source requires its owner-bound mock route, never coordinator-file
        # fabrication and never automatic retry of learner execution.
        f = self.mock_supervisor()
        self.ready_mock(f)
        def fail(where, context):
            if where == 'certificate_before_ack':
                raise OSError('original acknowledgment unknown')
        f['s']._fault = fail
        with self.assertRaisesRegex(OSError, 'original acknowledgment unknown'):
            f['s'].certify(mock_evidence_validator)
        def fail_fresh(where, context):
            if where == 'certificate_after_replace':
                raise OSError('fresh publication unresolved')
        with self.assertRaisesRegex(OSError, 'fresh publication unresolved'):
            self.attempts.Supervisor.reconcile_fixture(owner=self.session, root=f['root'],
                budget=self.budget, validator=mock_evidence_validator, fault_hook=fail_fresh)
        with self.assertRaises(Exception):
            self.attempts.Supervisor.reconcile_fixture(owner=self.session, root=f['root'],
                budget=self.budget, validator=mock_evidence_validator)
        self.assertTrue((f['root'] / 'reconciliation_certificate.json').exists())
        self.assert_no_retry(f)
        f['row']['asserted'] = True
