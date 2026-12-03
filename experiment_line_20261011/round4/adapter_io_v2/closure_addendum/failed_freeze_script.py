from pathlib import Path
import sys,json,hashlib,os,time,datetime
r=Path('experiment_line_20261011/round4/adapter_io_v2').resolve();sys.path.insert(0,str(r))
from io_bounds import AggregateBudget,inventory
b=AggregateBudget(r)
assert not list(r.glob('MANIFEST_v1.json'))
start=time.perf_counter();members=[]
excluded={'.aggregate_counter.json','.aggregate_counter.lock','MANIFEST_v1.json'}
for p in sorted(r.rglob('*')):
 rel=str(p.relative_to(r))
 if rel in excluded or p.is_dir():continue
 if p.is_symlink():
  payload=os.fsencode(os.readlink(p)); kind='symlink_target_bytes'
 elif p.is_file():payload=p.read_bytes();kind='regular_file'
 else:raise RuntimeError('Unknown artifact kind: '+rel)
 members.append({'path':rel,'kind':kind,'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest()})
manifest={'schema':'R04-E04-immutable-partial-v1','task':'R04-E04','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'partial checkpoint stopped by explicit human instruction','scope':'all substantive source/specification/results and retained attempts; no fullcohort or realdata','files':members,'member_count':len(members),'bound_bytes':sum(x['bytes'] for x in members),'excluded_root_runtime_files':sorted(excluded),'excluded_reason':'self-reference and mutable aggregate counter/lock; per-attempt counters and receipts remain bound','symlink_rule':'hash link target bytes without following; regular hardlink paths each counted as logical file lengths','final_attempt':'check_runs/attempt_1791880376017530000','functional_tests_passed':50,'completed_traces':5,'planned_traces':6,'entire_suite_passed':False,'new_charged_seconds':82.65840783398016,'preserved_E03_seconds':577.320322292071,'source_and_packaging_hash_seconds_before_manifest_write':time.perf_counter()-start,'full_final_E04_independent_review':'pending; no new dispatch while paused','human_resume_required':True}
b.write_json(r/'MANIFEST_v1.json',manifest)
raw=(r/'MANIFEST_v1.json').read_bytes();digest=hashlib.sha256(raw).hexdigest()
# Verify each just-frozen payload once, including link text rather than targets.
for row in members:
 p=r/row['path'];payload=os.fsencode(os.readlink(p)) if row['kind']=='symlink_target_bytes' else p.read_bytes()
 assert len(payload)==row['bytes'] and hashlib.sha256(payload).hexdigest()==row['sha256']
report=b.reconcile();actual=inventory(r,exclude_counter=False)
statuspath=Path('research/continuous_20261012/status/experiments.json')
s=json.loads(statuspath.read_bytes());s.update({'task_id':'R04-E04','state':'stopped','updated_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'current_question':'Closed bounded partial E04 checkpoint; human pause after current work is in force.','next_action':'None while paused. Resume requires explicit human instruction; no new peer dispatch or automatic run.','remaining':['Complete the128-call all-new engineering trace','Independent final E04 state/fault/IO review','Separately admitted complete three-arm/all-unit synthetic pipeline','Source-certified future full-cohort storage/runtime envelope; realdata remains gated'],'pause':{'request':'SLEEP01','manifest':'experiment_line_20261011/round4/adapter_io_v2/MANIFEST_v1.json','manifest_sha256':digest,'all_launched_workers_reaped':True,'active_child_agents':0,'no_new_peer_review_dispatched':True,'explicit_human_resume_required':True},'dependencies':['Direct human resume required','FinalE04 review and full synthetic pipeline remain unverified; no resource increase or realdata approval']})
s['artifacts'].append({'path':'experiment_line_20261011/round4/adapter_io_v2/MANIFEST_v1.json','sha256':digest})
s['completed'].extend(['R04-E04 strict cohort-local typed-array CAS and JSON snapshot representation implemented; numerical/cost sources unchanged.','Final source-bound50 functional tests passed;5of6 engineering traces complete;128allnew trace retained38closedcalls/openstage afterboundedSIGTERM.','Allfailedattempts,sourceversions,bytecode/linkaccountingrepairs retained; no latestpartialdump inference from finaltrace.','Immutablepartialcheckpoint saved; allknownworkersreaped and childrenidle; stopped perSLEEP01 withoutnewpeerdispatch.'])
s['cumulative_compute']['R04_E04']={'conservative_diagnostic_seconds':82.65840783398016,'measured_child_monitor_reap_seconds':73.65840783398016,'allowed_seconds':120,'unused_seconds':37.34159216601984,'executed_batches':4,'prelaunch_blocks':1,'final_functional_passes':50,'final_suite_tests_run':51,'final_suite_errors':1,'complete_traces':5,'planned_traces':6,'artifact_bytes_at_closure':actual['bytes'],'allowed_artifact_bytes':128*1024**2,'manifest_members':len(members),'manifest_bound_bytes':manifest['bound_bytes'],'threads':1,'full_cohort_passed':False,'new_realdata_fits':0,'prior_E03_seconds_separately_preserved':577.320322292071,'metadata_hash_packaging_seconds_this_freeze':time.perf_counter()-start,'other_overhead':'not exhaustively measured; unknown, not zero','late_allocations_explicitly_debited_not_claimed_preadmitted':True}
s['message_ids'].extend(['HB09-C-E01 source corrections incorporated','SLEEP01-C-E01 received; currentboundedcheckpoint closed thenstopped'])
statuspath.write_text(json.dumps(s,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'manifest':str(r/'MANIFEST_v1.json'),'sha256':digest,'member_count':len(members),'bound_bytes':manifest['bound_bytes'],'artifact_bytes_including_counter':actual['bytes'],'aggregate_counter':report['counter'],'status':'stopped','all_known_workers_reaped':True,'freeze_hash_seconds':time.perf_counter()-start},indent=2))
