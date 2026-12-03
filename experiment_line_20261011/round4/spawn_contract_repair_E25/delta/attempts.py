"""Single-use outer attempts and live outcome capabilities (source-only R1).

No learner, NumPy, Journal, or target runtime is imported. An inner closed
record is not an accepted outcome. See ATTEMPT_PROTOCOL.md and adopted policy.
"""
import codec_bounds
from diagnostics import exception_summary
from bounded_events import EVENTS, EventBudget
import admission_policy as policy
from pathlib import Path
from contextlib import contextmanager
import functools
import hashlib
import json
import math
import os
import secrets
import stat
import subprocess
import sys
import tempfile
import time


class AttemptError(RuntimeError):
    pass


class AttemptBlocked(AttemptError):
    pass


class AttemptUnresolved(AttemptError):
    pass


class CertificationError(AttemptError):
    pass


_SCHEMA = 'R04-E05-R1-attempt-v1'
_TOKEN = object()
_CURRENT = None
_MAX_JSON = 1024 * 1024
_BOUND_FILE_BYTES = 16 * 1024**2
BOUND_EVENTS = EventBudget({'bound_file_hash':4096,'spec_verify':8,'bound_file_set':16})
_APPROVAL_ROOT = Path(__file__).resolve().parents[3] / 'research/continuous_20261012/admissions'


def _close(fd):
    primary = sys.exc_info()[0] is not None
    try:
        os.close(fd)
    except BaseException:
        if not primary:
            raise


def _close_file(handle):
    primary = sys.exc_info()[0] is not None
    try:
        handle.close()
    except BaseException:
        if not primary:
            raise


def _json(value):
    codec_bounds.take('codec')
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False).encode('utf-8')


def _hash(raw):
    codec_bounds.take('array_hash')
    return hashlib.sha256(raw).hexdigest()


def _copy(value):
    return json.loads(_json(value))


def _pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise AttemptBlocked('duplicate outer metadata key')
        out[key] = value
    return out


def _read(path, *, canonical=True):
    EVENTS.take('capability_reads')
    path = Path(path)
    fd = os.open(path, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > _MAX_JSON:
            raise AttemptBlocked('invalid outer metadata file')
        pieces, total = [], 0
        while total <= _MAX_JSON:
            piece = os.read(fd, min(65536, _MAX_JSON + 1 - total))
            if not piece:
                break
            pieces.append(piece)
            total += len(piece)
        raw = b''.join(pieces)
        after=os.fstat(fd)
        fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
        if len(raw)>_MAX_JSON or len(raw)!=info.st_size or fields(info)!=fields(after):
            raise AttemptBlocked('outer metadata quota/growth/identity')
        value = json.loads(raw, object_pairs_hook=_pairs,
                           parse_constant=lambda x: (_ for _ in ()).throw(AttemptBlocked('nonfinite JSON')))
        if canonical and _json(value) != raw:
            raise AttemptBlocked('noncanonical outer metadata')
        return value, _hash(raw)
    finally:
        _close(fd)


def _path(path):
    if len(str(path).encode())>policy.PATH_BYTES:raise AttemptBlocked('attempt path byte cap')
    original = Path(path).absolute()
    for part in (original, *original.parents):
        if part.is_symlink():
            raise AttemptBlocked('symlink in attempt path')
    return original.resolve()


def _inside(path, root):
    path, root = _path(path), _path(root)
    if path == root or root not in path.parents:
        raise AttemptBlocked('path outside required namespace')
    return path


def _sync_dirs(directory, stop):
    directory, stop = _path(directory), _path(stop)
    if directory != stop and stop not in directory.parents:
        raise AttemptBlocked('directory synchronization outside aggregate root')
    while True:
        fd = os.open(directory, os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0) | getattr(os, 'O_NOFOLLOW', 0))
        try:
            os.fsync(fd)
        finally:
            _close(fd)
        if directory == stop:
            break
        directory = directory.parent


def _mkdir(path, budget):
    path = _inside(path, budget.root)
    path.mkdir(parents=True, exist_ok=True)
    _sync_dirs(path, budget.root)


def _write(path, value, budget, *, hook=None, certificate=False):
    """One new outer record; failed writes retain temps/reservations/evidence."""
    path = _inside(path, budget.root)
    if path.exists():
        raise AttemptBlocked('outer record already exists; no retry or overwrite')
    raw = _json(value)
    if len(raw) > _MAX_JSON:
        raise AttemptBlocked('outer metadata quota')
    if certificate and hook:
        hook('certificate_before_write', {'path': str(path)})
    budget.before_write(path, len(raw))
    _mkdir(path.parent, budget)
    handle = tempfile.NamedTemporaryFile(dir=path.parent, prefix='.' + path.name + '.', delete=False)
    try:
        temporary = Path(handle.name)
        if handle.write(raw) != len(raw):
            raise OSError('short outer metadata write')
        handle.flush()
        os.fsync(handle.fileno())
    finally:
        _close_file(handle)
    os.replace(temporary, path)
    if certificate and hook:
        hook('certificate_after_replace', {'path': str(path)})
    _sync_dirs(path.parent, budget.root)
    if certificate and hook:
        hook('certificate_after_dirsync', {'path': str(path)})
    budget.after_write(path, len(raw))
    return _hash(raw)


