"""Proposed one-use fake-batch OUTSIDE child supervisor. Unexecuted source.

Coordinator must additionally bound this whole command to 120 seconds (including
startup/final fsync/reap); this script bounds its owned child to 90 seconds with
10 seconds cleanup. No delayed tool poll or child timer substitutes for either.
The approval file must be newly issued by the coordinator, never this module.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import signal
import subprocess
import sys
import time

BASE=Path(__file__).resolve().parent
JOB=BASE/'check_runs'/'R04_E07_FAKE01'
PYTHON=Path('/Users/question/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3.12')
RUNTIME_SHA='21a9986bad1dbbcd813a252b19b4263fc0755ed2dbf8632c83e5d6117a12f319'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def control():
    root=BASE.parents[2]/'research'/'continuous_20261012'
    if (root/'STOP.json').exists() or (root/'STOP').exists():raise RuntimeError('human STOP')
    state=json.loads((root/'CONTROL.json').read_text())
    if state.get('mode')!='active':raise RuntimeError('control not active')

def main(admission):
    start=time.monotonic();control();grant=json.loads(Path(admission).read_text())
    # This schema describes requested execution scope, not scientific authority.
    required=dict(task_id='R04-E07-FAKE01',decision='approved',max_attempts=1,threads=1,child_seconds=90,outside_seconds=120,cleanup_seconds=10,aggregate_bytes=32*1024**2,real_data=False,full_cohort=False)
    if any(type(grant.get(k))is not type(v) or grant.get(k)!=v for k,v in required.items()):raise RuntimeError('scope differs from exact batch')
    freeze=BASE/'SOURCE_FREEZE.json'
    if grant.get('plan_sha256')!=sha(BASE/'NEXT_BATCH_PLAN.json'):raise RuntimeError('batch plan binding')
    if grant.get('source_freeze_sha256')!=sha(freeze):raise RuntimeError('source freeze binding')
    manifest=json.loads(freeze.read_text())
    for name,expected in manifest['source_sha256'].items():
        if sha(name)!=expected:raise RuntimeError('source changed: '+name)
    if sha(PYTHON)!=RUNTIME_SHA:raise RuntimeError('runtime changed')
    if time.monotonic()-start>10:raise RuntimeError('preflight exceeded allowance')
    JOB.parent.mkdir(parents=True,exist_ok=True);JOB.mkdir(exist_ok=False)
    # Exclusive directory is a consumed software attempt marker. Never remove
    # it, retry it, or publish a scientific certificate on any failure.
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
    for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):env[k]='1'
    command=[str(PYTHON),'-B',str(BASE/'fixture_batch.py'),'--output',str(JOB/'fixtures')]
    proc=None;reason=None;maximum_bytes=0;reaped=False
    try:
        with (JOB/'stdout.log').open('xb') as log:
            control();proc=subprocess.Popen(command,cwd=BASE,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            deadline=start+100 # all preflight+child work, not a late-start timer
            child_deadline=min(deadline,time.monotonic()+90)
            while proc.poll() is None:
                control()
                size=sum(p.stat().st_size for p in JOB.rglob('*') if p.is_file());maximum_bytes=max(maximum_bytes,size)
                if size>32*1024**2:reason='aggregate byte ceiling';break
                if time.monotonic()>=child_deadline:reason='outside child deadline';break
                time.sleep(.05)
            if reason is not None:
                os.killpg(proc.pid,signal.SIGTERM)
                try:proc.wait(timeout=2)
                except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL)
            proc.wait(timeout=8);reaped=True
            if proc.returncode!=0 and reason is None:reason='nonzero child exit'
    except BaseException as exc:
        reason=reason or type(exc).__name__
        if proc is not None and proc.poll() is None:
            os.killpg(proc.pid,signal.SIGKILL)
            try:proc.wait(timeout=8);reaped=True
            except subprocess.TimeoutExpired:pass
    finally:
        try:control()
        except BaseException as exc:reason=reason or str(exc)
        elapsed=time.monotonic()-start
        size=sum(p.stat().st_size for p in JOB.rglob('*') if p.is_file());maximum_bytes=max(maximum_bytes,size)
        if size>32*1024**2:reason=reason or 'aggregate byte ceiling'
        if elapsed>110:reason=reason or 'cleanup/finalization reserve exceeded'
        report=dict(kind='external-fake-batch-observation',command=command,elapsed_seconds=elapsed,exit_code=None if proc is None else proc.returncode,reaped=reaped,failed=reason is not None,reason=reason,observed_peak_artifact_bytes=maximum_bytes,scientific_acceptance=False,validated_trial_roots=[],supervisor_hard_deadline_requires_coordinator=True)
        with (JOB/'SUPERVISOR.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
    control()
    if reason is not None or not reaped:raise SystemExit(1)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--admission',required=True);main(parser.parse_args().admission)
