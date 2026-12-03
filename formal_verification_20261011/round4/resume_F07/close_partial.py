"""Preserve all current partial evidence, restore historical active bindings, and describe unmet gates."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
from datetime import datetime,timezone
B=Path(__file__).resolve().parents[2];R=B.parent;W=Path(__file__).resolve().parent;O=W/'unified';D=O/'partial_attempt'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active'
assert not any((R/'research/continuous_20261012'/s).exists() for s in ['STOP','STOP.json'])
assert not (O/'PARTIAL_CLOSURE.json').exists()
for target in ['replay','replay_delta']:
 d=read(O/target/'kernel_replay_receipt.json');assert d['exit_code']==124 and d['source_unchanged']
assert not (O/'INTEGRATION_RECEIPT.json').exists()
assert len(read(D/'technical/verified_declarations.json'))==1113
assert len(read(D/'technical/build_scope.json')['included_modules'])==65
assert all(c['exit_code']==0 for c in read(O/'build/build_commands.json'))
for f in read(D/'MANIFEST.json')['files']:assert sha(B/f['staged_path'])==f['sha256']
restored=[]
for group in ['technical','lean']:
 for before in sorted((O/'before'/group).glob('*')):
  if not before.is_file():continue
  active=B/group/before.name;staged=D/group/before.name
  assert sha(active)==sha(staged)
  shutil.copy2(before,active);assert sha(active)==sha(before)
  restored.append({'path':str(active.relative_to(B)),'sha256':sha(active),'partial_evidence':str(staged.relative_to(B)),'partial_sha256':sha(staged)})
write(O/'ACTIVE_BINDING_RESTORATION.json',{'at_utc':datetime.now(timezone.utc).isoformat(),'reason':'Both fresh replay gates timed out; preserve32accepted originals and1025accepted scoped declarations. Current .lake build caches remain generated partial65 artifacts, not accepted61 replay evidence. No new compilation was performed.','files':restored,'project_module_sources_restored_or_modified':False,'generated_olean_caches_accepted_as_baseline_evidence':False})
r=read(B/'audit/claim_registry.json');claims={c['id']:c for c in r['claims']}
assert len(claims)==229 and sum(c['status']=='kernel_checked_faithful' for c in claims.values())==32
assert r['proof_integration']['strict_scoped_declarations']==1025
assert claims['F09-round4-B3']['status']!='kernel_checked_faithful'
assert len(read(B/'technical/verified_declarations.json'))==1025
assert read(B/'technical/kernel_replay.json')['exit_code']==0
assert all(sha(B/p)==h for p,h in read(B/'technical/kernel_replay.json')['project_source_sha256'].items())
subprocess.run([sys.executable,str(W/'resource_snapshot.py')],check=True,cwd=B)
res=read(W/'RESOURCE_SNAPSHOT.json');corpus=read(W/'CORPUS_INTAKE.json')
assert res['current_command_wall_seconds']<=1800
report={'task_id':'R04-F07-B3-CORPUS-01','created_utc':datetime.now(timezone.utc).isoformat(),'disposition':'auditable_partial_no_new_original_promotion','canonical_counts':{'source_records':229,'complete_original_proofs':32,'checked_refutations':1,'unfinished':196,'scoped_declarations':1025,'stable_modules':61},'staged_partial':{'strict_modules':65,'strict_public_theorems':1113,'new_theorems':88,'definitions_separately_reviewed':29,'B3_group_theorems':97,'strict_build_type_axiom_dependency_checks':'passed','original_source_fidelity_review':'passed subject to unmet fresh replay gate','finite_positive_epsilon_actual_CE_statement':'Exact specified model; actual all-parameter CE gap >0.000384 is strictly compiled and source-reviewed, but no completed-original credit while replay gate remains unmet.','manifest':str((D/'MANIFEST.json').relative_to(B)),'manifest_sha256':sha(D/'MANIFEST.json')},'fresh_replay_attempts':[{'path':str((O/n/'kernel_replay_receipt.json').relative_to(B)),'sha256':sha(O/n/'kernel_replay_receipt.json'),'target':read(O/n/'kernel_replay_receipt.json')['command'][-1],'exit_code':124,'seconds':read(O/n/'kernel_replay_receipt.json')['elapsed_seconds']} for n in ['replay','replay_delta']],'fresh_F07_replay_passed':False,'active_replay_evidence':'Restored historical successful F06 receipt, with its original timestamp and source hashes; not a new F07 replay. The generated current .olean cache is not baseline replay evidence.','restoration_receipt':'round4/resume_F07/unified/ACTIVE_BINDING_RESTORATION.json','source_inventory':{k:corpus[k] for k in ['full_distinct_sources','full_source_lines','exact_byte_copies','new_source_lines','new_spans','canonical_records_added']},'resources':{'new_command_wall_seconds':res['current_command_wall_seconds'],'prior_F06_seconds':res['prior_command_wall_seconds'],'commands':res['commands'],'failed_commands_retained':res['failed_commands_retained'],'remaining_seconds':res['remaining_seconds'],'no_more_compiler_batches_admitted':True,'new_artifact_limit_bytes':536870912,'max_compiler_workers':2,'training_commands':0,'paid_compute':False,'final_storage':'Measured after freeze in external FINAL_CLOSURE.json;16MiB margin reserves unknown metadata/final receipt overhead.'},'B3_remaining':['Successful fresh same-kernel replay of the exact frozen B3 dependency closure under a newly admitted realistic time budget','Independent final replay receipt intake and immutable source/compiled-artifact binding','Canonical promotion and unified mapping only after those checks pass'],'O3':{'complete':False,'dependency_graph':'round4/resume_F07/O3_DEPENDENCY_GRAPH.json','next_lemma_plan':'round4/resume_F07/O3_NEXT_LEMMA_PLAN.md','new_compiler_commands':0,'prerequisite_B3_not_promoted':True},'paper':{'changed':False,'pages':163,'tex_sha256':sha(B/'manuscript/unified_research_paper.tex'),'pdf_sha256':sha(B/'output/unified_research_paper.pdf'),'new_compile_or_visual_review_claimed':False},'research_gate':'not_met','full_formal_gate':'not_met','semantic_denominator_complete':False,'next_bounded_action':'Reserve sufficient command-wall for the already compiled frozen VerifyBirthWitness closure, verify its staged sources/configs and generated artifacts, run one fresh replay, preserve any failures, then independently intake before B3 promotion. Do not restart proof construction or rerun experiments.'}
write(O/'PARTIAL_CLOSURE.json',report)
(O/'PARTIAL_CLOSURE.md').write_text(f'''# R04-F07 partial checkpoint

B3 has a strict compiled and independently source-reviewed proof for the specified actual finite-positive-epsilon Adam model, including the finite CE gap greater than0.000384. Its required fresh replay remains incomplete: VerifyAll timed out after600.039436seconds and VerifyBirthWitness after430.029488seconds, both exit124. Neither attempt receives success credit. No source record is promoted.

The accepted registry remains229 records:32 complete original proofs,1 checked refutation and196 unfinished, with61 stable modules and1025 scoped declarations. The65-module strict build and1113 actual type/axiom/dependency exports are separately preserved as partial evidence, including88 new theorems and29 separately reviewed definitions. The original B3 review and exact97-declaration group remain available for a future replay; they do not authorize a completed-original count now.

The current active technical bindings and generated import-source files have been restored to the accepted F06 scope after preserving all partial files. Their successful replay is historical F06 evidence. The generated current .olean cache is not used as proof of a new baseline replay.

The source-only inventory adds three full files,932lines and94contiguous reviewed segments, reaching87 distinct full sources,131 exact copies and22682lines. It adds zero canonical claim records or proof credits. The whole-corpus denominator remains incomplete.

All24 build/compiler/replay commands are charged: {res['current_command_wall_seconds']:.6f}seconds, including9 unsuccessful commands. Both timeout receipts and all worker attempts remain preserved. No further compiler batch is admitted under this1800second limit. Artifact accounting is completed after freezing the package.

O3 remains unproved, with its exact dependency graph and next two-newborn model lemma saved. The next bounded formal action is a realistically budgeted fresh replay of the already compiled B3 closure and independent receipt intake. The163-page conventional paper is unchanged; no experiment, training or held-out-data access occurred. Both global gates remain unmet.
''')
print(json.dumps(report['canonical_counts']|{'new_seconds':res['current_command_wall_seconds'],'new_originals':0}))
