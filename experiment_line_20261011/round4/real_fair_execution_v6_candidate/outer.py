"""E15 external O: stopped session anchor, NOTE_EXIT, EOF, census, then reap.

Only cooperative pinned descendants are covered. Unknown cleanup is retained
as failure; no process-identity claim is inferred after the anchor is reaped.
"""
from pathlib import Path
import hashlib
import json
import os
import select
import signal
import stat
import sys
import time
import types

BASE=Path(__file__).absolute().parent
ROOT=BASE/'outer_runs/FAIR01_main_20114300_candidate_attempt01'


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
            or admission.get('task')!='R04-E19-CANDIDATE-INTEGRATION01'
            or admission.get('slot')!='FAIR01/main/20114300/candidate/attempt01'
            or type(admission.get('spec')) is not dict
            or set(admission['spec'])!={'path','sha256'}
            or admission['spec']['path']!=str(base/'admissions/RUNTIME_SPEC.json')):
        raise RuntimeError('exact E19 bootstrap admission/spec identity')
    spec_raw=checked_read(admission['spec']['path'],131072)
    if hashlib.sha256(spec_raw).hexdigest()!=admission['spec']['sha256']:
        raise RuntimeError('bootstrap spec hash differs')
    spec=parse(spec_raw)
    if (spec.get('schema')!='E15-runtime-spec-v1'
            or spec.get('task')!='R04-E19-CANDIDATE-INTEGRATION01'
            or spec.get('slot')!='FAIR01/main/20114300/candidate/attempt01'):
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


