import json, hashlib, math, time
from pathlib import Path
ROOT=Path.cwd()
P=ROOT/'theory_line_20261011/round4/fair_attrition_v1'
R=ROOT/'experiment_line_20261011/round4/real_fair_execution_v2/coordination/records'
OUT=ROOT/'research/continuous_20261012/reviews/RESUME08_HB06_THEORY_INTAKE.json'
TASK='RESUME08-HB06-INTAKE-T01'
checks=[]
def ck(name, condition, detail=None):
 checks.append({'check':name,'pass':bool(condition),'detail':detail})
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text())
manifest=read(P/'MANIFEST.json'); bindings=read(P/'SOURCE_BINDINGS.json')
for row in manifest['files']:
 f=P/row['path']; ck('payload:'+row['path'],f.is_file() and len(f.read_bytes())==row['bytes'] and sha(f)==row['sha256'])
ck('payload_count',len(manifest['files'])==manifest['bound_file_count']==47)
ck('payload_bytes',sum(r['bytes'] for r in manifest['files'])==manifest['bound_bytes'])
mutable=['CURRENT_CONTROL','STATUS_AT_START']
for key,row in bindings.items():
 f=P/row['snapshot']; ck('snapshot:'+key,sha(f)==row['sha256'] and f.stat().st_size==row['bytes'] and len(f.read_text().splitlines())==row['lines'])
 if key not in mutable: ck('original_binding:'+key,sha(ROOT/row['path'])==row['sha256'])
quotes=read(P/'RULE_QUOTES.json')
for i,q in enumerate(quotes):
 source=bindings[q['source_key']]
 ck('verbatim_quote:'+str(i),q['sha256']==source['sha256'] and q['path']==source['path'] and (P/source['snapshot']).read_text().splitlines()[q['line']-1]==q['verbatim'])
mat=read(P/'ORIGINAL_20_SLOT_MATRIX.json'); template=read(P/'source/MANIFEST_TEMPLATE.json'); rows=mat['rows']
ck('20_unique_logical_requests',len(rows)==20 and len({r['logical_id'] for r in rows})==20)
ck('20_unique_slots',len({r['slot_template'] for r in rows})==20)
for i,(row,old) in enumerate(zip(rows,template['fit_execution_order'])):
 ck('original_request_exact:'+str(i),all(row[k]==v for k,v in old.items()) and row['original_execution_index']==i+1)
 ck('hold_and_null_measurements:'+str(i),row['current_target_authority'] is False and all(x is None for x in row['current_measurements'].values()))
 ck('attempt_consumption:'+str(i),row['slot_consumed']==(i==0) and row['target_attempts']==(1 if i==0 else 0))
ck('main_order_unchanged',mat['main_serialization_order_unchanged']==template['main_serialization_order'])
ck('control_order_unchanged',mat['control_serialization_order_unchanged']==template['control_serialization_order'])
ck('one_failed_19_unexecuted',rows[0]['observed_status']=='consumed_failed_before_training' and all(r['observed_status']=='unexecuted' for r in rows[1:]))
ck('candidate_no_failed_screened_dependency',rows[1]['logical_id']=='20114300/candidate' and rows[1]['candidate_dependency'] is None)
ck('scratch_depends_same_seed_candidate',all(r['candidate_dependency']==str(r['seed'])+'/candidate' for r in rows if r['arm']=='scratch'))
ck('controls_no_candidate_dependency',all(r['candidate_dependency'] is None for r in rows if r['kind']=='external_fixed_control'))
u=read(P/'UTILITY_DISPOSITION.json')
ck('utility_eight_unique',len(u['rows'])==8 and len({r['logical_id'] for r in u['rows']})==8)
for i,(row,old) in enumerate(zip(u['rows'],template['utility_order'])):
 ck('utility_identity:'+str(i),all(row[k]==v for k,v in old.items()))
 ck('utility_not_triggered:'+str(i),row['trigger_met'] is False and row['current_target_authority'] is False)
