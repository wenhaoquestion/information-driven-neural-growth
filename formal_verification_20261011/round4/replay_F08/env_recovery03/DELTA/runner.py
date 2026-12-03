"""One authorized F08 recovery; explicit child map and bounded owned-process observation."""
import argparse,datetime,hashlib,json,os,signal,subprocess,time,traceback
from pathlib import Path
E=Path(__file__).resolve().parent;W=E.parent;B=W.parents[1];R=B.parent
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
    a=read(E/'ADMISSION.json');n=a['accepted_prior_seconds']+a['recovery_conservative_misc_seconds']
    n+=sum(read(p)['elapsed_seconds_including_cleanup'] for p in (E/'runs').glob('*/RECEIPT.json'))
    n+=sum(read(p)['elapsed_seconds'] for p in (E/'guards').glob('*.json'))
    n+=sum(read(p)['uncovered_driver_overhead_seconds'] for p in E.glob('DRIVER_*.json'))
    ledger=E/'review/REVIEW_COMMAND_LEDGER.jsonl'
    if ledger.exists():n+=sum(json.loads(s)['elapsed_monotonic_seconds'] for s in ledger.read_text().splitlines())
    return n
def storage_forecast(tag):
    files=[p for p in W.rglob('*') if p.is_file()];retained=max(sum(p.stat().st_size for p in files),sum(p.stat().st_blocks*512 for p in files))
    ef=[p for p in E.rglob('*') if p.is_file() and 'DELTA' not in p.relative_to(E).parts]
    recovery=max(sum(p.stat().st_size for p in ef),sum(p.stat().st_blocks*512 for p in ef))
    attempts=[read(p) for p in (E/'runs').glob('*/RECEIPT.json') if read(p)['role'] in ['diagnostic','fresh']]
    future_metadata=1024**2 if not (E/'BINDINGS.json').exists() else 0
    future_logs=(5-len(attempts))*8*1024**2
    future_other=4*1024**2;delta=recovery+future_metadata+future_logs+future_other
    forecast=retained+future_metadata+future_logs+future_other+delta+16*1024**2
    d={'tag':tag,'at_utc':now(),'retained_F08_logical_bytes':sum(p.stat().st_size for p in files),'retained_F08_allocated_bytes':sum(p.stat().st_blocks*512 for p in files),'retained_counted_once':retained,'remaining_metadata_bytes':future_metadata,'remaining_checker_log_bytes':future_logs,'future_other_metadata_temp_bytes':future_other,'new_delta_forecast_bytes':delta,'finalization_reserve_bytes':16*1024**2,'forecast_total_bytes':forecast,'limit_bytes':256*1024**2,'old_delta_or_restart_bundle_copied':False,'physical_volume_certified':False,'filesystem_limit':'Logical/file-allocation observations; APFS sharing and directory metadata unknown, reserve retained.'}
    write(E/'forecasts'/f'{tag}.json',d);assert forecast<256*1024**2,d
    return d
def prior_failure_gate():
    a=read(E/'ADMISSION.json');known=a['acknowledged_failures'];assert len(known)==2
    assert [x['sha256'] for x in known]==['0fc90029f0eef0a060b81c11221f07c60071f823d0ac0b9dd7fe2a76385670d6','5778b70a7a16718e4fee6d77a5746f1ca7a8f792026a03ea68d63817edb96029']
    assert all(sha(R/x['path'])==x['sha256'] for x in known)
    assert set(W.glob('RUNNER_FAILURE_*.json'))=={R/known[0]['path']}
    assert set((W/'env_recovery02').glob('FAILURE_*.json'))=={R/known[1]['path']}
    assert {p.name for p in (W/'env_recovery02/runs').iterdir()}=={'001_inspector','002_bind_refresh'}
    assert not list(E.glob('FAILURE_*.json')),'Unknown/new recovery driver failure'
    assert not list((W/'attempts').glob('*/RECEIPT.json')) and not list((W/'attempts/01_diagnostic').iterdir())
    for q in (E/'runs').glob('*'):
        assert (q/'RECEIPT.json').exists(),'Missing duration/receipt prohibits launch'
        x=read(q/'RECEIPT.json');assert x['success'] and x['process_reaped'] and x['group_absent'] and x['within_cap'],'Prior unsuccessful/unknown recovery execution'
    for ref in a['preserved_references']:assert sha(R/ref['path'])==ref['sha256']

