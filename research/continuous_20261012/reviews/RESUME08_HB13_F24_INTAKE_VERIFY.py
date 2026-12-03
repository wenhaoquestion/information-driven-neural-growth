from pathlib import Path
import json, hashlib, math, ast, os
ROOT=Path.cwd().resolve(); R=ROOT/'formal_verification_20261011/round4/execution_F24'; V=ROOT/'experiment_line_20261011/round4/real_fair_execution_v6_candidate'; RECORDS=ROOT/'experiment_line_20261011/round4/real_fair_execution_v2/coordination/records'
OUT=ROOT/'research/continuous_20261012/reviews/RESUME08_HB13_F24_INTAKE.json'
checks=[]
def ck(name,passed,details=None):
 checks.append(dict(name=name,passed=bool(passed),details=details))
def read(p):return json.loads(Path(p).read_text())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
D={n:read(R/n) for n in ['HANDOFF.json','MANIFEST.json','FINAL_CLOSURE.json','EXECUTABLE_RESOURCE_HOST_REVIEW.json','RESOURCE_LEDGER.json','FINAL_SOURCE_STATE_VERIFICATION.json','CANONICAL_PRESERVATION.json','HOST_CAPABILITY_REVIEW.json','STARTUP_PARENT_EVIDENCE.json','CHILD_MANIFEST_INTAKE.json','review/resource/HANDOFF.json','review/resource/MANIFEST.json','review/resource/RESOURCE_SOURCE_FIXTURE_REVIEW.json','review/resource/RESOURCE_LEDGER.json']}
ck('root_manifest_expected',digest(R/'MANIFEST.json')=='48c78eda440cad6c3e43ea648a08a29c05066e8aa934ef3379022ea69e1db5d6')
ck('root_review_expected',digest(R/'EXECUTABLE_RESOURCE_HOST_REVIEW.json')=='5b8d246e2d5c3c8c66738597fc0aba20e1491f06a5d551d903086ec7b6870c19')
pins={}
def collect(x):
 if isinstance(x,dict):
  if isinstance(x.get('path'),str) and isinstance(x.get('sha256'),str) and len(x['sha256'])==64 and isinstance(x.get('bytes'),int):
   pins[(x['path'],x['sha256'],x['bytes'])]=x
  for y in x.values():collect(y)
 elif isinstance(x,list):
  for y in x:collect(y)
for x in D.values():collect(x)
pin_results=[]
for path,sha,size in sorted(pins):
 p=Path(path);inside=p.is_absolute() and p.is_relative_to(ROOT)
 exists=inside and p.is_file() and not p.is_symlink()
 actual=pin(p) if exists else None
 ok=exists and actual['sha256']==sha and actual['bytes']==size
 ck('stable_pin:'+path,ok,actual)
 pin_results.append(dict(path=path,expected_sha256=sha,expected_bytes=size,actual=actual,passed=bool(ok)))
m=D['MANIFEST.json'];ck('payload_count',len(m['files'])==m['file_count']==24)
ck('payload_bytes',sum(x['bytes'] for x in m['files'])==m['bound_payload_bytes']==523705)
ss=D['FINAL_SOURCE_STATE_VERIFICATION.json'];canon=D['CANONICAL_PRESERVATION.json'];rv=D['EXECUTABLE_RESOURCE_HOST_REVIEW.json'];ledger=D['RESOURCE_LEDGER.json'];h=D['HANDOFF.json']
ck('source_count',len(ss['source_map'])==123)
ck('E21_payload_count',len(ss['package_payload'])==94)
ck('canonical_27',len(canon['checks'])==27)
ck('canonical_partition',canon['partition']==[242,38,1,4,199])
ck('canonical_semantics',canon['full_semantics']==[108,154,24695] and canon['partial_lines']==0 and canon['paper_pages']==167)
ck('canonical_global_gates_unmet',canon['both_global_gates']=='not_met' and canon['new_proof_semantic_empirical_credit']==0)
absence=[]
for x in ss['future_and_target_paths']:
 p=Path(x['path']);ok=not p.exists() and not p.is_symlink();ck('future_absence:'+str(p),ok);absence.append(dict(path=str(p),absent=ok))
