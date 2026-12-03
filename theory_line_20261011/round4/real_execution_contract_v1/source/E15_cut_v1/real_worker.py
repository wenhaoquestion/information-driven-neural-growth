"""The sole admitted raw entry and120-epoch screened learner; no retry path."""
from pathlib import Path
import hashlib
import json
import os
import sys
import time

BASE = Path(__file__).resolve().parent
SITE = Path('/Users/question/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages')
SLOT = 'FAIR01/main/20114300/screened/attempt01'

def run():
    if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError('real worker requires -I -S -B')
    sys.path[:0] = [str(BASE),str(SITE)]
    from startup_env import child_environment, verify_environment
    from runtime_contract import load_admission, control, read, parse, need, verify_sources
    from io_bounds import AggregateBudget
    from attempts import WorkerSession, _json
    aggregate = BASE/'runs/FAIR01_main_20114300_screened_attempt01/attempt'
    expected = child_environment(aggregate)
    startup = verify_environment(expected,'E15.N.before_handoff')
    budget = AggregateBudget.from_environment()
    need(budget is not None and budget.root == aggregate,'real aggregate identity')
    # Initial check is metadata-only. The exact admission is recovered from the
    # once-consumed parent FIFO's already source-verified attempt specification.
    session = WorkerSession.from_handoff(budget=budget,check=control)
    spec = session.claim['spec']
    need(spec['attempt_id']==SLOT and spec['config']==dict(task='R04-E15-REAL-RUNNER-SCREENED01',
         scope='incomplete_real_development_cohort',arm='screened',seed=20114300), 'real trial spec')
    after = dict(expected);del after['ADAPTER_ATTEMPT_FD']
    verify_environment(after,'E15.N.after_handoff')
    a = load_admission(spec['runtime_admission_path'],spec['runtime_admission_sha256'])
    need(spec['sources']==a['effective_sources'],'effective exact source identity')
    timing = parse(read(Path(a['paths']['outer_root'])/'RUNTIME_CLAIM.json',65536))
    need(timing['admission_sha256']==a['admission_sha256'] and timing['slot']==SLOT,'numeric outer clock binding')
    def check():
        control()
        need(time.monotonic_ns()<timing['work_deadline_ns'],'numeric work deadline')
        verify_environment(after,'E15.N.live')
    session._check = check
    from verified_imports import install
    install(a['source_files'])
    cap = session.trial('screened-20114300',fixture=False)
    from real_data import load_real
    entry = a['runtime_admission']['entry_approval']
    load_start = time.monotonic_ns()
    data = load_real(cap,arm='screened',seed=20114300,approval_path=entry['path'],approval_sha256=entry['sha256'])
    load_seconds = (time.monotonic_ns()-load_start)/1e9
    # No numerical or model module was imported before the independently
    # approved actual real entry above. Subsequent numerical work is journaled.
    import numpy as np
    import engine
    import numerics
    from durability import Journal
    from resource_limits import JOURNAL_BYTES,POOL_BLOB_BYTES,POOL_ADMISSION_BYTES,POOL_OBJECTS,ARRAY_BYTES,METADATA_BYTES,MAX_CALLS,MAX_STAGES,MAX_FILES,MAX_DIRECTORIES
    from incremental_bytes import full_seal, stream_digest
    from retained_data import save
    numerics.verify_source_bindings()
    check()
    data_manifest = save(data,cap.root/'actual_input',budget)
    costs = engine.cost_model(data)
    config = dict(task='R04-E15-REAL-RUNNER-SCREENED01',algorithm=engine.CONFIG,
        data=data.specification(),seeds=[20114300],integrity_contract='E15-live-prefix-v1')
    journal = Journal(cap.root/'journal',spec['sources'],config,execution=cap,
        control_dir=BASE.parents[2]/'research/continuous_20261012',cap=costs.screened_fit_bound(),
        storage_limit=JOURNAL_BYTES,deadline_seconds=max(.001,(timing['work_deadline_ns']-time.monotonic_ns())/1e9),
        metadata_limit=METADATA_BYTES,max_calls=MAX_CALLS,max_stages=MAX_STAGES,
        snapshot_limits=dict(max_objects=POOL_OBJECTS,max_array_bytes=ARRAY_BYTES,
                             max_blob_bytes=POOL_BLOB_BYTES,max_admission_bytes=POOL_ADMISSION_BYTES))
    journal.enroll(dict(scope='incomplete_real_development_cohort',slot=SLOT,arm='screened',seed=20114300,
                         design_sha256=a['scientific_design_sha256'],operational_addendum=a['theory_addendum']))
    began = time.monotonic_ns()
    fit = engine.run_fit(data,journal,'screened',20114300)
    learner_seconds = (time.monotonic_ns()-began)/1e9
    completion = journal.complete([fit.name+'/complete'])
    def ordinary(value):
        if isinstance(value,np.ndarray):return value.tolist()
        if isinstance(value,np.generic):return value.item()
        if type(value) is dict:return {k:ordinary(v) for k,v in value.items()}
        if type(value) in (list,tuple):return [ordinary(v) for v in value]
        return value
    returned = ordinary(dict(schema='E15-actual-return-v1',slot=SLOT,name=fit.name,arm=fit.arm,seed=fit.seed,
        selected_state=fit.selected_state,selected_state_sha256=engine.state_digest(fit.selected_state),
        selected_epoch=fit.selected_epoch,terminal_step=fit.terminal_step,history=fit.history,
        events=fit.events,work=fit.work,development=fit.development))
    return_path = cap.root/'RETURNED.json'
    budget.write_bytes(return_path,_json(returned))
    check();verify_sources(a)
    # Whole history is sealed before the process exits; final independent audit
    # rereads this complete inventory and every typed numerical witness.
    sealed = full_seal(journal.root,max_bytes=JOURNAL_BYTES,max_files=MAX_FILES,max_dirs=MAX_DIRECTORIES)
    seal = dict(schema='E15-learner-seal-v1',slot=SLOT,journal_root=str(journal.root),
        identity=journal._identity,journal=sealed,completion=completion,
        return_path=str(return_path),return_sha256=stream_digest(return_path,1048576),
        data_manifest_path=str(data_manifest),data_manifest_sha256=stream_digest(data_manifest,65536),
        integrity_contract='E15-live-prefix-v1',scientific_acceptance=False)
    seal_path = cap.root/'SEAL.json';budget.write_bytes(seal_path,_json(seal))
    report = dict(kind='E15-real-screened-fit-worker',success=True,slot=SLOT,seed=20114300,
        trial_root=str(cap.root),journal_root=str(journal.root),seal_path=str(seal_path),
        seal_sha256=stream_digest(seal_path,1048576),return_path=str(return_path),
        return_sha256=seal['return_sha256'],data_manifest_path=str(data_manifest),
        data_manifest_sha256=seal['data_manifest_sha256'],learner_seconds=learner_seconds,
        raw_entry_seconds=load_seconds,raw_training_loads=1,scientific_acceptance=False,
        selected_width=len(fit.selected_state['ids']),selected_epoch=fit.selected_epoch,proxy=fit.work,
        io_observed=journal.observed_io(),startup_environment=startup,
        terminal_step=fit.terminal_step,validated_trial_roots=[])
    check();session.finish(report)

if __name__ == '__main__':
    run()
