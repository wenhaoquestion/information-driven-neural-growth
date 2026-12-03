"""The sole admitted raw entry and120-epoch candidate learner; no retry path."""
from pathlib import Path
import hashlib
import json
import os
import sys
import time

BASE = Path(__file__).resolve().parent
SITE = Path('/Users/question/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages')
SLOT = 'FAIR01/main/20114300/candidate/attempt01'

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
    if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError('real worker requires -I -S -B')
    rc = bootstrap_runtime(admission_path,admission_sha256)
    a = rc.load_admission(admission_path,admission_sha256)
    # Project imports use the authenticated E18 finder, never BASE on sys.path.
    # Only approved numeric-library discovery is enabled after dependency verification.
    sys.path.insert(0,str(SITE))
    from startup_env import child_environment, verify_environment
    from runtime_contract import load_admission, control, read, parse, need, verify_sources
    from io_bounds import AggregateBudget
    from attempts import WorkerSession, _json
    aggregate = BASE/'runs/FAIR01_main_20114300_candidate_attempt01/attempt'
    expected = child_environment(aggregate)
    startup = verify_environment(expected,'E15.N.before_handoff')
    budget = AggregateBudget.from_environment()
    try:
        need(budget is not None and budget.root == aggregate,'real aggregate identity')
        # Initial check is metadata-only. The exact admission is recovered from the
        # once-consumed parent FIFO's already source-verified attempt specification.
        session = WorkerSession.from_handoff(budget=budget,check=control)
        spec = session.claim['spec']
        need(spec['attempt_id']==SLOT and spec['config']==dict(task='R04-E19-CANDIDATE-INTEGRATION01',
             scope='incomplete_real_development_cohort',arm='candidate',seed=20114300), 'real trial spec')
        after = dict(expected);del after['ADAPTER_ATTEMPT_FD']
        verify_environment(after,'E15.N.after_handoff')
        need(spec['runtime_admission_path']==admission_path and spec['runtime_admission_sha256']==admission_sha256,
             'FIFO and bootstrap admission anchors differ')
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
        cap = session.trial('candidate-20114300',fixture=False)
        from runtime_dependencies import install_for_numeric,verify_loaded_numeric
        install_for_numeric(a['runtime_dependencies'])
        from real_data import load_real
        entry = a['runtime_admission']['entry_approval']
        load_start = time.monotonic_ns()
        data = load_real(cap,arm='candidate',seed=20114300,approval_path=entry['path'],approval_sha256=entry['sha256'])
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
        config = dict(task='R04-E19-CANDIDATE-INTEGRATION01',algorithm=engine.CONFIG,
            data=data.specification(),seeds=[20114300],integrity_contract='E15-live-prefix-v1')
        journal = Journal(cap.root/'journal',spec['sources'],config,execution=cap,
            control_dir=BASE.parents[2]/'research/continuous_20261012',cap=costs.candidate_fit_bound(),
            storage_limit=JOURNAL_BYTES,deadline_seconds=max(.001,(timing['work_deadline_ns']-time.monotonic_ns())/1e9),
            metadata_limit=METADATA_BYTES,max_calls=MAX_CALLS,max_stages=MAX_STAGES,
            snapshot_limits=dict(max_objects=POOL_OBJECTS,max_array_bytes=ARRAY_BYTES,
                                 max_blob_bytes=POOL_BLOB_BYTES,max_admission_bytes=POOL_ADMISSION_BYTES))
        journal.enroll(dict(scope='incomplete_real_development_cohort',slot=SLOT,arm='candidate',seed=20114300,
                             design_sha256=a['scientific_design_sha256'],operational_addendum=a['theory_addendum']))
        began = time.monotonic_ns()
        fit = engine.run_fit(data,journal,'candidate',20114300)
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
        report = dict(kind='E15-real-candidate-fit-worker',success=True,slot=SLOT,seed=20114300,
            trial_root=str(cap.root),journal_root=str(journal.root),seal_path=str(seal_path),
            seal_sha256=stream_digest(seal_path,1048576),return_path=str(return_path),
            return_sha256=seal['return_sha256'],data_manifest_path=str(data_manifest),
            data_manifest_sha256=seal['data_manifest_sha256'],learner_seconds=learner_seconds,
            raw_entry_seconds=load_seconds,raw_training_loads=1,scientific_acceptance=False,
            selected_width=len(fit.selected_state['ids']),selected_epoch=fit.selected_epoch,proxy=fit.work,
            io_observed=journal.observed_io(),startup_environment=startup,
            terminal_step=fit.terminal_step,validated_trial_roots=[])
        from origin_records import save_origins
        report['numeric_module_origins']=save_origins(budget,aggregate,'LEARNER',verify_loaded_numeric(a['runtime_dependencies']),a['runtime_dependencies'])
        report['guard_events']=rc.guard_snapshot()
        check();session.finish(report)
    except BaseException as primary:
        try:rc.preserve_guard_failure(budget,aggregate,'LEARNER',primary)
        except BaseException as secondary:
            # Failure to save diagnostics never becomes a successful attempt.
            sys.stderr.write(rc.error_summary(secondary,256)+'\n')
        raise

if __name__ == '__main__':
    if len(sys.argv)!=3:raise RuntimeError('numeric entry requires exact admission and hash')
    run(*sys.argv[1:])