def execute(run_id,command,execution_timeout,cap,role,prelaunch=None):
    """No blocking reap; unknown cleanup is retained and prohibits every later launch."""
    D=E/'runs'/run_id;assert not D.exists();D.mkdir(parents=True)
    t=time.monotonic();started=now();proc=None;code=None;usage=None;termination=None;error=None;cleanup_errors=[];reaped=False;group_absent=False;spawn_attempted=False;telemetry=[]
    policy=read(E/'ENVIRONMENT_POLICY.json');env=policy['effective_environment'];last=-15
    def reap():
        nonlocal code,usage,reaped
        if proc is not None and not reaped:
            pid,status,u=os.wait4(proc.pid,os.WNOHANG)
            if pid:
                code=os.waitstatus_to_exitcode(status);proc.returncode=code;reaped=True
                usage={'user_seconds':u.ru_utime,'system_seconds':u.ru_stime,'max_rss_bytes_macos':u.ru_maxrss}
    def absent():
        if proc is None:return False
        try:os.killpg(proc.pid,0);return False
        except ProcessLookupError:return True
    try:
        control();assert env['LEAN_NUM_THREADS']=='2' and not any(k.startswith(('DYLD_','LD_')) for k in env)
        if prelaunch:prelaunch()
        with (D/'stdout.log').open('w') as out,(D/'stderr.log').open('w') as err:
            spawn_attempted=True
            proc=subprocess.Popen(command,cwd=policy['runtime_cwd'],env=env,stdout=out,stderr=err,start_new_session=True)
            write(D/'RUNNING.json',{'pid':proc.pid,'pgid':proc.pid,'command':command,'started_utc':started,'execution_timeout':execution_timeout,'cap_including_cleanup':cap})
            while not reaped:
                reap()
                if reaped:break
                elapsed=time.monotonic()-t
                if elapsed-last>=15:telemetry.append({'elapsed_seconds':elapsed,'pid':proc.pid,'state':'not_yet_reaped','live_cpu_rss':'unavailable; final wait4 usage recorded when reaped'});last=elapsed
                control()
                if elapsed>=execution_timeout:termination='execution_timeout';break
                if sum((D/n).stat().st_size for n in ['stdout.log','stderr.log'])>=8*1024**2:termination='log_limit';break
                time.sleep(.1)
    except BaseException as x:error=repr(x)
    finally:
        if proc is not None:
            try:group_absent=absent()
            except BaseException as x:cleanup_errors.append('group_probe:'+repr(x))
            if not reaped or not group_absent:
                if reaped and termination is None:termination='remaining_owned_group'
                try:os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                except BaseException as x:cleanup_errors.append('kill_owned_group:'+repr(x))
                while time.monotonic()-t<cap-.15:
                    try:reap();group_absent=absent()
                    except BaseException as x:cleanup_errors.append('bounded_cleanup_observation:'+repr(x));break
                    if reaped and group_absent:break
                    time.sleep(.05)
        elapsed=time.monotonic()-t
        cleanup_known=proc is not None and reaped and group_absent
        d={'run_id':run_id,'role':role,'command':command,'cwd':policy['runtime_cwd'],'environment':env,'environment_policy_sha256':sha(E/'ENVIRONMENT_POLICY.json'),'started_utc':started,'finished_utc':now(),'elapsed_seconds_including_cleanup':elapsed,'execution_timeout_seconds':execution_timeout,'cap_seconds':cap,'returncode':code,'termination':termination,'error':error,'spawn_attempted':spawn_attempted,'pid':proc.pid if proc else None,'process_reaped':reaped,'group_absent':group_absent,'cleanup_known':cleanup_known,'cleanup_errors':cleanup_errors,'within_cap':elapsed<=cap,'normal_exit_zero':code==0 and termination is None and error is None,'success':code==0 and termination is None and error is None and cleanup_known and not cleanup_errors and elapsed<=cap,'final_usage':usage,'telemetry':telemetry,'supervisor_sha256':sha(Path(__file__)),'identity_after_passed':False}
        write(D/'RECEIPT.json',d);print(json.dumps({k:d[k] for k in ['run_id','returncode','success','elapsed_seconds_including_cleanup','process_reaped','group_absent']}),flush=True)
    return d

