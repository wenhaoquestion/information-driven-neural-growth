"""One-use C/G/A/W[/N] coordinator launcher. SOURCE ONLY; no live grant.

Call coordinator_launch(mode, admission_sha256) in the trusted, already-running,
single-threaded isolated coordinator Python. C owns the continuous observation;
A's entire preflight, target work, final writes and exit are within its deadline.
A standalone CLI cannot observe its own interpreter startup and is refused.
"""
from pathlib import Path
import ctypes
import hashlib
import importlib.util
import json
import os
import selectors
import signal
import stat
import sys
import threading
import time

BASE = Path(__file__).absolute().parent
PROJECT = BASE.parents[2]
SLOTS = {'metadata': {'attempt_id': 'R04-E10-METADATA01', 'stem': 'R04_E10_METADATA01'},
         'fake': {'attempt_id': 'R04-E10-FAKE01', 'stem': 'R04_E10_FAKE01'},
         'stage2': {'attempt_id': 'R04-E10-STAGE2-01', 'stem': 'R04_E10_STAGE2_01'}}


def _json(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def _nofollow(path, missing_leaf=False):
    path = Path(path)
    if not path.is_absolute() or '..' in path.parts:
        raise RuntimeError('normalized absolute path required')
    current = Path(path.anchor)
    for index, part in enumerate(path.parts[1:]):
        current /= part
        try:
            item = current.lstat()
        except FileNotFoundError:
            if missing_leaf and index == len(path.parts) - 2:
                return path
            raise
        if stat.S_ISLNK(item.st_mode):
            raise RuntimeError('symlink path component')
        if index < len(path.parts) - 2 and not stat.S_ISDIR(item.st_mode):
            raise RuntimeError('non-directory path ancestor')
    return path


def _read(path, ceiling=262144):
    _nofollow(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        item = os.fstat(fd)
        if not stat.S_ISREG(item.st_mode) or item.st_nlink != 1 or item.st_size > ceiling:
            raise RuntimeError('read type/link/byte bound')
        pieces, size = [], 0
        while True:
            raw = os.read(fd, min(65536, ceiling + 1 - size))
            if not raw:
                break
            pieces.append(raw)
            size += len(raw)
            if size > ceiling:
                raise RuntimeError('read overflow')
        if size != item.st_size:
            raise RuntimeError('file changed during read')
        return b''.join(pieces)
    finally:
        os.close(fd)


def _exclusive(path, raw, ceiling=16384):
    if type(raw) is not bytes or len(raw) > ceiling:
        raise RuntimeError('pre-write coordinator record ceiling')
    _nofollow(path, missing_leaf=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        view = memoryview(raw)
        while view:
            count = os.write(fd, view)
            if count <= 0:
                raise RuntimeError('partial record write')
            view = view[count:]
        os.fsync(fd)
    finally:
        os.close(fd)
    fd = os.open(Path(path).parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _inventory(root):
    _nofollow(root)
    files, directories, stack = [], [], [Path(root)]
    while stack:
        current = stack.pop()
        for entry in os.scandir(current):
            item = entry.stat(follow_symlinks=False)
            path = Path(entry.path)
            relative = str(path.relative_to(root))
            if stat.S_ISDIR(item.st_mode):
                directories.append(relative)
                stack.append(path)
            elif stat.S_ISREG(item.st_mode) and item.st_nlink == 1:
                files.append({'path': relative, 'bytes': item.st_size})
            else:
                raise RuntimeError('census link/non-regular member')
            if len(files) > 20000 or len(directories) > 4096:
                raise RuntimeError('census item ceiling')
    return {'files': sorted(files, key=lambda x: x['path']),
            'directories': sorted(directories), 'bytes': sum(x['bytes'] for x in files)}


def _summary(inventory):
    return dict(bytes=inventory['bytes'], files=len(inventory['files']),
                directories=len(inventory['directories']),
                inventory_sha256=hashlib.sha256(_json(inventory)).hexdigest())


def _receipt(root, filename, record, ceiling):
    """Exclusive pre-bounded closure; final census includes its own size."""
    initial = _inventory(root)
    if any(x['path'] == filename for x in initial['files']):
        raise RuntimeError('existing terminal record; never overwrite/resume')
    size = 0
    for _ in range(8):
        future = dict(files=sorted(initial['files'] + [{'path': filename, 'bytes': size}], key=lambda x: x['path']),
                      directories=initial['directories'], bytes=initial['bytes'] + size)
        if future['bytes'] > 1048576:
            raise RuntimeError('complete overhead ceiling')
        record['final_overhead_census'] = _summary(future)
        raw = _json(record)
        if len(raw) == size:
            break
        size = len(raw)
    else:
        raise RuntimeError('closure census failed to converge')
    _exclusive(root / filename, raw, ceiling)
    actual = _inventory(root)
    if actual != future:
        raise RuntimeError('post-final-write census differs')
    return actual


def _members(pgid):
    library = ctypes.CDLL('/usr/lib/libproc.dylib', use_errno=True)
    function = library.proc_listpids
    function.argtypes = [ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_int]
    function.restype = ctypes.c_int
    buffer = (ctypes.c_int * 64)()
    ctypes.set_errno(0)
    size = function(2, pgid, buffer, ctypes.sizeof(buffer))
    if size < 0 or (size == 0 and ctypes.get_errno()) or size >= ctypes.sizeof(buffer) or size % ctypes.sizeof(ctypes.c_int):
        raise RuntimeError('uncertain/truncated group census')
    return sorted(x for x in buffer[:size // ctypes.sizeof(ctypes.c_int)] if x > 0)


def _guardian(read_fd, status_fd, deadline_ns):
    os.setpgid(0, 0)
    from startup_env import verify_environment, base_environment
    verify_environment(base_environment(), 'G')
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    signal.signal(signal.SIGHUP, signal.SIG_IGN)
    os.set_blocking(read_fd, False)
    selector = selectors.DefaultSelector()
    selector.register(read_fd, selectors.EVENT_READ)
    os.write(status_fd, b'READY\n')
    cleanup_deadline = None
    while True:
        now = time.monotonic_ns()
        if cleanup_deadline is None and now >= deadline_ns - 10_000_000_000:
            cleanup_deadline = deadline_ns
        for _, _ in selector.select(.02):
            command = os.read(read_fd, 64)
            if command == b'R' and _members(os.getpgrp()) == [os.getpid()]:
                os._exit(0)
            if cleanup_deadline is None:
                cleanup_deadline = min(time.monotonic_ns() + 10_000_000_000, deadline_ns)
                if command.startswith(b'K') and command[1:].strip().isdigit():
                    cleanup_deadline = min(cleanup_deadline, int(command[1:].strip()))
        if cleanup_deadline is not None:
            os.killpg(os.getpgrp(), signal.SIGTERM)
            if time.monotonic_ns() >= cleanup_deadline - 1_000_000_000:
                os.killpg(os.getpgrp(), signal.SIGKILL)


def _controller(admission_path, claim, started_ns, group):
    # No target imports before checking their bytes. This bootstrap itself is
    # the already-loaded, externally pinned coordinator launcher source.
    raw = _read(admission_path)
    if hashlib.sha256(raw).hexdigest() != claim['admission_sha256']:
        raise RuntimeError('admission digest differs')
    admission = json.loads(raw)
    for name in ('observer.py', 'bounded_io.py', 'launcher.py', 'startup_env.py'):
        path = BASE / name
        if hashlib.sha256(_read(path, 16 * 1024 * 1024)).hexdigest() != admission['source_files'][str(path)]:
            raise RuntimeError('bootstrap source pin differs')
    if str(BASE) not in sys.path:
        sys.path.insert(0, str(BASE))
    spec = importlib.util.spec_from_file_location('_e08_observer', BASE / 'observer.py')
    observer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(observer)
    return observer.run_supervised(str(admission_path), claim, started_ns, group)


def _poll(pid, result):
    if pid is None or result is not None:
        return result
    found, status = os.waitpid(pid, os.WNOHANG)
    return os.waitstatus_to_exitcode(status) if found else None


def coordinator_launch(mode, admission_sha256):
    coordinator_entered_ns = time.monotonic_ns()
    if type(mode) is not str or mode not in SLOTS:
        raise RuntimeError('no fixed coordinator slot for this mode')
    slot = SLOTS[mode]
    parent = BASE / 'check_runs'
    _nofollow(parent)
    overhead = parent / (slot['stem'] + '_OVERHEAD')
    _nofollow(overhead, missing_leaf=True)
    overhead.mkdir(mode=0o700, exist_ok=False)  # Permanent consumption, before all preflight.
    claim_path = overhead / 'CLAIM.json'
    admission_path = BASE / 'admissions' / (slot['attempt_id'] + '.json')
    claim = dict(schema='E08-consumed-claim-v1', attempt_id=slot['attempt_id'], mode=mode,
                 admission_path=str(admission_path), admission_sha256=str(admission_sha256)[:128],
                 claim_path=str(claim_path), overhead_root=str(overhead),
                 output_root=str(parent / slot['stem']), coordinator_pid=os.getpid(),
                 coordinator_runtime=sys.executable, consumption_started_monotonic_ns=coordinator_entered_ns,
                 consumed=True, uncertain_attempt_must_never_resume=True)
    _exclusive(claim_path, _json(claim))
    # C startup and durable claim consumption are separate, charged coordinator
    # overhead. The observed command begins BEFORE either owned child launch.
    # We do not claim that C continuously observed its own interpreter startup.
    started_ns = time.monotonic_ns()
    total_deadline = started_ns + 120_000_000_000
    work_deadline = started_ns + 110_000_000_000
    cleanup_deadline = None
    guardian = controller = None
    controller_exit = guardian_exit = None
    life_write = status_read = console_read = None
    reason = None
    startup_metadata = None
    group_clear = False
    console = bytearray()
    console_truncated = False
    observed_members = set()
    selector = selectors.DefaultSelector()
    interrupted = [None]
    previous = {}
    try:
        # These checks also burn the already-consumed slot on failure. The
        # coordinator bootstrap/runtime is an external trust prerequisite.
        if sys.platform != 'darwin' or threading.active_count() != 1 or not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
            raise RuntimeError('dedicated isolated single-threaded macOS coordinator required')
        if any(x == 'numpy' or x.startswith('numpy.') for x in sys.modules):
            raise RuntimeError('fork coordinator must not have imported NumPy')
        for module in tuple(sys.modules.values()):
            filename = getattr(module, '__file__', None)
            if isinstance(filename, str):
                path = Path(filename).absolute()
                if (path == PROJECT or PROJECT in path.parents) and path != BASE / 'launcher.py':
                    raise RuntimeError('project module preloaded in fork coordinator')
        if str(BASE) not in sys.path: sys.path.insert(0, str(BASE))
        from startup_env import verify_environment, base_environment
        startup_metadata = verify_environment(base_environment(), 'C')
        if type(admission_sha256) is not str or len(admission_sha256) != 64 or any(c not in '0123456789abcdef' for c in admission_sha256):
            raise RuntimeError('expected admission digest format')
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            previous[sig] = signal.signal(sig, lambda value, frame: interrupted.__setitem__(0, value))
        life_read, life_write = os.pipe()
        status_read, status_write = os.pipe()
        guardian = os.fork()
        if guardian == 0:
            os.close(life_write)
            os.close(status_read)
            try:
                _guardian(life_read, status_write, total_deadline)
            finally:
                os._exit(125)
        os.close(life_read)
        os.close(status_write)
        os.set_blocking(status_read, False)
        selector.register(status_read, selectors.EVENT_READ, 'guardian')
        ready = b''
        while b'\n' not in ready:
            if interrupted[0] is not None or time.monotonic_ns() >= started_ns + 5_000_000_000:
                raise RuntimeError('guardian readiness deadline/interruption')
            for key, _ in selector.select(.02):
                raw = os.read(key.fd, 64)
                if not raw:
                    raise RuntimeError('guardian died before controller launch')
                ready += raw
                if len(ready) > 64:
                    raise RuntimeError('guardian readiness overflow')
        if ready != b'READY\n' or os.getpgid(guardian) != guardian:
            raise RuntimeError('guardian group identity')
        console_read, console_write = os.pipe()
        coordinator_pid = os.getpid()
        controller = os.fork()
        if controller == 0:
            # Close C's unique lifeline writer BEFORE any fallible child work.
            os.close(life_write)
            os.close(status_read)
            os.close(console_read)
            if os.getppid() != coordinator_pid:
                os._exit(126)
            os.setpgid(0, guardian)
            if os.getppid() != coordinator_pid:
                os._exit(126)
            for sig in previous:
                signal.signal(sig, signal.SIG_DFL)
            os.dup2(console_write, 1)
            os.dup2(console_write, 2)
            os.close(console_write)
            try:
                success = _controller(admission_path, claim, started_ns, guardian)
                os._exit(0 if success else 1)
            except BaseException as exc:
                os.write(2, (type(exc).__name__ + ': ' + str(exc)[:2048] + '\n').encode())
                os._exit(1)
        os.close(console_write)
        os.set_blocking(console_read, False)
        selector.register(console_read, selectors.EVENT_READ, 'console')
        console_open = True
        while True:
            if interrupted[0] is not None:
                raise RuntimeError('coordinator interruption ' + str(interrupted[0]))
            if time.monotonic_ns() >= work_deadline:
                raise RuntimeError('outside work deadline; ten seconds cleanup reserved')
            members = _members(guardian)
            observed_members.update(members)
            if guardian not in members or len(members) > (4 if mode in ('stage2', 'metadata') else 3):
                raise RuntimeError('unexpected group membership')
            for key, _ in selector.select(.02):
                raw = os.read(key.fd, 4096)
                if key.data == 'guardian':
                    raise RuntimeError('guardian died/unexpected message')
                if raw:
                    room = 8192 - len(console)
                    console.extend(raw[:max(room, 0)])
                    if len(raw) > room:
                        console_truncated = True
                        raise RuntimeError('controller console ceiling')
                else:
                    selector.unregister(key.fd)
                    console_open = False
            controller_exit = _poll(controller, controller_exit)
            if controller_exit is not None and not console_open:
                if _members(guardian) != [guardian]:
                    raise RuntimeError('descendant survives controller exit')
                group_clear = True
                if controller_exit != 0:
                    raise RuntimeError('nonzero controller exit')
                break
    except BaseException as exc:
        reason = type(exc).__name__ + ': ' + str(exc)[:1024]
    finally:
        if guardian is not None:
            cleanup_deadline = min(time.monotonic_ns() + 10_000_000_000, total_deadline)
            try:
                if reason is not None:
                    os.write(life_write, b'K' + str(cleanup_deadline).encode() + b'\n')
                    os.killpg(guardian, signal.SIGTERM)
                term_deadline = min(time.monotonic_ns() + 2_000_000_000, cleanup_deadline)
                killed = False
                while time.monotonic_ns() < cleanup_deadline:
                    controller_exit = _poll(controller, controller_exit)
                    members = _members(guardian)
                    if set(members).issubset({guardian}) and (controller is None or controller_exit is not None):
                        group_clear = True
                        break
                    if not killed and time.monotonic_ns() >= term_deadline:
                        os.killpg(guardian, signal.SIGKILL)
                        killed = True
                    time.sleep(.02)
                if not group_clear:
                    os.killpg(guardian, signal.SIGKILL)
                    reason = (reason or 'cleanup failed') + '; unresolved group at absolute deadline'
                if group_clear:
                    try:
                        os.write(life_write, b'R')
                    except BrokenPipeError:
                        pass  # Dead G is still unreaped; wait below records it.
                # G is NEVER reaped/polled before all group cleanup/signals end.
                while time.monotonic_ns() < cleanup_deadline:
                    guardian_exit = _poll(guardian, guardian_exit)
                    if guardian_exit is not None:
                        break
                    time.sleep(.02)
                if guardian_exit is None:
                    reason = (reason or 'cleanup failed') + '; unresolved guardian reap at absolute deadline'
            except BaseException as exc:
                reason = (reason or 'cleanup failed') + '; ' + type(exc).__name__ + ': ' + str(exc)[:256]
                # Best-effort only while G has NOT been reaped. Never signal a
                # potentially reused PGID after the ownership anchor is gone.
                if guardian_exit is None:
                    try:
                        os.killpg(guardian, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    # The last group signal has now been sent. Use only the
                    # SAME remaining cleanup interval for direct-child reap;
                    # uncertain descendants stay explicitly unresolved.
                    while time.monotonic_ns() < cleanup_deadline:
                        controller_exit = _poll(controller, controller_exit)
                        guardian_exit = _poll(guardian, guardian_exit)
                        if guardian_exit is not None and (controller is None or controller_exit is not None):
                            break
                        time.sleep(.02)
                    if guardian_exit is None or (controller is not None and controller_exit is None):
                        reason += '; unresolved direct-child reap at absolute deadline'
        for fd in (life_write, status_read, console_read):
            if fd is not None:
                try:
                    os.close(fd)
                except OSError:
                    pass
        selector.close()
        for sig, handler in previous.items():
            signal.signal(sig, handler)
    observed_end_ns = time.monotonic_ns()
    if observed_end_ns > total_deadline:
        reason = (reason or 'deadline failure') + '; observed command exceeded 120 seconds'
    # A has exited before any C terminal write. C's <=32 KiB console+receipt
    # partition is separate from A's immutable 999424-byte hard ceiling.
    terminal_started_ns = time.monotonic_ns()
    try:
        inventory = _inventory(overhead)
        if inventory['bytes'] > 1048576 - 49152:
            raise RuntimeError('controller exceeded its pre-reserved overhead partition')
        if console:
            _exclusive(overhead / 'CONTROLLER_CONSOLE.log', bytes(console), 8192)
        worker_inventory = None
        output = Path(claim['output_root'])
        if os.path.lexists(output) and group_clear:
            worker_inventory = _inventory(output)
            if worker_inventory['bytes'] > 33554432:
                raise RuntimeError('worker final byte ceiling')
            legacy = sum(x['bytes'] for x in worker_inventory['files'] if x['path'].startswith('attempt/'))
            if mode in ('stage2', 'metadata') and legacy > 16777216:
                raise RuntimeError('legacy final byte ceiling')
        controller_report = None
        if reason is None:
            controller_report = json.loads(_read(overhead / 'OBSERVER.json'))
            if (controller_report.get('controller_completed') is not True or
                    controller_report.get('admission_sha256') != claim['admission_sha256'] or
                    controller_report.get('controller_pid') != controller or
                    controller_report.get('anchor_pid') != guardian or
                    controller_report.get('started_monotonic_ns') != started_ns):
                raise RuntimeError('controller final report binding')
        complete = (reason is None and controller_exit == 0 and guardian_exit == 0 and group_clear
                    and observed_end_ns <= total_deadline and worker_inventory is not None)
        terminal = dict(schema='E08-coordinator-terminal-v1', claim_consumed=True,
                        admission_sha256=claim['admission_sha256'], started_monotonic_ns=started_ns,
                        claim_consumption_seconds=(started_ns - coordinator_entered_ns) / 1e9,
                        observed_command_end_ns=observed_end_ns,
                        observed_command_seconds=(observed_end_ns - started_ns) / 1e9,
                        coordinator_pid=os.getpid(), anchor_pid=guardian, controller_pid=controller,
                        startup_metadata=startup_metadata,
                        controller_exit=controller_exit, guardian_exit=guardian_exit,
                        owned_group_clear=group_clear, observed_group_pids=sorted(observed_members),
                        cleanup_deadline_ns=cleanup_deadline, failure=reason,
                        console_truncated=console_truncated,
                        worker_final_census=None if worker_inventory is None else _summary(worker_inventory),
                        terminal_receipt_outside_observed_command=True,
                        engineering_observation_complete=complete,
                        scientific_acceptance=False, validated_trial_roots=[])
        final_overhead = _receipt(overhead, 'COORDINATOR_TERMINAL.json', terminal, 24576)
        # This memory census is after the LAST write. No further artifact writes
        # are allowed on success; the caller separately charges this receipt time.
        return dict(terminal=terminal, final_overhead_census=final_overhead,
                    final_worker_census=worker_inventory,
                    terminal_receipt_seconds=(time.monotonic_ns() - terminal_started_ns) / 1e9,
                    complete_within_interval=complete)
    except BaseException as exc:
        record = dict(schema='E08-launcher-failure-v1', consumed=True,
                      started_monotonic_ns=started_ns, failed_monotonic_ns=time.monotonic_ns(),
                      failure=type(exc).__name__ + ': ' + str(exc)[:2048],
                      complete_within_interval=False, scientific_acceptance=False, validated_trial_roots=[])
        _receipt(overhead, 'LAUNCHER_FAILURE.json', record, 16384)
        raise


if __name__ == '__main__':
    raise SystemExit('No standalone CLI: use coordinator_launch in the already-running trusted coordinator process.')
