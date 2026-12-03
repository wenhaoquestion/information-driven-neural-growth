"""E15 exact runtime admission and bounded cooperative-process primitives.

No function in this module creates approval. Startup and final full pin checks
are explicit boundaries; sampled metadata is not continuous byte identity.
"""
import codec_bounds
from pathlib import Path
import ctypes
import hashlib
import json
import math
import os
import stat
import sys
import time
from bounded_events import EVENTS, EventBudget
import admission_policy as policy
READ_EVENTS = EventBudget({'runtime_read':2097152})

BASE = Path(__file__).absolute().parent
PROJECT = BASE.parents[2]
CONTROL = PROJECT / 'research/continuous_20261012'
TASK = 'R04-E19-CANDIDATE-INTEGRATION01'
SLOT = 'FAIR01/main/20114300/candidate/attempt01'
OWNER = '01a162e0-7b20-7833-96d1-9d90d0579895'
NS = 1_000_000_000
RESOURCE_KEYS = {'outer_seconds','work_seconds','cleanup_seconds','receipt_seconds',
    'term_grace_seconds','startup_seconds','sample_interval_seconds','live_rss_bytes',
    'max_session_processes','max_process_threads','artifact_bytes','failure_reserve_bytes',
    'worker_bytes','overhead_bytes','outer_bytes','console_bytes','max_files',
    'max_directories','min_free_bytes'}


def need(ok, message):
    if not ok: raise RuntimeError(message)


def error_summary(exc, limit=2048):
    """Bound an existing text argument without invoking exception __str__/repr."""
    limit=max(0,min(6144,limit))
    try:
        label=type.__getattribute__(type(exc),'__name__')[:96]
        args=BaseException.args.__get__(exc,type(exc))
        detail=args[0][:limit] if type(args) is tuple and args and type(args[0]) is str else ''
        return (label+(': '+detail if detail else ''))[:limit]
    except BaseException:
        return 'Exception'[:limit]


def poll_step(budgets, name, limit):
    # Each source-declared loop has its own cleanup budget; work failure cannot
    # consume the independently reserved TERM/KILL/reap iteration allowance.
    need(type(budgets) is dict and type(name) is str and len(name)<=64, 'poll family')
    if name not in budgets:
        need(len(budgets)<8, 'poll family count')
        budgets[name]=EventBudget({'iterations':limit})
    need(budgets[name].limits=={'iterations':limit}, 'poll limit changed')
    budgets[name].take('iterations')


def poll_snapshot(budgets):
    return {name:budget.snapshot() for name,budget in budgets.items()}


def canonical(value):
    codec_bounds.take('codec')
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def safe_path(path, missing=False):
    path = Path(path)
    need(len(str(path).encode())<=policy.PATH_BYTES, 'runtime path byte cap')
    need(path.is_absolute() and '..' not in path.parts, 'absolute normalized path required')
    p = Path(path.anchor)
    for i, part in enumerate(path.parts[1:]):
        p /= part
        try: st = p.lstat()
        except FileNotFoundError:
            if missing and i == len(path.parts)-2: return path
            raise
        need(not stat.S_ISLNK(st.st_mode), 'symlink path component')
        if i < len(path.parts)-2: need(stat.S_ISDIR(st.st_mode), 'non-directory ancestor')
    return path


def read(path, cap=2*1024**2):
    READ_EVENTS.take('runtime_read')
    need(type(cap) is int and 0<=cap<=134217728,'runtime read cap')
    safe_path(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        st = os.fstat(fd)
        need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and 0 <= st.st_size <= cap, 'read envelope')
        raw = bytearray()
        while len(raw) <= cap:
            part = os.read(fd, min(65536, cap+1-len(raw)))
            if not part: break
            raw.extend(part)
        after = os.fstat(fd)
        need(len(raw) == st.st_size and len(raw) <= cap and
             (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns) ==
             (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns), 'read changed')
        return bytes(raw)
    finally:
        primary=sys.exc_info()[1]
        try:os.close(fd)
        except BaseException:
            if primary is None:raise
            primary.add_note('secondary runtime read close failure')