APPROVED=None
def set_approved():
    global APPROVED
    review=read(E/'review/LAUNCH_REVIEW.json');assert review['launch_clearance']
    hashes=review['approved_hashes'];assert all(sha(E/p)==h for p,h in hashes.items())
    overlay=read(E/'BINDINGS.json');old=read(W/'RUNTIME_BINDINGS.json')
    assert sha(W/'RUNTIME_BINDINGS.json')==overlay['prior_bindings_sha256']
    APPROVED={'hashes':hashes,'overlay':overlay,'base':old,'inspector':read(R/overlay['inspector_output_path']),'requested_environment':read(E/'ENVIRONMENT_POLICY.json')['effective_environment']}
    assert_approved()
def assert_approved():
    assert APPROVED is not None
    assert all(sha(E/p)==h for p,h in APPROVED['hashes'].items())
    assert sha(W/'RUNTIME_BINDINGS.json')==APPROVED['overlay']['prior_bindings_sha256']
    reuse=read(E/'ADMISSION.json')['reused_inspector']
    for name in ['output','receipt','source']:assert sha(R/reuse[name])==reuse[name+'_sha256']
    assert sha(R/APPROVED['overlay']['inspector_output_path'])==APPROVED['overlay']['inspector_output_sha256']

def guard(tag):
    control();t=time.monotonic();errors=[];base=APPROVED['base'];dest=E/'guards'/f'{tag}.json';assert not dest.exists()
    try:
        assert_approved()
        for q in base['identities']:
            p=Path(q['path']);s=p.stat()
            if (s.st_size,s.st_mtime_ns,sha(p))!=(q['bytes'],q['mtime_ns'],q['sha256']):errors.append(q['path'])
        for p in base['absent_paths']:
            if Path(p).exists():errors.append('formerly absent:'+p)
        paths=[Path(x) if Path(x).is_absolute() else Path(base['runtime_cwd'])/x for x in base['search_path']];sets={}
        for x in base['targets']:
            target=x['target'];suffix=Path(*target.split('.'));found=set()
            for root in paths:
                if (root/suffix.with_suffix('.olean')).is_file():found.add(target)
                if (root/suffix).is_dir():
                    for p in (root/suffix).rglob('*.olean'):
                        resolved=p.resolve();owner=next((q.resolve() for q in paths if resolved.is_relative_to(q.resolve())),None)
                        if owner is not None:found.add('.'.join(resolved.relative_to(owner).with_suffix('').parts))
            sets[target]=sorted(found)
            if found!={target}:errors.append('target_set:'+target)
        roots={}
        for q in APPROVED['inspector']['imported_modules']:
            name=q['module'];pkg=name.split('.')[0]
            if pkg not in roots:roots[pkg]=next((p for p in paths if (p/pkg).is_dir() or (p/(pkg+'.olean')).exists()),None)
            root=roots[pkg]
            if root is None or (root/Path(*name.split('.')).with_suffix('.olean')).resolve()!=Path(q['resolved']).resolve():errors.append('resolution:'+name)
        for d in base['pinned_dependency_repositories']:
            repo=B/'lean/.lake/packages'/d['name']
            head=subprocess.run(['git','-C',str(repo),'rev-parse','HEAD'],capture_output=True,text=True,timeout=5,check=True,env=APPROVED['requested_environment'],cwd=base['runtime_cwd']).stdout.strip()
            status=subprocess.run(['git','-C',str(repo),'status','--porcelain','--untracked-files=no'],capture_output=True,text=True,timeout=5,check=True,env=APPROVED['requested_environment'],cwd=base['runtime_cwd']).stdout.strip()
            if head!=d['pinned_revision'] or status:errors.append('dependency:'+d['name'])
        assert_approved();control()
    except BaseException as x:errors.append(repr(x))
    d={'tag':tag,'at_utc':now(),'elapsed_seconds':time.monotonic()-t,'passed':not errors,'errors':errors,'bound_files':len(base['identities']),'absences':len(base['absent_paths']),'target_sets':locals().get('sets',{}),'bindings_sha256':sha(E/'BINDINGS.json'),'prior_bindings_sha256':APPROVED['overlay']['prior_bindings_sha256']}
    write(dest,d);print(json.dumps({'guard':tag,'passed':d['passed'],'seconds':d['elapsed_seconds']}),flush=True);assert d['passed'],errors[:3]
    return d

