"""E15 C/G/A coordinator. G remains unreaped until the final owned-group signal.

All deadlines descend from O's admitted lease-start clock. This process does
not extend the budget when startup, fit, audit, writes, or cleanup fails.
"""
from pathlib import Path
import os
import selectors
import signal
import sys
import threading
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
        raise RuntimeError('fixed E16 bootstrap grant path')
    raw=checked_read(admission_path,16384)
    if type(admission_sha256) is not str or hashlib.sha256(raw).hexdigest()!=admission_sha256:
        raise RuntimeError('bootstrap admission hash differs')
    admission=parse(raw)
    if (set(admission)!={'schema','decision','task','slot','spec','review','entry_approval','coordinator_acceptance'}
            or admission.get('schema')!='E15-runtime-admission-v1'
            or admission.get('decision')!='approved_once'
            or admission.get('task')!='R04-E16-BOUNDED-IO-SCREENED01'
            or admission.get('slot')!='FAIR01/main/20114300/screened/attempt01'
            or type(admission.get('spec')) is not dict
            or set(admission['spec'])!={'path','sha256'}
            or admission['spec']['path']!=str(base/'admissions/RUNTIME_SPEC.json')):
        raise RuntimeError('exact E16 bootstrap admission/spec identity')
    spec_raw=checked_read(admission['spec']['path'],131072)
    if hashlib.sha256(spec_raw).hexdigest()!=admission['spec']['sha256']:
        raise RuntimeError('bootstrap spec hash differs')
    spec=parse(spec_raw)
    if (spec.get('schema')!='E15-runtime-spec-v1'
            or spec.get('task')!='R04-E16-BOUNDED-IO-SCREENED01'
            or spec.get('slot')!='FAIR01/main/20114300/screened/attempt01'):
        raise RuntimeError('exact E16 bootstrap spec identity')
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
    for name in ('NS','SLOT','Partition','control','inventory','load_admission','members','need',
                 'parse','read','summary','verify_sources','check_report','error_summary','poll_step','poll_snapshot'):
        globals()[name]=getattr(rc,name)
    globals()['verify_environment']=sys.modules['startup_env'].verify_environment
    return rc


def poll(pid, previous):
    if pid is None or previous is not None:return previous
    found,status=os.waitpid(pid,os.WNOHANG)
    return os.waitstatus_to_exitcode(status) if found else None


def guardian(readfd,statusfd,claim,r,environment):
    poll_budgets={}
    os.setpgid(0,0);verify_environment(environment,'G')
    for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP):signal.signal(sig,signal.SIG_IGN)
    os.set_blocking(readfd,False);selector=selectors.DefaultSelector()
    selector.register(readfd,selectors.EVENT_READ);os.write(statusfd,b'READY\n')
    cleanup_at=None
    while True:
        try:poll_step(poll_budgets,'guardian',262144)
        except BaseException:
            os.killpg(os.getpgrp(),signal.SIGKILL)
            raise
        now=time.monotonic_ns()
        if now>=claim['work_deadline_ns'] and cleanup_at is None:cleanup_at=now
        for _,_ in selector.select(r['sample_interval_seconds']):
            command=os.read(readfd,64)
            if command==b'R' and members(os.getpgrp())==[os.getpid()]:os._exit(0)
            if cleanup_at is None:cleanup_at=time.monotonic_ns()
        if cleanup_at is not None:
            os.killpg(os.getpgrp(),signal.SIGTERM)
            if time.monotonic_ns()>=min(cleanup_at+int(r['term_grace_seconds']*NS),claim['cleanup_deadline_ns']):
                os.killpg(os.getpgrp(),signal.SIGKILL)


