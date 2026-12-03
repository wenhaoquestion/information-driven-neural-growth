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
SLOT = 'FAIR01/main/20114300/screened/attempt01'


def run(admission_path, admission_sha256, worker_result):
    from runtime_contract import load_admission, control, read, parse, need, canonical, verify_sources
    from startup_env import base_environment, verify_environment
    from verified_imports import install
    a = load_admission(admission_path, admission_sha256)
    install(a['source_files'])
    sys.path[:] = a['import_paths'] + [p for p in sys.path if p not in a['import_paths']]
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
    need(worker.get('kind')=='E15-real-screened-fit-worker' and worker.get('success') is True and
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
    from incremental_bytes import verify_seal,stream_digest
    trial = Path(worker['trial_root'])
    need(trial.is_relative_to(aggregate/'outputs'/'real_trials') and trial.name==hashlib.sha256(b'screened-20114300').hexdigest()[:24],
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
    need(journal['plan']['slot']==SLOT and journal['plan']['arm']=='screened' and
         journal['plan']['seed']==20114300 and journal['plan']['scope']=='incomplete_real_development_cohort',
         'retained plan identity')
    from retained_data import load
    entry = a['runtime_admission']['entry_approval']
    data = load(seal['data_manifest_path'],seal['data_manifest_sha256'],approved_entry_sha256=entry['sha256'])
    from journal_bridge import Bridge
    bridge = Bridge(journal,dict(d=36,c=6,n=3102,g=662,v=671),
        dict(zip(('fit','gate','development'),data.specification()['row_order_sha256'])),data=data)
    check()
    result = bridge.reconstruct_one('screened',20114300)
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
    expected = dict(schema='E15-actual-return-v1',slot=SLOT,name='fit/screened/20114300',arm='screened',seed=20114300,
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
    report = dict(kind='E15-real-screened-retained-evidence-audit',passed=True,scientific_acceptance=False,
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
    tree.write_bytes('AUDIT_RESULT.json',canonical(report))
    return report


if __name__ == '__main__':
    if len(sys.argv)!=4:raise RuntimeError('audit requires exact admission/hash/worker report arguments')
    if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError('audit requires -I -S -B')
    sys.path.insert(0,str(BASE))
    run(*sys.argv[1:])