ledger=read(P/'RESOURCE_LEDGER.json')
old_receipts=[]
for row in ledger['closed_commands_before_final_publication']:
 f=ROOT/row['canonical_path']; d=read(f); old_receipts.append(d)
 ck('closed_receipt:'+row['id'],sha(f)==row['sha256'] and f.read_bytes()==(P/row['snapshot']).read_bytes() and d.get('end_unix') is not None and d['returncode']==0 and d['child_reaped'] is True and d['child_cleanup_unknown'] is False and d['task']=='R04-T-FAIR-ATTRITION-DISPOSITION01' and d['conservative_command_charge_seconds']==math.ceil(d['elapsed_seconds'])+1)
 ck('receipt_accounting:'+row['id'],d['conservative_command_charge_seconds']==row['conservative_command_charge_seconds'] and d['elapsed_seconds']==row['actual_elapsed_seconds'])
finalp=R/'413101a5387f473890e4e8a7343170f3.json'; final=read(finalp)
ck('final_authoritative_closed_receipt',final.get('end_unix') is not None and final['returncode']==0 and final['child_reaped'] and not final['child_cleanup_unknown'] and final['task']=='R04-T-FAIR-ATTRITION-DISPOSITION01' and final['conservative_command_charge_seconds']==math.ceil(final['elapsed_seconds'])+1)
prior_charge=sum(d['conservative_command_charge_seconds'] for d in old_receipts)
charge=ledger['bootstrap_metadata_reads']['conservative_charge_seconds']+prior_charge+final['conservative_command_charge_seconds']
ck('owner_charge_reconciled',prior_charge==18 and ledger['known_charged_at_publication_cut_seconds']==24 and charge==26)
ck('owner_retirement_reconciled',ledger['allocation_seconds']-charge==274 and ledger['settlement']['remaining_available_seconds']==0)
d=read(P/'FROZEN_RULE_DISPOSITION.json'); metric=read(P/'source/METRIC_CONTRACT.json')
ck('no_R1_primary_inference',d['primary']['R1_primary_interval_permitted'] is False and d['primary']['R1_feasibility_verdict']=='NOT_ASSESSABLE')
ck('complete_cohort_fixed_contract',metric['complete_cohort_only'] is True and metric['rescue_R1_failure'] is False)
ck('actual_startup_not_quality_failure',d['failure']['consumed'] and not d['failure']['qualifying_scientific_checkpoint_exists'] and not d['failure']['model_quality_observed'] and not d['failure']['numerical_quality_failure_established'])
ck('not_automatic_training_permission',not d['remaining_requests']['remaining_requests_authorized_by_this_document'] and not read(P/'HANDOFF.json')['current_training_permission'])
ck('STOP_absent',not (ROOT/'research/continuous_20261012/STOP.json').exists())
ck('CONTROL_active',read(ROOT/'research/continuous_20261012/CONTROL.json')['mode']=='active')
ck('historical_phase_unchanged',sha(ROOT/'experiment_line_20261011/round4/real_fair_execution_v2/coordination/PHASE.json')=='c4985e0a6702f0e907ee143c4d1a21b02b93461f73328decd54260818ce79b91')
own=[]; active=[]
for f in R.glob('*.json'):
 x=read(f)
 if x.get('task')==TASK:
  if x.get('end_unix') is None: active.append((f,x))
  else: own.append((f,x))