ph=ss['historical_phase'];ck('historical_failed_phase_exact',digest(ph['path'])=='c4985e0a6702f0e907ee143c4d1a21b02b93461f73328decd54260818ce79b91' and read(ph['path'])['phase']=='target_failed_unknown')
spec=read(V/'RUNTIME_SPEC_TEMPLATE.json')['spec'];parent_states=[]
for key in ['outer_root','output_root','overhead_root']:
 leaf=Path(spec['paths'][key]);par=leaf.parent
 ok=not par.exists() and not par.is_symlink() and not leaf.exists() and not leaf.is_symlink()
 ck('missing_runtime_parent:'+key,ok)
 parent_states.append(dict(key=key,parent=str(par),leaf=str(leaf),parent_absent=not par.exists(),leaf_absent=not leaf.exists()))
outer=(V/'outer.py').read_text();host=(V/'host_boundary.py').read_text();protocol=(V/'HOST_EXECUTION_PROTOCOL.md').read_text();launcher=(V/'launcher.py').read_text();observer=(V/'observer.py').read_text()
ck('outer_fixed_root',"ROOT=BASE/'outer_runs/FAIR01_main_20114300_candidate_attempt01'" in outer)
ck('outer_ancestor_reject',"if current.is_symlink() or not current.is_dir():raise RuntimeError('outer ancestor absent/linked')" in outer)
ck('outer_leaf_exclusive_not_parents',"ROOT.mkdir(mode=0o700,exist_ok=False)" in outer)
ht=ast.parse(host);stage=next(n for n in ht.body if isinstance(n,ast.FunctionDef) and n.name=='stage');stage_text=ast.get_source_segment(host,stage)
ck('stage_only_host_inputs_directory',"INPUTS.mkdir(mode=0o700)" in stage_text and not any(s in stage_text for s in ['outer_runs','overhead','output_root','outer_root']))
ck('protocol_no_runtime_parent_preparation',not any(x in protocol for x in ['outer_runs','overhead_root','output_root','prepare_runtime_parents']))
ck('commit_consumes_before_run',"intent_sha=once(io,ROOT,intent,ownership)" in host and "'host_not_started':True" in host)
ck('launcher_overhead_leaf_no_parent',"overhead=Path(a['paths']['overhead_root']);overhead.mkdir(mode=0o700,exist_ok=False)" in launcher)
ck('observer_output_leaf_no_parent',"Path(a['paths']['output_root']).mkdir(mode=0o700,exist_ok=False)" in observer)
ck('HOLD_single_specific_finding',rv['decision']=='HOLD' and len(rv['findings'])==1 and rv['findings'][0]['id']=='F24-OPEN01')
ck('HOLD_no_approval',not rv['execution_admission_granted'] and not rv['entry_approval_created'] and not h['target_or_application_execution'])
cap=D['HOST_CAPABILITY_REVIEW.json'];prov=cap['provenance'];tim=cap['timing_and_cleanup']
ck('provider_provenance_future_not_certified',prov['actual_runtime_receipt_provenance_certified'] is False and cap['all_genuine_future_receipts_remain_unobserved'] is True)
ck('request_id_not_native_field',prov['external_request_id_is_coordinator_retained_envelope_field'] and prov['no_native_same_named_field_declared'] and prov['chunk_id_is_not_documented_provider_request_id'])
ck('no_provider_PID_clock_reap_claim',prov['native_process_PID_start_end_reap_or_clock_domain_not_declared'])
ck('cost_not_wall_lifetime',tim['tool_wait_cost_distinct_from_runtime'])
ck('clock_not_fake_currtime_monotonic',cap['tools']['clock__curr_time']['not_same_host_monotonic_proof'])
ck('provider_not_execution_PASS',next(x for x in rv['checks'] if x['name']=='actual_provider_fields')['decision']=='COMPATIBLE_WITH_FUTURE_OBLIGATIONS')
ck('static_timing_scope',next(x for x in rv['checks'] if x['name']=='clock_and_owned_reap_chain')['decision']=='PASS_STATIC_SCOPED')
# Read only actual canonical receipts, not copies; each lease ID is charged once.
rows=ledger['closed_records'];ids=[x['lease_id'] for x in rows];ck('unique_31_prior_receipts',len(ids)==len(set(ids))==31)
receipt_results=[]
for row in rows:
 p=Path(row['path']);a=read(p)
 for key,actual,expected in [('id',a['id'],row['lease_id']),('role',a['role'],'formal'),('task',a['task'],'R04-F24-CANDIDATE-EXECUTABLE-REVIEW01'),('phase',a['phase'],'closure'),('reaped',a.get('child_reaped'),True),('cleanup_unknown',a.get('child_cleanup_unknown'),False),('returncode',a.get('returncode'),row['returncode']),('charge',a['conservative_command_charge_seconds'],row['charge_seconds']),('elapsed',a['elapsed_seconds'],row['elapsed_seconds'])]:ck('receipt:'+a['id']+':'+key,actual==expected)
 ck('receipt:'+a['id']+':ceil_rule',a['conservative_command_charge_seconds']==math.ceil(a['elapsed_seconds'])+1)
 receipt_results.append(dict(**pin(p),id=a['id'],owner=row['owner'],charge_seconds=a['conservative_command_charge_seconds'],elapsed_seconds=a['elapsed_seconds'],returncode=a['returncode'],start_unix=a['start_unix'],end_unix=a['end_unix']))