def parse(raw):
    codec_bounds.take('codec')
    def pairs(rows):
        value = {}
        for k,v in rows:
            need(k not in value, 'duplicate JSON key'); value[k] = v
        return value
    obj = json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(RuntimeError('nonfinite JSON')))
    need(type(obj) is dict, 'JSON object required')
    return obj


def digest(path, cap=16*1024**2):
    return hashlib.sha256(read(path, cap)).hexdigest()


def pin(value, cap=2*1024**2):
    policy.validate_pin(value)
    raw = read(value['path'], cap)
    need(hashlib.sha256(raw).hexdigest() == value['sha256'], 'pin differs: '+value['path'])
    return parse(raw)


def control():
    EVENTS.take('control_read')
    need(not any(os.path.lexists(CONTROL/n) for n in ('STOP','STOP.json')), 'live STOP')
    c = parse(read(CONTROL/'CONTROL.json'))
    need(c.get('mode') == 'active' and c.get('round') == 'round04' and any(w.get('role') == 'experiments' and
         w.get('task_id') == TASK and w.get('thread_id') == OWNER for w in c.get('workers',[])),
         'inactive CONTROL or changed owner/task')


def resources(r):
    need(type(r) is dict and set(r) == RESOURCE_KEYS, 'resource schema differs')
    for k,v in r.items():
        need(type(v) in (int,float) and math.isfinite(v) and v > 0, 'nonpositive resource '+k)
        if k.endswith('_bytes') or k.startswith('max_'): need(type(v) is int, 'integer resource '+k)
    need((r['outer_seconds'],r['work_seconds'],r['cleanup_seconds'],r['receipt_seconds'])==(895,840,40,15),
         'exact unchanged E19 time partition')
    need(r['work_seconds']+r['cleanup_seconds']+r['receipt_seconds'] <= r['outer_seconds'] <= 900,
         'unapproved total time partition')
    need(0 < r['term_grace_seconds'] < r['cleanup_seconds'] and
         r['startup_seconds'] < r['work_seconds'] and .02 <= r['sample_interval_seconds'] <= 1,
         'timer ordering')
    need(r['max_session_processes'] == 6 and r['max_process_threads'] == 1, 'process/thread contract')
    need(r['artifact_bytes'] <= 1024**3 and r['failure_reserve_bytes'] >= 64*1024**2 and
         r['worker_bytes']+r['overhead_bytes']+r['outer_bytes']+r['failure_reserve_bytes'] <= r['artifact_bytes'],
         'byte partition exceeds allocation')
    need(r['min_free_bytes'] >= r['worker_bytes']+r['overhead_bytes']+r['outer_bytes']+r['failure_reserve_bytes'],
         'free-space reserve below admitted runtime allocation')
    need(r['receipt_seconds'] >= 4 and r['cleanup_seconds'] >= 3, 'cleanup/receipt envelope too small')
    need(r['console_bytes'] <= 65536 and r['outer_bytes'] >= 65536+r['console_bytes'] and
         r['overhead_bytes'] >= max(262144,81920+2*r['console_bytes']+65536),
         'supervision metadata partition')
    return r


def command(a, name, admission_path, admission_sha256, claim_path):
    values = dict(admission_path=str(admission_path), admission_sha256=admission_sha256,
                  claim_path=str(claim_path), worker_result=str(Path(a['paths']['output_root'])/'WORKER_RESULT.json'))
    argv = a['commands'][name]
    need(type(argv) is list and 0<len(argv)<=128 and all(type(x) is str and len(x.encode())<=4096 for x in argv), 'argv schema')
    return [values[x[1:-1]] if x.startswith('{') and x.endswith('}') else x for x in argv]


def verify_sources(a):
    policy.validate_sources(a['effective_sources'])
    need(sum(safe_path(p).stat().st_size for p in a['effective_sources']) <= policy.SOURCE_BYTES, 'total source byte envelope')
    for path, sha in a['effective_sources'].items():
        need(digest(path) == sha, 'changed pinned source: '+path)
    from runtime_dependencies import verify_manifest
    verify_manifest(a['runtime_dependencies'])


