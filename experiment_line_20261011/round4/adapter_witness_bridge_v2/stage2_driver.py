"""Same-group real Supervisor + numerical WorkerSession under E08 observer.

The outside watchdog owns the whole group on any parent exception/interruption.
No certificates are issued; successful child report remains engineering only.
"""
import hashlib
import json
import os
from pathlib import Path
import selectors
import sys

HERE=Path(__file__).resolve().parent
PYTHON='/Users/question/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3.12'

def main(output):
    from bounded_io import worker_tree
    from io_bounds import AggregateBudget
    from attempts import Supervisor
    tree=worker_tree();root=Path(output).absolute()
    if root!=tree.root or os.environ.get('E08_OWNED_PGID')!=str(os.getpgrp()):
        raise RuntimeError('Stage2 outside ownership/output binding absent')
    aggregate=root/'attempt'
    os.environ['ADAPTER_AGGREGATE_ROOT']=str(aggregate)
    budget=AggregateBudget(aggregate)
    freeze_path=HERE/'SOURCE_FREEZE.json';plan_path=HERE/'STAGE2_PLAN.json'
    freeze=json.loads(freeze_path.read_bytes());sources=freeze['sources']
    command=[PYTHON,'-I','-S','-B',str(HERE/'stage2_worker.py')]
    spec=dict(attempt_id='R04-E08-STAGE2-01',mode='engineering',sources=sources,
        config={'task':'E08-stage2-engineering-only'},plan_path=str(plan_path),
        plan_sha256=hashlib.sha256(plan_path.read_bytes()).hexdigest(),
        resource_limits=dict(seconds=90,aggregate_bytes=16*1024**2,threads=1),
        resource_receipt_path=str(aggregate/'resource.json'),output_root=str(aggregate/'outputs'),
        command=command,validator=dict(path=str(HERE/'stage2_worker.py'),entrypoint='run',sha256=sources[str(HERE/'stage2_worker.py')]),
        source_freeze_path=str(freeze_path),source_freeze_sha256=hashlib.sha256(freeze_path.read_bytes()).hexdigest(),aggregate_root=str(aggregate))
    supervisor=Supervisor.reserve(aggregate/'session',spec,budget)
    process=supervisor.spawn(command)
    # Bounded drainage prevents PIPE deadlock; every byte goes through outer quota.
    selector=selectors.DefaultSelector();selector.register(process.stdout,selectors.EVENT_READ)
    total=0
    while selector.get_map():
        for key,_ in selector.select(.05):
            raw=os.read(key.fileobj.fileno(),4096)
            if not raw:selector.unregister(key.fileobj);continue
            total+=len(raw)
            if total>65536:raise RuntimeError('Stage2 numeric console cap')
            tree.append_bytes('NUMERIC_CONSOLE.log',raw)
    process.wait()  # Actual parent reap; outside 90/120 deadlines remain active.
    observed=supervisor.observe_exit()
    if observed['exit_code']!=0:raise RuntimeError('Stage2 numerical child failed')
    report_path=aggregate/'session/child_report.json'
    if not report_path.is_file() or report_path.stat().st_size>131072:
        raise RuntimeError('Stage2 child report missing or oversized')
    report=json.loads(report_path.read_bytes())
    if report.get('success') is not True or report['result'].get('scientific_acceptance') is not False:
        raise RuntimeError('Stage2 report invalid')
    actual_counts={k:report['result'][k] for k in ('calls','snapshots','actual_training_epochs','batches_per_epoch','proxy')}
    if actual_counts!={'calls':51,'snapshots':102,'actual_training_epochs':18,'batches_per_epoch':1,'proxy':278456}:
        raise RuntimeError('Stage2 child count mismatch')
    payload=dict(actual_counts=actual_counts,kind='actual-numerical-engineering-smoke',numeric_child_exit=observed,
                 result=report['result'],scientific_acceptance=False,validated_trial_roots=[],
                 full_fit_covered=False,full_cohort=False,throughput_claim=False)
    tree.write_bytes('REPORT.json',(json.dumps(payload,indent=2)+'\n').encode(),closure=True)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True)
    main(parser.parse_args().output)
