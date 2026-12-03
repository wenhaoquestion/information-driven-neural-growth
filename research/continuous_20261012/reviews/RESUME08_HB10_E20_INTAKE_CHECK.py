from pathlib import Path
import json, hashlib, math, os, datetime
ROOT=Path.cwd(); P=ROOT/'experiment_line_20261011/round4/real_fair_execution_v5_candidate'; V4=P.parent/'real_fair_execution_v4_candidate'; REV=ROOT/'research/continuous_20261012/reviews'; TASK='RESUME08-HB10-E20-INTAKE01'
checks=[];bindings={}; failures=[]
def check(name,ok,detail=None):
 checks.append({'name':name,'pass':bool(ok),'detail':detail})
 if not ok: failures.append(name)
def read(p):return json.loads(Path(p).read_text())
def pin(p):
 p=Path(p);b=p.read_bytes();v={'path':str(p.resolve()),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)};bindings[str(p.resolve())]=v;return v
def verify(v,label):
 p=Path(v['path']);check(label+':exists',p.is_file())
 if not p.is_file():return
 a=pin(p);check(label+':sha256',a['sha256']==v['sha256'])
 if 'bytes' in v:check(label+':bytes',a['bytes']==v['bytes'])
def refs(obj,label):
 if isinstance(obj,dict):
  if isinstance(obj.get('path'),str) and isinstance(obj.get('sha256'),str):verify(obj,label)
  else:
   for k,v in obj.items():refs(v,label+'.'+k)
 elif isinstance(obj,list):
  for i,v in enumerate(obj):refs(v,label+'.'+str(i))
