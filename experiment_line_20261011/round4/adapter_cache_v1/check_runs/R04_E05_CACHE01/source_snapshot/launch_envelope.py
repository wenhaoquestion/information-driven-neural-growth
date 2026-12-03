"""One fixed engineering launch; source candidate, not an execution admission.

The outside owns/reaps the parent. The parent alone owns/reaps its worker.
Missing worker evidence remains unresolved; this module never signals a saved
grandchild PID. The worker's independent alarm is a fallback, not exit evidence.
"""
import time
MODULE_STARTED = time.perf_counter()

import argparse
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import runpy
import secrets
import selectors
import signal
import socket
import stat
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
CONTROL = PROJECT / 'research/continuous_20261012'
TASK = 'R04-E05-CACHE01'
SCHEMA = 'R04-E05-CACHE01-outside-v1'
OUTSIDE_SECONDS = 60.0
INNER_SECONDS = 45.0
PARENT_READY_SECONDS = 5.0
PARENT_TERM_SECONDS = 50.0
WORKER_ALARM_SECONDS = 52.0
PARENT_KILL_SECONDS = 55.0
PARENT_REAP_SECONDS = 56.0
RECORD_CAP = 16 * 1024
PARENT_OUTCOME_CAP = 64 * 1024
CONSOLE_CAP = 64 * 1024
EVENT_CAP = 16 * 1024
FRAME_CAP = 4096
THREAD_VARIABLES = ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS',
                    'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS')
_CTX = None


class LaunchBlocked(RuntimeError):
    pass


def _require(value, message):
    if not value:
        raise LaunchBlocked(message)


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False).encode('utf-8')


def _error(exc):
    try:
        return (type(exc).__name__ + ': ' + str(exc))[:512]
    except BaseException:
        return type(exc).__name__ + ': <unavailable>'


def _close(fd):
    primary = sys.exc_info()[0] is not None
    try:
        os.close(fd)
    except BaseException:
        if not primary:
            raise


