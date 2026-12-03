"""Single-attempt sequential checker controller; immutable input identities, bounded cleanup."""
import argparse,datetime,hashlib,json,os,resource,signal,subprocess,time,traceback
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text())
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
    return h.hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2)+'\n')
def control():
    assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active'
    assert not any((R/'research/continuous_20261012'/n).exists() for n in ['STOP','STOP.json'])
def charges():
    total=read(W/'UNWRAPPED_READ_ACCOUNTING.json')['conservative_charged_seconds']
    total+=sum(read(p)['elapsed_seconds_including_reap'] for p in (W/'helpers').glob('*/RECEIPT.json'))
    total+=sum(read(p)['elapsed_seconds'] for p in (W/'guards').glob('*.json'))
    total+=sum(read(p)['elapsed_seconds_including_reap'] for p in (W/'attempts').glob('*/RECEIPT.json'))
    total+=sum(read(p)['uncovered_driver_overhead_seconds'] for p in W.glob('DRIVER_*.json'))
    ledger=W/'review/REVIEW_COMMAND_LEDGER.jsonl'
    if ledger.exists():
        for line in ledger.read_text().splitlines():
            q=json.loads(line);total+=q['elapsed_monotonic_seconds']
    return total

APPROVED=None
def freeze_approved(review):
    global APPROVED
    assert APPROVED is None
    raw=(W/'RUNTIME_BINDINGS.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==review['bindings_sha256']
    base=json.loads(raw)
    inspector_path=B/base['runtime_inspector_output']
    inspector_raw=inspector_path.read_bytes()
    assert hashlib.sha256(inspector_raw).hexdigest()==base['runtime_inspector_output_sha256']
    APPROVED={'runner_sha256':review['runner_sha256'],'bindings_sha256':review['bindings_sha256'],'base':base,'inspector':json.loads(inspector_raw),'inspector_path':inspector_path}
    assert_approved()

def assert_approved():
    assert APPROVED is not None
    assert sha(Path(__file__))==APPROVED['runner_sha256'],'Approved controller changed'
    assert sha(W/'RUNTIME_BINDINGS.json')==APPROVED['bindings_sha256'],'Approved binding document changed'
    assert sha(APPROVED['inspector_path'])==APPROVED['base']['runtime_inspector_output_sha256'],'Recorded inspector output changed'
    assert sha(W/'RuntimeInspect.lean')==APPROVED['base']['runtime_inspector_source_sha256'],'Recorded inspector source changed'

def guard(tag):
    control();dest=W/'guards'/f'{tag}.json';assert not dest.exists();t=time.monotonic();started=now();base=APPROVED['base'];errors=[]
    try:
        assert_approved()
        for q in base['identities']:
            p=Path(q['path']);s=p.stat()
            if s.st_size!=q['bytes'] or s.st_mtime_ns!=q['mtime_ns'] or sha(p)!=q['sha256']:errors.append(q['path'])
        for p in base['absent_paths']:
            if Path(p).exists():errors.append('formerly absent: '+p)
        paths=[Path(x) if Path(x).is_absolute() else Path(base['runtime_cwd'])/x for x in base['search_path']]
        # Exact source-library prefix rules, independently observed initially via Lean APIs.
        sets={}
        for target in [q['target'] for q in base['targets']]:
            found=set();suffix=Path(*target.split('.'))
            for root in paths:
                candidate=root/suffix.with_suffix('.olean')
                if candidate.is_file():found.add(target)
                directory=root/suffix
                if directory.is_dir():
                    for q in directory.rglob('*.olean'):
                        resolved=q.resolve()
                        owner=next((p.resolve() for p in paths if resolved.is_relative_to(p.resolve())),None)
                        if owner is not None:found.add('.'.join(resolved.relative_to(owner).with_suffix('').parts))
            sets[target]=sorted(found)
            if found!={target}:errors.append('target set '+target+': '+str(found))
        roots={}
        for q in APPROVED['inspector']['imported_modules']:
            module=q['module'];pkg=module.split('.')[0]
            if pkg not in roots:roots[pkg]=next((p for p in paths if (p/pkg).is_dir() or (p/(pkg+'.olean')).exists()),None)
            root=roots[pkg]
            if root is None or (root/Path(*module.split('.')).with_suffix('.olean')).resolve()!=Path(q['resolved']).resolve():errors.append('resolution '+module)
        for d in base['pinned_dependency_repositories']:
            repo=B/'lean/.lake/packages'/d['name']
            head=subprocess.run(['git','-C',str(repo),'rev-parse','HEAD'],capture_output=True,text=True,timeout=8,check=True).stdout.strip()
            status=subprocess.run(['git','-C',str(repo),'status','--porcelain','--untracked-files=no'],capture_output=True,text=True,timeout=8,check=True).stdout.strip()
            if head!=d['pinned_revision'] or status:errors.append('dependency '+d['name'])
        assert_approved()
    except BaseException as e:errors.append(repr(e))
    receipt={'tag':tag,'started_utc':started,'finished_utc':now(),'elapsed_seconds':time.monotonic()-t,'base_bindings_sha256':APPROVED['bindings_sha256'],'complete_bound_file_count':len(base['identities']),'complete_file_hash_recheck':not errors,'mtime_and_size_checked':True,'absence_paths_checked':len(base['absent_paths']),'target_sets':locals().get('sets',{}),'errors':errors}
    write(dest,receipt);print(json.dumps({'identity_guard':tag,'passed':not errors,'seconds':receipt['elapsed_seconds']}),flush=True)
    assert not errors,errors[:5]
    control();return receipt

def run(kind,index,target,execution_timeout,cap):
    control();D=W/'attempts'/f'{index:02d}_{kind}';D.mkdir(parents=True,exist_ok=False)
    assert charges()+cap+70<=1800,'Insufficient reserve for identity checks, child cleanup and finalization'
    current_bytes=sum(p.stat().st_size for p in W.rglob('*') if p.is_file())
    assert 2*current_bytes+64*1024**2<256*1024**2,'Insufficient compact-package/log/overhead reserve'
    guard(f'{index:02d}_before')
    used=charges();assert used+cap+40<=1800,(used,cap)
    if kind=='fresh':
        assert not list(W.glob('RUNNER_FAILURE_*.json')),'Prior driver failure prohibits fresh replay'
        previous=[read(p) for p in sorted((W/'attempts').glob('*diagnostic/RECEIPT.json'))]
        assert [q['target'] for q in previous]==['Project.BirthWitness'+s for s in ['Geometry','Spectral','Model','Bounds']]
        assert all(q['kind']=='diagnostic' and q['normal_exit_zero'] and q['process_reaped'] and q['within_attempt_cap'] and q['elapsed_seconds_including_reap']<=45 and q['process_group_absent_after_reap'] and q['identity_after_passed'] and q['runner_sha256']==APPROVED['runner_sha256'] and q['bindings_sha256']==APPROVED['bindings_sha256'] for q in previous)
        assert sum(q['elapsed_seconds_including_reap'] for q in previous)<=180
    base=APPROVED['base'];env=dict(os.environ)
    for name,value in base['runtime_environment'].items():
        if value is None:env.pop(name,None)
        else:env[name]=value
    assert env['LEAN_NUM_THREADS']=='2' and Path(env['LEAN_SYSROOT']).resolve()==Path(base['sysroot']).resolve()
    assert not any(os.environ.get(n) for n in ['DYLD_LIBRARY_PATH','DYLD_FALLBACK_LIBRARY_PATH','DYLD_INSERT_LIBRARIES','LD_LIBRARY_PATH','LD_PRELOAD'])
    command=[base['resolved_binaries']['leanchecker'],'-v']+(['--fresh'] if kind=='fresh' else [])+[target]
    t=time.monotonic();started=now();proc=None;code=None;termination=None;usage=None;exception=None;group_absent=False;telemetry=[]
    # wait4 reports exact owned child's exit, CPU and RSS; no semantic checker modifications.
    try:
        with (D/'stdout.log').open('w') as out,(D/'stderr.log').open('w') as err:
            assert_approved();control()
            proc=subprocess.Popen(command,cwd=base['runtime_cwd'],env=env,stdout=out,stderr=err,start_new_session=True)
            write(D/'RUNNING.json',{'pid':proc.pid,'pgid':proc.pid,'started_utc':started,'command':command,'execution_timeout':execution_timeout,'hard_cap_including_cleanup':cap})
            last=-60
            while code is None:
                pid,status,rusage=os.wait4(proc.pid,os.WNOHANG)
                if pid:
                    code=os.waitstatus_to_exitcode(status);proc.returncode=code;usage={'user_seconds':rusage.ru_utime,'system_seconds':rusage.ru_stime,'max_rss_bytes_macos':rusage.ru_maxrss};break
                elapsed=time.monotonic()-t
                if elapsed-last>=15:telemetry.append({'elapsed_seconds':elapsed,'owner_pid':proc.pid,'state':'not_yet_reaped','cpu_rss_live':'unavailable_without_extra_process-inspection; final wait4 usage will be recorded'});last=elapsed
                if any((R/'research/continuous_20261012'/n).exists() for n in ['STOP','STOP.json']):termination='STOP'
                elif (D/'stdout.log').stat().st_size+(D/'stderr.log').stat().st_size>8*1024**2:termination='log_storage_limit'
                elif elapsed>=execution_timeout:termination='execution_timeout'
                if termination:
                    try:os.killpg(proc.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                    pid,status,rusage=os.wait4(proc.pid,0);code=os.waitstatus_to_exitcode(status);proc.returncode=code;usage={'user_seconds':rusage.ru_utime,'system_seconds':rusage.ru_stime,'max_rss_bytes_macos':rusage.ru_maxrss};break
                time.sleep(.1)
    except BaseException as e:exception=repr(e)
    finally:
        if proc is not None and proc.returncode is None:
            try:os.killpg(proc.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            try:
                pid,status,rusage=os.wait4(proc.pid,0);code=os.waitstatus_to_exitcode(status);proc.returncode=code;usage={'user_seconds':rusage.ru_utime,'system_seconds':rusage.ru_stime,'max_rss_bytes_macos':rusage.ru_maxrss}
            except ChildProcessError:pass
        if proc is not None:
            try:os.killpg(proc.pid,0)
            except ProcessLookupError:group_absent=True
            except PermissionError:group_absent=False
            if not group_absent:
                termination=termination or 'remaining_process_group'
                try:os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                end=t+cap-0.5
                while time.monotonic()<end:
                    try:os.killpg(proc.pid,0)
                    except ProcessLookupError:group_absent=True;break
                    time.sleep(.05)
        elapsed=time.monotonic()-t
        receipt={'kind':kind,'target':target,'command':command,'cwd':base['runtime_cwd'],'environment':base['runtime_environment'],'started_utc':started,'finished_utc':now(),'elapsed_seconds_including_reap':elapsed,'execution_timeout_seconds':execution_timeout,'cap_seconds_including_cleanup':cap,'returncode':code,'termination':termination,'exception':exception,'normal_exit_zero':code==0 and termination is None and exception is None,'process_reaped':proc is not None and proc.returncode is not None,'process_group_absent_after_reap':group_absent,'within_attempt_cap':elapsed<=cap,'final_owned_process_usage':usage,'elapsed_telemetry':telemetry,'bindings_sha256':sha(W/'RUNTIME_BINDINGS.json'),'runner_sha256':sha(Path(__file__)),'identity_after_passed':False}
        write(D/'RECEIPT.json',receipt);print(json.dumps({k:receipt[k] for k in ['kind','target','returncode','normal_exit_zero','elapsed_seconds_including_reap','process_group_absent_after_reap']}),flush=True)
    post=guard(f'{index:02d}_after');receipt['identity_after_passed']=post['complete_file_hash_recheck'];write(D/'RECEIPT.json',receipt)
    assert receipt['normal_exit_zero'] and receipt['process_reaped'] and group_absent and elapsed<=cap,'Checker failed or limit exceeded; no retry or next checker admitted.'
    return receipt

def main():
    p=argparse.ArgumentParser();p.add_argument('--diagnostics',action='store_true');p.add_argument('--fresh',action='store_true');a=p.parse_args();assert a.diagnostics!=a.fresh
    control();review=read(W/'review/LAUNCH_REVIEW.json');assert review['launch_clearance'];assert review['runner_sha256']==sha(Path(__file__)) and review['bindings_sha256']==sha(W/'RUNTIME_BINDINGS.json')
    freeze_approved(review)
    if a.diagnostics:
        for i,s in enumerate(['Geometry','Spectral','Model','Bounds'],1):run('diagnostic',i,'Project.BirthWitness'+s,38,45)
    else:run('fresh',5,'VerifyBirthWitness',1188,1200)
if __name__=='__main__':
    driver_start=time.monotonic();before_nested=charges();failure=None
    try:main()
    except BaseException as e:
        failure=repr(e)
        write(W/('RUNNER_FAILURE_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S')+'.json'),{'error':repr(e),'traceback':traceback.format_exc(),'at_utc':now(),'no_further_checker_admitted':True})
        raise
    finally:
        elapsed=time.monotonic()-driver_start;nested=charges()-before_nested
        write(W/('DRIVER_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S')+'.json'),{'elapsed_seconds':elapsed,'already_charged_nested_seconds':nested,'uncovered_driver_overhead_seconds':max(0,elapsed-nested),'failure':failure,'interpreter_startup':'Not separately measured; conservative miscellaneous command allowance remains charged.'})
