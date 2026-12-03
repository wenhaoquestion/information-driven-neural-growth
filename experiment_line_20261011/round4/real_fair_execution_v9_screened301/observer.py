"""A supervises W/N, then a separate retained-evidence audit; no overlapping fit.

C/G own cleanup. A never creates a second cleanup interval or reaps G.
"""
from pathlib import Path
import hashlib
import importlib.util
import os
import selectors
import subprocess
import sys
import time

BASE=Path(__file__).absolute().parent
def bootstrap_runtime(admission_path, admission_sha256):
    """CLI/runtime/entry file are cooperative immutable-startup trust anchors.

    Reading the entry file later is a consistency check, not self-attestation.
    All subsequent project code executes the exact authenticated readback bytes.
    This function intentionally imports only interpreter-provided stdlib.
    """
    import hashlib
    import json
    import os
    from pathlib import Path
    import stat
    import sys
    import types

    def checked_read(path, cap=2*1024**2):
        p=Path(path)
        if (type(cap) is not int or not 0<=cap<=2097152 or len(str(p).encode())>4096
                or not p.is_absolute() or str(p)!=str(p.absolute()) or '..' in p.parts):
            raise RuntimeError('bootstrap absolute normalized path')
        current=Path(p.anchor)
        for component in p.parts[1:]:
            current/=component
            if stat.S_ISLNK(current.lstat().st_mode):raise RuntimeError('bootstrap linked path')
        fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            before=os.fstat(fd)
            if not stat.S_ISREG(before.st_mode) or before.st_nlink!=1 or not 0<=before.st_size<=cap:
                raise RuntimeError('bootstrap file envelope')
            raw=bytearray()
            while len(raw)<=cap:
                chunk=os.read(fd,min(65536,cap+1-len(raw)))
                if not chunk:break
                raw.extend(chunk)
            after=os.fstat(fd)
            fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
            if len(raw)!=before.st_size or len(raw)>cap or fields(before)!=fields(after):
                raise RuntimeError('bootstrap file changed')
            return bytes(raw)
        finally:
            primary=sys.exc_info()[1]
            try:os.close(fd)
            except BaseException:
                if primary is None:raise
                primary.add_note('secondary bootstrap close failure')

    def parse(raw):
        def pairs(items):
            result={}
            for key,value in items:
                if key in result:raise RuntimeError('bootstrap duplicate JSON key')
                result[key]=value
            return result
        value=json.loads(raw,object_pairs_hook=pairs,
            parse_constant=lambda x:(_ for _ in ()).throw(RuntimeError('bootstrap nonfinite JSON')))
        if type(value) is not dict:raise RuntimeError('bootstrap object required')
        return value

    base=Path(__file__).absolute().parent
    if str(admission_path)!=str(base/'admissions/RUNTIME_ADMISSION.json'):
        raise RuntimeError('fixed E19 bootstrap grant path')
    raw=checked_read(admission_path,16384)
    if type(admission_sha256) is not str or hashlib.sha256(raw).hexdigest()!=admission_sha256:
        raise RuntimeError('bootstrap admission hash differs')
    admission=parse(raw)
    if (set(admission)!={'schema','decision','task','slot','spec','review','entry_approval','coordinator_acceptance'}
            or admission.get('schema')!='E15-runtime-admission-v1'
            or admission.get('decision')!='approved_once'
            or admission.get('task')!='R04-E26-SCREENED301-INTEGRATION01'
            or admission.get('slot')!='FAIR01/main/20114301/screened/attempt01'
            or type(admission.get('spec')) is not dict
            or set(admission['spec'])!={'path','sha256'}
            or admission['spec']['path']!=str(base/'admissions/RUNTIME_SPEC.json')):
        raise RuntimeError('exact E19 bootstrap admission/spec identity')
    spec_raw=checked_read(admission['spec']['path'],131072)
    if hashlib.sha256(spec_raw).hexdigest()!=admission['spec']['sha256']:
        raise RuntimeError('bootstrap spec hash differs')
    spec=parse(spec_raw)
    if (spec.get('schema')!='E15-runtime-spec-v1'
            or spec.get('task')!='R04-E26-SCREENED301-INTEGRATION01'
            or spec.get('slot')!='FAIR01/main/20114301/screened/attempt01'):
        raise RuntimeError('exact E19 bootstrap spec identity')
    if type(spec.get('source_files')) is not dict or not 1<=len(spec['source_files'])<=128:
        raise RuntimeError('bootstrap source count envelope')
    for source,digest in spec['source_files'].items():
        if (type(source) is not str or len(source.encode())>4096 or not Path(source).is_absolute()
                or '..' in Path(source).parts or type(digest) is not str or len(digest)!=64
                or any(c not in '0123456789abcdef' for c in digest)):
            raise RuntimeError('bootstrap source row envelope')
    entry=Path(__file__).absolute()
    if hashlib.sha256(checked_read(entry)).hexdigest()!=spec['source_files'].get(str(entry)):
        raise RuntimeError('entry-file consistency differs; initial execution not self-attested')
    path=base/'bootstrap_verified.py';raw=checked_read(path)
    expected=spec['source_files'].get(str(path))
    if hashlib.sha256(raw).hexdigest()!=expected:raise RuntimeError('bootstrap helper source differs')
    module=sys.modules.get('bootstrap_verified')
    if module is None:
        module=types.ModuleType('bootstrap_verified');module.__file__=str(path);module.__package__=''
        module._E15_CHECKED_SOURCE_SHA256=expected
        sys.modules['bootstrap_verified']=module
        try:exec(compile(raw,str(path),'exec',dont_inherit=True),module.__dict__)
        except BaseException:
            sys.modules.pop('bootstrap_verified',None)
            raise
    elif getattr(module,'__file__',None)!=str(path) or getattr(module,'_E15_CHECKED_SOURCE_SHA256',None)!=expected:
        raise RuntimeError('bootstrap helper cache origin differs')
    return module.initialize(admission_path,admission_sha256,admission,spec)