def _read(path, cap=1024 * 1024):
    path = Path(path).absolute()
    _require(not any(p.is_symlink() for p in (path, *path.parents)), 'symlink evidence path')
    fd = os.open(path, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    try:
        info = os.fstat(fd)
        _require(stat.S_ISREG(info.st_mode) and info.st_size <= cap, 'evidence file quota/type')
        pieces, size = [], 0
        while size <= cap:
            raw = os.read(fd, min(65536, cap + 1 - size))
            if not raw:
                break
            pieces.append(raw)
            size += len(raw)
        _require(size == info.st_size and size <= cap, 'evidence size changed/over quota')
        return b''.join(pieces)
    finally:
        _close(fd)


def _digest(path, cap=1024 * 1024):
    return hashlib.sha256(_read(path, cap)).hexdigest()


def _runtime_guard(expected_sha256):
    """Validate the observed runtime using metadata only; never import NumPy.

    Python 3.12 metadata.version/distribution/read_text/locate_file and the
    top-level util.find_spec API are used. A dotted submodule lookup would
    import its parent; this guard deliberately asks only for 'numpy'. This is
    not a new importability/extension-library probe or a dependency guarantee.
    """
    raw = _read(ROOT / 'RUNTIME_BINDING.json', RECORD_CAP)
    digest = hashlib.sha256(raw).hexdigest()
    _require(type(expected_sha256) is str and digest == expected_sha256, 'runtime binding hash mismatch')
    bound = json.loads(raw)
    _require(bound['schema'] == 'R04-E05-R3-runtime-binding-v1'
             and bound['metadata_hash_only'] is True
             and bound['runtime_import_verification_performed_now'] is False, 'runtime binding scope mismatch')
    executable = Path(sys.executable)
    _require(executable.is_absolute()
             and str(executable.absolute()) == bound['python_executable'] == str(PROJECT / '.venv/bin/python')
             and str(executable.resolve()) == bound['python_executable_realpath'], 'wrong bound Python executable')
    _require(sys.version == bound['python_version']
             and list(sys.version_info[:3]) == bound['python_version_info']
             and sys.prefix == bound['sys_prefix'] == str(PROJECT / '.venv')
             and sys.base_prefix == bound['base_prefix'], 'wrong Python version/prefix')
    _require(bound['optimize'] == 0 and sys.flags.optimize == 0
             and bound['dont_write_bytecode'] is True and sys.dont_write_bytecode is True
             and sys.flags.dont_write_bytecode == 1, 'runtime flags differ from admitted -B/no-O')
    _require(set(bound['thread_environment']) == set(THREAD_VARIABLES)
             and all(bound['thread_environment'][key] == os.environ.get(key) == '1' for key in THREAD_VARIABLES),
             'runtime thread environment mismatch')
    _require(bound['pyvenv_cfg_path'] == str(PROJECT / '.venv/pyvenv.cfg'), 'wrong pyvenv configuration path')
    cfg_raw = _read(bound['pyvenv_cfg_path'], RECORD_CAP)
    _require(hashlib.sha256(cfg_raw).hexdigest() == bound['pyvenv_cfg_sha256']
             and cfg_raw.decode('utf-8') == bound['pyvenv_cfg_text'], 'pyvenv configuration changed')
    _require('numpy' not in sys.modules, 'NumPy was imported before runtime metadata guard')
    from importlib import metadata, util
    _require(metadata.version('numpy') == bound['numpy_version'], 'NumPy distribution version changed')
    spec = util.find_spec('numpy')
    _require(spec is not None and spec.origin is not None
             and str(Path(spec.origin).absolute()) == bound['numpy_module_path'], 'NumPy module origin changed')
    metadata_raw = _read(bound['numpy_metadata_path'])
    _require(hashlib.sha256(metadata_raw).hexdigest() == bound['numpy_metadata_sha256']
             and _digest(bound['numpy_module_path']) == bound['numpy_module_sha256'], 'NumPy metadata/init bytes changed')
    distribution = metadata.distribution('numpy')
    relative_metadata = Path(bound['numpy_metadata_path']).relative_to(Path(bound['numpy_module_path']).parent.parent)
    _require(str(Path(distribution.locate_file(relative_metadata)).absolute()) == bound['numpy_metadata_path']
             and distribution.read_text('METADATA') == metadata_raw.decode('utf-8')
             and 'numpy' not in sys.modules, 'selected NumPy distribution metadata changed/imported')
    return digest


def _active():
    _require(not (CONTROL / 'STOP.json').exists(), 'STOP present')
    value = json.loads(_read(CONTROL / 'CONTROL.json'))
    _require(value.get('mode') == 'active' and value.get('round') == 'round04', 'CONTROL inactive')


def _thread_env(env):
    result = dict(env)
    result['PYTHONDONTWRITEBYTECODE'] = '1'
    for key in THREAD_VARIABLES:
        result[key] = '1'
    return result


def _sync(directory):
    fd = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        _close(fd)


def _write_all(fd, raw):
    offset = 0
    while offset < len(raw):
        count = os.write(fd, raw[offset:])
        _require(count > 0, 'short write')
        offset += count


def _claim(path, value, budget):
    raw = _json(value)
    _require(len(raw) <= RECORD_CAP, 'outside claim quota')
    budget.before_write(path, len(raw))
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    try:
        _write_all(fd, raw)
        os.fsync(fd)
    finally:
        _close(fd)
    _sync(path.parent)
    budget.after_write(path, len(raw))
    return hashlib.sha256(raw).hexdigest()


def _fallback(path, value):
    """Only overwrite the already admitted fixed slot; never repair accounting."""
    raw = _json(value)
    _require(len(raw) <= RECORD_CAP, 'fallback quota')
    fd = os.open(path, os.O_WRONLY | getattr(os, 'O_NOFOLLOW', 0))
    try:
        info = os.fstat(fd)
        _require(stat.S_ISREG(info.st_mode) and info.st_size == RECORD_CAP, 'fallback slot changed')
        _write_all(fd, raw + b' ' * (RECORD_CAP - len(raw)))
        os.fsync(fd)
    finally:
        _close(fd)
    _sync(path.parent)


def _send(channel, kind, payload, binding):
    raw = _json({'schema': SCHEMA, 'nonce': binding['nonce'],
                 'launch_sha256': binding['launch_sha256'], 'kind': kind, 'payload': payload}) + b'\n'
    _require(len(raw) <= FRAME_CAP, 'control frame quota')
    channel.sendall(raw)


def _recv(channel, kind, binding, deadline):
    raw = bytearray()
    while b'\n' not in raw:
        remaining = deadline - time.perf_counter()
        _require(remaining > 0, 'control handshake deadline')
        channel.settimeout(remaining)
        chunk = channel.recv(1)
        _require(chunk, 'control channel closed')
        raw.extend(chunk)
        _require(len(raw) <= FRAME_CAP, 'control frame quota')
    value = json.loads(raw)
    _require(value.get('schema') == SCHEMA and value.get('nonce') == binding['nonce']
             and value.get('launch_sha256') == binding['launch_sha256'] and value.get('kind') == kind,
             'control frame identity/order')
    return value['payload']


def _parent():
    _require(_CTX is not None and _CTX['role'] == 'parent' and _CTX['pid'] == os.getpid(),
             'outside-bound real parent required; mocks/direct imports have no authority')
    _require(os.getppid() == _CTX['binding']['outside_pid'], 'outside owner changed')
    _require(time.perf_counter() < _CTX['binding']['started'] + PARENT_KILL_SECONDS, 'parent deadline')
    return _CTX


def parent_bind(module_started, checked):
    """Bind the real runner after its lease checks; return its earlier deadline."""
    ctx = _parent()
    _require(not ctx['bound'], 'parent binding is one-use')
    ctx['bound'] = True
    b = ctx['binding']
    _require(type(module_started) in (int, float) and math.isfinite(module_started)
             and b['started'] <= module_started <= time.perf_counter(), 'parent clock identity')
    _require(checked['path'] == b['admission'] and checked['sha256'] == b['admission_sha256']
             and checked['source_freeze_sha256'] == b['source_freeze_sha256']
             and checked['runtime_binding_sha256'] == b['runtime_binding_sha256']
             and checked['case_matrix_sha256'] == b['case_matrix_sha256']
             and checked['plan_sha256'] == b['plan_sha256'], 'parent admission binding changed')
    deadline = min(module_started + INNER_SECONDS, b['started'] + PARENT_TERM_SECONDS)
    _send(ctx['channel'], 'parent_ready', {'pid': os.getpid(), 'module_started': module_started,
                                         'deadline_monotonic': deadline}, b)
    _recv(ctx['channel'], 'parent_go', b, b['started'] + PARENT_READY_SECONDS)
    return {'deadline_monotonic': deadline, 'outside_deadline_monotonic': b['started'] + OUTSIDE_SECONDS,
            'launch_sha256': b['launch_sha256']}


def worker_command():
    ctx = _parent()
    _require(ctx['bound'], 'parent must bind before choosing worker command')
    return [sys.executable, '-B', str(Path(__file__).resolve()), '--worker',
            '--admission', ctx['binding']['admission']]


def worker_launch_options(env):
    """Real Supervisor only: merge extra_fds with the original handoff FD."""
    ctx = _parent()
    _require(ctx['bound'] and not ctx['spawn_intent'], 'sole real worker slot already used/unbound')
    ctx['spawn_intent'] = True
    b = ctx['binding']
    _send(ctx['channel'], 'worker_intent', {'parent_pid': os.getpid()}, b)
    _recv(ctx['channel'], 'worker_intent_go', b, b['started'] + PARENT_TERM_SECONDS)
    result = _thread_env(env)
    result.pop('CACHE01_PARENT_CHANNEL', None)
    result['CACHE01_WORKER_CHANNEL'] = str(ctx['worker_fd'])
    result['CACHE01_STARTED'] = repr(b['started'])
    return result, (ctx['worker_fd'],)


def register_owned_worker(proc):
    """Call after storing actual Popen, before any post-Popen fault hook."""
    ctx = _parent()
    _require(ctx['spawn_intent'] and ctx['proc'] is None and type(proc) is subprocess.Popen,
             'actual unique parent-owned Popen required')
    ctx['proc'] = proc  # Preserve ownership even if notification fails.
    _close(ctx['worker_fd'])
    ctx['worker_fd'] = None
    b = ctx['binding']
    _send(ctx['channel'], 'parent_worker', {'pid': proc.pid, 'parent_pid': os.getpid()}, b)
    _recv(ctx['channel'], 'worker_registered', b, b['started'] + PARENT_TERM_SECONDS)


def report_owned_worker_reaped(proc):
    """Idempotent for the same owned Popen and actually observed return code."""
    ctx = _parent()
    _require(proc is ctx['proc'] and type(proc) is subprocess.Popen, 'wrong owned process')
    code = proc.poll()  # Popen performs the actual parent waitpid observation.
    _require(type(code) is int, 'worker has no observed exit/reap')
    if ctx['reaped'] is not None:
        _require(ctx['reaped'] == code, 'owned return code changed')
        return
    ctx['reaped'] = code
    _send(ctx['channel'], 'worker_reaped', {'pid': proc.pid, 'returncode': code, 'reaped': True}, ctx['binding'])


def final_parent_ack(certified, reason):
    """Last runner action after all closure; outer still requires real exit0."""
    ctx = _parent()
    _require(type(certified) is bool and not ctx['final'], 'invalid/repeated final parent acknowledgment')
    ctx['final'] = True
    payload = {'certified': certified, 'reason': None if reason is None else str(reason)[:512],
               'worker_pid': None if ctx['proc'] is None else ctx['proc'].pid,
               'worker_returncode': ctx['reaped']}
    if certified:
        _require(reason is None and ctx['reaped'] == 0, 'certified parent lacks successful worker')
        attempt = ROOT / 'check_runs' / TASK.replace('-', '_')
        payload['parent_outcome_sha256'] = _digest(attempt / 'parent_outcome.json', PARENT_OUTCOME_CAP)
        payload['certificate_sha256'] = _digest(attempt / 'certificate.json')
    _send(ctx['channel'], 'parent_final', payload, ctx['binding'])


def _bootstrap(role, admission):
    global _CTX
    # These settings precede target imports. A copied environment cannot supply
    # the inherited socket handshake or one-use parent/worker admission.
    for key in THREAD_VARIABLES:
        _require(os.environ.get(key) == '1', 'thread environment not set before interpreter start')
    started = float(os.environ['CACHE01_STARTED'])
    _require(math.isfinite(started) and 0 <= time.perf_counter() - started < OUTSIDE_SECONDS,
             'expired/invalid outside clock')
    alarm_at = started + (PARENT_KILL_SECONDS if role == 'parent' else WORKER_ALARM_SECONDS)
    remaining = alarm_at - time.perf_counter()
    _require(remaining > 0, 'bootstrap alarm deadline already expired')
    signal.signal(signal.SIGALRM, signal.SIG_DFL)
    signal.setitimer(signal.ITIMER_REAL, remaining)
    if role == 'parent':
        def terminate(signum, frame):
            raise TimeoutError('outside parent termination request')
        signal.signal(signal.SIGTERM, terminate)
    fd = int(os.environ.pop('CACHE01_PARENT_CHANNEL' if role == 'parent' else 'CACHE01_WORKER_CHANNEL'))
    _require(stat.S_ISSOCK(os.fstat(fd).st_mode), 'inherited outside socket absent')
    channel = socket.socket(fileno=fd)
    channel.settimeout(max(.001, alarm_at - time.perf_counter()))
    # The first message carries the capability, rather than trusting env/PID.
    raw = bytearray()
    while b'\n' not in raw:
        chunk = channel.recv(1)
        _require(chunk, 'outside binding channel closed')
        raw.extend(chunk)
        _require(len(raw) <= FRAME_CAP, 'outside binding quota')
    b = json.loads(raw)
    _require(b['schema'] == SCHEMA and b['started'] == started and b['admission'] == str(admission)
             and b['target'] == str(ROOT / 'run_checks.py'), 'bootstrap source/clock binding')
    _require(os.getppid() == b['outside_pid' if role == 'parent' else 'parent_pid'], 'bootstrap owner changed')
    _require(_digest(ROOT / 'SOURCE_FREEZE.json') == b['source_freeze_sha256']
             and _digest(ROOT / 'FAULT_PLAN.json') == b['plan_sha256']
             and _digest(ROOT / 'CASE_MATRIX.json') == b['case_matrix_sha256'], 'bootstrap frozen identity changed')
    _require(json.loads(_read(ROOT / 'SOURCE_FREEZE.json'))['runtime_binding_sha256'] == b['runtime_binding_sha256'],
             'bootstrap frozen runtime binding changed')
    _runtime_guard(b['runtime_binding_sha256'])
    _CTX = {'role': role, 'pid': os.getpid(), 'binding': b, 'channel': channel,
            'bound': False, 'spawn_intent': False, 'proc': None, 'reaped': None, 'final': False}
    if role == 'parent':
        _CTX['worker_fd'] = int(os.environ['CACHE01_WORKER_CHANNEL'])
    else:
        _send(channel, 'worker_hello', {'pid': os.getpid(), 'ppid': os.getppid(),
                  'pgid': os.getpgrp(), 'alarm_deadline': alarm_at}, b)
        _recv(channel, 'worker_go', b, started + PARENT_TERM_SECONDS)
        _require(os.getppid() == b['parent_pid'], 'worker lost parent before target import')
    # runpy's target imports see this exact live module, not a second context.
    sys.modules['launch_envelope'] = sys.modules[__name__]
    sys.dont_write_bytecode = True
    sys.argv = [str(ROOT / 'run_checks.py')] + (['--worker'] if role == 'worker' else []) + [
        '--admission', str(admission), '--seconds', str(INNER_SECONDS)]
    runpy.run_path(str(ROOT / 'run_checks.py'), run_name='__main__')


def _preflight(admission, started):
    _active()
    _require(admission.parent.resolve() == (CONTROL / 'admissions').resolve(), 'coordinator admission required')
    raw = _read(admission, 256 * 1024)
    lease = json.loads(raw)
    wanted = {'task': TASK, 'decision': 'approved', 'source_only': False, 'max_attempts': 1,
              'seconds': INNER_SECONDS, 'outside_seconds': OUTSIDE_SECONDS, 'aggregate_bytes': 16 * 1024**2,
              'bootstrap_cleanup_seconds': 15.0, 'protected_bytes': 2 * 1024**2,
              'cache_negative_matrix': 'E05-CR-01-v1', 'threads': 1, 'full_cohort': False, 'real_data': False, 'patterns': ['test_cache_negative.py']}
    _require(all(lease.get(k) == v for k, v in wanted.items()), 'outside exact lease mismatch')
    reviews = lease.get('reviews')
    _require(type(reviews) is dict and set(reviews) == {'lifecycle', 'resource', 'cache_matrix'},
             'outside reviews absent')
    for row in reviews.values():
        path = (PROJECT / row['path']).resolve()
        _require(PROJECT in path.parents and _digest(path) == row['sha256'], 'outside review binding changed')
    expiry = datetime.datetime.fromisoformat(lease['expires_at_utc'])
    _require(expiry.tzinfo is not None and expiry.timestamp() > time.time() + max(0., started + OUTSIDE_SECONDS - time.perf_counter()),
             'lease does not cover outside closure')
    freeze_raw, plan_raw = _read(ROOT / 'SOURCE_FREEZE.json'), _read(ROOT / 'FAULT_PLAN.json')
    freeze_sha, plan_sha = hashlib.sha256(freeze_raw).hexdigest(), hashlib.sha256(plan_raw).hexdigest()
    _require(lease['source_freeze_sha256'] == freeze_sha and lease['plan_sha256'] == plan_sha,
             'outside frozen lease binding mismatch')
    freeze = json.loads(freeze_raw)
    _require(freeze['plan_sha256'] == plan_sha, 'freeze/plan mismatch')
    runtime_sha = lease['runtime_binding_sha256']
    _require(freeze['runtime_binding_sha256'] == runtime_sha, 'freeze/runtime binding mismatch')
    _runtime_guard(runtime_sha)
    matrix_sha = _digest(ROOT / 'CASE_MATRIX.json')
    _require(lease.get('case_matrix_sha256') == matrix_sha
             and freeze.get('case_matrix_sha256') == matrix_sha
             and json.loads(plan_raw).get('case_matrix_sha256') == matrix_sha,
             'outside cache case matrix binding mismatch')
    schedule_sha = _digest(ROOT / 'resource/BYTE_SCHEDULE.json')
    _require(lease.get('byte_schedule_sha256') == schedule_sha
             and freeze.get('byte_schedule_sha256') == schedule_sha
             and lease.get('outside_wrapper_sha256') == _digest(Path(__file__)),
             'outside byte schedule/wrapper lease mismatch')
    for relative, digest in freeze['source_sha256'].items():
        path = ROOT / relative
        _require(not Path(relative).is_absolute() and '..' not in Path(relative).parts
                 and _digest(path) == digest, 'frozen source mismatch')
    _require('launch_envelope.py' in freeze['source_sha256'], 'outside launcher absent from source freeze')
    return {'admission': str(admission), 'admission_sha256': hashlib.sha256(raw).hexdigest(),
            'source_freeze_sha256': freeze_sha, 'plan_sha256': plan_sha,
            'byte_schedule_sha256': schedule_sha,
            'runtime_binding_sha256': runtime_sha, 'case_matrix_sha256': matrix_sha,
            'sources': {str(ROOT / key): value for key, value in freeze['source_sha256'].items()}}


def _outer(admission):
    started = MODULE_STARTED
    directory = ROOT / 'outside_launch'
    parent = budget = None
    claimed = slot_ready = False
    reason = None
    state = {'parent_ready': None, 'worker_intent': False, 'parent_worker': None,
             'worker_hello': None, 'worker_go': False, 'worker_reaped': None, 'parent_final': None}
    event_bytes = console_bytes = 0
    channels = []
    parent_channel = worker_channel = None
    parent_peer = worker_peer = None
    binding = None
    term_sent = kill_sent = False
    parent_popen_attempted = False
    selector = None
    def bounded():
        _active()
        _require(time.perf_counter() < started + OUTSIDE_SECONDS, 'outside 60-second deadline')
    def event(kind, detail=None):
        nonlocal event_bytes
        raw = _json({'kind': kind, 'elapsed': time.perf_counter() - started, 'detail': detail}) + b'\n'
        _require(event_bytes + len(raw) <= EVENT_CAP, 'outside event quota')
        budget.append_bytes(directory / 'events.jsonl', raw)
        event_bytes += len(raw)
    try:
        _active()
        # Any existing evidence consumes this fixed invocation; never overwrite it.
        _require(not directory.exists() or not any(directory.iterdir()), 'outside launch already consumed')
        from io_bounds import AggregateBudget, durable_makedirs
        budget = AggregateBudget(ROOT)
        durable_makedirs(directory)
        initial = _json({'schema': SCHEMA, 'state': 'reserved failure slot; not an outcome'})
        budget.write_bytes(directory / 'failure.slot', initial + b' ' * (RECORD_CAP - len(initial)))
        slot_ready = True
        checked = _preflight(admission, started)
        sources = checked.pop('sources')
        binding = dict(checked, schema=SCHEMA, nonce=secrets.token_hex(32), outside_pid=os.getpid(),
                       started=started, target=str(ROOT / 'run_checks.py'))
        launch_sha = _claim(directory / 'claim.json', dict(binding, task=TASK,
                            single_use=True, outside_seconds=OUTSIDE_SECONDS, inner_seconds=INNER_SECONDS), budget)
        claimed = True
        binding['launch_sha256'] = launch_sha
        # Finite-byte admission is independent of merely having a quota counter.
        from finite_bytes import finite_preflight
        schedule = finite_preflight(ROOT, sources, stage='outside', budget=budget)
        _require(schedule['byte_schedule_sha256'] == checked['byte_schedule_sha256'], 'outside schedule changed')
        bounded()
        _require(time.perf_counter() < started + PARENT_READY_SECONDS, 'preparation consumed parent-ready window')
        parent_channel, parent_peer = socket.socketpair()
        worker_channel, worker_peer = socket.socketpair()
        channels = [parent_channel, parent_peer, worker_channel, worker_peer]
        env = _thread_env(os.environ)
        env.update(CACHE01_PARENT_CHANNEL=str(parent_peer.fileno()), CACHE01_WORKER_CHANNEL=str(worker_peer.fileno()),
                   CACHE01_STARTED=repr(started), ADAPTER_AGGREGATE_ROOT=str(ROOT))
        command = [sys.executable, '-B', str(Path(__file__).resolve()), '--parent', '--admission', str(admission)]
        parent_popen_attempted = True
        parent = subprocess.Popen(command, env=env, pass_fds=(parent_peer.fileno(), worker_peer.fileno()),
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
        parent_peer.close(); worker_peer.close()
        binding['parent_pid'] = parent.pid
        parent_channel.settimeout(1.0)
        parent_channel.sendall(_json(binding) + b'\n')
        event('parent_owned', {'pid': parent.pid})
        os.set_blocking(parent.stdout.fileno(), False)
        for channel in (parent_channel, worker_channel):
            channel.setblocking(False)
        selector = selectors.DefaultSelector()
        selector.register(parent.stdout, selectors.EVENT_READ, 'console')
        selector.register(parent_channel, selectors.EVENT_READ, 'parent')
        selector.register(worker_channel, selectors.EVENT_READ, 'worker')
        buffers = {'parent': bytearray(), 'worker': bytearray()}
        ended = set()
        def send(channel, kind):
            bounded()
            _require(reason is None and time.perf_counter() < started + PARENT_TERM_SECONDS,
                     'outside no longer authorizes positive handshake')
            channel.settimeout(max(.001, min(1., started + PARENT_TERM_SECONDS - time.perf_counter())))
            try:
                _send(channel, kind, {}, binding)
            finally:
                channel.setblocking(False)
        def frame(role, value):
            _require(value.get('schema') == SCHEMA and value.get('nonce') == binding['nonce']
                     and value.get('launch_sha256') == launch_sha, 'outside control identity mismatch')
            kind, row = value['kind'], value['payload']
            _require(type(row) is dict, 'control payload type')
            event(kind, row)
            if role == 'parent' and kind == 'parent_ready':
                _require(state['parent_ready'] is None and row['pid'] == parent.pid
                         and time.perf_counter() <= started + PARENT_READY_SECONDS
                         and started <= row['module_started'] <= time.perf_counter()
                         and row['deadline_monotonic'] <= started + PARENT_TERM_SECONDS, 'late/invalid parent ready')
                state['parent_ready'] = row
                send(parent_channel, 'parent_go')
            elif role == 'parent' and kind == 'worker_intent':
                _require(state['parent_ready'] is not None and not state['worker_intent']
                         and row['parent_pid'] == parent.pid, 'duplicate/unbound worker intent')
                state['worker_intent'] = True
                worker_channel.settimeout(1.)
                worker_channel.sendall(_json(binding) + b'\n')
                worker_channel.setblocking(False)
                send(parent_channel, 'worker_intent_go')
            elif role == 'parent' and kind == 'parent_worker':
                _require(state['worker_intent'] and state['parent_worker'] is None
                         and row['parent_pid'] == parent.pid and type(row['pid']) is int and row['pid'] > 0,
                         'invalid parent-owned worker announcement')
                state['parent_worker'] = row
            elif role == 'worker' and kind == 'worker_hello':
                _require(state['worker_intent'] and state['worker_hello'] is None
                         and row['ppid'] == parent.pid and type(row['pid']) is int and row['pid'] > 0
                         and row['pgid'] == row['pid'] and row['alarm_deadline'] == started + WORKER_ALARM_SECONDS,
                         'invalid direct worker announcement')
                state['worker_hello'] = row
            elif role == 'parent' and kind == 'worker_reaped':
                _require(state['worker_intent'] and state['worker_reaped'] is None and row['reaped'] is True
                         and type(row['pid']) is int and row['pid'] > 0 and type(row['returncode']) is int
                         and (state['parent_worker'] is None or row['pid'] == state['parent_worker']['pid']),
                         'invalid parent-owned reap observation')
                state['worker_reaped'] = row
            elif role == 'parent' and kind == 'parent_final':
                _require(state['parent_final'] is None and type(row['certified']) is bool, 'duplicate/invalid parent final')
                state['parent_final'] = row
            else:
                raise LaunchBlocked('unexpected outside control message')
            if state['parent_worker'] and state['worker_hello'] and not state['worker_go']:
                _require(state['parent_worker']['pid'] == state['worker_hello']['pid'] and parent.poll() is None,
                         'worker identity mismatch or parent already dead')
                send(worker_channel, 'worker_go')
                send(parent_channel, 'worker_registered')
                state['worker_go'] = True
        while True:
            now = time.perf_counter()
            try:
                bounded()
                _require(state['parent_ready'] is not None or now < started + PARENT_READY_SECONDS,
                         'parent did not become ready within five seconds')
            except BaseException as exc:
                reason = reason or _error(exc)
            if now >= started + PARENT_TERM_SECONDS and parent.poll() is None:
                reason = reason or 'outside ordinary-work deadline reached'
            if reason and not term_sent and parent.poll() is None:
                parent.terminate(); term_sent = True
            if now >= started + PARENT_KILL_SECONDS and parent.poll() is None:
                parent.kill(); kill_sent = True
            if now >= started + PARENT_REAP_SECONDS:
                break
            for key, _ in selector.select(timeout=.05):
                role = key.data
                chunk = os.read(key.fileobj.fileno(), 4096) if role == 'console' else key.fileobj.recv(4096)
                if not chunk:
                    selector.unregister(key.fileobj)
                    ended.add(role)
                    continue
                if role == 'console':
                    if console_bytes + len(chunk) > CONSOLE_CAP:
                        reason = reason or 'outside parent console quota exceeded'
                    else:
                        budget.append_bytes(directory / 'parent_console.log', chunk)
                        console_bytes += len(chunk)
                else:
                    buffers[role].extend(chunk)
                    _require(len(buffers[role]) <= 2 * FRAME_CAP, 'outside control buffer quota')
                    while b'\n' in buffers[role]:
                        raw, _, rest = buffers[role].partition(b'\n')
                        buffers[role] = bytearray(rest)
                        _require(len(raw) + 1 <= FRAME_CAP, 'outside control frame quota')
                        frame(role, json.loads(raw))
            if parent.poll() is not None and 'console' in ended and 'parent' in ended:
                break
        _require(parent.poll() is not None, 'owned parent remains unresolved')
        _require(parent.returncode == 0 and reason is None, reason or 'parent exited nonzero')
        _require(state['worker_go'] and state['worker_reaped'] is not None
                 and state['worker_reaped']['returncode'] == 0, 'actual worker exit/reap unresolved or failed')
        final = state['parent_final']
        _require(final is not None and final['certified'] is True and final['reason'] is None
                 and final['worker_pid'] == state['worker_reaped']['pid'] and final['worker_returncode'] == 0,
                 'missing successful complete parent acknowledgment')
        attempt = ROOT / 'check_runs' / TASK.replace('-', '_')
        _require(_digest(attempt / 'parent_outcome.json', PARENT_OUTCOME_CAP) == final['parent_outcome_sha256']
                 and _digest(attempt / 'certificate.json') == final['certificate_sha256'], 'parent final evidence changed')
        outcome = json.loads(_read(attempt / 'parent_outcome.json', PARENT_OUTCOME_CAP))
        _require(outcome.get('engineering_certificate_acknowledged') is True and outcome.get('reason') is None,
                 'parent outcome does not acknowledge success')
        bounded()
    except BaseException as exc:
        reason = reason or _error(exc)
    finally:
        # Only this directly owned Popen is signaled. A worker PID is never used
        # for outside kill/reap; missing ownership evidence stays unresolved.
        if parent is not None and parent.poll() is None:
            try:
                parent.terminate(); term_sent = True
                remaining = max(0., min(2., started + PARENT_KILL_SECONDS - time.perf_counter()))
                if remaining:
                    parent.wait(timeout=remaining)
            except BaseException:
                pass
            if parent.poll() is None:
                try:
                    parent.kill(); kill_sent = True
                    remaining = max(0., started + PARENT_REAP_SECONDS - time.perf_counter())
                    if remaining:
                        parent.wait(timeout=remaining)
                except BaseException:
                    pass
        if selector is not None:
            try:
                selector.close()
            except BaseException as exc:
                reason = reason or _error(exc)
        for channel in channels:
            try:
                channel.close()
            except BaseException as exc:
                reason = reason or _error(exc)
        if parent is not None and parent.stdout is not None:
            try:
                parent.stdout.close()
            except BaseException as exc:
                reason = reason or _error(exc)
    reaped = parent is not None and parent.poll() is not None
    successful = reason is None and reaped and parent.returncode == 0 and state['parent_final'] is not None
    receipt = {'schema': SCHEMA, 'task': TASK, 'claimed': claimed,
               'launch_sha256': None if binding is None else binding.get('launch_sha256'),
               'parent_popen_attempted': parent_popen_attempted,
               'parent_pid': None if parent is None else parent.pid, 'parent_reaped_by_outside': reaped,
               'parent_returncode': None if parent is None else parent.returncode,
               'worker_identity': state['worker_hello'], 'worker_parent_reap_observation': state['worker_reaped'],
               'worker_reaped_by_outside': False, 'missing_worker_is_unresolved': True,
               'parent_term_sent': term_sent, 'parent_kill_sent': kill_sent,
               'reason': reason, 'engineering_only': True, 'scientific_acceptance': False,
               'reserved_seconds': OUTSIDE_SECONDS, 'observed_seconds_before_receipt': time.perf_counter() - started,
               'charged_seconds': max(OUTSIDE_SECONDS, time.perf_counter() - started),
               'single_use': True, 'automatic_retry': False,
               'timing_origin': 'first wrapper module clock; coordinator must separately measure wrapper bootstrap',
               'receipt_file_alone_is_not_acknowledgment': True}
    acknowledged = False
    try:
        _require(budget is not None and claimed, 'outside preparation incomplete')
        reconciliation = budget.reconcile()
        counter = reconciliation['counter']
        receipt['budget'] = {key: counter[key] for key in ('limit', 'retained', 'reserved', 'remaining_protection')}
        receipt['physical_bytes'] = reconciliation['physical']['bytes']
        receipt['engineering_completion_candidate'] = successful
        raw = _json(receipt)
        _require(len(raw) <= RECORD_CAP, 'outside outcome quota')
        budget.write_bytes(directory / 'outcome.json', raw)
        budget.reconcile()
        bounded()
        acknowledged = successful
    except BaseException as exc:
        publication_failure = _error(exc)
        reason = reason or _error(exc)
        if slot_ready:
            try:
                _fallback(directory / 'failure.slot', {'schema': SCHEMA, 'reason': reason,
                    'claimed': claimed, 'parent_reaped_by_outside': reaped,
                    'parent_returncode': None if parent is None else parent.returncode,
                    'worker_parent_reap_observation': state['worker_reaped'],
                    'observed_seconds': time.perf_counter() - started, 'accepted': False,
                    'charged_seconds': max(OUTSIDE_SECONDS, time.perf_counter() - started),
                    'publication_failure': publication_failure,
                    'counter_repaired': False, 'automatic_retry': False})
            except BaseException:
                pass
    elapsed = time.perf_counter() - started
    if elapsed > OUTSIDE_SECONDS:
        acknowledged = False
        reason = reason or 'outside closure exceeded 60 seconds'
        if slot_ready:
            try:
                _fallback(directory / 'failure.slot', {'schema': SCHEMA, 'reason': reason,
                    'publication_failure': 'outside closure exceeded 60 seconds',
                    'observed_seconds': elapsed, 'charged_seconds': elapsed, 'accepted': False,
                    'parent_reaped_by_outside': reaped, 'worker_parent_reap_observation': state['worker_reaped'],
                    'counter_repaired': False, 'automatic_retry': False})
            except BaseException:
                pass
    # This bounded live result, actual wrapper exit and coordinator observation
    # are required in addition to any surviving receipt/certificate file.
    print(json.dumps({'task': TASK, 'engineering_acknowledged': acknowledged, 'reason': reason,
                      'observed_seconds': elapsed, 'charged_seconds': max(OUTSIDE_SECONDS, elapsed),
                      'parent_reaped': reaped, 'worker_reaped_by_outside': False,
                      'scientific_acceptance': False}), flush=True)
    return 0 if acknowledged else 2


def main():
    parser = argparse.ArgumentParser()
    role = parser.add_mutually_exclusive_group(required=True)
    for name in ('outside', 'parent', 'worker'):
        role.add_argument('--' + name, action='store_true')
    parser.add_argument('--admission', required=True)
    args = parser.parse_args()
    admission = Path(args.admission).absolute()
    if args.outside:
        return _outer(admission)
    return _bootstrap('parent' if args.parent else 'worker', admission)


if __name__ == '__main__':
    raise SystemExit(main())