def load_admission(path, expected, *, verify=True):
    control()
    need(str(path)==str(policy.FIXED_PATHS['grant']),'fixed runtime grant path')
    raw = read(path, policy.DOC_CAPS['grant'])
    need(hashlib.sha256(raw).hexdigest() == expected, 'admission hash differs')
    grant = parse(raw)
    need(set(grant) == {'schema','decision','task','slot','spec','review','entry_approval','coordinator_acceptance'} and
         grant['schema'] == 'E15-runtime-admission-v1' and grant['decision'] == 'approved_once' and
         grant['task'] == TASK and grant['slot'] == SLOT, 'exact one-slot admission required')
    for key,kind in [('spec','runtime_spec'),('review','review'),('entry_approval','entry'),('coordinator_acceptance','coordinator')]:
        policy.validate_pin(grant[key],kind)
    a = pin(grant['spec'],policy.DOC_CAPS['runtime_spec'])
    review = policy.validate_review(pin(grant['review'],policy.DOC_CAPS['review']))
    entry = policy.validate_entry(pin(grant['entry_approval'],policy.DOC_CAPS['entry']))
    coordinator = policy.validate_coordinator(pin(grant['coordinator_acceptance'],policy.DOC_CAPS['coordinator']),grant['spec'],grant['review'])
    policy.validate_sources(a['source_files'])
    need(a.get('schema') == 'E15-runtime-spec-v1' and a.get('task') == TASK and a.get('slot') == SLOT,
         'runtime spec identity')
    need(a.get('seed') == 20114300 and a.get('arm') == 'candidate', 'fixed seed/arm')
    resources(a['resources'])
    need(review.get('task') == TASK and review.get('slot') == SLOT and
         review.get('decision') == 'accepted_exact_e19_candidate_execution', 'candidate execution approval absent')
    review_path = safe_path(grant['review']['path'])
    need(review_path == policy.FIXED_PATHS['review'] and
         review.get('reviewer_role') == 'formal' and review.get('execution_admission_granted') is True,
         'designated independent formal approval required')
    bindings = review['bindings']
    need(bindings.get(grant['spec']['path']) == grant['spec']['sha256'], 'review does not bind exact spec')
    need(type(a['source_files']) is dict and a['source_files'], 'source inventory absent')
    for p,h in a['source_files'].items():
        need(bindings.get(p) == h, 'review omits executable binding: '+p)
    for name in ('outer.py','launcher.py','observer.py','startup_env.py','runtime_contract.py',
                 'command_lease.py','bootstrap_verified.py','bounded_events.py','admission_policy.py','verified_imports.py','runtime_dependencies.py',
                 'real_driver.py','real_worker.py','real_audit.py'):
        need(str(BASE/name) in a['source_files'], 'required runtime source absent: '+name)
    need(review.get('schema') == 'E15-executable-admission-review-v1', 'formal review schema')
    for key in ('theory_addendum','resource_contract'):
        doc = pin(a[key])
        need(bindings.get(a[key]['path']) == a[key]['sha256'], 'unreviewed '+key)
    entry_policy = a['entry_policy']
    need(entry['conditions']==review['conditions'] and entry['reviewer']==review['reviewer'] and
         entry['acceptance_id']==review['acceptance_id'],'entry/formal decision identity differs')
    for key,review_key in (('design_manifest','design_manifest_sha256'),('design_approval','F19_approval_sha256'),('theory_addendum','operational_addendum_sha256')):
        need(entry[key]['sha256']==review[review_key],'entry/formal evidence differs: '+key)
    need(entry['source_bindings']==a['source_files'],'entry binds exact complete prospective source inventory')
    need(grant['entry_approval']['path'] == entry_policy['path'] and entry.get('schema') == entry_policy['schema'],
         'entry approval policy differs')
    for k,v in entry_policy['requires'].items(): need(entry.get(k) == v, 'entry approval predicate: '+k)
    need(entry.get('runtime_spec') == grant['spec'] and entry.get('execution_review') == grant['review'] and
         entry.get('theory_addendum') == a['theory_addendum'], 'entry/runtime review pin mismatch')
    need(sys.platform == 'darwin' and a['runtime']['platform'] == 'darwin' and
         str(Path(sys.executable).absolute()) == a['runtime']['path'] and
         list(sys.version_info[:3]) == a['runtime']['version'] and
         digest(a['runtime']['path'],134217728) == a['runtime']['sha256'], 'runtime identity differs')
    dependency_pin=a['runtime_dependencies']
    need(type(dependency_pin) is dict and set(dependency_pin)=={'path','sha256'} and
         a['source_files'].get(dependency_pin['path'])==dependency_pin['sha256'],
         'dependency manifest absent from reviewed source inventory')
    from startup_env import base_environment
    need(a['environment'] == base_environment(), 'fixed startup environment differs')
    need(a['paths']['cwd'] == str(BASE), 'fixed working directory')
    for k in ('output_root','overhead_root','outer_root'):
        p = safe_path(a['paths'][k], missing=True)
        need(p.is_relative_to(BASE) and p != BASE, 'output path escapes E15')
    roots = [Path(a['paths'][k]) for k in ('output_root','overhead_root','outer_root')]
    need(all(x != y and x not in y.parents and y not in x.parents for i,x in enumerate(roots) for y in roots[i+1:]),
         'overlapping supervision roots')
    need(a['commands']['numeric'] == [a['runtime']['path'],'-I','-S','-B',str(BASE/'real_worker.py'),
         '{admission_path}','{admission_sha256}'],
         'numeric argv differs')
    for name, script, tail in (
        ('coordinator','launcher.py',['{admission_path}','{admission_sha256}','{claim_path}']),
        ('worker','observer.py',['--worker','{admission_path}','{admission_sha256}','{claim_path}']),
        ('audit','real_audit.py',['{admission_path}','{admission_sha256}','{worker_result}'])):
        need(a['commands'][name] == [a['runtime']['path'],'-I','-S','-B',str(BASE/script)]+tail,
             'exact argv differs: '+name)
    outer_launch=['/usr/bin/env','-i']+[k+'='+v for k,v in sorted(a['environment'].items())]+[
        a['runtime']['path'],'-I','-S','-B',str(BASE/'outer.py'),'{admission_path}','{admission_sha256}']
    need(a['commands']['outer_launch'] == outer_launch, 'exact clean outer launch argv differs')
    for key,kind,flag in (('worker','E15-real-candidate-fit-worker','success'),
                          ('audit','E15-real-candidate-retained-evidence-audit','passed')):
        report_expected=a['expected_reports'][key]
        need(report_expected.get('kind') == kind and report_expected.get(flag) is True and
             report_expected.get('scientific_acceptance') is False, 'expected report success schema')
    need(type(a['import_paths']) is list and a['import_paths'][0] == str(BASE) and
         len(a['import_paths']) == len(set(a['import_paths'])), 'import path inventory')
    for p in a['import_paths']: need(safe_path(p).is_dir(), 'import directory')
    effective = dict(a['source_files'])
    for p in (grant['spec'],grant['review'],grant['entry_approval'],grant['coordinator_acceptance'],dict(path=str(path),sha256=expected)):
        need(p['path'] not in effective or effective[p['path']] == p['sha256'], 'pin collision')
        effective[p['path']] = p['sha256']
    policy.validate_sources(effective)
    need(review['resource_envelope_sha256']==a['resource_contract']['sha256'],'candidate resource envelope binding')
    a.update(effective_sources=effective, admission_path=str(path), admission_sha256=expected,
             runtime_admission=grant)
    if verify: verify_sources(a)
    control()
    return a