def checker(kind,index,target,timeout,cap):
    control();prior_failure_gate();assert_approved();assert charges()+cap+65<=1800,'Insufficient guard/finalization reserve'
    storage_forecast(f'{index:02d}_before');guard(f'{index:02d}_before');assert charges()+cap+45<=1800
    expected=['Project.BirthWitness'+s for s in ['Geometry','Spectral','Model','Bounds']]
    if kind=='fresh':
        xs=[read(p) for p in sorted((E/'runs').glob('diagnostic*/RECEIPT.json'))]
        assert [x['target'] for x in xs]==expected
        assert all(x['success'] and x['normal_exit_zero'] and x['process_reaped'] and x['group_absent'] and x['within_cap'] and x['elapsed_seconds_including_cleanup']<=45 and x['identity_after_passed'] and x['bindings_sha256']==sha(E/'BINDINGS.json') and x['supervisor_sha256']==sha(Path(__file__)) for x in xs)
        assert sum(x['elapsed_seconds_including_cleanup'] for x in xs)<=180
        assert not list((E/'runs').glob('fresh*'))
    policy=read(E/'ENVIRONMENT_POLICY.json');cmd=[policy['pinned_binaries']['leanchecker'],'-v']+(['--fresh'] if kind=='fresh' else [])+[target]
    d=execute(f'{kind}{index:02d}',cmd,timeout,cap,kind,assert_approved)
    d.update({'target':target,'bindings_sha256':sha(E/'BINDINGS.json')});write(E/'runs'/d['run_id']/'RECEIPT.json',d)
    if d['cleanup_known']:
        post=guard(f'{index:02d}_after');d['identity_after_passed']=post['passed'];write(E/'runs'/d['run_id']/'RECEIPT.json',d)
    assert d['success'] and d['identity_after_passed'],'Checker failure or unknown cleanup; no next checker admitted'
    return d
def main():
    p=argparse.ArgumentParser();sp=p.add_subparsers(dest='mode',required=True)
    hp=sp.add_parser('helper');hp.add_argument('--id',required=True);hp.add_argument('--timeout',type=float,required=True);hp.add_argument('--cap',type=float,required=True);hp.add_argument('command',nargs=argparse.REMAINDER)
    sp.add_parser('diagnostics');sp.add_parser('fresh');a=p.parse_args();control()
    if a.mode=='helper':
        prior_failure_gate();assert charges()+a.cap+25<=1800
        cmd=a.command[1:] if a.command[:1]==['--'] else a.command
        d=execute(a.id,cmd,a.timeout,a.cap,'metadata');assert d['success']
    else:
        set_approved()
        if a.mode=='diagnostics':
            for i,s in enumerate(['Geometry','Spectral','Model','Bounds'],1):checker('diagnostic',i,'Project.BirthWitness'+s,38,45)
        else:checker('fresh',5,'VerifyBirthWitness',1188,1200)
if __name__=='__main__':
    t=time.monotonic();before=charges();failure=None
    try:main()
    except BaseException as x:
        failure=repr(x);write(E/f'FAILURE_{time.time_ns()}.json',{'error':failure,'traceback':traceback.format_exc(),'at_utc':now(),'no_later_launch':True});raise
    finally:
        elapsed=time.monotonic()-t;nested=charges()-before
        write(E/f'DRIVER_{time.time_ns()}.json',{'elapsed_seconds':elapsed,'nested_already_charged_seconds':nested,'uncovered_driver_overhead_seconds':max(0,elapsed-nested),'failure':failure,'startup':'Covered by retained recovery miscellaneous allowance; orchestration/reasoning unmeasured, not zero.'})
