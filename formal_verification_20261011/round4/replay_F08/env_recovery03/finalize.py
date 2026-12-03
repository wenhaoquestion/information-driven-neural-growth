"""Freeze this recovery's evidence only; successful replay is still a proposal."""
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
    spec=importlib.util.spec_from_file_location('f08_env03_runner',E/'runner.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.control()
    admission=read(E/'ADMISSION.json');refs=admission['preserved_references']
    for x in refs:assert sha(R/x['path'])==x['sha256']
    runs=[read(p) for p in sorted((E/'runs').glob('*/RECEIPT.json'))];metadata=[x for x in runs if x['role']=='metadata'];diags=[x for x in runs if x['role']=='diagnostic'];fresh=[x for x in runs if x['role']=='fresh']
    assert len(metadata)==1 and len(diags)<=4 and len(fresh)<=1
    cleanup=all(x['process_reaped'] and x['group_absent'] and x['cleanup_known'] for x in runs)
    assert cleanup,'Unconfirmed cleanup requires separate explicit preservation, no clean closure claim'
    guards=[read(p) for p in sorted((E/'guards').glob('*.json'))]
    failures=[{'path':str(p.relative_to(E)),'sha256':sha(p),'contents':read(p)} for p in E.glob('FAILURE_*.json')]
    expected=['Project.BirthWitness'+s for s in ['Geometry','Spectral','Model','Bounds']]
    passed=(not failures and len(diags)==4 and len(fresh)==1 and [x['target'] for x in diags]==expected and fresh[0]['target']=='VerifyBirthWitness' and all(x['success'] and x['within_cap'] and x['normal_exit_zero'] and x['identity_after_passed'] for x in diags+fresh) and sum(x['elapsed_seconds_including_cleanup'] for x in diags)<=180 and all(x['elapsed_seconds_including_cleanup']<=45 for x in diags) and fresh[0]['elapsed_seconds_including_cleanup']<=1200 and len(guards)==10 and all(x['passed'] for x in guards))
    registry=read(B/'audit/claim_registry.json');assert sum(x['status']=='kernel_checked_faithful' for x in registry['claims'])==32
    assert next(x for x in registry['claims'] if x['id']=='F09-round4-B3')['status']=='unformalized_source_statement'
    old=read(W/'RUNTIME_BINDINGS.json')
    for q in old['identities']:
        if 'unchanged_canonical_acceptance' in q['kinds']:assert sha(Path(q['path']))==q['sha256']
    binding=read(E/'BINDINGS.json') if (E/'BINDINGS.json').exists() else None
    role=read(E/'PYTHON_ROLE_ENVIRONMENT.json') if (E/'PYTHON_ROLE_ENVIRONMENT.json').exists() else None
    review=read(E/'review/LAUNCH_REVIEW.json') if (E/'review/LAUNCH_REVIEW.json').exists() else None
    if review:
        for p,h in review['approved_hashes'].items():assert sha(E/p)==h
    if passed:assert binding and role and review and review['launch_clearance']
    remaining=['Coordinator independent intake before any B3 promotion'] if passed else ['Independent intake of the exact retained failure or unperformed obligation; no automatic retry.','Successful bounded fresh replay still required before B3 promotion.']
    result={'task_id':admission['task_id'],'parent_task':admission['parent_task'],'closed_utc':now(),'disposition':'fresh_replay_passed_proposal_only' if passed else 'partial_no_fresh_acceptance','fresh_success':passed,'metadata_helper_count':len(metadata),'diagnostic_launches':len(diags),'diagnostic_successes':sum(x['success'] and x['identity_after_passed'] for x in diags),'fresh_launches':len(fresh),'checker_outcomes':[{k:x.get(k) for k in ['role','target','command','returncode','termination','error','normal_exit_zero','success','elapsed_seconds_including_cleanup','within_cap','process_reaped','group_absent','identity_after_passed']} for x in diags+fresh],'new_driver_failures':failures,'requested_child_map_sha256':sha(E/'ENVIRONMENT_POLICY.json'),'python_role_observation':role['allowed_exception'] if role else None,'python_extra_not_forwarded_to_children':True,'Lean_observed_fields_reused_from_ENV02':admission['reused_inspector'],'new_inspector_run':False,'runtime_binding_completed':binding is not None,'same_kernel_not_independent_implementation':True,'static_native_provenance_limit':'Static Mach-O load-command strings and pinned file identities; not exhaustive runtime-image resolution.','canonical_counts_unchanged':{'records':229,'original_proofs':32,'checked_refutations':1,'unfinished':196,'accepted_modules':61,'accepted_scoped_declarations':1025,'staged_modules':65,'staged_scoped_declarations':1113},'canonical_mutations':False,'new_theorem_dependency_build_corpus_O3_paper_experiment':False,'remaining_obligations':remaining,'research_gate':'not_met','full_formal_gate':'not_met','semantic_denominator_complete':False}
    write(E/'RESULT.json',result)
    if passed:
        f=B/'round4/resume_F07/corpus/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json';c=read(f)['claims']['F09-round4-B3']
        assert c['statement_sha256']=='5d48bff68e4a1370937a8e144c80a2e791317bfcd8aa116dfc2caf4166db5276'
        for k in ['canonical_source','canonical_proof_source']:assert sha(R/c[k]['path'])==c[k]['sha256']
        assert len(c['complete_declaration_group'])==97
        proposal={'status':'PROPOSAL_ONLY_COORDINATOR_INTAKE_REQUIRED','source_id':'F09-round4-B3','statement_sha256':c['statement_sha256'],'source':c['canonical_source'],'proof_source':c['canonical_proof_source'],'complete_declaration_group':c['complete_declaration_group'],'fidelity_review_path':str(f.relative_to(R)),'fidelity_review_sha256':sha(f),'actual_canonical_originals':32,'proposed_originals_if_independently_accepted':33,'strict_union':'65 modules/1113 scoped declarations remains staged until intake','canonical_registry_edited':False,'fresh_receipt':'runs/fresh05/RECEIPT.json'}
        write(E/'PROPOSED_INTEGRATION.json',proposal)
    baseline={x['path']:x for x in read(W/'CACHE_BASELINE.json')};changed=[]
    for root in [B/'lean/.lake/build',B/'lean/.lake/packages']:
        for p in root.rglob('*'):
            if not p.is_file():continue
            s=p.stat();oldrow=baseline.get(str(p.relative_to(B)))
            if oldrow is None or (s.st_size,s.st_mtime_ns)!=(oldrow['size'],oldrow['mtime_ns']):changed.append(p)
    current=set(p for p in W.rglob('*') if p.is_file())|set(changed);owned=[p for p in E.rglob('*') if p.is_file() and 'DELTA' not in p.relative_to(E).parts]
    retained=max(sum(p.stat().st_size for p in current),sum(p.stat().st_blocks*512 for p in current));copy=max(sum(p.stat().st_size for p in owned),sum(p.stat().st_blocks*512 for p in owned))
    forecast={'retained_F08_counted_once_bytes':retained,'enumerated_new_delta_file_bytes':copy,'reserve_bytes':16*1024**2,'forecast_total_bytes':retained+copy+16*1024**2,'limit_bytes':256*1024**2,'old_deltas_and_restart_bundle_copied':False,'changed_cache_files':[str(p.relative_to(B)) for p in changed],'physical_volume_certificate':False};assert forecast['forecast_total_bytes']<256*1024**2
    write(E/'FINAL_COPY_ADMISSION.json',forecast);owned.append(E/'FINAL_COPY_ADMISSION.json');D=E/'DELTA';D.mkdir();entries=[]
    for p in sorted(owned):
        rel=p.relative_to(E);dest=D/rel;dest.parent.mkdir(parents=True,exist_ok=True);h=sha(p);shutil.copy2(p,dest);assert sha(p)==h==sha(dest);entries.append({'path':str(rel),'bytes':dest.stat().st_size,'sha256':h})
    manifest={'task_id':admission['task_id'],'created_utc':now(),'disposition':result['disposition'],'fresh_success':passed,'files':entries,'external_immutable_references':refs,'canonical_originals_unchanged':32,'scope':'Compact ENV03 execution/binding delta; ENV02 successful inspector and all old proof/restart evidence referenced by hash.'};write(D/'MANIFEST.json',manifest)
    assert len({x['path'] for x in entries})==len(entries)
    for x in entries:assert (D/x['path']).stat().st_size==x['bytes'] and sha(D/x['path'])==x['sha256']
    for x in refs:assert sha(R/x['path'])==x['sha256']
    verification={'verified_utc':now(),'manifest_sha256':sha(D/'MANIFEST.json'),'files':len(entries),'bytes':sum(x['bytes'] for x in entries),'all_packaged_hashes_and_sizes_match':True,'external_references_unchanged':True,'fresh_success':passed,'canonical_originals_unchanged':32};write(E/'DELTA_VERIFICATION.json',verification)
    current=set(p for p in W.rglob('*') if p.is_file())|set(changed);logical=sum(p.stat().st_size for p in current);allocated=sum(p.stat().st_blocks*512 for p in current)
    elapsed=time.monotonic()-T;charged=m.charges()+elapsed;assert charged<=1800 and max(logical,allocated)+16*1024**2<256*1024**2
    write(E/'FINALIZATION_RECEIPT.json',{'elapsed_seconds_charged':elapsed,'scope':'In-process preservation/copy/verification/cache accounting body; no subprocesses launched','normal_body_completion':True,'startup_and_last_serialization':'Covered by retained10second ENV03 miscellaneous allowance; reasoning/orchestration unmeasured, not zero.'})
    ledger=E/'review/REVIEW_COMMAND_LEDGER.jsonl';review_seconds=sum(json.loads(x)['elapsed_monotonic_seconds'] for x in ledger.read_text().splitlines());drivers=[read(p) for p in E.glob('DRIVER_*.json')]
    closure={'task_id':admission['task_id'],'parent_task':admission['parent_task'],'completed_utc':now(),'disposition':result['disposition'],'fresh_success':passed,'references':[{'path':str(p.relative_to(R)),'sha256':sha(p)} for p in [D/'MANIFEST.json',E/'DELTA_VERIFICATION.json',E/'FINALIZATION_RECEIPT.json',W/'env_recovery02/FINAL_CLOSURE.json']],'cumulative_command_seconds':charged,'accepted_prior_seconds':admission['accepted_prior_seconds'],'new_added_seconds':charged-admission['accepted_prior_seconds'],'metadata_helper_seconds':sum(x['elapsed_seconds_including_cleanup'] for x in metadata),'checker_seconds':sum(x['elapsed_seconds_including_cleanup'] for x in diags+fresh),'diagnostic_seconds':sum(x['elapsed_seconds_including_cleanup'] for x in diags),'fresh_seconds':sum(x['elapsed_seconds_including_cleanup'] for x in fresh),'identity_guard_seconds':sum(x['elapsed_seconds'] for x in guards),'reviewer_seconds':review_seconds,'uncovered_driver_seconds':sum(x['uncovered_driver_overhead_seconds'] for x in drivers),'conservative_misc_seconds':10,'finalization_seconds':elapsed,'limit_seconds':1800,'remaining_seconds':1800-charged,'no_budget_reset_or_nested_double_charge':True,'all_failed_costs_retained':True,'prior_F06_seconds':1543.0796947509807,'prior_F07_seconds':1739.5631546280347,'known_logical_bytes_entire_F08':logical,'known_allocated_file_bytes_entire_F08':allocated,'storage_reserve_bytes':16*1024**2,'storage_bound_including_reserve':max(logical,allocated)+16*1024**2,'storage_limit_bytes':256*1024**2,'changed_cache_files':len(changed),'APFS_sharing_and_filesystem_metadata_unknown':True,'all_owned_child_processes_reaped_and_groups_absent':cleanup,'finalizer_return_evidence':'Recorded separately by parent tool after this script exits; not self-certified here.','reviewer_idle_before_execution':True,'canonical_counts_unchanged':result['canonical_counts_unchanged'],'canonical_mutations':False,'remaining_obligations':remaining,'both_global_gates':'not_met'};write(E/'FINAL_CLOSURE.json',closure)
    p=R/'research/continuous_20261012/status/formal.json';s=read(p);s.update({'state':'ready_for_review','updated_at_utc':now(),'current_question':'ENV03 execution closed; independent coordinator intake required.','current_milestone':result['disposition'],'next_action':remaining[0],'current_batch_command_wall_seconds':charged,'current_batch_command_wall_seconds_completed':charged,'current_batch_running_replay_reservation_seconds':0,'closure_manifest':str((D/'MANIFEST.json').relative_to(R)),'closure_manifest_sha256':sha(D/'MANIFEST.json'),'current_final_closure':{'path':str((E/'FINAL_CLOSURE.json').relative_to(R)),'sha256':sha(E/'FINAL_CLOSURE.json')},'active_children':[],'automatic_continuation_allowed':False,'child_states':{'/root/b1_spectral':'completed_idle','/root/b2_hessian':'completed_idle','/root/source_delta_review':'completed_idle'}});s['cumulative_compute'].update({'F08_command_seconds_recorded_plus_conservative_misc':charged,'F08_ENV03_added_seconds':closure['new_added_seconds'],'F08_ENV03_helper_seconds':closure['metadata_helper_seconds'],'F08_ENV03_reviewer_seconds':review_seconds,'F08_ENV03_finalization_seconds':elapsed,'checker_attempts':len(diags)+len(fresh),'fresh_attempts':len(fresh),'current_known_parent_processes':0});s['current_batch_evidence'].update({'fresh_success':passed,'canonical_B3_accepted':False,'proposed_integration_only':passed,'ENV03_runtime_binding_completed':binding is not None,'ENV03_checker_outcomes':result['checker_outcomes']});s['artifacts']+=closure['references']+[s['current_final_closure']];write(p,s)
    print(json.dumps({'manifest_sha256':sha(D/'MANIFEST.json'),'files':len(entries),'bytes':verification['bytes'],'closure_sha256':sha(E/'FINAL_CLOSURE.json'),'fresh_success':passed,'cumulative_seconds':charged,'known_logical_bytes':logical,'known_allocated_bytes':allocated}))
if __name__=='__main__':
    try:main()
    except BaseException as x:
        write(E/f'FINALIZATION_FAILURE_{time.time_ns()}.json',{'error':repr(x),'traceback':traceback.format_exc(),'elapsed_seconds':time.monotonic()-T,'no_checker_admitted':True});raise