def lease(a, admission_path, admission_sha256):
    coord=BASE.parent/'real_fair_execution_v2/coordination'
    # Read-only historical failure binding: candidate does not clear or retry it.
    historical_raw = read(coord/'PHASE.json',65536)
    historical_sha256 = 'c4985e0a6702f0e907ee143c4d1a21b02b93461f73328decd54260818ce79b91'
    need(hashlib.sha256(historical_raw).hexdigest()==historical_sha256,
         'historical screened phase bytes changed')
    historical = parse(historical_raw)
    need(historical.get('phase')=='target_failed_unknown', 'historical failed phase changed')
    phase = parse(read(coord/'ACTIVE_CANDIDATE_20114300.json',65536))
    need(phase.get('historical_phase_sha256')==historical_sha256,
         'candidate active phase historical binding')
    need(type(phase.get('lease_id')) is str and len(phase['lease_id'])==32 and
         all(c in '0123456789abcdef' for c in phase['lease_id']), 'lease token syntax')
    need(phase.get('task')==TASK and phase.get('slot')==SLOT and
         phase.get('original_slot_entered_no_retry') is True,'exact E19 target phase')
    need(phase.get('phase') == 'target' and phase.get('wrapper_pid') == os.getppid() and
         phase.get('preparation_commands_blocked') is True, 'exclusive target phase absent')
    record = parse(read(coord/'records'/(phase['lease_id']+'.json'),65536))
    need(record.get('task')==TASK and record.get('slot')==SLOT and record.get('id')==phase['lease_id'] and
         record.get('wrapper_path')==str(BASE/'command_lease.py') and
         record.get('shared_coordination_root')==str(coord) and
         record.get('historical_phase_sha256')==historical_sha256,'exact E19 retained lease identity')
    need(record['phase'] == 'target' and record['role'] == 'experiments' and record['slots'] == [0,1] and
         record['wrapper_pid'] == os.getppid() and 'end_unix' not in record and
         record.get('child_pid',os.getpid()) == os.getpid(), 'live two-slot command lease differs')
    need(record['seconds_cap'] == a['resources']['outer_seconds'] and
         record['argv'] == command(a,'outer_launch',admission_path,admission_sha256,''), 'lease argv/duration differs')
    need(type(record.get('start_monotonic_ns')) is int and
         0 <= time.monotonic_ns()-record['start_monotonic_ns'] < a['resources']['startup_seconds']*NS,
         'lease monotonic startup anchor absent/stale')
    return record


