"""Sequential E15 audit of actual retained bytes after learner/supervisor exit.

No raw dataset access, learner, RNG, SVD or fabricated missing-cohort records.
The outside observer owns process lifetime; this module reports one audited fit.
"""
from pathlib import Path
import hashlib
import os
import sys
import time

BASE = Path(__file__).resolve().parent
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


def run(admission_path, admission_sha256, worker_result):
    rc = bootstrap_runtime(admission_path,admission_sha256)
    from runtime_contract import load_admission, control, read, parse, need, canonical, verify_sources
    from startup_env import base_environment, verify_environment
    from verified_imports import install
    a = load_admission(admission_path, admission_sha256)
    install(a['source_files'])
    # Project imports remain on the authenticated flat finder; only numeric paths
    # are exposed after load_admission has verified the runtime dependencies.
    numeric_paths = [p for p in a['import_paths'] if p != str(BASE)]
    sys.path[:] = numeric_paths + [p for p in sys.path if p not in a['import_paths']]
    environment = dict(base_environment(), E08_OWNED_PGID=str(os.getpgrp()))
    startup = verify_environment(environment, 'E15.AUDIT.before_retained_read')
    started = time.monotonic_ns()
    timing = parse(read(Path(a['paths']['outer_root'])/'RUNTIME_CLAIM.json',65536))
    need(timing['admission_sha256']==admission_sha256 and timing['slot']==SLOT,'audit clock binding')
    def check():
        control()
        need(time.monotonic_ns() < timing['work_deadline_ns'], 'independent audit/export work deadline')
    check()
    root = Path(a['paths']['output_root'])
    need(Path(worker_result)==root/'WORKER_RESULT.json','fixed worker result path')
    worker_bytes = read(worker_result)
    worker = parse(worker_bytes)
    worker_sha = hashlib.sha256(worker_bytes).hexdigest()
    need(worker.get('kind')=='E15-real-candidate-fit-worker' and worker.get('success') is True and
         worker.get('scientific_acceptance') is False and worker.get('slot')==SLOT and worker.get('seed')==20114300,
         'worker result identity')
    need(worker['numeric_exit']['exit_code']==0 and worker['numeric_exit']['reaped'] is True and
         worker['raw_training_loads']==1 and worker['validated_trial_roots']==[], 'numeric completion facts')
    aggregate = root/'attempt'
    from resource_limits import WORKER_BYTES,AGGREGATE_BYTES,JOURNAL_BYTES,MAX_FILES,MAX_DIRECTORIES,PARTIAL_EXPORT_BYTES
    from bounded_io import BoundedTree, configure_worker
    from io_bounds import AggregateBudget, COUNTER_FILENAME, COUNTER_LOCK, durable_makedirs
    need((aggregate/COUNTER_FILENAME).is_file() and (aggregate/COUNTER_LOCK).is_file(),
         'audit may not initialize a missing attempt counter')
    tree = BoundedTree(root,limit=WORKER_BYTES,closure_reserve=1048576,
        legacy_reservations={'attempt':AGGREGATE_BYTES},allow_existing=True,
        max_files=MAX_FILES,max_dirs=MAX_DIRECTORIES)
    configure_worker(tree)
    os.environ['ADAPTER_AGGREGATE_ROOT'] = str(aggregate)
    verify_environment(dict(environment,ADAPTER_AGGREGATE_ROOT=str(aggregate)),'E15.AUDIT.bound_writer')
    budget = AggregateBudget(aggregate)
    try:
        from origin_records import save_origins,verify_origins
        learner_origins=verify_origins(worker['numeric_module_origins'],aggregate,'LEARNER',a['runtime_dependencies'])
        from incremental_bytes import verify_seal,stream_digest
        trial = Path(worker['trial_root'])
        need(trial.is_relative_to(aggregate/'outputs'/'real_trials') and trial.name==hashlib.sha256(b'candidate-20114300').hexdigest()[:24],
             'audit trial root outside original real attempt')
        journal_root = trial/'journal'
        need(worker['journal_root']==str(journal_root) and worker['seal_path']==str(trial/'SEAL.json') and
             worker['return_path']==str(trial/'RETURNED.json') and
             worker['data_manifest_path']==str(trial/'actual_input'/'MANIFEST.json'), 'actual evidence fixed paths')
        need(stream_digest(trial/'SEAL.json',1048576)==worker['seal_sha256'],'learner seal bytes changed')
        seal = parse(read(trial/'SEAL.json',1048576))
        need(seal['schema']=='E15-learner-seal-v1' and seal['slot']==SLOT and
             seal['journal_root']==str(journal_root) and seal['integrity_contract']=='E15-live-prefix-v1' and
             seal['scientific_acceptance'] is False, 'learner seal identity')
        for k in ('return_path','return_sha256','data_manifest_path','data_manifest_sha256'):
            need(seal[k]==worker[k],'worker/seal exact member binding '+k)
        need(seal['identity']['sources']==a['effective_sources'], 'journal exact source identity')
        check();verify_sources(a)
        first_inventory = verify_seal(journal_root,seal['journal'],max_bytes=JOURNAL_BYTES,
                                     max_files=MAX_FILES,max_dirs=MAX_DIRECTORIES)
        from journal_reader import parse_journal, equal
        journal = parse_journal(journal_root,seal['journal']['files'],seal['identity'],max_bytes=JOURNAL_BYTES)
        need(journal['plan']['slot']==SLOT and journal['plan']['arm']=='candidate' and
             journal['plan']['seed']==20114300 and journal['plan']['scope']=='incomplete_real_development_cohort',
             'retained plan identity')
        from runtime_dependencies import install_for_numeric,verify_loaded_numeric
        install_for_numeric(a['runtime_dependencies'])
        from retained_data import load
        entry = a['runtime_admission']['entry_approval']
        data = load(seal['data_manifest_path'],seal['data_manifest_sha256'],approved_entry_sha256=entry['sha256'])
        from journal_bridge import Bridge
        bridge = Bridge(journal,dict(d=36,c=6,n=3102,g=662,v=671),
            dict(zip(('fit','gate','development'),data.specification()['row_order_sha256'])),data=data)
        check()
        result = bridge.reconstruct_one('candidate',20114300)
        check()
        # Equality is against values actually returned by the learner, including its
        # full optimizer/age/identity selected state and every returned loss/correct row.
        def materialize(value):
            if type(value) is dict:
                if set(value)=={'id','dtype','shape','nbytes'}:return bridge.raw.array(value).tolist()
                return {k:materialize(v) for k,v in value.items()}
            if type(value) in (list,tuple):return [materialize(v) for v in value]
            return value
        return_raw = read(seal['return_path'],1048576)
        need(hashlib.sha256(return_raw).hexdigest()==seal['return_sha256'],'actual return bytes changed')
        returned = parse(return_raw)
        terminal = result['terminal']
        expected = dict(schema='E15-actual-return-v1',slot=SLOT,name='fit/candidate/20114300',arm='candidate',seed=20114300,
            selected_state=materialize(terminal['selected_state']),
            selected_state_sha256=bridge.raw.state_digest(terminal['selected_state']),
            selected_epoch=terminal['selected_epoch'],terminal_step=terminal['terminal_step'],
            history=materialize(terminal['history']),events=materialize(terminal['events']),
            work=terminal['work'],development=materialize(terminal['development']))
        equal(returned,expected)
        for key,expected_value in (('selected_width',result['counts']['selected_width']),
                                  ('selected_epoch',terminal['selected_epoch']),('proxy',result['actual_total']),
                                  ('terminal_step',terminal['terminal_step'])):
            equal(worker[key],expected_value)
        fit = result['fit']
        losses = bridge.raw.array(fit['development']['losses'])
        correct = bridge.raw.array(fit['development']['correct'])
        metrics = dict(development_ce=float(losses.mean()),development_accuracy=float(correct.mean()),
            development_rows=len(losses),selected_epoch=fit['selected_epoch'],
            selected_width=result['counts']['selected_width'],terminal_width=result['counts']['terminal_width'],
            selected_parameters=result['counts']['selected_parameters'],terminal_parameters=result['counts']['terminal_parameters'])
        rank_reports = result['relation_audit']['ranks']
        physical_counts = dict(rank_baseline_forwards=len(rank_reports),
            physical_fallback_baseline_forwards=sum(int(r['fallback_triggered']) for r in rank_reports),
            physical_fallback_unit_forwards=sum(r['fallback_units_checked'] for r in rank_reports),
            total_ranking_forwards=sum(r['ranking_forward_checks'] for r in rank_reports),
            cached_deleted_logit_checks=sum(r['cached_deleted_logits_checks'] for r in rank_reports),
            independent_gradient_adam_checks=sum(r['independent_gradient_adam_checks'] for r in result['relation_audit']['epochs']))
        # Export an immutable endpoint projection; all operation witnesses stay in
        # the exact inventory above and are not discarded or replaced by this view.
        from partial_export import build_export,PartialExport
        export_root = trial/'partial_export'
        need(not export_root.exists(),'partial export already exists; no retry')
        durable_makedirs(export_root/'arrays')
        export_written = 0
        def put_bytes(relative,payload):
            nonlocal export_written
            check()
            path = Path(relative)
            need(not path.is_absolute() and '..' not in path.parts and
                 (relative=='MANIFEST.json' or len(path.parts)==2 and path.parts[0]=='arrays'), 'export path escape')
            need(not (export_root/path).exists(),'export overwrite forbidden')
            export_written += len(payload)
            need(export_written<=PARTIAL_EXPORT_BYTES,'whole export pre-write ceiling')
            budget.write_bytes(export_root/path,payload)
        export = build_export(result,bridge.raw,data,bindings=dict(runtime_admission=dict(path=admission_path,sha256=admission_sha256),
            worker_result_sha256=worker_sha,learner_seal_sha256=worker['seal_sha256'],
            actual_return_sha256=seal['return_sha256'],source_spec=a['runtime_admission']['spec']),put_bytes=put_bytes)
        checked_export = PartialExport(export_root,export['manifest_sha256'])
        equal(checked_export.manifest['content']['fit'],result['fit'])
        equal(checked_export.manifest['content']['terminal'],result['terminal'])
        equal(checked_export.manifest['content']['counts'],result['counts'])
        need(export_written==export['bytes'],'export actual byte accounting')
        check();verify_sources(a)
        verify_seal(journal_root,seal['journal'],max_bytes=JOURNAL_BYTES,max_files=MAX_FILES,max_dirs=MAX_DIRECTORIES)
        need(stream_digest(seal['return_path'],1048576)==seal['return_sha256'] and
             stream_digest(seal['data_manifest_path'],65536)==seal['data_manifest_sha256'], 'audit final evidence pins')
        retained_manifest=parse(read(seal['data_manifest_path'],65536))
        for row in retained_manifest['arrays']:
            need(stream_digest(Path(seal['data_manifest_path']).parent/row['file'],1048576)==row['sha256'],
                 'retained input changed during independent audit')
        audit_origins=save_origins(budget,aggregate,'AUDIT',verify_loaded_numeric(a['runtime_dependencies']),a['runtime_dependencies'])
        learner_origins_final=verify_origins(learner_origins,aggregate,'LEARNER',a['runtime_dependencies'])
        accounting = budget.reconcile()
        need(accounting['counter']['reserved']==0,'unresolved writes cannot pass')
        # Inventory detail is retained in its source counter/seal; this closure is
        # bounded and must itself use the pre-reserved protected path exactly once.
        closure = dict(schema='E15-resource-closure-v1',slot=SLOT,counter=accounting['counter'],
            physical_bytes=accounting['physical']['bytes'],physical_files=len(accounting['physical']['files']),
            before_closure=True,failed_writes_not_refunded=True,scientific_acceptance=False)
        budget.write_bytes(aggregate/'RESOURCE_CLOSURE.json',canonical(closure))
        final_accounting = budget.reconcile()
        check()
        report = dict(kind='E15-real-candidate-retained-evidence-audit',passed=True,scientific_acceptance=False,
            slot=SLOT,seed=20114300,worker_result_sha256=worker_sha,learner_seal_sha256=worker['seal_sha256'],
            actual_return_sha256=seal['return_sha256'],return_equality=True,full_source_history_readback=True,
            integrity_contract='E15-live-prefix-v1',journal_bytes=first_inventory['bytes'],journal_files=len(first_inventory['files']),
            partial_export=dict(root=str(export_root),**export),counts=result['counts'],physical_forward_counts=physical_counts,
            metrics=metrics,actual_proxy_cost=result['actual_total'],numeric_audit=result['relation_audit'],
            aggregate_counter=final_accounting['counter'],aggregate_physical_bytes=final_accounting['physical']['bytes'],
            aggregate_physical_files=len(final_accounting['physical']['files']),
            member_io=dict(reads=bridge.raw.member_reads,read_bytes=bridge.raw.member_read_bytes,
                           copy_bytes_upper=bridge.raw.member_copy_bytes_upper,max_member_bytes=bridge.raw.max_member_bytes),
            audit_export_seconds=(time.monotonic_ns()-started)/1e9,startup_environment=startup,
            no_raw_dataset_read=True,no_learner_or_rng=True,complete_main_cohort=False,utilities_complete=False,
            validated_trial_roots=[],observer_process_acceptance_required=True)
        report['numeric_module_origins']=audit_origins
        report['learner_numeric_module_origins']=learner_origins_final
        report['guard_events']=rc.guard_snapshot()
        tree.write_bytes('AUDIT_RESULT.json',canonical(report))
        return report
    except BaseException as primary:
        try:rc.preserve_guard_failure(budget,aggregate,'AUDIT',primary)
        except BaseException as secondary:
            # Failure to save diagnostics never becomes a successful attempt.
            sys.stderr.write(rc.error_summary(secondary,256)+'\n')
        raise


if __name__ == '__main__':
    if len(sys.argv)!=4:raise RuntimeError('audit requires exact admission/hash/worker report arguments')
    if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError('audit requires -I -S -B')
    run(*sys.argv[1:])
