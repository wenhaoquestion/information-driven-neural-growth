"""Finish two independent checks; preserve V1 harness-cleanup failure."""
import hashlib, importlib.util, inspect, json, os, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
F = Path(__file__).resolve().parents[1]
R = F.parents[2]
SRC = F / 'source/supervisor.py'
spec = importlib.util.spec_from_file_location('f14_tail', SRC)
s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
DEST = F / 'review/SUPERVISOR_TESTS_TAIL'
env = {'PATH':'/usr/bin:/bin','LC_ALL':'C','LEAN_NUM_THREADS':'2'}
def control():
    d = R / 'research/continuous_20261012'
    assert json.loads((d/'CONTROL.json').read_text())['mode']=='active'
    assert not any((d/n).exists() for n in ('STOP','STOP.json'))
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
before = time.monotonic(); tests=[]; error=None
try:
    control(); DEST.mkdir(exist_ok=False)
    previous=json.loads((F/'review/SUPERVISOR_TEST_RESULTS.json').read_text())
    assert previous['source_sha256']==h(SRC)
    assert len(previous['tests'])==6 and all(x['checks_passed'] for x in previous['tests'])
    assert previous['error']=="ChildProcessError(10, 'No child processes')"
    # Popen.__del__ calls its own waitpid-based _internal_poll when returncode is unknown.
    destructor=inspect.getsource(subprocess.Popen.__del__)
    assert '_internal_poll' in destructor
    rows=s.snapshot(); old=json.loads((F/'review/SUPERVISOR_TESTS/lost_wait_ownership/RECEIPT.json').read_text())
    assert not any(x['pid']==old['pid'] or x['pgid']==old['pid'] for x in rows)
    (DEST/'V1_CLEANUP_RECONCILIATION.json').write_text(json.dumps({'synthetic_unknown_receipt_preserved':True,'current_test_pid_and_group_absent':True,'test_pid':old['pid'],'Popen_destructor_source':destructor,'explanation':'The supervisor correctly failed closed without signaling after injected ECHILD. The temporary Popen destructor can reap via waitpid before the harness supplemental wait4. V1 post-test cleanup required a still-waitable child and was too strict; absence does not revise the supervisor unknown receipt.'},indent=2)+'\n')

    original_sleep=s.time.sleep
    s.time.sleep=lambda duration: None
    try:
        # Accelerate only test polling to exercise the exact production 8 MiB write guard.
        r=s.execute(DEST/'output_limit',[sys.executable,'-c',"import os; b=b'x'*65536; [os.write(1,b) for _ in range(160)]"],str(DEST),env,control,20,15)
    finally:s.time.sleep=original_sleep
    assert not r['success'] and r['termination']=='log_limit' and r['cleanup_known'],r
    actual=sum((DEST/'output_limit'/n).stat().st_size for n in ('stdout.log','stderr.log'))
    assert actual==r['output_bytes'] and actual<=8*1024**2
    tests.append({'name':'output_limit','passed':True,'output_bytes':actual,'poll_sleep_removed_only_in_test':True,'receipt':'review/SUPERVISOR_TESTS_TAIL/output_limit/RECEIPT.json'})

    calls=[0]
    def stop():
        control();calls[0]+=1
        if calls[0]>=3:raise RuntimeError('injected human STOP')
    r=s.execute(DEST/'stop',[sys.executable,'-c','import time;time.sleep(60)'],str(DEST),env,stop,8,2)
    assert not r['success'] and r['cleanup_known'] and 'injected human STOP' in r['error']
    tests.append({'name':'stop','passed':True,'receipt':'review/SUPERVISOR_TESTS_TAIL/stop/RECEIPT.json'})
except BaseException as exc:
    error=repr(exc);raise
finally:
    report={'source_sha256':h(SRC),'harness_sha256':h(Path(__file__)),'prior_results_sha256':h(F/'review/SUPERVISOR_TEST_RESULTS.json'),'elapsed_seconds':time.monotonic()-before,'tests':tests,'passed':error is None and len(tests)==2,'error':error,'lean_executions':0,'fresh_attempts':0}
    (F/'review/SUPERVISOR_TEST_TAIL_RESULTS.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)
