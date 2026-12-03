"""Freeze a compact immutable F08 delta, never a canonical proof promotion."""
import argparse,datetime,hashlib,json,shutil
from pathlib import Path
W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for x in iter(lambda:f.read(4*1024**2),b''):h.update(x)
    return h.hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active'
assert not any((R/'research/continuous_20261012'/n).exists() for n in ['STOP','STOP.json'])
assert not (W/'DELTA').exists()
canonical=read(B/'audit/claim_registry.json');assert sum(x['status']=='kernel_checked_faithful' for x in canonical['claims'])==32
claims={x['id']:x for x in canonical['claims']};assert claims['F09-round4-B3']['status']!='kernel_checked_faithful'
attempts=[read(p) for p in sorted((W/'attempts').glob('*/RECEIPT.json'))]
diagnostics=[x for x in attempts if x['kind']=='diagnostic'];fresh=[x for x in attempts if x['kind']=='fresh']
assert len(diagnostics)<=4 and len(fresh)<=1
passed=bool(len(diagnostics)==4 and len(fresh)==1 and not list(W.glob('RUNNER_FAILURE_*.json')) and all(x['normal_exit_zero'] and x['process_reaped'] and x['process_group_absent_after_reap'] and x['identity_after_passed'] and x['within_attempt_cap'] for x in attempts) and sum(x['elapsed_seconds_including_reap'] for x in diagnostics)<=180 and fresh[0]['elapsed_seconds_including_reap']<=1200)
refs=[]
for path,h in [('round4/checkpoints/integrated_229_1025_R04_F06_20261013/MANIFEST.json','18d4c235a16ea53b5ac12451ef1edb62fdfbae08f217812b6c5410f5764273bc'),('round4/checkpoints/partial_229_1025_B3_strict1113_R04_F07_20261014/MANIFEST.json','f7809d2899a49d7eb1671a9bc009bea4f1d348ac2c6991fa90026b956ec2228f')]:
    assert sha(B/path)==h;refs.append({'path':str((B/path).relative_to(R)),'sha256':h,'copied_recursively':False})