def inventory(root, r):
    safe_path(root); files=[]; dirs=[]; stack=[Path(root)]
    while stack:
        p=stack.pop()
        with os.scandir(p) as entries:
            for e in entries:
                st=e.stat(follow_symlinks=False); q=Path(e.path); rel=str(q.relative_to(root))
                if stat.S_ISDIR(st.st_mode): dirs.append(rel);stack.append(q)
                elif stat.S_ISREG(st.st_mode) and st.st_nlink == 1: files.append({'path':rel,'bytes':st.st_size})
                else: raise RuntimeError('inventory link/nonregular file')
                need(len(files)<=r['max_files'] and len(dirs)<=r['max_directories'], 'inventory count ceiling')
    return dict(files=sorted(files,key=lambda x:x['path']),directories=sorted(dirs),bytes=sum(x['bytes'] for x in files))


def summary(value):
    return dict(bytes=value['bytes'],files=len(value['files']),directories=len(value['directories']),
                inventory_sha256=hashlib.sha256(canonical(value)).hexdigest())


class Partition:
    def __init__(self, root, limit): self.root=Path(root);self.limit=limit;self.debited=0
    def write(self,name,value,cap=65536):
        raw=value if type(value) is bytes else canonical(value)
        need(Path(name).name == name and len(raw)<=cap and self.debited+len(raw)<=self.limit,
             'supervision pre-write quota')
        self.debited+=len(raw)  # failed writes remain charged
        p=safe_path(self.root/name,missing=True)
        fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        try:
            view=memoryview(raw)
            while view:
                n=os.write(fd,view);need(n>0,'short write');view=view[n:]
            os.fsync(fd)
        finally:os.close(fd)
        fd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(fd)
        finally:os.close(fd)
        need(read(p,cap)==raw,'supervision readback differs')
        return hashlib.sha256(raw).hexdigest()