def _bind_runtime(admission_path,admission_sha256):
    rc=bootstrap_runtime(admission_path,admission_sha256)
    for name in ('NS','SLOT','Partition','canonical','command','control','digest','inventory',
                 'load_admission','members','need','parse','process_sample','read','summary',
                 'verify_sources','check_report','error_summary','poll_step','poll_snapshot'):
        globals()[name]=getattr(rc,name)
    globals()['verify_environment']=sys.modules['startup_env'].verify_environment
    return rc


def install_imports(a):
    # The guard itself was compiled from authenticated readback before any
    # subsequent project module. Never reload it through a filesystem loader.
    from bootstrap_verified import initialize
    initialize(a['admission_path'],a['admission_sha256'],a['runtime_admission'],a)


def _worker(admission_path, admission_sha256, claim_path):
    _bind_runtime(admission_path,admission_sha256)
    a=load_admission(admission_path,admission_sha256)
    claim=parse(read(claim_path))
    need(claim['admission_sha256']==admission_sha256 and claim['slot']==SLOT,
         'worker outer claim differs')
    need(os.environ.get('E08_OWNED_PGID')==str(os.getpgrp()) and os.getpgrp()!=os.getpid(),
         'worker group ownership absent')
    startup=verify_environment(dict(a['environment'],E08_OWNED_PGID=str(os.getpgrp())),'W')
    control();need(time.monotonic_ns()<claim['work_deadline_ns'],'work deadline before driver')
    os.chdir(a['paths']['cwd'])
    # Authenticated flat finder resolves project modules; expose numeric paths only.
    sys.path[:]=[p for p in a['import_paths'] if p!=str(BASE)]+[p for p in sys.path if p not in a['import_paths'] and p!=str(BASE)]
    install_imports(a)
    # Metadata belongs to the dedicated supervision partition, not journal pool.
    part=Partition(Path(a['paths']['overhead_root']),16384)
    part.write('WORKER_READY.json',dict(schema='E15-worker-ready-v1',slot=SLOT,
        admission_sha256=admission_sha256,at_ns=time.monotonic_ns(),startup=startup),16384)
    import real_driver
    real_driver.main(a['paths']['output_root'],admission_path,admission_sha256)