disposition='fresh_replay_passed_proposed_B3_integration_pending_coordinator_intake' if passed else 'partial_no_fresh_acceptance'
summary={'task_id':'R04-F08-B3-REPLAY-RECOVERY-01','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'disposition':disposition,'canonical_counts_unchanged':{'records':229,'original_proofs':32,'refutations':1,'unfinished':196,'accepted_modules':61,'accepted_scoped_declarations':1025},'staged_strict_modules':65,'staged_strict_declarations':1113,'diagnostic_count':len(diagnostics),'diagnostic_normal_successes':sum(x['normal_exit_zero'] for x in diagnostics),'fresh_attempts':len(fresh),'fresh_success':passed,'checker_attempts':[{'target':x['target'],'kind':x['kind'],'returncode':x['returncode'],'termination':x['termination'],'normal_exit_zero':x['normal_exit_zero'],'seconds_including_reap':x['elapsed_seconds_including_reap'],'process_reaped':x['process_reaped'],'group_absent':x['process_group_absent_after_reap'],'identity_after_passed':x['identity_after_passed']} for x in attempts],'same_kernel_not_independent_implementation':True,'metadata_helper_failure_preserved':True,'prior_packages':refs,'runtime_bindings_sha256':sha(W/'RUNTIME_BINDINGS.json'),'scope':'Existing original B3 conjunction only; no theorem/source/model/paper/experiment changes; incremental checks never substitute for fresh success.','proposed_integration_only':passed,'canonical_mutations':False,'source_statement_sha256':claims['F09-round4-B3']['statement_sha256'],'resource_snapshot':{'path':'RESOURCE_SNAPSHOT.json','sha256':sha(W/'RESOURCE_SNAPSHOT.json'),'timing':'Before final freeze/helper completion; external final closure supplies final cumulative accounting.'},'remaining':['Coordinator independent receipt intake before any B3 promotion'] if passed else ['Preserve this exact failed or blocked attempt and obtain a specific bounded recovery decision; no automatic retry'], 'research_gate':'not_met','full_formal_gate':'not_met','semantic_denominator_complete':False}
write(W/'RESULT.json',summary)
if (W/'LAUNCH_ENVIRONMENT_BLOCKER.json').exists():
    blocker=read(W/'LAUNCH_ENVIRONMENT_BLOCKER.json')
    summary['disposition']='partial_prelaunch_environment_guard_blocked_no_checker_started'
    disposition=summary['disposition']
    summary['launch_blocker']={'path':'LAUNCH_ENVIRONMENT_BLOCKER.json','sha256':sha(W/'LAUNCH_ENVIRONMENT_BLOCKER.json'),'cause':'Inherited nonempty LD_LIBRARY_PATH failed the controller no-loader-overrides precondition after successful full identity guard; no Popen reached.','proven_wrong_library_resolution':False}
    summary['remaining']=[blocker['required_recovery']]
    write(W/'RESULT.json',summary)
if passed:
    source_review=B/'round4/resume_F07/corpus/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json'
    c=read(source_review)['claims']['F09-round4-B3']
    write(W/'PROPOSED_INTEGRATION.json',{'source_id':'F09-round4-B3','status':'PROPOSAL_ONLY_COORDINATOR_INTAKE_REQUIRED','canonical_source_unchanged':c['canonical_source'],'canonical_proof_source_unchanged':c['canonical_proof_source'],'statement_sha256':c['statement_sha256'],'complete_declaration_group':c['complete_declaration_group'],'source_review':str(source_review.relative_to(R)),'source_review_sha256':sha(source_review),'proposed_complete_original_count_if_accepted':33,'actual_canonical_complete_original_count':32,'fresh_receipt':'attempts/05_fresh/RECEIPT.json','actual_registry_edited':False})
paths=sorted(p for p in W.rglob('*') if p.is_file() and 'DELTA' not in p.relative_to(W).parts and not p.name.startswith('FINAL_CLOSURE') and p.name!='DELTA_VERIFICATION.json')
paths=[p for p in paths if not (p.relative_to(W).parts[0]=='helpers' and not (W/'helpers'/p.relative_to(W).parts[1]/'RECEIPT.json').exists())]
size=sum(p.stat().st_size for p in paths);allocated=sum(p.stat().st_blocks*512 for p in paths)
assert max(size,allocated)*2+32*1024**2<256*1024**2,'Cannot fit compact delta and overhead reserve'
write(W/'DELTA_COPY_ADMISSION.json',{'enumerated_source_files':len(paths),'enumerated_logical_bytes':size,'enumerated_allocated_bytes':allocated,'current_plus_copy_and32MiB_reserve_bound':max(size,allocated)*2+32*1024**2,'limit_bytes':256*1024**2,'external_prior_packages':refs,'dependency_cache_copied':False,'physical_volume_delta_certified':False})
paths.append(W/'DELTA_COPY_ADMISSION.json');D=W/'DELTA';D.mkdir();entries=[]
for src in paths:
    rel=src.relative_to(W);dst=D/rel;dst.parent.mkdir(parents=True,exist_ok=True);h=sha(src);shutil.copy2(src,dst);assert sha(src)==h==sha(dst)
    entries.append({'path':str(rel),'sha256':h,'bytes':dst.stat().st_size})
manifest={'schema_version':1,'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'task_id':summary['task_id'],'scope':'Compact F08 execution/provenance delta plus exact project restart bytes; prior F06/F07 packages referenced by immutable hash, no canonical promotion.','disposition':disposition,'canonical_original_proofs':32,'fresh_success':passed,'external_references':refs,'files':entries}
write(D/'MANIFEST.json',manifest)
print(json.dumps({'manifest':str((D/'MANIFEST.json').relative_to(R)),'sha256':sha(D/'MANIFEST.json'),'files':len(entries),'bytes':sum(x['bytes'] for x in entries),'fresh_success':passed}))