ck('single_final_publication_receipt_pending',len(active)==1)
spent=sum(x['conservative_command_charge_seconds'] for _,x in own)
report={'schema':'coordinator-independent-theory-intake-v1','task_id':TASK,'reviewed_task':'R04-T-FAIR-ATTRITION-DISPOSITION01','decision':'accepted_source_only_attrition_disposition' if all(c['pass'] for c in checks) else 'HOLD','checks_passed':sum(c['pass'] for c in checks),'checks_total':len(checks),'checks':checks,'payload_count':len(manifest['files']),'source_binding_count':len(bindings),'verbatim_quote_count':len(quotes),'source_manifest_sha256':sha(P/'MANIFEST.json'),'handoff_sha256':sha(P/'HANDOFF.json'),'source_ledger_sha256':sha(P/'RESOURCE_LEDGER.json'),'source_final_receipt':{'path':str(finalp.relative_to(ROOT)),'sha256':sha(finalp),'charge_seconds':final['conservative_command_charge_seconds'],'elapsed_seconds':final['elapsed_seconds']},'owner_accounting':{'charged_seconds':charge,'retired_seconds':300-charge,'available_seconds':0,'closed_leased_seconds':sum(x['elapsed_seconds'] for x in old_receipts)+final['elapsed_seconds'],'bootstrap_conservative_charge_seconds':6,'bootstrap_actual_duration_not_exactly_observed':True},'accepted_scope':['47 bound payloads and immutable source pins; mutable CONTROL/status pins are historical snapshots, not required to equal current records.','All 20 identities and original ordering preserved: one consumed startup failure, 19 unexecuted HOLD; no new execution authority.','R1 complete-cohort result cannot be produced under unchanged slots: derived from P41/P49/P53 and observed absence of any qualifying checkpoint. Startup failure does not establish a scientific numerical or quality failure.','Candidate 20114300 has no dependency on a successful screened result. Coordinator may separately admit that original unconsumed candidate after repaired actual source/environment/resources review; its same-seed scratch remains conditional on accepted returned-width receipt.','Any valid pair supports only single-seed conditional measurements, with D, S and D+S and missing screened row. It does not recover R1, usefulness/equivalence, a four-seed interval, overall cost advantage or utility completion.','Fixed-control standalone inference under attrition is withheld by reasoned reading of complete_cohort_only and joined-report rules; P63 alone does not explicitly discuss this startup. A separate reviewed future exploratory scope is not created here.','Utility requires a complete failure-free main cohort including complete cohorts failing feasibility. Partial cohorts do not automatically trigger utilities; no cherry-picked unit or replacement-fit rescue.'],'source_clauses':{'immutable_attempt_and_failure':'FAIR_PROTOCOL:41,45','main_cohort_and_failure':'FAIR_PROTOCOL:49,53; ORIGINAL_PROTOCOL:26','coordinator_disposition':'ORIGINAL_PROTOCOL:42','candidate_scratch_order':'FAIR_PROTOCOL:15,17,39','fixed_report_complete_gate':'METRIC_CONTRACT:55,56; FAIR_PROTOCOL:35,63,65,81','utility':'R1_ADDENDUM:7,9,11; FAIR_PROTOCOL:57,59'},'limits':['No runtime/source repair approval, no raw-data or numerical review, no source fixture execution, no target.','F23 full E16 cost and startup evidence acceptance is separate.','Current missing-request classification relies on frozen author evidence and actual known consumed slot, not an OS-wide audit.','Historical native session uncertainty remains; current PHASE not changed.'],'intake_accounting':{'allocation_seconds':60,'closed_charge_before_publication':spent,'closed_receipts':[{'path':str(f.relative_to(ROOT)),'sha256':sha(f),'charge_seconds':x['conservative_command_charge_seconds'],'returncode':x['returncode']} for f,x in own],'recorded_error':'One bounded source presentation command raised AttributeError by treating RULE_QUOTES list as dict; no original artifacts changed; failed receipt retained.','final_publication_receipt_path':str(active[0][0].relative_to(ROOT)) if active else None,'final_settlement_formula':str(spent)+' + actual final publication receipt charge; retire remainder of 60; available 0','final_receipt_pending_at_authoring_cut':True},'checks_are_metadata_and_source_logic_not_model_validation':True,'created_at_unix':time.time()}
OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'path':str(OUT.relative_to(ROOT)),'sha256':sha(OUT),'decision':report['decision'],'checks':[report['checks_passed'],report['checks_total']],'owner_charge_retire':[charge,300-charge],'intake_before_publication':spent,'final_receipt':report['intake_accounting']['final_publication_receipt_path'],'failures':[c for c in checks if not c['pass']]},ensure_ascii=False))