finalpath=Path(ledger['final_command']['canonical_record']);f=read(finalpath)
for k,val in {'id':'6f78e6ad85c04cf3aaa0f335796a8693','task':'R04-F24-CANDIDATE-EXECUTABLE-REVIEW01','role':'formal','phase':'closure','returncode':0,'child_reaped':True,'child_cleanup_unknown':False}.items():ck('final_receipt:'+k,f.get(k)==val)
ck('final_charge_actual2',f['conservative_command_charge_seconds']==math.ceil(f['elapsed_seconds'])+1==2)
ck('final_not_charged_before',f['id'] not in ids)
prior_charge=sum(x['charge_seconds'] for x in receipt_results);manual=ledger['manual_initial_pwd']['charged_seconds'];total=prior_charge+manual+f['conservative_command_charge_seconds']
ck('prior62_manual2',prior_charge==62 and manual==2 and ledger['known_charge_including_manual_before_final']==64)
ck('actual66_retired534',total==66 and 600-total==534)
ck('child_once10_20',sum(x['owner']=='resource_child' for x in receipt_results)==10 and sum(x['charge_seconds'] for x in receipt_results if x['owner']=='resource_child')==20)
childfinal=D['review/resource/HANDOFF.json']['final_external_receipt']['id'];ck('child_final_in_parent_once',ids.count(childfinal)==1)
childledger=D['review/resource/RESOURCE_LEDGER.json'];ck('parent21_plus_final1',sum(x['owner']=='root' for x in receipt_results)==21)
failures=[x for x in receipt_results if x['returncode']!=0];ck('three_read_failures_kept',len(failures)==3 and all(x['charge_seconds']==2 for x in failures))
all_times=sorted(receipt_results+[dict(start_unix=f['start_unix'],end_unix=f['end_unix'],id=f['id'])],key=lambda x:x['start_unix']);overlaps=[(a['id'],b['id']) for a,b in zip(all_times,all_times[1:]) if b['start_unix']<a['end_unix']];ck('no_observed_command_overlap',not overlaps)
ck('closure_matches_HOLD',D['FINAL_CLOSURE.json']['decision']=='HOLD' and D['FINAL_CLOSURE.json']['specific_blocker'].startswith('F24-OPEN01'))
report=dict(schema='RESUME08-HB13-F24-independent-intake-v1',task_id='RESUME08-HB13-F24-INTAKE01',decision='accepted_complete_HOLD_delivery_no_execution_admission' if all(x['passed'] for x in checks) else 'intake_failure_requires_resolution',checks=checks,checks_passed=sum(x['passed'] for x in checks),checks_total=len(checks),failed_checks=[x for x in checks if not x['passed']],bindings={n:pin(R/n) for n in ['HANDOFF.json','MANIFEST.json','FINAL_CLOSURE.json','EXECUTABLE_RESOURCE_HOST_REVIEW.json','HOST_CAPABILITY_REVIEW.json']},counts=dict(manifest_payloads=24,unique_stable_pin_tuples=len(pins),E21_current_sources=123,E21_payloads=94,canonical_anchors=27,absent_future_and_target_paths=len(absence),runtime_parents_absent=3,F24_prior_closed_receipts=31,F24_final_closed_receipts=32,resource_child_receipts_included_once=10),pin_results=pin_results,absences=absence,parent_evidence=parent_states,static_counterexample='With authentic future authority and every preceding check successful, the documented stage/commit/run chain leaves three fixed runtime parents absent. If outer is reached, its mandatory ancestor rejection precedes claim/bootstrap/learner after earlier H/S attempt commitment. This is a source-level conditional counterexample, not an attempted candidate or measured runtime failure.',provider_scope='Current exec_command/write_stdin declaration fields match reviewed optional session/completion/output/waiting-cost capabilities. external_request_id is trusted coordinator envelope provenance, not a native provider field; chunk_id is not a process/request identity. Future actual request/response, same-clock retain timestamp and owned H/S completion are required. No fake envelope establishes them. Accepted only at the finite HB10 trusted boundary, not runtime certification.',author_cost=dict(allocation_seconds=600,prior_closed_receipts=31,prior_charge_seconds=prior_charge,manual_initial_pwd_charge_seconds=manual,manual_pwd_evidence_limit='Recorded initial pwd tool chunk and returncode; separate from canonical lease receipts.',final_receipt={**pin(finalpath),**{k:f[k] for k in ['id','returncode','child_reaped','child_cleanup_unknown','conservative_command_charge_seconds','elapsed_seconds']}},actual_total_charge_seconds=total,retired_seconds=600-total,remaining_seconds=0,measured_32_receipt_elapsed_seconds=sum(x['elapsed_seconds'] for x in receipt_results)+f['elapsed_seconds'],failures_preserved=failures,overlaps=overlaps,child_cost_counted_once=True,unknown_reasoning_native_transport_cost_not_zero=True),nonclaims=['No target approval, ENTRY creation or candidate consumption.','No application imports, fixtures, runtime probes, scientific code, NumPy/RNG/data/test/model access.','No new proof, semantic count or performance evidence.','Static resource, clock and provider compatibility retains all actual future evidence obligations.','Original failed screened slot and historical target_failed_unknown remain unchanged.'],intake_failures=[dict(kind='IndexError',tool_chunk='8ae462',detail='Requested source excerpt through line47 of 45-line protocol; no source mutation; corrected bounds in chunk093f54. Actual canonical lease failure is charged and retained.')],intake_truncation='No tool-level truncated output observed in this intake; first read explicitly limited each large file to22000 characters and complete required review was within that size.',intake_own_budget=dict(allocated_seconds=120,output_cap_bytes=16777216,remaining_policy='All unused budget retires at final publication; final actual canonical receipt is external and settled by root once.'))
OUT.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(dict(report=str(OUT),sha256=digest(OUT),passed=report['checks_passed'],total=report['checks_total'],failed=report['failed_checks'],pins=len(pins),charge=total,retired=600-total),ensure_ascii=False))