def members(identifier, *, session=False):
    lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True)
    f=lib.proc_listpids;f.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_int];f.restype=ctypes.c_int
    buf=(ctypes.c_int*(32768 if session else 64))();ctypes.set_errno(0)
    n=f(1 if session else 2,0 if session else identifier,buf,ctypes.sizeof(buf))
    need(n>=0 and not(n==0 and ctypes.get_errno()) and n<ctypes.sizeof(buf) and n%4==0,'unknown/truncated census')
    result=[]
    for pid in buf[:n//4]:
        if pid<=0:continue
        if session:
            try:
                if os.getsid(pid)!=identifier:continue
            except ProcessLookupError:continue
        result.append(pid)
    return sorted(set(result))


class TaskInfo(ctypes.Structure):
    _fields_=[(n,ctypes.c_uint64) for n in ('virtual','resident','total_user','total_system','threads_user','threads_system')]+[(n,ctypes.c_int32) for n in ('policy','faults','pageins','cow_faults','messages_sent','messages_received','syscalls_mach','syscalls_unix','csw','threadnum','numrunning','priority')]


class BsdInfo(ctypes.Structure):
    # macOS SDK sys/proc_info.h proc_bsdinfo; MAXCOMLEN=16.
    _fields_=[(n,ctypes.c_uint32) for n in ('flags','status','xstatus','pid','ppid','uid','gid','ruid','rgid','svuid','svgid','reserved')]+[('comm',ctypes.c_char*16),('name',ctypes.c_char*32)]+[(n,ctypes.c_uint32) for n in ('nfiles','pgid','pjobc','tdev','tpgid')]+[('nice',ctypes.c_int32),('start_sec',ctypes.c_uint64),('start_usec',ctypes.c_uint64)]


def process_sample(pids, r):
    lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True)
    f=lib.proc_pidinfo;f.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];f.restype=ctypes.c_int
    rows=[]
    for pid in pids:
        value=TaskInfo();ctypes.set_errno(0);n=f(pid,4,0,ctypes.byref(value),ctypes.sizeof(value))
        if n!=ctypes.sizeof(value):
            try:os.kill(pid,0)
            except ProcessLookupError:continue
            # A proven SZOMB has no live task; retain that observation explicitly.
            # A merely inaccessible live PID is never silently counted as zero.
            bsd=BsdInfo();bn=f(pid,3,0,ctypes.byref(bsd),ctypes.sizeof(bsd))
            if bn==ctypes.sizeof(bsd) and bsd.pid==pid and bsd.status==5:
                rows.append(dict(pid=pid,observed_zombie=True,resident_bytes=None,threads=None))
                continue
            try:os.kill(pid,0)
            except ProcessLookupError:continue
            raise RuntimeError('unknown process taskinfo')
        need(0<=value.threadnum<=r['max_process_threads'],'unexpected native thread count')
        rows.append(dict(pid=pid,resident_bytes=value.resident,threads=value.threadnum,
                         user_ns=value.total_user,system_ns=value.total_system))
    total=sum(x['resident_bytes'] for x in rows if x.get('resident_bytes') is not None)
    need(total<=r['live_rss_bytes'],'sampled owned RSS ceiling')
    return dict(at_ns=time.monotonic_ns(),rss_bytes=total,processes=rows)


def check_report(path, expected):
    raw=read(path); value=parse(raw)
    for k,v in expected.items():need(k in value and type(value[k]) is type(v) and value[k]==v,'report predicate differs: '+k)
    need(value.get('scientific_acceptance') is False,'partial fit cannot accept science')
    return value,hashlib.sha256(raw).hexdigest()


def guard_snapshot():
    value={'events':EVENTS.snapshot(),'runtime_reads':READ_EVENTS.snapshot()}
    module=sys.modules.get('attempts')
    if module is not None:
        value['attempt_bound_reads']=module.BOUND_EVENTS.snapshot()
    module=sys.modules.get('codec_bounds')
    if module is not None:
        value['codec_bounds']=module.snapshot()
    return value


def preserve_guard_failure(budget, aggregate, component, exc):
    # One best-effort protected publication, never a complete disk-fault dump.
    need(component in ('LEARNER','AUDIT'),'failure component')
    value={'schema':'E16-guard-failure-v1','task':TASK,'slot':SLOT,'component':component,
           'error':error_summary(exc,1024),'guards':guard_snapshot(),
           'cost_status':'retained prefix; incomplete runtime overhead remains unknown',
           'target_success':False,'residual_process_state':'owned by outside observers'}
    raw=canonical(value);need(len(raw)<=16384,'failure diagnostic envelope')
    name='FAILURE.json' if component=='LEARNER' else 'AUDIT_FAILURE.json'
    budget.write_bytes(Path(aggregate)/name,raw)
