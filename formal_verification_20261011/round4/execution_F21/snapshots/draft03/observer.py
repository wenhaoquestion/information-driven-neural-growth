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
sys.path.insert(0,str(BASE))
from runtime_contract import (NS, SLOT, Partition, canonical, command, control, digest,
    inventory, load_admission, members, need, parse, process_sample, read, summary,
    verify_sources, check_report)
from startup_env import verify_environment


def install_imports(a):
    p=BASE/'verified_imports.py'
    need(digest(p)==a['source_files'].get(str(p)), 'import guard source unbound')
    import types
    raw=read(p)
    need(hashlib.sha256(raw).hexdigest()==a['source_files'][str(p)], 'import guard changed')
    module=types.ModuleType('verified_imports');module.__file__=str(p);module.__package__=''
    sys.modules['verified_imports']=module
    exec(compile(raw,str(p),'exec'),module.__dict__)
    module.install(a['source_files'])


def _worker(admission_path, admission_sha256, claim_path):
    a=load_admission(admission_path,admission_sha256)
    claim=parse(read(claim_path))
    need(claim['admission_sha256']==admission_sha256 and claim['slot']==SLOT,
         'worker outer claim differs')
    need(os.environ.get('E08_OWNED_PGID')==str(os.getpgrp()) and os.getpgrp()!=os.getpid(),
         'worker group ownership absent')
    startup=verify_environment(dict(a['environment'],E08_OWNED_PGID=str(os.getpgrp())),'W')
    control();need(time.monotonic_ns()<claim['work_deadline_ns'],'work deadline before driver')
    os.chdir(a['paths']['cwd'])
    sys.path[:]=a['import_paths']+[p for p in sys.path if p not in a['import_paths'] and p!=str(BASE)]
    install_imports(a)
    # Metadata belongs to the dedicated supervision partition, not journal pool.
    part=Partition(Path(a['paths']['overhead_root']),16384)
    part.write('WORKER_READY.json',dict(schema='E15-worker-ready-v1',slot=SLOT,
        admission_sha256=admission_sha256,at_ns=time.monotonic_ns(),startup=startup),16384)
    import real_driver
    real_driver.main(a['paths']['output_root'],admission_path,admission_sha256)


def run_supervised(admission_path, admission_sha256, claim_path, group):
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
                phase_reason=type(exc).__name__+': '+str(exc)[:1024]
                raise
            finally:
                if child is not None and child.stdout is not None:child.stdout.close()
                selector.close()
                if console:part.write(phase.upper()+'_CONSOLE.log',bytes(console),r['console_bytes'])
                status['phases'].append(dict(phase=phase,argv=argv,pid=None if child is None else child.pid,
                    start_ns=entered,end_ns=time.monotonic_ns(),exit=exited,reaped=exited is not None,
                    console_bytes=len(console),console_truncated=truncated,failure=phase_reason))
            if phase=='worker':
                worker_result,worker_sha=check_report(Path(a['paths']['output_root'])/'WORKER_RESULT.json',
                    a['expected_reports']['worker'])
                need(worker_result.get('slot')==SLOT and worker_result.get('seed')==20114300 and
                     worker_result.get('numeric_exit')==0,'worker fixed slot / N exit')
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
        status['failure']=type(exc).__name__+': '+str(exc)[:2048]
    status.update(ended_before_receipt_ns=time.monotonic_ns(),peak_sampled_group_rss_bytes=peak_rss,
                  sample_count=sample_count,last_sample=last_sample,
                  sampled_rss_is_not_continuous_peak=True,requires_coordinator_cleanup_observation=True)
    part.write('OBSERVER.json',status,65536)
    return status['complete']


if __name__=='__main__':
    if len(sys.argv)!=5 or sys.argv[1]!='--worker':raise SystemExit('observer.py --worker ADMISSION SHA CLAIM')
    _worker(sys.argv[2],sys.argv[3],sys.argv[4])