def run(admission_path,admission_sha256):
    entered=time.monotonic_ns()
    # This fixed leaf is the permanent first launch consumption, even when the
    # admission/bootstrap fails. Never delete, resume, replace, or choose a suffix.
    current=Path(ROOT.anchor)
    for component in ROOT.parent.parts[1:]:
        current/=component
        if current.is_symlink() or not current.is_dir():raise RuntimeError('outer ancestor absent/linked')
    ROOT.mkdir(mode=0o700,exist_ok=False)
    raw=(json.dumps(dict(schema='E15-launch-consumption-v1',slot='FAIR01/main/20114300/candidate/attempt01',
        outer_pid=os.getpid(),admission_sha256=admission_sha256,entered_ns=entered,
        consumed=True,never_retry=True),sort_keys=True)+'\n').encode()
    if len(raw)>4096:raise RuntimeError('outer claim byte envelope')
    fd=os.open(ROOT/'CLAIM.json',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try:
        view=memoryview(raw)
        while view:
            n=os.write(fd,view)
            if n<=0:raise RuntimeError('claim short write')
            view=view[n:]
        os.fsync(fd)
    finally:os.close(fd)
    fd=os.open(ROOT,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)
    # Bootstrap failure still leaves a durable consumed claim. The lease records
    # no closure evidence and must remain in target_failed_unknown.
    rc=bootstrap_runtime(admission_path,admission_sha256)
    poll_budgets={}
    part=rc.Partition(ROOT,65536);part.debited=len(raw)
    pid=None;reaped=False;exit_code=None;exit_seen=False;session_clear=False
    readfd=writefd=None;queue=None;pipe_open=False;failure=None;console=bytearray();truncated=False
    previous={};interrupted=[None];seen=set();events=[];signals=[];peak_rss=0;sample_count=0;last_sample=None
    a=None;r=None;lease_record=None;terminal=None;audit_sha=None;start=entered
    deadline=entered+900*rc.NS;cleanup_deadline=deadline-rc.NS
    try:
        a=rc.load_admission(admission_path,admission_sha256);r=a['resources']
        from startup_env import verify_environment
        startup=verify_environment(a['environment'],'O')
        rc.need(a['paths']['outer_root']==str(ROOT),'fixed outer root differs')
        lease_record=rc.lease(a,admission_path,admission_sha256)
        start=lease_record['start_monotonic_ns'];deadline=start+int(r['outer_seconds']*rc.NS)
        work_deadline=start+int(r['work_seconds']*rc.NS)
        cleanup_deadline=work_deadline+int(r['cleanup_seconds']*rc.NS)
        part.limit=r['outer_bytes']
        rc.need(time.monotonic_ns()<work_deadline,'startup exceeded work budget')
        disk=os.statvfs(BASE)
        rc.need(disk.f_bavail*disk.f_frsize>=r['min_free_bytes'],'admitted free-space feasibility')
        before=rc.inventory(BASE,r)
        rc.need(before['bytes']+r['worker_bytes']+r['overhead_bytes']+r['outer_bytes']+
                r['failure_reserve_bytes']<=r['artifact_bytes'],'batch bytes plus runtime partitions exceed cap')
        runtime_claim=dict(schema='E15-outer-runtime-claim-v1',slot=rc.SLOT,
            admission_sha256=admission_sha256,outer_pid=os.getpid(),lease_id=lease_record['id'],
            lease_start_ns=start,outer_entered_ns=entered,work_deadline_ns=work_deadline,
            cleanup_deadline_ns=cleanup_deadline,outer_deadline_ns=deadline,startup=startup,
            batch_before=rc.summary(before),consumed=True)
        claim_path=ROOT/'RUNTIME_CLAIM.json';part.write(claim_path.name,runtime_claim,16384)
        argv=rc.command(a,'coordinator',admission_path,admission_sha256,claim_path)
        for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):
            previous[sig]=signal.signal(sig,lambda n,f:interrupted.__setitem__(0,n))
        readfd,writefd=os.pipe();os.set_blocking(readfd,False);pipe_open=True
        pid=os.fork()
        if pid==0:
            try:
                os.close(readfd);os.setsid()
                for sig in previous:signal.signal(sig,signal.SIG_DFL)
                null=os.open('/dev/null',os.O_RDONLY);os.dup2(null,0);os.close(null)
                os.dup2(writefd,1);os.dup2(writefd,2);os.close(writefd)
                os.chdir(a['paths']['cwd']);os.kill(os.getpid(),signal.SIGSTOP)
                os.execve(argv[0],argv,a['environment'])
            except BaseException:os._exit(126)
        os.close(writefd);writefd=None
        stop_deadline=min(work_deadline,time.monotonic_ns()+int(r['startup_seconds']*rc.NS));stopped=False
        while time.monotonic_ns()<stop_deadline:
            rc.poll_step(poll_budgets,'startup',8192)
            found,status=os.waitpid(pid,os.WNOHANG|os.WUNTRACED)
            if found:
                if os.WIFSTOPPED(status) and os.WSTOPSIG(status)==signal.SIGSTOP:stopped=True;break
                if os.WIFEXITED(status) or os.WIFSIGNALED(status):
                    reaped=True;exit_code=os.waitstatus_to_exitcode(status)
                    raise RuntimeError('C exited before stopped-session handshake')
                raise RuntimeError('unexpected stop; C remains unreaped')
            rc.control();rc.need(interrupted[0] is None,'outer signal during handshake');time.sleep(.01)
        rc.need(stopped and os.getsid(pid)==pid and os.getpgid(pid)==pid,'C stopped session identity')
        queue=select.kqueue();event=select.kevent(pid,filter=select.KQ_FILTER_PROC,
            flags=select.KQ_EV_ADD|select.KQ_EV_ENABLE,fflags=select.KQ_NOTE_EXIT)
        queue.control([event],0,0);os.kill(pid,signal.SIGCONT)
        events.append(dict(event='NOTE_EXIT_registered_before_continue',pid=pid,at_ns=time.monotonic_ns()))
        term_at=None;killed=False;next_sample=0
        # C's cleanup endpoint is followed by the shared receipt reserve. O may
        # use part of that reserve only for final observation/reap, never work.
        reap_deadline=deadline-int(max(1,r['receipt_seconds']/2)*rc.NS)
        while time.monotonic_ns()<reap_deadline:
            rc.poll_step(poll_budgets,'work',262144)
            now=time.monotonic_ns()
            try:rc.control()
            except BaseException as exc:failure=failure or rc.error_summary(exc,2048)
            if interrupted[0] is not None:failure=failure or 'outer interruption'
            if now>=work_deadline:failure=failure or 'absolute work cutoff'
            if failure is not None and term_at is None and not exit_seen:
                os.kill(pid,signal.SIGTERM);term_at=now;signals.append(dict(signal='TERM',at_ns=now))
            if term_at is not None and now>=cleanup_deadline and not killed and not exit_seen:
                os.kill(pid,signal.SIGKILL);killed=True;signals.append(dict(signal='KILL',at_ns=now))
            if not exit_seen:
                for e in queue.control(None,1,0):
                    rc.need(e.ident==pid and e.filter==select.KQ_FILTER_PROC and e.fflags&select.KQ_NOTE_EXIT,
                            'unexpected child process event')
                    exit_seen=True;events.append(dict(event='C_NOTE_EXIT',at_ns=time.monotonic_ns()))
            if pipe_open:
                try:chunk=os.read(readfd,4096)
                except BlockingIOError:chunk=None
                if chunk==b'':pipe_open=False
                elif chunk:
                    room=r['console_bytes']-len(console);console.extend(chunk[:max(0,room)])
                    if len(chunk)>room:truncated=True;failure=failure or 'C console cap'
            current=rc.members(pid,session=True);seen.update(current)
            rc.need(len(current)<=r['max_session_processes'],'unexpected session membership count')
            if now>=next_sample and not exit_seen:
                sample=rc.process_sample(current+[os.getpid()],r);sample_count+=1;last_sample=sample
                peak_rss=max(peak_rss,sample['rss_bytes']);next_sample=now+int(r['sample_interval_seconds']*rc.NS)
            if exit_seen and set(current).issubset({pid}) and not pipe_open:
                if set(rc.members(pid,session=True)).issubset({pid}):session_clear=True;break
            time.sleep(r['sample_interval_seconds'])
        rc.need(exit_seen and session_clear,'unknown C exit/session clearance at external cutoff')
        found,status=os.waitpid(pid,os.WNOHANG);rc.need(found==pid,'exit event without available reap')
        reaped=True;exit_code=os.waitstatus_to_exitcode(status)
        rc.need(exit_code==0,'nonzero coordinator exit')
        terminal=rc.parse(rc.read(Path(a['paths']['overhead_root'])/'COORDINATOR_TERMINAL.json'))
        rc.need(terminal['coordinator_pid']==pid and terminal['admission_sha256']==admission_sha256 and
            terminal['complete'] is True and terminal['owned_group_clear'] is True and
            terminal['unknown_residual'] is False and terminal['controller_exit']==0 and terminal['guardian_exit']==0,
            'coordinator final identity/closure differs')
        audit,audit_sha=rc.check_report(Path(a['paths']['output_root'])/'AUDIT_RESULT.json',a['expected_reports']['audit'])
        rc.need(terminal['audit_result_sha256']==audit_sha and audit['return_equality'] is True,'audit final hash/equality differs')
        rc.verify_sources(a);rc.control()
    except BaseException as exc:
        failure=failure or rc.error_summary(exc,2048)
    finally:
        if pid is not None and not reaped:
            # Killing C closes its unique G lifeline. No PID/PGID-scoped work
            # after reaping C. G owns descendant TERM/KILL and C owns direct reap.
            try:
                os.kill(pid,signal.SIGKILL);signals.append(dict(signal='KILL_exception',at_ns=time.monotonic_ns()))
                until=deadline-int(max(1,(r or {}).get('receipt_seconds',2)/2)*rc.NS)
                while time.monotonic_ns()<until:
                    rc.poll_step(poll_budgets,'cleanup',8192)
                    current=rc.members(pid,session=True);seen.update(current)
                    if set(current).issubset({pid}):
                        found,status=os.waitpid(pid,os.WNOHANG)
                        if found:reaped=True;exit_code=os.waitstatus_to_exitcode(status);session_clear=True;break
                    time.sleep(.02)
            except BaseException as exc:failure=(failure or '')+'; unknown cleanup: '+rc.error_summary(exc,256)
        if queue is not None:queue.close()
        for fd in (readfd,writefd):
            if fd is not None:os.close(fd)
        for sig,handler in previous.items():signal.signal(sig,handler)
    if console:part.write('CONSOLE.log',bytes(console),(r or {}).get('console_bytes',65536))
    unknown=pid is not None and not(reaped and session_clear)
    final_inventory=None
    if a is not None:
        try:
            final_inventory=rc.inventory(BASE,r)
            rc.need(final_inventory['bytes']+r['failure_reserve_bytes']<=r['artifact_bytes'],'batch final bytes ceiling')
        except BaseException as exc:failure=(failure or '')+'; final inventory '+rc.error_summary(exc,256)
    prewrite=time.monotonic_ns()
    complete=failure is None and reaped and exit_code==0 and session_clear and exit_seen and prewrite<=deadline
    receipt=dict(schema='E15-outer-receipt-v1',slot=rc.SLOT,admission_sha256=admission_sha256,
        lease_id=None if lease_record is None else lease_record['id'],outer_pid=os.getpid(),coordinator_pid=pid,
        coordinator_exit=exit_code,direct_child_reaped=reaped,exit_notification_seen=exit_seen,
        session_clear_before_reap=session_clear,unknown_residual=unknown,observed_session_pids=sorted(seen),poll_events=rc.poll_snapshot(poll_budgets),
        lease_start_ns=start,outer_entered_ns=entered,receipt_prewrite_ns=prewrite,
        complete_before_receipt=complete,failure=failure,events=events,signals=signals,
        peak_sampled_session_and_outer_rss_bytes=peak_rss,sample_count=sample_count,last_sample=last_sample,
        sampled_rss_is_not_continuous_peak=True,audit_result_sha256=audit_sha,
        batch_before_receipt=None if final_inventory is None else rc.summary(final_inventory),
        console_truncated=truncated,scientific_acceptance=False,validated_trial_roots=[])
    receipt_sha=part.write('RECEIPT.json',receipt,32768)
    end=time.monotonic_ns();complete=complete and end<=deadline
    output=rc.canonical(dict(schema='E15-postwrite-summary-v1',slot=rc.SLOT,lease_id=receipt['lease_id'],
        receipt_sha256=receipt_sha,complete=complete,postwrite_ns=end,total_seconds=(end-start)/rc.NS,
        outer_entry_seconds=(end-entered)/rc.NS,direct_child_reaped=reaped,session_clear=session_clear,
        unknown_residual=unknown,outer_debited_bytes=part.debited,scientific_acceptance=False))
    rc.need(len(output)<=4096,'summary bound')
    # Receipt timestamp precedes stdout delivery; the external lease records
    # the latter too. Bounded nonblocking delivery cannot stall past the cap.
    os.set_blocking(1,False);view=memoryview(output)
    while view:
        rc.poll_step(poll_budgets,'summary',8192)
        rc.need(time.monotonic_ns()<deadline,'summary delivery deadline')
        try:n=os.write(1,view)
        except BlockingIOError:
            select.select([], [1], [], min(.02,max(0,(deadline-time.monotonic_ns())/rc.NS)))
            continue
        rc.need(n>0,'summary short write');view=view[n:]
    return 0 if complete and time.monotonic_ns()<=deadline else 1


if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('outer.py ADMISSION SHA')
    raise SystemExit(run(sys.argv[1],sys.argv[2]))
