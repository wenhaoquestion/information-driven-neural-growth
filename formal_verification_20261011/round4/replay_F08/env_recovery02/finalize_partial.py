"""Preserve this failed recovery and useful metadata; no subprocess or new launch."""
import datetime,hashlib,importlib.util,json,shutil,time,traceback
from pathlib import Path
T=time.monotonic();E=Path(__file__).resolve().parent;W=E.parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text())
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
    return h.hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def main():
    assert not (E/'DELTA').exists() and not (E/'FINAL_CLOSURE.json').exists()
    spec=importlib.util.spec_from_file_location('f08_recovery_runner',E/'runner.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.control()
    admission=read(E/'ADMISSION.json');refs=admission['preserved_references']
    for x in refs:assert sha(R/x['path'])==x['sha256']
    runs=[read(p) for p in sorted((E/'runs').glob('*/RECEIPT.json'))]
    assert len(runs)==2 and all(x['role']=='metadata' for x in runs)
    assert all(x['process_reaped'] and x['group_absent'] and x['cleanup_known'] and x['within_cap'] for x in runs)
    assert runs[0]['success'] and not runs[1]['success']
    assert not (E/'BINDINGS.json').exists() and not (E/'NATIVE_PROVENANCE.json').exists()
    boundary=read(E/'review/FINAL_BOUNDARY_REVIEW.json')
    old=read(W/'RUNTIME_BINDINGS.json');policy=read(E/'ENVIRONMENT_POLICY.json')
    fresh=read(E/'runs/001_inspector/stdout.log');oldraw=read(W/'helpers/003_runtime_inspector_repaired/stdout.log')
    fields=['cwd','sysroot','search_path','targets','imported_modules']
    equality={k:fresh[k]==oldraw[k] for k in fields};assert all(equality.values())
    assert all(fresh['environment'][n]==v for n,v in policy['effective_environment'].items())
    assert all(fresh['environment'][n] is None for n in policy['probe_absent_names'])
    preserved=[]
    for q in old['copied_project_bundle']:
        original=B/q['original_path'];frozen=W/'DELTA'/q['packaged_path']
        assert sha(original)==q['sha256']==sha(frozen)
        preserved.append({'path':q['original_path'],'sha256':q['sha256'],'bytes':q['bytes']})
    for q in old['identities']:
        if 'unchanged_canonical_acceptance' in q['kinds']:assert sha(Path(q['path']))==q['sha256']
    registry=read(B/'audit/claim_registry.json');assert sum(x['status']=='kernel_checked_faithful' for x in registry['claims'])==32
    failures=[{'path':str(p.relative_to(E)),'sha256':sha(p),'contents':read(p)} for p in E.glob('FAILURE_*.json')];assert len(failures)==1
    result={'task_id':'R04-F08-ENV-RECOVERY02','parent_task':admission['parent_task'],'closed_utc':now(),'disposition':'partial_new_metadata_binding_failure_no_checker_launched','failed_obligation':'Exact Python helper environment comparison found extra __CF_USER_TEXT_ENCODING; bind_refresh stopped before full identity/native provenance refresh. No new failure was acknowledged or bypassed.','old_LD_effect_or_wrong_native_resolution_claimed':False,'successful_metadata_inspector':{'receipt':'runs/001_inspector/RECEIPT.json','seconds':runs[0]['elapsed_seconds_including_cleanup'],'actual_recorded_effective_fields_match_policy':True,'recorded_loader_overrides_absent':True,'metadata_fields_equal_prior':equality,'targets':{x['target']:x['matched_names'] for x in fresh['targets']},'imported_modules':len(fresh['imported_modules'])},'preservation_validation_only':{'restart_bundle_files':len(preserved),'restart_bundle_bytes':sum(x['bytes'] for x in preserved),'all_current_and_frozen_restart_file_hashes_match_prior':True,'current_canonical_acceptance_hashes_match_prior':True,'complete_new_runtime_binding_obligation_satisfied':False,'no_acceptance_reinterpretation_of_failed_helper':True},'preserved_failure':failures,'diagnostic_launches':0,'fresh_launches':0,'fresh_success':False,'canonical_counts_unchanged':{'records':229,'original_proofs':32,'checked_refutations':1,'unfinished':196,'accepted_modules':61,'accepted_scoped_declarations':1025,'staged_modules':65,'staged_scoped_declarations':1113},'remaining_obligations':['Independent intake of partial recovery and a specific decision about the extra Python-observed __CF_USER_TEXT_ENCODING field; no automatic repair/retry.','A revised, independently reviewed same-environment binding strategy and explicit acknowledgment of this new failure if any later recovery is authorized.','Complete affected runtime/native provenance binding and final launch review.','All four original singleton default diagnostics remain unlaunched.','The one conditional fresh VerifyBirthWitness replay remains unlaunched; canonical B3 promotion still requires coordinator intake.'],'no_proof_source_dependency_rebuild_or_other_research':True,'research_gate':'not_met','full_formal_gate':'not_met','semantic_denominator_complete':False,'final_boundary_review_sha256':sha(E/'review/FINAL_BOUNDARY_REVIEW.json')}
    write(E/'RESULT.json',result)
    baseline={x['path']:x for x in read(W/'CACHE_BASELINE.json')};changed=[]
    for root in [B/'lean/.lake/build',B/'lean/.lake/packages']:
        for p in root.rglob('*'):
            if not p.is_file():continue
            st=p.stat();prior=baseline.get(str(p.relative_to(B)))
            if prior is None or (st.st_size,st.st_mtime_ns)!=(prior['size'],prior['mtime_ns']):changed.append(p)
    current=set(p for p in W.rglob('*') if p.is_file())|set(changed)
    owned=[p for p in E.rglob('*') if p.is_file() and 'DELTA' not in p.relative_to(E).parts]
    retained=max(sum(p.stat().st_size for p in current),sum(p.stat().st_blocks*512 for p in current));copy=max(sum(p.stat().st_size for p in owned),sum(p.stat().st_blocks*512 for p in owned))
    forecast={'retained_counted_once_bytes':retained,'enumerated_new_delta_max_file_bytes':copy,'finalization_reserve_bytes':16*1024**2,'total_bound_bytes':retained+copy+16*1024**2,'limit_bytes':256*1024**2,'new_or_changed_cache_files':len(changed),'old_DELTA_restart_bundle_copied':False,'physical_volume_certified':False};assert forecast['total_bound_bytes']<256*1024**2
    write(E/'FINAL_COPY_ADMISSION.json',forecast)
    owned.append(E/'FINAL_COPY_ADMISSION.json');D=E/'DELTA';D.mkdir();entries=[]
    for p in sorted(owned):
        rel=p.relative_to(E);dst=D/rel;dst.parent.mkdir(parents=True,exist_ok=True);h=sha(p);shutil.copy2(p,dst);assert sha(p)==h==sha(dst);entries.append({'path':str(rel),'bytes':dst.stat().st_size,'sha256':h})
    manifest={'task_id':result['task_id'],'created_utc':now(),'disposition':result['disposition'],'files':entries,'external_immutable_references':refs,'canonical_originals_unchanged':32,'checker_launches':0,'fresh_success':False,'scope':'Compact environment recovery evidence only; prior F08 DELTA/restart bytes remain external hash-bound references.'}
    write(D/'MANIFEST.json',manifest)
    for x in entries:assert (D/x['path']).stat().st_size==x['bytes'] and sha(D/x['path'])==x['sha256']
    for x in refs:assert sha(R/x['path'])==x['sha256']
    verification={'verified_utc':now(),'manifest_sha256':sha(D/'MANIFEST.json'),'all_packaged_hashes_and_sizes_match':True,'files':len(entries),'bytes':sum(x['bytes'] for x in entries),'prior_references_unchanged':True,'preservation_restart_files_verified':len(preserved),'no_new_runtime_binding_acceptance':True,'canonical_originals':32,'checker_launches':0}
    write(E/'DELTA_VERIFICATION.json',verification)
    current=set(p for p in W.rglob('*') if p.is_file())|set(changed);logical=sum(p.stat().st_size for p in current);allocated=sum(p.stat().st_blocks*512 for p in current)
    elapsed=time.monotonic()-T;charged=m.charges()+elapsed
    finalization={'command':['python3',str(Path(__file__).resolve())],'started_monotonic_scope':'Script body before final receipt/status serialization','elapsed_seconds_charged':elapsed,'normal_body_completion':True,'subprocesses_launched':0,'last_record_and_startup_overhead':'Covered by retained20second miscellaneous recovery allowance; no assertion of zero orchestration time.'}
    write(E/'FINALIZATION_RECEIPT.json',finalization)
    assert charged<=1800 and max(logical,allocated)+16*1024**2<256*1024**2
    ledger=E/'review/REVIEW_COMMAND_LEDGER.jsonl';review_rows=[json.loads(x) for x in ledger.read_text().splitlines()];drivers=[read(p) for p in E.glob('DRIVER_*.json')]
    closure={'task_id':result['task_id'],'parent_task':admission['parent_task'],'completed_utc':now(),'disposition':result['disposition'],'references':[{'path':str(p.relative_to(R)),'sha256':sha(p)} for p in [D/'MANIFEST.json',E/'DELTA_VERIFICATION.json',E/'FINALIZATION_RECEIPT.json',E/'review/FINAL_BOUNDARY_REVIEW.json',W/'FINAL_CLOSURE.json']],'cumulative_command_seconds':charged,'parent_accepted_seconds':171.13643658423098,'recovery_added_seconds':charged-171.13643658423098,'recovery_helper_seconds':sum(x['elapsed_seconds_including_cleanup'] for x in runs),'recovery_reviewer_seconds':sum(x['elapsed_monotonic_seconds'] for x in review_rows),'recovery_driver_uncovered_seconds':sum(x['uncovered_driver_overhead_seconds'] for x in drivers),'recovery_miscellaneous_allowance_seconds':20,'recovery_finalization_seconds':elapsed,'total_limit_seconds':1800,'remaining_seconds':1800-charged,'budget_reset':False,'prior_F06_seconds':1543.0796947509807,'prior_F07_seconds':1739.5631546280347,'all_failed_attempt_costs_retained':True,'diagnostic_launches':0,'fresh_launches':0,'fresh_success':False,'known_logical_bytes_entire_F08':logical,'known_allocated_file_bytes_entire_F08':allocated,'storage_reserve_bytes':16*1024**2,'storage_bound_including_reserve':max(logical,allocated)+16*1024**2,'storage_limit_bytes':256*1024**2,'new_changed_cache_files':len(changed),'APFS_physical_sharing_and_filesystem_metadata_unknown':True,'all_owned_metadata_helpers_returned_reaped_and_groups_absent':True,'finalizer_return_evidence':'Parent tool return is recorded separately after this script exits; this file does not self-certify process reaping.','child_reviewer_completed':True,'canonical_counts_unchanged':result['canonical_counts_unchanged'],'remaining_obligations':result['remaining_obligations'],'no_canonical_mutation':True,'both_global_gates':'not_met','unmeasured_reasoning_orchestration':'Not asserted zero; small commands/startup/final writing covered conservatively.'}
    write(E/'FINAL_CLOSURE.json',closure)
    p=R/'research/continuous_20261012/status/formal.json';s=read(p);s.update({'state':'ready_for_review','updated_at_utc':now(),'current_question':'Versioned F08 environment recovery closed partial; new binding-helper failure remains fail-closed.','current_milestone':result['disposition'],'next_action':result['remaining_obligations'][0],'current_batch_command_wall_seconds':charged,'current_batch_command_wall_seconds_completed':charged,'current_batch_running_replay_reservation_seconds':0,'closure_manifest':str((D/'MANIFEST.json').relative_to(R)),'closure_manifest_sha256':sha(D/'MANIFEST.json'),'current_final_closure':{'path':str((E/'FINAL_CLOSURE.json').relative_to(R)),'sha256':sha(E/'FINAL_CLOSURE.json')},'active_children':[],'automatic_continuation_allowed':False,'child_states':{'/root/b1_spectral':'completed_idle','/root/b2_hessian':'completed_idle','/root/source_delta_review':'completed_idle'}});s['cumulative_compute'].update({'F08_command_seconds_recorded_plus_conservative_misc':charged,'F08_recovery02_added_seconds':closure['recovery_added_seconds'],'checker_attempts':0,'fresh_attempts':0,'current_known_parent_processes':0,'recovery02_failed_metadata_helpers':1});s['current_batch_evidence'].update({'fresh_success':False,'canonical_B3_accepted':False,'recovery02_metadata_inspector_passed':True,'recovery02_binding_completed':False,'recovery02_checker_launches':0});s['artifacts']+=closure['references']+[s['current_final_closure']];write(p,s)
    print(json.dumps({'manifest_sha256':sha(D/'MANIFEST.json'),'files':len(entries),'bytes':verification['bytes'],'closure_sha256':sha(E/'FINAL_CLOSURE.json'),'cumulative_seconds':charged,'known_logical_bytes':logical,'known_allocated_bytes':allocated,'finalization_seconds':elapsed}))
if __name__=='__main__':
    try:main()
    except BaseException as x:
        write(E/f'FINALIZATION_FAILURE_{time.time_ns()}.json',{'error':repr(x),'traceback':traceback.format_exc(),'elapsed_seconds':time.monotonic()-T,'no_checker_admitted':True});raise