def coordinator_launch(admission_path,admission_sha256,claim_path):
    poll_budgets={}
    entered=time.monotonic_ns();_bind_runtime(admission_path,admission_sha256)
    a=load_admission(admission_path,admission_sha256)
    r=a['resources'];claim=parse(read(claim_path))
    need(claim['slot']==SLOT and claim['admission_sha256']==admission_sha256,'outer claim binding')
    need(sys.platform=='darwin' and threading.active_count()==1 and
         not any(n=='numpy' or n.startswith('numpy.') for n in sys.modules),'single-threaded clean fork runtime')
    need(os.getppid()==claim['outer_pid'] and os.getsid(0)==os.getpid(), 'C outer parent/session differs')
    startup=verify_environment(a['environment'],'C')
    overhead=Path(a['paths']['overhead_root']);overhead.mkdir(mode=0o700,exist_ok=False)
    part=Partition(overhead,65536)
    part.write('COORDINATOR_READY.json',dict(schema='E15-coordinator-ready-v1',slot=SLOT,
        coordinator_pid=os.getpid(),admission_sha256=admission_sha256,at_ns=entered,startup=startup),8192)
    g=c=None;gexit=cexit=None;failure=None;clear=False;console=bytearray();truncated=False
    life_r=life_w=status_r=status_w=console_r=console_w=None
    selector=selectors.DefaultSelector();seen=set();interrupted=[None];previous={};signals=[]
    try:
        for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):
            previous[sig]=signal.signal(sig,lambda n,f:interrupted.__setitem__(0,n))
        life_r,life_w=os.pipe();status_r,status_w=os.pipe()
        g=os.fork()
        if g==0:
            os.close(life_w);os.close(status_r)
            try:guardian(life_r,status_w,claim,r,a['environment'])
            finally:os._exit(125)
        os.close(life_r);life_r=None;os.close(status_w);status_w=None
        os.set_blocking(status_r,False);selector.register(status_r,selectors.EVENT_READ,'guardian')
        ready=b'';ready_deadline=min(claim['work_deadline_ns'],time.monotonic_ns()+int(r['startup_seconds']*NS))
        while b'\n' not in ready:
            poll_step(poll_budgets,'startup',8192)
            control();need(interrupted[0] is None and time.monotonic_ns()<ready_deadline,'guardian readiness cutoff')
            for key,_ in selector.select(r['sample_interval_seconds']):
                raw=os.read(key.fd,64);need(bool(raw),'guardian died before ready');ready+=raw
                need(len(ready)<=64,'guardian readiness overflow')
        need(ready==b'READY\n' and os.getpgid(g)==g and os.getsid(g)==os.getsid(0),'guardian identity')
        console_r,console_w=os.pipe();parent=os.getpid();c=os.fork()
        if c==0:
            os.close(life_w);os.close(status_r);os.close(console_r)
            if os.getppid()!=parent:os._exit(126)
            os.setpgid(0,g)
            if os.getppid()!=parent:os._exit(126)
            for sig in previous:signal.signal(sig,signal.SIG_DFL)
            os.dup2(console_w,1);os.dup2(console_w,2);os.close(console_w)
            try:
                # Finder is already authenticated and installed before this fork.
                sys.path.insert(0,str(BASE))
                from observer import run_supervised
                success=run_supervised(admission_path,admission_sha256,claim_path,g)
                os._exit(0 if success else 1)
            except BaseException as exc:
                os.write(2,(error_summary(exc,2048)+'\n').encode());os._exit(1)
        os.close(console_w);console_w=None
        os.set_blocking(console_r,False);selector.register(console_r,selectors.EVENT_READ,'console');pipe_open=True
        while True:
            poll_step(poll_budgets,'work',262144)
            control();need(os.getppid()==claim['outer_pid'],'outer lifeline parent disappeared')
            need(interrupted[0] is None,'coordinator interruption')
            need(time.monotonic_ns()<claim['work_deadline_ns'],'coordinator absolute work cutoff')
            current=members(g);seen.update(current)
            need(g in current and len(current)<=4,'owned group membership')
            for key,_ in selector.select(r['sample_interval_seconds']):
                raw=os.read(key.fd,4096)
                need(key.data!='guardian','guardian died or unexpected message')
                if raw:
                    room=min(r['console_bytes'],8192)-len(console);console.extend(raw[:max(0,room)])
                    if len(raw)>room:truncated=True;raise RuntimeError('controller console ceiling')
                else:selector.unregister(key.fd);pipe_open=False
            cexit=poll(c,cexit)
            if cexit is not None and not pipe_open:
                need(members(g)==[g],'descendant survives controller exit')
                clear=True;need(cexit==0,'nonzero controller exit');break
    except BaseException as exc:
        failure=error_summary(exc,2048)
    finally:
        if g is not None:
            # G is the live or unreaped process-group identity anchor.
            try:
                if failure is not None:
                    if life_w is not None:os.write(life_w,b'K')
                    os.killpg(g,signal.SIGTERM);signals.append(dict(signal='TERM',at_ns=time.monotonic_ns()))
                kill_at=min(time.monotonic_ns()+int(r['term_grace_seconds']*NS),claim['cleanup_deadline_ns'])
                killed=False
                while time.monotonic_ns()<claim['cleanup_deadline_ns']:
                    poll_step(poll_budgets,'cleanup_1',8192)
                    cexit=poll(c,cexit);current=members(g);seen.update(current)
                    if set(current).issubset({g}) and (c is None or cexit is not None):clear=True;break
                    if not killed and time.monotonic_ns()>=kill_at:
                        os.killpg(g,signal.SIGKILL);killed=True
                        signals.append(dict(signal='KILL',at_ns=time.monotonic_ns()))
                    time.sleep(r['sample_interval_seconds'])
                if not clear:
                    os.killpg(g,signal.SIGKILL);failure=(failure or '')+'; group clearance unknown'
                if clear and life_w is not None:
                    try:os.write(life_w,b'R')
                    except BrokenPipeError:pass
                # No group signal/census after G is reaped.
                while time.monotonic_ns()<claim['cleanup_deadline_ns']:
                    poll_step(poll_budgets,'cleanup_2',8192)
                    cexit=poll(c,cexit);gexit=poll(g,gexit)
                    if gexit is not None and (c is None or cexit is not None):break
                    time.sleep(r['sample_interval_seconds'])
            except BaseException as exc:
                failure=(failure or '')+'; cleanup '+error_summary(exc,256)
                if gexit is None:
                    try:os.killpg(g,signal.SIGKILL)
                    except ProcessLookupError:pass
                    while time.monotonic_ns()<claim['cleanup_deadline_ns']:
                        try:poll_step(poll_budgets,'cleanup_3',8192)
                        except BaseException as loop_exc:
                            failure=(failure or '')+'; cleanup iteration ceiling: '+error_summary(loop_exc,128)
                            break
                        cexit=poll(c,cexit);gexit=poll(g,gexit)
                        if gexit is not None and (c is None or cexit is not None):break
                        time.sleep(r['sample_interval_seconds'])
        for fd in (life_r,life_w,status_r,status_w,console_r,console_w):
            if fd is not None:
                try:os.close(fd)
                except OSError:pass
        selector.close()
        for sig,handler in previous.items():signal.signal(sig,handler)
    observed_end=time.monotonic_ns()
    if gexit is None or (c is not None and cexit is None):failure=(failure or '')+'; direct child reap unknown'
    if observed_end>claim['cleanup_deadline_ns']:failure=(failure or '')+'; cleanup deadline exceeded'
    observer=None;worker_inv=None;audit_hash=None
    if failure is None:
        try:
            observer=parse(read(overhead/'OBSERVER.json'))
            need(observer['complete'] is True and observer['controller_pid']==c and observer['anchor_pid']==g and
                 observer['admission_sha256']==admission_sha256,'controller receipt binding')
            _,audit_hash=check_report(Path(a['paths']['output_root'])/'AUDIT_RESULT.json',a['expected_reports']['audit'])
            need(observer['audit_result_sha256']==audit_hash,'audit receipt hash differs')
            verify_sources(a);control();worker_inv=inventory(a['paths']['output_root'],r)
            need(worker_inv['bytes']<=r['worker_bytes'],'worker final byte ceiling')
        except BaseException as exc:failure=error_summary(exc,2048)
    if console:part.write('CONTROLLER_CONSOLE.log',bytes(console),8192)
    complete=failure is None and clear and gexit==0 and cexit==0
    terminal=dict(schema='E15-coordinator-terminal-v1',slot=SLOT,admission_sha256=admission_sha256,
        coordinator_pid=os.getpid(),anchor_pid=g,controller_pid=c,controller_exit=cexit,guardian_exit=gexit,
        started_ns=entered,observed_end_ns=observed_end,receipt_prewrite_ns=time.monotonic_ns(),
        owned_group_clear=clear,observed_group_pids=sorted(seen),signals=signals,
        unknown_residual=not(clear and gexit is not None and (c is None or cexit is not None)),
        failure=failure,console_truncated=truncated,complete=complete,poll_events=poll_snapshot(poll_budgets),
        audit_result_sha256=audit_hash,worker_inventory=None if worker_inv is None else summary(worker_inv),
        scientific_acceptance=False)
    part.write('COORDINATOR_TERMINAL.json',terminal,32768)
    need(inventory(overhead,r)['bytes']<=r['overhead_bytes'],'final supervision ceiling')
    return 0 if complete else 1


if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit('launcher.py ADMISSION SHA CLAIM')
    raise SystemExit(coordinator_launch(sys.argv[1],sys.argv[2],sys.argv[3]))
