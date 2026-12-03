"""Source-only outside observer proposal; execution requires a new admission.

C is the outside coordinator and sole lifeline holder for group anchor G.
A is this supervised controller; W is its target worker. Stage2 permits one N
child in the same G process group. C death makes G clean its own anchored group.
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
import subprocess
import sys
import time

BASE = Path(__file__).absolute().parent
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))
from startup_env import verify_environment, base_environment
from bounded_io import BoundedTree, BoundsError, census, configure_worker, nofollow, read_file

SCHEMA = 'E08-execution-admission-v1'
LIMITS = dict(outside_seconds=120, inner_seconds=90, cleanup_seconds=10,
              worker_bytes=33554432, worker_closure_bytes=1048576,
              overhead_bytes=1048576, overhead_closure_bytes=262144,
              max_files=20000, max_directories=4096)
THREAD_KEYS = ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS',
               'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS')
IMPORT_PATHS = [str(BASE), str(BASE.with_name('adapter_witness_bridge_v1')),
                str(BASE.with_name('adapter_trace_v1')),
                '/Users/question/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages']


class ObservationFailure(RuntimeError):
    pass


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def digest(path, maximum=16 * 1024 * 1024):
    return hashlib.sha256(read_file(path, maximum)).hexdigest()


def object_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ObservationFailure('duplicate JSON key')
            result[key] = value
        return result
    result = json.loads(raw, object_pairs_hook=pairs,
                        parse_constant=lambda x: (_ for _ in ()).throw(ObservationFailure('nonfinite JSON')))
    if type(result) is not dict:
        raise ObservationFailure('JSON object required')
    return result


def exact(actual, expected):
    return canonical(actual) == canonical(expected)


def check_control(admission):
    for path in admission['stop_paths']:
        # A symlink STOP is still a stop. Never follow it or treat it as absent.
        if os.path.lexists(path):
            raise ObservationFailure('STOP exists')
    control = object_json(read_file(admission['control_path'], 1048576))
    if control.get('mode') != 'active':
        raise ObservationFailure('CONTROL is not active')


def preflight(admission_path, claim, started_ns):
    raw = read_file(admission_path, 262144)
    if hashlib.sha256(raw).hexdigest() != claim['admission_sha256']:
        raise ObservationFailure('admission binding changed')
    a = object_json(raw)
    required = {'schema', 'decision', 'attempt_id', 'mode', 'source_files', 'runtime',
                'worker_argv', 'environment', 'import_paths', 'cwd', 'target',
                'output_root', 'overhead_root', 'claim_path', 'control_path',
                'stop_paths', 'limits', 'numeric_argv', 'expected_report', 'platform', 'supervised_call'}
    if set(a) != required or a['schema'] != SCHEMA or a['decision'] != 'approved_once':
        raise ObservationFailure('exact admission schema/decision required')
    if a['mode'] not in ('fake', 'stage2', 'metadata') or a['platform'] != 'darwin' or sys.platform != 'darwin':
        raise ObservationFailure('unsupported mode/platform')
    if any(not exact(a[key], claim[key]) for key in ('mode', 'attempt_id', 'output_root')):
        raise ObservationFailure('fixed coordinator slot identity differs')
    if not exact(a['supervised_call'], {'kind': 'fork', 'entrypoint': 'launcher._controller', 'mode': a['mode']}):
        raise ObservationFailure('supervised controller invocation differs')
    if type(a['attempt_id']) is not str or not a['attempt_id'] or len(a['attempt_id']) > 128:
        raise ObservationFailure('attempt identity')
    if not exact(a['limits'], LIMITS):
        raise ObservationFailure('limits differ from reviewed constants')
    if not exact(a['claim_path'], claim['claim_path']) or not exact(a['overhead_root'], claim['overhead_root']):
        raise ObservationFailure('claim path binding')
    if not exact(a['runtime'], {'path': a['runtime']['path'], 'sha256': a['runtime']['sha256'], 'version': [3, 12, 14]}):
        raise ObservationFailure('runtime schema/version')
    runtime = nofollow(a['runtime']['path'])
    if tuple(sys.version_info[:3]) != (3, 12, 14) or str(Path(sys.executable).absolute()) != str(runtime):
        raise ObservationFailure('coordinator runtime differs')
    if digest(runtime, 134217728) != a['runtime']['sha256']:
        raise ObservationFailure('runtime hash differs')
    if type(a['source_files']) is not dict or not a['source_files']:
        raise ObservationFailure('empty source inventory')
    for path, sha in a['source_files'].items():
        if type(path) is not str or type(sha) is not str or len(sha) != 64 or digest(path) != sha:
            raise ObservationFailure('source pin differs: ' + str(path))
    for path in (BASE / 'observer.py', BASE / 'launcher.py', BASE / 'bounded_io.py'):
        if str(path) not in a['source_files']:
            raise ObservationFailure('supervision source not pinned')
    for name in ('SOURCE_FREEZE.json', 'NEXT_BATCH_PLAN.json', 'STAGE2_PLAN.json', 'METADATA_PLAN.json',
                 'FINAL_REVIEW.json', 'FINAL_REVIEW.md'):
        if str(BASE / name) not in a['source_files']:
            raise ObservationFailure('freeze/plan/review dependency not pinned: ' + name)
    freeze = object_json(read_file(BASE / 'SOURCE_FREEZE.json', 1048576))
    if type(freeze.get('sources')) is not dict or not exact(freeze.get('runtime'), a['runtime']):
        raise ObservationFailure('source freeze schema/runtime differs')
    if any(a['source_files'].get(path) != sha for path, sha in freeze['sources'].items()):
        raise ObservationFailure('admission omits/changes frozen source')
    old_freeze_path = BASE.with_name('adapter_witness_bridge_v1') / 'SOURCE_FREEZE.json'
    if str(old_freeze_path) not in a['source_files']:
        raise ObservationFailure('immutable E07 freeze not pinned')
    old = object_json(read_file(old_freeze_path, 1048576))
    if type(old.get('source_sha256')) is not dict or any(
            a['source_files'].get(path) != sha or freeze['sources'].get(path) != sha
            for path, sha in old['source_sha256'].items()):
        raise ObservationFailure('immutable E07 dependency pin differs')
    if type(a['target']) is not dict or set(a['target']) != {'path', 'entrypoint', 'report'}:
        raise ObservationFailure('target schema')
    if a['target']['entrypoint'] != 'main' or a['target']['report'] != 'REPORT.json':
        raise ObservationFailure('target entry/report')
    expected_target = BASE / {'fake':'fixture_batch.py','stage2':'stage2_driver.py','metadata':'metadata_driver.py'}[a['mode']]
    if a['target']['path'] != str(expected_target) or str(expected_target) not in a['source_files']:
        raise ObservationFailure('target source binding')
    expected_argv = [str(runtime), '-I', '-S', '-B', str(BASE / 'observer.py'),
                     '--worker', str(admission_path), claim['claim_path']]
    if not exact(a['worker_argv'], expected_argv):
        raise ObservationFailure('exact isolated worker argv differs')
    expected_numeric = [str(runtime), '-I', '-S', '-B', str(BASE / ('metadata_child.py' if a['mode']=='metadata' else 'stage2_worker.py'))]
    if not exact(a['numeric_argv'], expected_numeric if a['mode'] in ('stage2', 'metadata') else None):
        raise ObservationFailure('numeric command differs')
    if type(a['environment']) is not dict or any(type(k) is not str or type(v) is not str for k, v in a['environment'].items()):
        raise ObservationFailure('environment types')
    if any(a['environment'].get(k) != '1' for k in THREAD_KEYS) or a['environment'].get('PYTHONDONTWRITEBYTECODE') != '1':
        raise ObservationFailure('thread/bytecode environment')
    if any(k.startswith(('PYTHON', 'DYLD_', 'LD_')) and k != 'PYTHONDONTWRITEBYTECODE' for k in a['environment']):
        raise ObservationFailure('startup injection environment')
    if any(k.startswith(('ADAPTER_', 'E08_')) for k in a['environment']):
        raise ObservationFailure('reserved dynamic environment')
    if a['environment'] != base_environment():
        raise ObservationFailure('fixed eight-key startup environment differs')
    if not exact(a['import_paths'], IMPORT_PATHS):
        raise ObservationFailure('import path inventory')
    for path in a['import_paths']:
        nofollow(path, directory=True)
    nofollow(a['cwd'], directory=True)
    if a['cwd'] != str(BASE):
        raise ObservationFailure('exact working directory')
    for path in (a['output_root'], a['overhead_root'], a['claim_path'], a['control_path']):
        nofollow(path, missing_leaf=path == a['output_root'])
    output, overhead = Path(a['output_root']), Path(a['overhead_root'])
    if output == overhead or output in overhead.parents or overhead in output.parents:
        raise ObservationFailure('worker/overhead roots overlap')
    if os.path.lexists(output):
        raise ObservationFailure('output already exists; attempt cannot resume')
    if Path(a['claim_path']).parent != overhead or Path(a['claim_path']).name != 'CLAIM.json':
        raise ObservationFailure('claim overhead placement')
    if type(a['stop_paths']) is not list or len(a['stop_paths']) != 2:
        raise ObservationFailure('STOP inventory')
    control_root = BASE.parents[2] / 'research' / 'continuous_20261012'
    if (a['control_path'] != str(control_root / 'CONTROL.json') or
            not exact(a['stop_paths'], [str(control_root / 'STOP'), str(control_root / 'STOP.json')])):
        raise ObservationFailure('fixed CONTROL/STOP paths differ')
    for p in a['stop_paths']:
        nofollow(Path(p).parent, directory=True)
    if type(a['expected_report']) is not dict or a['expected_report'].get('scientific_acceptance') is not False or a['expected_report'].get('validated_trial_roots') != []:
        raise ObservationFailure('engineering-only report requirements')
    check_control(a)
    if time.monotonic_ns() - started_ns > 10_000_000_000:
        raise ObservationFailure('preflight exceeded ten seconds')
    return a


def group_members(pgid):
    """macOS libproc census, bounded buffer, fail closed on truncation/error."""
    library = ctypes.CDLL('/usr/lib/libproc.dylib', use_errno=True)
    function = library.proc_listpids
    function.argtypes = [ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_int]
    function.restype = ctypes.c_int
    buffer = (ctypes.c_int * 64)()
    ctypes.set_errno(0)
    count = function(2, pgid, buffer, ctypes.sizeof(buffer))  # PROC_PGRP_ONLY
    if count < 0 or (count == 0 and ctypes.get_errno()) or count >= ctypes.sizeof(buffer) or count % ctypes.sizeof(ctypes.c_int):
        raise ObservationFailure('uncertain/truncated process-group census')
    return sorted(x for x in buffer[:count // ctypes.sizeof(ctypes.c_int)] if x > 0)


def _worker(admission_path, claim_path):
    claim = object_json(read_file(claim_path, 16384))
    raw = read_file(admission_path, 262144)
    if hashlib.sha256(raw).hexdigest() != claim['admission_sha256']:
        raise ObservationFailure('worker admission binding')
    a = object_json(raw)
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise ObservationFailure('worker requires -I -S -B')
    if os.environ.get('E08_OWNED_PGID') != str(os.getpgrp()) or os.getpid() == os.getpgrp():
        raise ObservationFailure('worker ownership absent')
    for path, expected in a['source_files'].items():
        if digest(path) != expected:
            raise ObservationFailure('worker source changed')
    expected_env = dict(a['environment'], E08_OWNED_PGID=str(os.getpgrp()))
    startup_metadata = verify_environment(expected_env, 'W')
    os.chdir(a['cwd'])
    sys.path[:] = a['import_paths'] + [x for x in sys.path if x not in a['import_paths'] and x != str(BASE)]
    tree = BoundedTree(a['output_root'], legacy_reservations={'attempt': 16777216} if a['mode'] in ('stage2', 'metadata') else {})
    numeric = None
    if a['mode'] in ('stage2', 'metadata'):
        numeric = {'argv': a['numeric_argv'], 'cwd': None,
                   'environment': dict(expected_env, ADAPTER_AGGREGATE_ROOT=str(tree.root / 'attempt'))}
    configure_worker(tree, allowed_subprocess=numeric)
    tree.write_bytes('STARTUP.json', canonical(startup_metadata))
    spec = importlib.util.spec_from_file_location('_e08_target', a['target']['path'])
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.main(a['output_root'])


def _summary(inventory):
    return dict(bytes=inventory['bytes'], files=len(inventory['files']),
                directories=len(inventory['directories']),
                inventory_sha256=hashlib.sha256(canonical(inventory)).hexdigest())


def final_report(tree, report):
    """Include this final file in its own size census (no self-hash claim)."""
    inventory = tree.census()
    entries = [x for x in inventory['files'] if x['path'] != 'OBSERVER.json']
    size = 0
    for _ in range(8):
        future = dict(files=sorted(entries + [{'path': 'OBSERVER.json', 'bytes': size}], key=lambda x: x['path']),
                      directories=inventory['directories'], bytes=sum(x['bytes'] for x in entries) + size)
        report['overhead_final_census'] = _summary(future)
        raw = canonical(report)
        if len(raw) == size:
            break
        size = len(raw)
    else:
        raise ObservationFailure('closure census did not converge')
    tree.write_bytes('OBSERVER.json', raw, closure=True)
    actual = tree.census()
    if not exact(_summary(actual), report['overhead_final_census']):
        raise ObservationFailure('post-write census differs')
    return report


def run_supervised(admission_path, claim, started_ns, anchor_pid):
    """Controller A; the coordinator C owns the anchor and sole cleanup clock.

    C has already placed this process in G's group. A never reaps/signals G or
    starts another cleanup interval. On failure it exits and C cleans the group.
    """
    if os.getpgrp() != anchor_pid or os.getpid() == anchor_pid:
        raise ObservationFailure('controller is outside the owned group')
    # 32 KiB coordinator terminal/log reservation + 16 KiB emergency fallback.
    overhead = BoundedTree(claim['overhead_root'], limit=1048576 - 49152,
                           closure_reserve=262144 - 49152, allow_existing=True)
    a = None
    startup_metadata = None
    worker = None
    worker_reaped = False
    child_status = None
    reason = None
    selector = selectors.DefaultSelector()
    try:
        a = preflight(admission_path, claim, started_ns)
        startup_metadata = verify_environment(a['environment'], 'A')
        Path(a['output_root']).mkdir(mode=0o700)
        environment = dict(a['environment'], E08_OWNED_PGID=str(anchor_pid))
        worker = subprocess.Popen(a['worker_argv'], cwd=a['cwd'], env=environment,
                                  stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, process_group=anchor_pid,
                                  start_new_session=False, close_fds=True)
        os.set_blocking(worker.stdout.fileno(), False)
        selector.register(worker.stdout, selectors.EVENT_READ)
        inner_deadline = min(time.monotonic_ns() + 90_000_000_000, started_ns + 100_000_000_000)
        pipe_open = True
        while True:
            check_control(a)
            if time.monotonic_ns() >= inner_deadline:
                raise ObservationFailure('inner absolute deadline')
            members = group_members(anchor_pid)
            if len(members) > (4 if a['mode'] in ('stage2', 'metadata') else 3) or anchor_pid not in members or os.getpid() not in members:
                raise ObservationFailure('unexpected owned group membership')
            for key, _ in selector.select(.02):
                raw = os.read(key.fd, 4096)
                if raw:
                    overhead.append_bytes('CONSOLE.log', raw)
                else:
                    selector.unregister(key.fileobj)
                    pipe_open = False
            child_status = worker.poll()
            if child_status is not None:
                worker_reaped = True
                if group_members(anchor_pid) != sorted([anchor_pid, os.getpid()]):
                    raise ObservationFailure('descendant survives worker exit')
                if not pipe_open:
                    break
        if child_status != 0:
            raise ObservationFailure('nonzero worker exit')
        result = object_json(read_file(Path(a['output_root']) / a['target']['report'], 262144))
        for key, expected in a['expected_report'].items():
            if key not in result or not exact(result[key], expected):
                raise ObservationFailure('missing/wrong worker report field: ' + key)
        for path, expected in a['source_files'].items():
            if digest(path) != expected:
                raise ObservationFailure('source changed during worker')
        check_control(a)
    except BaseException as exc:
        reason = type(exc).__name__ + ': ' + str(exc)[:1024]
    finally:
        # No waits or group signals here. C remains outside all controller
        # preflight/final writes and has the sole absolute cleanup deadline.
        if worker is not None and worker.stdout is not None:
            worker.stdout.close()
        selector.close()
    worker_inventory = None
    if reason is None:
        try:
            worker_inventory = census(a['output_root'])
            if worker_inventory['bytes'] > LIMITS['worker_bytes']:
                raise ObservationFailure('worker final byte ceiling')
            legacy = sum(x['bytes'] for x in worker_inventory['files'] if x['path'].startswith('attempt/'))
            if a['mode'] in ('stage2', 'metadata') and legacy > 16777216:
                raise ObservationFailure('legacy final byte ceiling')
        except BaseException as exc:
            reason = type(exc).__name__ + ': ' + str(exc)[:1024]
    report = dict(schema='E08-supervised-controller-v1', admission_sha256=claim['admission_sha256'],
                  claim_consumed=True, started_monotonic_ns=started_ns,
                  controller_pid=os.getpid(), anchor_pid=anchor_pid, startup_metadata=startup_metadata,
                  observed_before_final_write_ns=time.monotonic_ns(),
                  child_exit=child_status, worker_reaped=worker_reaped,
                  worker_pid=None if worker is None else worker.pid,
                  worker_final_census=None if worker_inventory is None else _summary(worker_inventory),
                  failure=reason, controller_completed=reason is None and worker_reaped,
                  requires_coordinator_exit_observation=True,
                  scientific_acceptance=False, validated_trial_roots=[])
    final_report(overhead, report)
    return reason is None and worker_reaped


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == '--worker':
        _worker(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit('use the coordinator one-use launcher entry')