H=read(P/'HANDOFF.json');C=read(P/'CLOSURE.json');M=read(P/'MANIFEST.json');S=read(P/'SOURCE_MANIFEST.json');L=read(P/'RESOURCE_LEDGER.json');R=read(P/'RESOURCE_ENVELOPE.json');T=read(P/'RUNTIME_SPEC_TEMPLATE.json');E=read(P/'ENTRY_CLOSURE_CONTRACT.json');HR=read(P/'HOST_EXECUTION_REQUIREMENTS.json')
for name in ['HANDOFF.json','CLOSURE.json','MANIFEST.json','SOURCE_MANIFEST.json','RESOURCE_LEDGER.json','RESOURCE_ENVELOPE.json','RUNTIME_SPEC_TEMPLATE.json','ENTRY_CLOSURE_CONTRACT.json','HOST_EXECUTION_REQUIREMENTS.json']:pin(P/name)
refs(H,'handoff');refs(C,'closure')
check('manifest_count',M['count']==len(M['files'])==108)
for i,v in enumerate(M['files']):verify(v,'payload'+str(i))
check('source_count',len(S['files'])==len(S['source_files'])==112)
for i,v in enumerate(S['files']):verify(v,'source'+str(i));check('source_map'+str(i),S['source_files'].get(v['path'])==v['sha256'])
check('source_size_sum',sum(v['bytes'] for v in S['files'])==S['source_bounds']['source_bytes']==2185117)
check('future_capacity',S['source_bounds']['effective_count_including_five_future_documents']==117)
check('source_future_combined_bytes',S['source_bounds']['source_bytes']+S['source_bounds']['future_document_reserved_bytes']==S['source_bounds']['combined_source_bytes_upper']==3643293)
for k,p in S['future_documents_absent'].items():check('future_absent:'+k,not Path(p).exists())
check('five_future_names',len(S['future_documents_absent'])==5 and S['future_documents_absent']==C['future_documents_absent'])
source_map=dict(S['source_files']);source_map.update({p:'0'*64 for p in S['future_documents_absent'].values()})
map_bytes=len(json.dumps(source_map,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode());check('effective_map_bytes',map_bytes==S['source_bounds']['effective_map_bytes_using_64_character_placeholder_digests']==27204,{'actual':map_bytes})
refs(S['historical_science_evidence'],'historical_science');refs(S['science_unchanged_evidence'],'science_delta')
V=read(P/'preparation/SOURCE_STATIC_VALIDATION.json');refs(V['v4_manifest'],'v4manifest');V4M=read(V4/'MANIFEST.json');check('v4_payload_count',len(V4M['files'])==164)
for i,v in enumerate(V4M['files']):verify(v,'v4_payload'+str(i))
check('unchanged_root_count',len(V['unchanged_v4_root_modules'])==38)
for n in V['unchanged_v4_root_modules']:check('v4_root_unchanged:'+n,pin(P/n)['sha256']==pin(V4/n)['sha256'])
check('changed_root_scope',V['changed_root_modules']==['admission_policy.py','command_lease.py','entry_dispatch.py','runtime_contract.py'])
for i,row in enumerate(S['baseline_migration']):
 check('migration_old'+str(i),pin(row['old_path'])['sha256']==row['old_sha256']);check('migration_new'+str(i),pin(row['new_path'])['sha256']==row['new_sha256'])
refs(R['baseline_binding'],'resource_baseline');check('resource_baseline_exact',read(R['baseline_binding']['path'])==R['baseline_document'])
for p,h in R['new_source_pins'].items():check('resource_pin:'+p,pin(p)['sha256']==h)
refs(R['source_delta'],'resource_delta');refs(R['runtime_manifest_binding'],'runtime_manifest');refs(R['reproduction']['old_generator'],'historical_generator')
for k,v in R['delta_total_upper'].items():check('delta_sum:'+k,sum(row[k] for row in R['delta_rows'])==v)
base=R['baseline_document']['outside_and_self_accounting']['total_upper']
for k,v in R['delta_total_upper'].items():check('total_once:'+k,base[k]+v==R['total_upper'][k])
check('resource_fsync',R['total_upper']['fsync_calls']==1041729)
check('protected_failure_capacity',R['storage']['external_protected_closure_bytes']==67108864 and R['storage']['total_partition_bytes']+67108864<=1073741824)
check('host_still_open',R['complete'] is False and R['whole_invocation_closed'] is False and HR['actual_host_implementation'] is None and HR['actual_host_source_pin'] is None and HR['actual_host_record'] is None)
refs(E['sources'],'entry_source');refs(E['future_command_not_executable_as_published']['host_required'],'host_requirement');refs(E['historical_phase'],'historical_phase')
check('exact_historical_phase_sha',E['historical_phase']['sha256']=='c4985e0a6702f0e907ee143c4d1a21b02b93461f73328decd54260818ce79b91')
check('same_shared_lock_paths',E['locks']['paths']==[str(P.parent/'real_fair_execution_v2/coordination'/n) for n in ['phase.lock','slot0.lock','slot1.lock']])
for k in ['active','root']:check('no_actual_entry_artifact:'+k,not Path(E['retention'][k]).exists())
check('zero_target_admission',all(d.get('execution_admission') is False for d in [H,C,S,R,T,E,HR]))
check('zero_target_count',H['new_target_attempts']==C['new_target_attempts']==L['new_target_attempts']==0)
check('zero_fixture_evidence',L['fixtures']['executions']==L['fixtures']['charge_seconds']==L['fixtures']['output_bytes']==0 and V['fixtures_executed']==0)
check('science_parameters_unchanged',C['scientific_scope']['epochs']==120 and C['scientific_scope']['checkpoints']==25 and C['scientific_scope']['candidate_seed']==20114300 and not C['scientific_scope']['scientific_budget_or_selection_changed'])
check('no_F24_dispatch_claim',H['F24_dispatched'] is False and C['F24_dispatched'] is False)
check('no_r1_recovery_claim',C['scientific_scope']['full_R1_recoverable'] is False)
refs(T['source_manifest'],'template_source');refs(T['entry_closure_contract'],'template_entry');refs(T['host_execution_requirements'],'template_host')
check('nested_source_map_consistent',T['spec']['source_files']==S['source_files'])
cb=len(json.dumps(T['spec'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode());check('nested_canonical_materialized_bytes',cb==T['materialized_spec_bytes']==34643)
COR=read(P/'preparation/TIME_LABEL_CORRECTION.json');refs(COR['after'],'time_correction_after');refs(COR['review'],'prior_review')
TR=read(P/'review/E20_TIME_LABEL_DELTA_REVIEW.json');MC=read(P/'review/E20_SERIALIZATION_METHOD_CORRECTION.json');refs(TR['reviewed_pins'],'latest_time_review');refs(MC['review_preserved'],'method_prior');refs(MC['runtime_template'],'method_template')
check('cleanup_label_corrected',E['time']['L_cleanup_deadline']==895 and E['time']['L_work_poll_deadline']==893 and E['time']['O_cleanup_deadline']==880)
check('method_correction_independently_reproduced',MC['match'] is True and MC['declared_materialized_spec_bytes']==MC['actual_canonical_bytes']==cb)
FR=read(P/'review/E20_FINAL_SOURCE_REVIEW.json');ER=read(P/'review/E20_ENTRY_INDEPENDENT_REVIEW.json');RR=read(P/'review/E20_RESOURCE_DELTA_REVIEW.json')
refs(FR['entry_source_pins'],'review_final_entry');refs(RR['resource_envelope_binding'],'review_resource_current');check('resource_review_matches_arithmetic',RR['new_total_upper']==R['total_upper'] and RR['delta_total_upper']==R['delta_total_upper'])
# Earlier review metadata is intentionally retained; bind its declared before state to append-only correction, not current bytes.
for n,v in COR['before'].items():check('prior_metadata_history:'+n,any(x['path']==v['path'] and x['sha256']==v['sha256'] for x in FR['document_pins']))
check('old_findings_preserved',len(ER['findings'])>=1 and len(FR['findings'])==1 and TR['prior23_of24_and_finding_retained'] is True)
entry_lines=(P/'entry_dispatch.py').read_text().splitlines()
check('failed_read_prefix_accounting_order',next(i for i,x in enumerate(entry_lines) if 'self.read_bytes+=len(raw)' in x.replace(' ',''))<next(i for i,x in enumerate(entry_lines) if 'after=os.fstat' in x.replace(' ','')))
receipts=[]
for i,x in enumerate(L['closed_receipts']):
 verify(x['canonical'],'receipt_canonical'+str(i));verify(x['copy'],'receipt_copy'+str(i));d=read(x['canonical']['path']);receipts.append(d)
 check('receipt_identity'+str(i),d['task']==L['task'] and d['role']=='experiments' and d['phase']=='closure')
 check('receipt_closed'+str(i),d['returncode']==x['returncode'] and d['child_reaped'] is True and d['child_cleanup_unknown'] is False and 'end_unix' in d)
 check('receipt_charge'+str(i),math.ceil(d['elapsed_seconds'])+1==d['conservative_command_charge_seconds']==x['charge_seconds'])
final_path=Path(H['final_publication_receipt']['path']);f=read(final_path);pin(final_path);receipts.append(f)
check('final_exact_identity',f['id']=='789c7555dc1b4878b6d2a17853dea35f' and f['task']==L['task'] and f['role']=='experiments' and f['phase']=='closure')
check('final_closed',f['returncode']==0 and f['child_reaped'] is True and f['child_cleanup_unknown'] is False and 'end_unix' in f)
check('final_charge',math.ceil(f['elapsed_seconds'])+1==f['conservative_command_charge_seconds']==2)
check('31_prior_unique',len(L['closed_receipts'])==len({d['id'] for d in receipts[:-1]})==31)
check('62_prior_plus4',sum(d['conservative_command_charge_seconds'] for d in receipts[:-1])==62 and L['manual_bootstrap_charge_seconds']==4 and L['closed_charge_including_manual_seconds']==66)
actual=sum(d['conservative_command_charge_seconds'] for d in receipts)+4
check('actual_not_cap_upper',actual==68 and L['conservative_total_charge_upper_seconds']==97 and L['allocation_seconds']-actual==532)
check('all_nontraining_receipts',all(d['phase']=='closure' and d['target_admission_granted_by_lease'] is False for d in receipts))
check('all_scopes_source_only',V['project_code_executed'] is False and C['target_executed'] is False and R['target_executed'] is False)
report={'schema':'RESUME08-HB10-E20-INDEPENDENT-INTAKE-v1','task_id':TASK,'at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'decision':'ACCEPT_SOURCE_ONLY_INCOMPLETE_ADMISSION' if not failures else 'INTAKE_HOLD_CHECK_FAILURE','execution_admission':False,'scientific_acceptance':False,'checks_total':len(checks),'checks_passed':sum(c['pass'] for c in checks),'failed_checks':failures,'counts':{'payloads':108,'current_sources':112,'future_documents_absent':5,'effective_sources':117,'resource_source_pins':len(R['new_source_pins']),'v4_payloads_unchanged':164,'v4_root_modules_unchanged':38,'prior_command_receipts':31,'final_command_receipts':1,'fixture_executions':0,'target_executions':0},'E20_cost':{'actual_charge_seconds':actual,'retired_seconds':600-actual,'remaining_seconds':0,'provisional97_is_not_actual':True,'manual_charge_seconds':4,'canonical_measured_receipts_seconds':sum(d['elapsed_seconds'] for d in receipts),'final_receipt':pin(final_path)},'gap_disposition':E['gap_status'],'host_boundary_recommendation':'A trusted coordinator durable prelaunch once-only journal plus one pinned stdlib supervisor is sufficient in principle. Freeze authorized identity/source/argv/env and no-retry uncertainty rule before physical invocation; retain supervisor monotonic launch/exit/reap/timeout/finalization observations and actual external receipt. Distinguish supervisor interval, coordinator/tool interval, and unknown native/bootstrap/transport residual. No recursive observer or global descendant proof is required. Operational <=900 timeout policy is not a hard completion guarantee; observed overruns remain failures/costs, not zero.','remaining_concrete_integration':'Actual pinned host entry and exact prelaunch/end receipt schemas/paths, genuine future authority, finite added cost/IO accounting and once-only failure disposition are not bound. Current source is not executable admission.','historical_reviews':'Earlier entry/read accounting finding and23/24 time-label review remain untouched. Append-only correction binds final labels and canonical34643-byte spec; independently recomputed here.','limitations':['Read/hash/scalar-JSON intake only; no project imports, fixtures, numerical execution, datasets, NumPy, science RNG, or process probes.','Zero execution statement is supported by receipts, declared scope and absent actual entry artifacts, not an OS-global event completeness proof.','Resource aggregate arithmetic and bindings checked; not a second whole-source semantic proof or a900-second success/RSS guarantee.'],'verified_bindings':list(bindings.values()),'checks':checks,'own_accounting':{'allocation_seconds':120,'prior_intake_failure':'One KeyError baseline lookup; preserved in actual canonical receipt, charged.','output_truncation':'Two early overly large metadata outputs were truncated; later targeted reads and this bounded script provide exact checks.','current_publication_receipt_id':os.environ.get('E15_COMMAND_LEASE_ID'),'current_receipt_unclosed_at_write':True}}
out=REV/'RESUME08_HB10_E20_INTAKE.json';out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'report':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'checks':len(checks),'passed':report['checks_passed'],'failures':failures,'cost':report['E20_cost'],'receipt':os.environ.get('E15_COMMAND_LEASE_ID')},ensure_ascii=False))