def _exclusive_write(path, value, budget):
    path = _inside(path, budget.root)
    raw = _json(value)
    if len(raw) > _MAX_JSON:
        raise AttemptBlocked('outer metadata quota')
    budget.before_write(path, len(raw))
    _mkdir(path.parent, budget)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    try:
        cursor = 0
        while cursor < len(raw):
            count = os.write(fd, memoryview(raw)[cursor:])
            if count <= 0:
                raise OSError('short exclusive record write')
            cursor += count
        os.fsync(fd)
    finally:
        _close(fd)
    _sync_dirs(path.parent, budget.root)
    budget.after_write(path, len(raw))
    return _hash(raw)


def _file_hash(path):
    BOUND_EVENTS.take('bound_file_hash')
    path = _path(path)
    fd = os.open(path, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    try:
        before=os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or before.st_nlink!=1 or not 0<=before.st_size<=_BOUND_FILE_BYTES:
            raise AttemptBlocked('bound evidence pre-read envelope')
        digest=hashlib.sha256();total=0
        while total<=before.st_size:
            raw=os.read(fd,min(1024*1024,before.st_size+1-total))
            if not raw:break
            total+=len(raw)
            if total>before.st_size:raise AttemptBlocked('bound evidence grew')
            digest.update(raw)
        after=os.fstat(fd)
        fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
        if total!=before.st_size or fields(before)!=fields(after):
            raise AttemptBlocked('bound evidence changed during hash')
        return digest.hexdigest()
    finally:
        _close(fd)


def _bound_files(files):
    BOUND_EVENTS.take('bound_file_set')
    policy.validate_sources(files)
    if type(files) is not dict:
        raise AttemptBlocked('missing bound evidence files')
    for name, expected in files.items():
        if (type(name) is not str or type(expected) is not str or len(expected) != 64
                or _file_hash(name) != expected):
            raise AttemptBlocked('bound source/evidence changed: ' + str(name))


def _identity(root, sources, config, limits_identity):
    return {'root': str(_path(root)), 'sources': _copy(sources), 'config': _copy(config),
            'limits_identity': _copy(limits_identity)}


def _verify_spec(spec):
    BOUND_EVENTS.take('spec_verify')
    required = ('attempt_id', 'mode', 'sources', 'config', 'plan_path', 'plan_sha256',
                'resource_limits', 'resource_receipt_path', 'output_root', 'command', 'validator',
                'source_freeze_path', 'source_freeze_sha256', 'aggregate_root')
    if type(spec) is not dict or any(key not in spec for key in required):
        raise AttemptBlocked('incomplete frozen attempt specification')
    if type(spec['attempt_id']) is not str or not spec['attempt_id'] or len(spec['attempt_id']) > 128:
        raise AttemptBlocked('invalid attempt ID')
    if spec['mode'] not in ('engineering', 'scientific'):
        raise AttemptBlocked('unknown attempt mode')
    if type(spec.get('mock_process_fixture', False)) is not bool:
        raise AttemptBlocked('mock fixture marker must be boolean')
    if not spec.get('mock_process_fixture',False):
        if (spec['attempt_id']!=policy.SLOT or spec['mode']!='scientific' or spec['config']!=
                {'task':policy.TASK,'scope':'incomplete_real_development_cohort','arm':'candidate','seed':20114300}
                or spec['plan_path']!=str(policy.FIXED_PATHS['runtime_spec'])
                or spec['source_freeze_path']!=spec['plan_path']
                or spec['source_freeze_sha256']!=spec['plan_sha256']):
            raise AttemptBlocked('exact E19 candidate one-slot specification differs')
    limits = spec['resource_limits']
    if (type(limits) is not dict or type(limits.get('seconds')) not in (int, float)
            or not math.isfinite(limits['seconds']) or limits['seconds'] <= 0
            or type(limits.get('aggregate_bytes')) is not int or limits['aggregate_bytes'] <= 0
            or type(limits.get('threads')) is not int or limits['threads'] != 1):
        raise AttemptBlocked('invalid admitted resources')
    if (type(spec['command']) is not list or not spec['command']
            or any(type(x) is not str for x in spec['command'])):
        raise AttemptBlocked('invalid exact command')
    _bound_files(spec['sources'])
    if _file_hash(spec['plan_path']) != spec['plan_sha256']:
        raise AttemptBlocked('frozen plan changed')
    if _file_hash(spec['source_freeze_path']) != spec['source_freeze_sha256']:
        raise AttemptBlocked('source freeze changed')
    validator = spec['validator']
    if (type(validator) is not dict or set(validator) != {'path', 'sha256', 'entrypoint'}
            or spec['sources'].get(str(_path(validator['path']))) != validator['sha256']):
        raise AttemptBlocked('validator is not source-bound')


def _records(root, claim_sha):
    """Fresh durable trial inventory; no arrays or scientific results read."""
    records = {}
    directory = root / 'trials'
    if not directory.is_dir():
        raise AttemptBlocked('missing trial registry namespace')
    for item in directory.iterdir():
        if item.is_symlink() or not item.is_dir():
            raise AttemptBlocked('orphan trial entry')
        row, _ = _read(item / 'trial.json')
        if (row['claim_sha256'] != claim_sha or item.name != _hash(row['name'].encode())[:24]
                or row['name'] in records):
            raise AttemptBlocked('trial identity mismatch')
        names = {p.name for p in item.iterdir()}
        if not {'trial.json'} <= names <= {'trial.json', 'journal.json', 'poison.json'}:
            raise AttemptBlocked('unresolved/orphan outer trial artifact')
        binding = None
        if 'journal.json' in names:
            binding, _ = _read(item / 'journal.json')
            if binding['trial_name'] != row['name'] or binding['claim_sha256'] != claim_sha:
                raise AttemptBlocked('journal ownership binding mismatch')
            if binding['identity_sha256'] != _hash(_json(binding['identity'])):
                raise AttemptBlocked('journal identity hash mismatch')
        records[row['name']] = {'trial': row, 'binding': binding, 'poison_exists': 'poison.json' in names}
    return records


def _verify_id_claim(root, claim, budget):
    spec = claim['spec']
    if (str(_path(spec['aggregate_root'])) != str(_path(budget.root))
            or spec['resource_limits']['aggregate_bytes'] != budget.limit):
        raise AttemptBlocked('aggregate root/resource identity mismatch')
    path = _path(budget.root) / 'outer_attempt_ids' / (_hash(spec['attempt_id'].encode()) + '.json')
    expected = {'schema': _SCHEMA, 'attempt_id': spec['attempt_id'],
                'root': str(root), 'spec_sha256': _hash(_json(spec))}
    recorded, _ = _read(path)
    if recorded != expected or claim['spec_sha256'] != expected['spec_sha256']:
        raise AttemptBlocked('irreversible attempt-ID claim changed')


class TrialCapability:
    def __init__(self, session, name, fixture, root, record_dir, *, _key=None):
        if _key is not _TOKEN:
            raise AttemptBlocked('trial authority cannot be constructed from files')
        self._session, self.name, self.fixture = session, name, fixture
        self.root, self._record_dir = root, record_dir
        self._journal = None
        self._binding = None
        self._claim_used = False
        self._poisoned = False
        self._failure = None

    def claim_journal(self, journal, root, sources, config, limits_identity):
        self._session._check_live()
        if self._claim_used or self._poisoned:
            raise AttemptBlocked('trial is single-use, already claimed or poisoned')
        self._claim_used = True  # Never reset, including failed preparation.
        self._journal = journal
        try:
            root = _inside(root, self.root)
            if root.exists():
                raise AttemptBlocked('new execution Journal requires a new root')
            identity = _identity(root, sources, config, limits_identity)
            self._binding = {'trial_name': self.name, 'claim_sha256': self._session.claim_sha256,
                             'identity': identity, 'identity_sha256': _hash(_json(identity))}
            _write(self._record_dir / 'journal.json', self._binding, self._session._budget)
        except BaseException as exc:
            self.poison(exc)
            raise

    def check_access(self, journal, mutating=False):
        self._session._check_live()
        if self._poisoned or self._journal is not journal or self._binding is None:
            raise AttemptBlocked('execution authority is poisoned, unclaimed or belongs to another Journal')
        current = _identity(journal.root, journal.sources, journal.config, journal._identity)
        if current != self._binding['identity']:
            raise AttemptBlocked('live Journal identity changed')
        binding, _ = _read(self._record_dir / 'journal.json')
        if binding != self._binding:
            raise AttemptBlocked('durable Journal binding changed')

    def poison(self, exc):
        # This assignment happens before any fallible persistence or callbacks.
        self._poisoned = True
        if not self.fixture:
            self._session._scientific_poison = True
        if self._failure is not None:
            return  # Preserve the first failure across later denied operations.
        try:
            message = exception_summary(exc)[:2048]
        except BaseException:
            message = '<exception text unavailable>'
        self._failure = {'type': type(exc).__name__, 'message': message}
        if self._journal is not None:
            try:
                self._journal._live_stage = None
            except BaseException:
                pass
        try:
            _write(self._record_dir / 'poison.json', {'claim_sha256': self._session.claim_sha256,
                   'trial_name': self.name, 'failure': self._failure}, self._session._budget)
        except BaseException:
            pass  # Memory poison still prevents success; no durable-marker promise.

    def status(self):
        return {'name': self.name, 'fixture': self.fixture,
                'root': None if self._binding is None else self._binding['identity']['root'],
                'identity_sha256': None if self._binding is None else self._binding['identity_sha256'],
                'poisoned': self._poisoned, 'failure': _copy(self._failure)}


class WorkerSession:
    @classmethod
    def from_handoff(cls, *, budget, check=None):
        global _CURRENT
        if _CURRENT is not None:
            raise AttemptBlocked('this process already consumed its worker capability')
        fd_text = os.environ.pop('ADAPTER_ATTEMPT_FD', None)
        if fd_text is None:
            raise AttemptBlocked('inherited worker handoff absent')
        fd = int(fd_text)
        try:
            if not stat.S_ISFIFO(os.fstat(fd).st_mode):
                raise AttemptBlocked('handoff is not an inherited pipe')
            raw = os.read(fd, 4097)
            if not raw or len(raw) > 4096 or os.read(fd, 1):
                raise AttemptBlocked('invalid consumed handoff')
        finally:
            _close(fd)
        handoff = json.loads(raw)
        root = _path(handoff['root'])
        claim, claim_sha = _read(root / 'claim.json')
        start, start_sha = _read(root / 'start.json')
        if (handoff['claim_sha256'] != claim_sha or handoff['start_sha256'] != start_sha
                or handoff['parent_pid'] != os.getppid() or start['parent_pid'] != os.getppid()
                or start['nonce_sha256'] != _hash(handoff['nonce'].encode())
                or start['claim_sha256'] != claim_sha or start['spec_sha256'] != _hash(_json(claim['spec']))):
            raise AttemptBlocked('worker parent/capability/spec binding mismatch')
        _verify_spec(claim['spec'])
        _verify_id_claim(root, claim, budget)
        if claim['spec'].get('mock_process_fixture', False):
            raise AttemptBlocked('mock claim cannot start a real worker')
        if check:
            check()
        self = cls.__new__(cls)
        self.root, self.claim, self.claim_sha256 = root, claim, claim_sha
        self._start, self._start_sha = start, start_sha
        self._pid, self._parent_pid = os.getpid(), os.getppid()
        self._budget, self._check = budget, check or (lambda: None)
        self._finished, self._scientific_poison = False, False
        self._trials = {}
        marker = {'schema': _SCHEMA, 'claim_sha256': claim_sha, 'start_sha256': start_sha,
                  'child_pid': self._pid, 'parent_pid': self._parent_pid, 'mock_process_fixture': False}
        # Single child consumption is O_EXCL, not an environment/PID credential.
        path = root / 'child_started.json'
        self._child_started_sha = _exclusive_write(path, marker, budget)
        _CURRENT = self
        return self

    @classmethod
    def current(cls):
        if _CURRENT is None:
            raise AttemptBlocked('no live inherited WorkerSession')
        _CURRENT._check_live()
        return _CURRENT

    def _check_live(self):
        if (self._finished or self._scientific_poison or os.getpid() != self._pid
                or os.getppid() != self._parent_pid):
            raise AttemptBlocked('worker is finished, poisoned or no longer owned by its parent')
        self._check()
        _, claim_sha = _read(self.root / 'claim.json')
        _, start_sha = _read(self.root / 'start.json')
        _, marker_sha = _read(self.root / 'child_started.json')
        if (claim_sha != self.claim_sha256 or start_sha != self._start_sha
                or marker_sha != self._child_started_sha):
            raise AttemptBlocked('worker durable capability changed')
        _verify_id_claim(self.root, self.claim, self._budget)

    def trial(self, name, *, fixture=False):
        self._check_live()
        if type(name) is not str or not name or len(name.encode()) > 512 or name in self._trials:
            raise AttemptBlocked('invalid or already used trial name')
        if type(fixture) is not bool or (fixture and self.claim['spec']['mode'] != 'engineering'):
            raise AttemptBlocked('fixtures require an engineering worker')
        slug = _hash(name.encode())[:24]
        directory = self.root / 'trials' / slug
        root = _inside(Path(self.claim['spec']['output_root']) / ('fixtures' if fixture else 'real_trials') / slug, self._budget.root)
        if directory.exists() or root.exists():
            raise AttemptBlocked('trial identity/root already exists')
        _mkdir(directory, self._budget)
        _mkdir(root, self._budget)
        _write(directory / 'trial.json', {'schema': _SCHEMA, 'name': name, 'fixture': fixture,
               'root': str(root), 'claim_sha256': self.claim_sha256}, self._budget)
        cap = TrialCapability(self, name, fixture, root, directory, _key=_TOKEN)
        self._trials[name] = cap
        return cap

    def status(self):
        return {'claim_sha256': self.claim_sha256, 'scientific_poison': self._scientific_poison,
                'finished': self._finished, 'trials': [cap.status() for cap in self._trials.values()]}

    def finish(self, report):
        self._check_live()
        if type(report) is not dict or report.get('success') is not True:
            raise AttemptBlocked('child wrapper cannot report success')
        self._finished = True  # Revoke all execution even if report persistence fails.
        result = {'schema': 'R04-E05-R1-child-report-v1', 'claim_sha256': self.claim_sha256,
                  'start_sha256': self._start_sha, 'child_started_sha256': self._child_started_sha,
                  'child_pid': self._pid, 'parent_pid': self._parent_pid,
                  'success': True, 'scientific_poison': False, 'mock_process_fixture': False,
                  'trials': [cap.status() for cap in self._trials.values()], 'result': _copy(report)}
        _write(self.root / 'child_report.json', result, self._budget)
        return _copy(result)


class AuditGrant:
    def __init__(self, root, claim_sha, *, _key=None):
        if _key is not _TOKEN:
            raise AttemptBlocked('audit grant requires a live supervisor/reconciler')
        self._root, self._claim_sha, self._pid = root, claim_sha, os.getpid()

    def check_access(self, journal, mutating=False):
        if mutating or os.getpid() != self._pid:
            raise AttemptBlocked('audit authority is read-only and process-local')
        _, claim_sha = _read(self._root / 'claim.json')
        if claim_sha != self._claim_sha:
            raise AttemptBlocked('attempt claim changed')
        for row in _records(self._root, self._claim_sha).values():
            binding = row['binding']
            if binding and binding['identity'] == _identity(journal.root, journal.sources, journal.config, journal._identity):
                return
        raise AttemptBlocked('audit Journal is not an exactly bound trial')


class CertifiedGrant(AuditGrant):
    def __init__(self, root, claim_sha, certificate_path, certificate_sha, evidence, *, _key=None):
        super().__init__(root, claim_sha, _key=_key)
        self._certificate_path, self._certificate_sha = certificate_path, certificate_sha
        self._evidence = _copy(evidence)

    def check_access(self, journal, mutating=False):
        super().check_access(journal, mutating=mutating)
        if str(_path(journal.root)) not in self._evidence['validated_trial_roots']:
            raise AttemptBlocked('this root was not certified for detached results')
        _, digest = _read(self._certificate_path)
        if digest != self._certificate_sha:
            raise AttemptBlocked('certificate bytes changed')
        _bound_files(self._evidence['evidence_files'])


class Supervisor:
    @classmethod
    def reserve(cls, root, spec, budget, *, check=None, fault_hook=None):
        return cls._reserve(root, spec, budget, check=check, fault_hook=fault_hook)

    @classmethod
    def _reserve(cls, root, spec, budget, *, check=None, fault_hook=None, fixture_owner=None, process_factory=None):
        if check:
            check()
        spec = _copy(spec)
        _verify_spec(spec)
        if (str(_path(spec['aggregate_root'])) != str(_path(budget.root))
                or spec['resource_limits']['aggregate_bytes'] != budget.limit):
            raise AttemptBlocked('aggregate root/resource identity mismatch')
        mock = bool(spec.get('mock_process_fixture', False))
        if mock:
            if (fixture_owner is None or fixture_owner is not WorkerSession.current()
                    or fixture_owner.claim['spec']['mode'] != 'engineering' or spec['mode'] != 'engineering'):
                raise AttemptBlocked('mock supervisor needs current engineering fixture authority')
        root = _inside(root, budget.root)
        if root.exists():
            raise AttemptBlocked('attempt root is permanently single-use')
        # This O_EXCL gate is outside any chosen attempt directory, so the same
        # admitted ID cannot gain a second launch by choosing another root.
        id_path = _path(budget.root) / 'outer_attempt_ids' / (_hash(spec['attempt_id'].encode()) + '.json')
        _exclusive_write(id_path, {'schema': _SCHEMA, 'attempt_id': spec['attempt_id'],
                         'root': str(root), 'spec_sha256': _hash(_json(spec))}, budget)
        _mkdir(root, budget)
        _mkdir(root / 'trials', budget)
        output = _path(spec['output_root'])
        if output != root and output != _path(budget.root) and _path(budget.root) not in output.parents:
            raise AttemptBlocked('fixture output namespace outside aggregate')
        claim = {'schema': _SCHEMA, 'reserved_by_pid': os.getpid(), 'reserved_at_ns': time.time_ns(),
                 'spec': spec, 'spec_sha256': _hash(_json(spec))}
        digest = _write(root / 'claim.json', claim, budget)
        self = cls.__new__(cls)
        self.root, self.spec, self.claim, self.claim_sha256 = root, spec, claim, digest
        self._budget, self._check, self._fault = budget, check or (lambda: None), fault_hook
        self._pid, self._mock = os.getpid(), mock
        self._process_factory = process_factory or subprocess.Popen
        self._proc = None
        self._spawn_attempted = self._certification_attempted = False
        self._start_failed = False
        self._exit = self._start = self._start_sha = None
        self._hook('reserve_after_claim', {'root': str(root)})
        return self

    @classmethod
    def fixture(cls, owner, root, spec, budget, *, process_factory, check=None, fault_hook=None):
        spec = _copy(spec)
        spec.update(mode='engineering', mock_process_fixture=True)
        return cls._reserve(root, spec, budget, check=check, fault_hook=fault_hook,
                            fixture_owner=owner, process_factory=process_factory)

    def _hook(self, point, context):
        if self._fault:
            self._fault(point, _copy(context))

    def _live(self, *, environment=True, sources=True):
        if os.getpid() != self._pid:
            raise AttemptBlocked('supervisor is process-local')
        if environment:
            self._check()
        claim, digest = _read(self.root / 'claim.json')
        if digest != self.claim_sha256 or claim != self.claim:
            raise AttemptBlocked('reserved attempt identity changed')
        _verify_id_claim(self.root, self.claim, self._budget)
        if sources:
            _verify_spec(self.spec)

    @property
    def process(self):
        """Retain owned Popen access even when an after-spawn hook raised."""
        if os.getpid() != self._pid:
            raise AttemptBlocked('owned process handle belongs to another supervisor')
        return self._proc

    def spawn(self, command, env=None, *, cwd=None):
        if self._spawn_attempted:
            raise AttemptBlocked('single child start already used')
        self._spawn_attempted = True
        try:
            return self._spawn_once(command, env, cwd=cwd)
        except BaseException:
            self._start_failed = True
            raise

    def _spawn_once(self, command, env, *, cwd=None):
        self._live()
        if list(command) != self.spec['command']:
            raise AttemptBlocked('exact command mismatch')
        nonce = secrets.token_hex(32)
        start = {'schema': _SCHEMA, 'claim_sha256': self.claim_sha256,
                 'spec_sha256': self.claim['spec_sha256'], 'parent_pid': self._pid,
                 'nonce_sha256': _hash(nonce.encode()), 'mock_process_fixture': self._mock}
        self._start_sha = _write(self.root / 'start.json', start, self._budget)
        self._start = start
        self._hook('start_after_claim', {'root': str(self.root)})
        child_env = dict(os.environ, **(env or {}))
        child_env['PYTHONDONTWRITEBYTECODE'] = '1'
        for name in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS',
                     'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
            child_env[name] = str(self.spec['resource_limits']['threads'])
        extra_fds = ()
        if not self._mock:
            if os.environ.get('E08_OWNED_PGID') != str(os.getpgrp()):
                raise AttemptBlocked('E08 owned group binding absent')
        read_fd, write_fd = os.pipe()
        try:
            handoff = _json({'root': str(self.root), 'claim_sha256': self.claim_sha256,
                             'start_sha256': self._start_sha, 'parent_pid': self._pid, 'nonce': nonce})
            if len(handoff) > 4096 or os.write(write_fd, handoff) != len(handoff):
                raise AttemptBlocked('handoff write incomplete')
            _close(write_fd); write_fd = None
            child_env['ADAPTER_ATTEMPT_FD'] = str(read_fd)
            self._proc = self._process_factory(list(command), env=child_env, cwd=cwd, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, start_new_session=False, pass_fds=(read_fd, *extra_fds))
            # E08 outside anchor owns this inherited group; retain actual Popen.
            if os.getpgid(self._proc.pid) != os.getpgrp():
                raise AttemptUnresolved('numeric child escaped owned group')
            self._hook('spawn_after_popen', {'child_pid': self._proc.pid})
            return self._proc
        finally:
            try:
                _close(read_fd)
            finally:
                if write_fd is not None:
                    _close(write_fd)

    def record_mock_child(self, report):
        self._live()
        if not self._mock or self._proc is None:
            raise AttemptBlocked('mock child records require explicit fixture supervisor')
        marker = {'schema': _SCHEMA, 'claim_sha256': self.claim_sha256,
                  'start_sha256': self._start_sha, 'child_pid': self._proc.pid,
                  'parent_pid': self._pid, 'mock_process_fixture': True}
        digest = _write(self.root / 'child_started.json', marker, self._budget)
        result = {'schema': 'R04-E05-R1-child-report-v1', 'claim_sha256': self.claim_sha256,
                  'start_sha256': self._start_sha, 'child_started_sha256': digest,
                  'child_pid': self._proc.pid, 'parent_pid': self._pid, 'success': report.get('success') is True,
                  'scientific_poison': False, 'mock_process_fixture': True, 'trials': [], 'result': _copy(report)}
        _write(self.root / 'child_report.json', result, self._budget)

    def observe_exit(self):
        # STOP/source rejection must not erase the owned child's observed exit.
        # Certification still rechecks environment, sources and all evidence.
        self._live(environment=False, sources=False)
        if self._proc is None or self._proc.poll() is None:
            raise AttemptUnresolved('owned child is unresolved; no exit/reap claim')
        # E08 parent directly owns/reaps this same-group numerical child.
        if self._exit is not None:
            return _copy(self._exit)
        result = {'schema': _SCHEMA, 'claim_sha256': self.claim_sha256,
                  'start_sha256': self._start_sha, 'child_pid': self._proc.pid,
                  'parent_pid': self._pid, 'exit_code': self._proc.returncode, 'reaped': True,
                  'unresolved_process': False,
                  'mock_process_fixture': self._mock, 'observed_at_ns': time.time_ns(),
                  'observation': 'mock engineering fixture' if self._mock else 'owned Popen.poll/waitpid'}
        _write(self.root / 'exit.json', result, self._budget)
        self._exit = result
        return _copy(result)

    def audit(self):
        if os.getpid() != self._pid:
            raise AttemptBlocked('audit authority requires the live supervisor/reconciler')
        _, digest = _read(self.root / 'claim.json')
        if digest != self.claim_sha256:
            raise AttemptBlocked('attempt claim changed')
        return AuditGrant(self.root, self.claim_sha256, _key=_TOKEN)

    def _context(self, *, reconciliation=False):
        self._live()
        exit_record, exit_sha = _read(self.root / 'exit.json')
        if (exit_record['claim_sha256'] != self.claim_sha256 or type(exit_record['exit_code']) is not int
                or exit_record['exit_code'] != 0 or exit_record['reaped'] is not True
                or exit_record.get('unresolved_process') is not False or exit_record['mock_process_fixture'] != self._mock):
            raise CertificationError('successful reaped child evidence absent')
        if not reconciliation:
            if (self._exit != exit_record or self._proc is None or self._proc.poll() != 0
                    or self._proc.pid != exit_record['child_pid']):
                raise CertificationError('live owned child exit/reap not established')
        report, report_sha = _read(self.root / 'child_report.json')
        marker, marker_sha = _read(self.root / 'child_started.json')
        start, start_sha = _read(self.root / 'start.json')
        if (start['claim_sha256'] != self.claim_sha256 or exit_record['start_sha256'] != start_sha
                or report['claim_sha256'] != self.claim_sha256 or report['start_sha256'] != start_sha
                or report['child_started_sha256'] != marker_sha or marker['start_sha256'] != start_sha
                or report['child_pid'] != exit_record['child_pid'] or marker['child_pid'] != exit_record['child_pid']
                or report['parent_pid'] != exit_record['parent_pid'] or marker['parent_pid'] != exit_record['parent_pid']
                or report['success'] is not True or report['scientific_poison'] is not False
                or report['mock_process_fixture'] != self._mock):
            raise CertificationError('child report/consumed-start/process bindings disagree')
        durable = _records(self.root, self.claim_sha256)
        rows = report['trials']
        if type(rows) is not list or len(rows) != len(durable) or {r['name'] for r in rows} != set(durable):
            raise CertificationError('trial report differs from durable inventory')
        for row in rows:
            binding = durable[row['name']]['binding']
            if (row['fixture'] != durable[row['name']]['trial']['fixture']
                    or row['root'] != (None if binding is None else binding['identity']['root'])
                    or row['identity_sha256'] != (None if binding is None else binding['identity_sha256'])
                    or (durable[row['name']]['poison_exists'] and row['poisoned'] is not True)
                    or (not row['fixture'] and row['poisoned'])):
                raise CertificationError('failed scientific trial or inconsistent trial ownership')
        return {'claim': _copy(self.claim), 'spec': _copy(self.spec), 'claim_sha256': self.claim_sha256,
                'process_receipt': exit_record, 'process_receipt_sha256': exit_sha,
                'child_report': report, 'child_report_sha256': report_sha}

    def _validate(self, validator, context):
        function = validator
        while isinstance(function, functools.partial):
            function = function.func
        declared = self.spec['validator']
        if (not hasattr(function, '__code__') or str(_path(function.__code__.co_filename)) != str(_path(declared['path']))
                or function.__qualname__ != declared['entrypoint'] or _file_hash(declared['path']) != declared['sha256']):
            raise CertificationError('validator callable differs from source-bound entrypoint')
        evidence = validator(attempt_root=self.root, supervisor=_copy(context), audit_grant=self.audit())
        if (type(evidence) is not dict or evidence.get('schema') != 'R04-E05-R1-evidence-v1'
                or evidence.get('accepted') is not True or evidence.get('kind') != self.spec['mode']
                or evidence.get('attempt_claim_sha256') != self.claim_sha256
                or evidence.get('plan_sha256') != self.spec['plan_sha256']
                or type(evidence.get('resource_summary')) is not dict
                or type(evidence.get('validated_trial_roots')) is not list
                or evidence.get('mock_process_fixture', False) != self._mock):
            raise CertificationError('validator did not return the bound evidence schema')
        _bound_files(evidence.get('evidence_files'))
        expected_paths = {str(self.root / name) for name in ('claim.json', 'start.json', 'child_started.json', 'child_report.json', 'exit.json')}
        expected_paths |= {str(_path(self.spec['plan_path'])), str(_path(self.spec['resource_receipt_path']))}
        expected_paths.add(str(_path(self.spec['source_freeze_path'])))
        expected_paths.add(str(_path(self._budget.root) / 'outer_attempt_ids' /
                               (_hash(self.spec['attempt_id'].encode()) + '.json')))
        expected_paths |= set(self.spec['sources'])
        if not expected_paths <= set(evidence['evidence_files']):
            raise CertificationError('validator omitted required outer/source/resource evidence')
        allowed = {row['root'] for row in context['child_report']['trials']
                   if row['root'] is not None and not row['poisoned']}
        roots = evidence['validated_trial_roots']
        if len(roots) != len(set(roots)) or not set(roots) <= allowed or (self._mock and roots):
            raise CertificationError('certificate tries to release failed, unknown or mock roots')
        return _copy(evidence)

    def _publish(self, validator, *, reconciliation=False, approval=None):
        if self._start_failed:
            raise CertificationError('failed parent start path needs explicit external reconciliation')
        if self._certification_attempted:
            raise CertificationError('certification is single-use; explicit reconciliation required')
        self._certification_attempted = True
        context = self._context(reconciliation=reconciliation)
        evidence = self._validate(validator, context)
        self._check()
        _bound_files(evidence['evidence_files'])
        certificate = {'schema': 'R04-E05-R1-certificate-v1', 'claim_sha256': self.claim_sha256,
                       'kind': self.spec['mode'], 'mock_process_fixture': self._mock,
                       'fresh_reconciliation': reconciliation, 'approval': approval,
                       'evidence': evidence, 'published_by_pid': os.getpid(), 'published_at_ns': time.time_ns()}
        if not self._mock:
            # Enforce the finite source-derived certificate envelope before any
            # allocation. The one-use failed attempt remains consumed.
            entries = evidence['evidence_files']
            if len(entries) > 440 or any(len(_json(name)) > 2048 for name in entries):
                raise CertificationError('certificate map exceeds finite R2 envelope')
            without_map = dict(certificate, evidence=dict(evidence, evidence_files={}))
            if len(_json(without_map)) > 32768 or len(_json(certificate)) > _MAX_JSON:
                raise CertificationError('certificate payload exceeds finite R2 envelope')
        path = self.root / ('reconciliation_certificate.json' if reconciliation else 'certificate.json')
        digest = _write(path, certificate, self._budget, hook=self._fault, certificate=True)
        # A later failure mints no grant, even though committed bytes may remain.
        _bound_files(evidence['evidence_files'])
        self._hook('certificate_before_ack', {'path': str(path), 'sha256': digest})
        self._check()  # No grant after a post-commit STOP/deadline/control failure.
        return CertifiedGrant(self.root, self.claim_sha256, path, digest, evidence, _key=_TOKEN)

    def certify(self, validator):
        return self._publish(validator)

    @classmethod
    def reconcile(cls, root, *, budget, validator, approval_path, check=None, fault_hook=None):
        """One explicit fresh external certification, never a child retry.

        Missing/unresolved exit evidence fails closed; this method cannot prove
        that a historical certificate fsync or acknowledgment succeeded.
        """
        if check:
            check()
        root = _path(root)
        claim, claim_sha = _read(root / 'claim.json')
        approval_path = _inside(approval_path, _APPROVAL_ROOT)
        approval, approval_sha = _read(approval_path, canonical=False)
        return cls._reconcile(root, budget=budget, validator=validator, approval=approval,
                              approval_path=approval_path, approval_sha=approval_sha,
                              check=check, fault_hook=fault_hook)

    @classmethod
    def reconcile_fixture(cls, owner, root, *, budget, validator, check=None, fault_hook=None):
        if owner is not WorkerSession.current() or owner.claim['spec']['mode'] != 'engineering':
            raise CertificationError('mock reconciliation needs live engineering owner')
        root = _path(root)
        claim, claim_sha = _read(root / 'claim.json')
        if claim['spec'].get('mock_process_fixture') is not True or claim['spec']['mode'] != 'engineering':
            raise CertificationError('fixture reconciliation cannot touch a real attempt')
        approval = {'decision': 'fresh_recertification', 'attempt_claim_sha256': claim_sha,
                    'max_reconciliations': 1, 'mock_process_fixture': True,
                    'engineering_owner_claim_sha256': owner.claim_sha256}
        path = root / 'fixture_reconciliation_approval.json'
        digest = _write(path, approval, budget)
        return cls._reconcile(root, budget=budget, validator=validator, approval=approval,
                              approval_path=path, approval_sha=digest, check=check, fault_hook=fault_hook)

    @classmethod
    def _reconcile(cls, root, *, budget, validator, approval, approval_path, approval_sha,
                   check=None, fault_hook=None):
        root = _path(root)
        claim, claim_sha = _read(root / 'claim.json')
        if (approval.get('decision') != 'fresh_recertification'
                or approval.get('attempt_claim_sha256') != claim_sha or approval.get('max_reconciliations') != 1):
            raise CertificationError('explicit one-use reconciliation approval absent')
        self = cls.__new__(cls)
        self.root, self.claim, self.claim_sha256, self.spec = root, claim, claim_sha, claim['spec']
        self._budget, self._check, self._fault = budget, check or (lambda: None), fault_hook
        self._pid, self._mock = os.getpid(), bool(self.spec.get('mock_process_fixture', False))
        self._proc = self._exit = None
        self._spawn_attempted = True
        self._start_failed = False
        self._certification_attempted = False
        self._live()
        _write(root / 'reconciliation_claim.json', {'claim_sha256': claim_sha,
               'approval_path': str(_path(approval_path)), 'approval_sha256': approval_sha,
               'reconciler_pid': os.getpid()}, budget)
        return self._publish(validator, reconciliation=True,
                             approval={'path': str(_path(approval_path)), 'sha256': approval_sha})