def run_supervised(admission_path, admission_sha256, claim_path, group):
    poll_budgets={}
    _bind_runtime(admission_path,admission_sha256)
    claim=parse(read(claim_path));a=load_admission(admission_path,admission_sha256)
    r=a['resources'];need(os.getpgrp()==group and os.getpid()!=group,'controller group identity')
    startup=verify_environment(a['environment'],'A')
    root=Path(a['paths']['overhead_root'])
    # C has 64 KiB, W readiness has 16 KiB; A retains the remaining allocation.
    part=Partition(root,r['overhead_bytes']-81920)
    status=dict(schema='E15-observer-v1',slot=SLOT,admission_sha256=admission_sha256,
                controller_pid=os.getpid(),anchor_pid=group,startup=startup,
                started_ns=time.monotonic_ns(),phases=[],failure=None,complete=False,
                scientific_acceptance=False)
    worker_result=None;audit_result=None;peak_rss=0;sample_count=0;last_sample=None
    try:
        Path(a['paths']['output_root']).mkdir(mode=0o700,exist_ok=False)
        for phase in ('worker','audit'):
            control();need(time.monotonic_ns()<claim['work_deadline_ns'],'absolute work deadline')
            need(members(group)==sorted([group,os.getpid()]),'residual before next sequential phase')
            if phase=='audit':
                need(worker_result is not None,'audit before successful worker')
                verify_sources(a)
            env=dict(a['environment'],E08_OWNED_PGID=str(group))
            argv=command(a,phase,admission_path,admission_sha256,claim_path)
            entered=time.monotonic_ns();child=None;selector=selectors.DefaultSelector();console=bytearray()
            exited=None;pipe_open=False;truncated=False;phase_reason=None
            try:
                child=subprocess.Popen(argv,cwd=a['paths']['cwd'],env=env,stdin=subprocess.DEVNULL,
                    stdout=subprocess.PIPE,stderr=subprocess.STDOUT,close_fds=True,process_group=group)
                os.set_blocking(child.stdout.fileno(),False);selector.register(child.stdout,selectors.EVENT_READ)
                pipe_open=True
                next_sample=0;next_inventory=0
                while True:
                    poll_step(poll_budgets,'work',262144)
                    now=time.monotonic_ns();control()
                    need(now<claim['work_deadline_ns'],'fit/audit absolute work cutoff')
                    for key,_ in selector.select(r['sample_interval_seconds']):
                        raw=os.read(key.fd,4096)
                        if raw:
                            room=r['console_bytes']-len(console);console.extend(raw[:max(0,room)])
                            if len(raw)>room:truncated=True;raise RuntimeError('phase console cap')
                        else:selector.unregister(key.fileobj);pipe_open=False
                    exited=child.poll()
                    current=members(group)
                    need(group in current and os.getpid() in current and len(current)<=4,
                         'unexpected owned group membership')
                    if now>=next_sample:
                        sample=process_sample(current,r);sample_count+=1;last_sample=sample
                        peak_rss=max(peak_rss,sample['rss_bytes']);next_sample=now+int(r['sample_interval_seconds']*NS)
                    if now>=next_inventory:
                        inv=inventory(a['paths']['output_root'],r)
                        need(inv['bytes']<=r['worker_bytes'],'worker sampled byte ceiling')
                        next_inventory=now+NS
                    if exited is not None:
                        need(current==sorted([group,os.getpid()]),'descendant survives sequential phase exit')
                        if not pipe_open:break
                need(exited==0,'nonzero '+phase+' exit')
            except BaseException as exc:
                phase_reason=error_summary(exc,1024)
                raise
            finally:
                cleanup=dict(attempted=False,signals=[],unreaped=False,deadline_ns=claim['cleanup_deadline_ns'])
                if child is not None and exited is None:
                    cleanup['attempted']=True
                    try:
                        # Direct child only: C/G retain group ownership. All
                        # waits consume the original absolute cleanup interval.
                        if child.poll() is None:
                            child.terminate();cleanup['signals'].append('TERM')
                            try:
                                child.wait(timeout=max(0,min(r['term_grace_seconds'],
                                    (claim['cleanup_deadline_ns']-time.monotonic_ns())/NS)))
                            except subprocess.TimeoutExpired:
                                child.kill();cleanup['signals'].append('KILL')
                                child.wait(timeout=max(0,(claim['cleanup_deadline_ns']-time.monotonic_ns())/NS))
                    except BaseException as exc:
                        cleanup['error']=error_summary(exc,256)
                    exited=child.returncode
                    cleanup['unreaped']=exited is None
                    cleanup['descendant_clearance_not_proved']=True
                if child is not None and child.stdout is not None:child.stdout.close()
                selector.close()
                if console:part.write(phase.upper()+'_CONSOLE.log',bytes(console),r['console_bytes'])
                status['phases'].append(dict(phase=phase,argv=argv,pid=None if child is None else child.pid,
                    start_ns=entered,end_ns=time.monotonic_ns(),exit=exited,reaped=exited is not None,
                    console_bytes=len(console),console_truncated=truncated,failure=phase_reason,cleanup=cleanup))
            if phase=='worker':
                worker_result,worker_sha=check_report(Path(a['paths']['output_root'])/'WORKER_RESULT.json',
                    a['expected_reports']['worker'])
                need(worker_result.get('slot')==SLOT and worker_result.get('seed')==20114301 and
                     type(worker_result.get('numeric_exit')) is dict and
                     type(worker_result['numeric_exit'].get('exit_code')) is int and
                     worker_result['numeric_exit']['exit_code']==0 and
                     worker_result['numeric_exit'].get('reaped') is True and
                     worker_result['numeric_exit'].get('unresolved_process') is False,
                     'worker fixed slot / N exit')
                status['worker_result_sha256']=worker_sha
            else:
                audit_result,audit_sha=check_report(Path(a['paths']['output_root'])/'AUDIT_RESULT.json',
                    a['expected_reports']['audit'])
                need(audit_result.get('worker_result_sha256')==worker_sha and
                     audit_result.get('return_equality') is True,'audit input/returned result binding')
                status['audit_result_sha256']=audit_sha
        verify_sources(a);control()
        inv=inventory(a['paths']['output_root'],r)
        need(inv['bytes']<=r['worker_bytes'],'final worker byte ceiling')
        status['worker_inventory']=summary(inv);status['complete']=True
    except BaseException as exc:
        status['failure']=error_summary(exc,2048)
    status.update(ended_before_receipt_ns=time.monotonic_ns(),peak_sampled_group_rss_bytes=peak_rss,
                  sample_count=sample_count,last_sample=last_sample,
                  sampled_rss_is_not_continuous_peak=True,requires_coordinator_cleanup_observation=True)
    status['poll_events']=poll_snapshot(poll_budgets)
    part.write('OBSERVER.json',status,65536)
    return status['complete']


if __name__=='__main__':
    if len(sys.argv)!=5 or sys.argv[1]!='--worker':raise SystemExit('observer.py --worker ADMISSION SHA CLAIM')
    _worker(sys.argv[2],sys.argv[3],sys.argv[4])
