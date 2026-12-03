"""Independent assertions against pure resource/lineage helpers; no model import.

Synthetic schema scaffolding is extracted from the author's fixture builder;
independent tests extend its boundary cases. Fixtures stay under the amendment.
"""
import ast,hashlib,json,os,pathlib,resource,signal,tempfile,time,io
Path=pathlib.Path
ROOT=Path(__file__).resolve().parents[1];HERE=ROOT/'resource_amendment_v4';SOURCE=HERE/'study.py';CONTROL=ROOT.parents[1]/'research/continuous_20261012';CHECKS=[]
def guard():
 assert not (CONTROL/'STOP.json').exists();v=json.loads((CONTROL/'CONTROL.json').read_text());assert v['mode']=='active' and v['round']=='round04'
guard();tic=time.perf_counter();tree=ast.parse(SOURCE.read_text());PURE={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
NAMES={'read','sha','json_bytes','stage_for','size_bytes','resource_check','write_blob','write','checked_project_path','sources','signature','validate_lineage','validate_stage','finish','ident'}
ENV=dict(Path=Path,hashlib=hashlib,json=json,os=os,resource=resource,signal=signal,tempfile=tempfile,time=time,io=io)
exec(compile(ast.Module(body=[PURE[n] for n in sorted(NAMES)],type_ignores=[]),str(SOURCE),'exec'),ENV)
scaffold=ast.parse((HERE/'selfcheck.py').read_text());definitions=[n for n in scaffold.body if isinstance(n,ast.FunctionDef) and n.name in ['dump','digest','fixture']]
exec(compile(ast.Module(body=definitions,type_ignores=[]),str(HERE/'selfcheck.py'),'exec'))
fixtures=HERE/'independent_review_fixtures';fixtures.mkdir(exist_ok=True)
def reject(fn):
 try:fn()
 except (AssertionError,FileNotFoundError,KeyError) as exc:return str(exc)
 raise AssertionError('Expected rejection')
def check(name,fn):
 guard()
 with tempfile.TemporaryDirectory(dir=fixtures,prefix='case_') as tmp:
  note=fn(*fixture(Path(tmp)))
 CHECKS.append({'name':name,'passed':True,'detail':note})
def valid(root,lineage,refresh):
 for stage in ENV['LEGACY_STAGES']:ENV['validate_stage'](stage)
 dest=root/'results/select_dynamic';dump(dest/'freeze.json',{'stage':'select_dynamic','signature':ENV['signature'](),'metadata':{}});dump(dest/'summary.json',[]);dump(dest/'completion.json',{'files':{p.name:digest(p) for p in dest.iterdir()},'trials':0,'failures':[],'selection_work':0,'executed_work':0})
 ENV['validate_stage']('select_dynamic');return 'four original signatures and a new v4 stage accepted without relabeling'
check('exact_old_and_new_stage_lineage',valid)
def bad_hash(root,lineage,refresh):
 lineage['completed_stages']['tune_fixed']['completion_sha256']='0'*64;dump(root/'PRETEST_LINEAGE_v4.json',lineage);refresh();return reject(lambda:ENV['validate_stage']('tune_cached'))
check('wrong_completed_stage_hash_even_after_new_clearance',bad_hash)
def extra_legacy(root,lineage,refresh):
 dump(root/'results/pilot_dynamic/freeze.json',{'stage':'pilot_dynamic','signature':lineage['legacy_signature'],'metadata':{}});return reject(lambda:ENV['validate_stage']('tune_fixed'))
check('unlisted_legacy_pilot_rejected_globally',extra_legacy)
def expanded_allowlist(root,lineage,refresh):
 lineage['completed_stages']['pilot_dynamic']=lineage['completed_stages']['tune_fixed'].copy();dump(root/'PRETEST_LINEAGE_v4.json',lineage);refresh();return reject(ENV['validate_lineage'])
check('review_cannot_silently_expand_four_stage_allowlist',expanded_allowlist)
def wrong_decision(root,lineage,refresh):
 decision=ENV['PROJECT']/lineage['resource_decision']['path'];v=json.loads(decision.read_text());v['cumulative_artifact_limit_bytes']+=1;dump(decision,v);lineage['resource_decision']['sha256']=digest(decision);dump(root/'PRETEST_LINEAGE_v4.json',lineage);refresh();return reject(ENV['validate_lineage'])
check('changed_resource_decision_rejected_even_if_lineage_rehashed',wrong_decision)
def wrong_old_clearance(root,lineage,refresh):
 p=ENV['PROJECT']/lineage['legacy_clearance']['path'];v=json.loads(p.read_text());v['scope']='altered';dump(p,v);lineage['legacy_clearance']['sha256']=digest(p);dump(root/'PRETEST_LINEAGE_v4.json',lineage);refresh();return reject(ENV['validate_lineage'])
check('changed_v3_clearance_rejected_even_if_lineage_rehashed',wrong_old_clearance)
def inventory(root,lineage,refresh):
 dump(root/'results/tune_fixed/extra.json',{'not_in_receipt':True});return reject(lambda:ENV['validate_stage']('tune_fixed'))
check('extra_completed_artifact_is_not_silently_accepted',inventory)
def incomplete(root,lineage,refresh):
 (root/'results/tune_fixed/completion.json').unlink();return reject(lambda:ENV['validate_stage']('tune_fixed'))
check('incomplete_legacy_stage_rejected',incomplete)
def path_escape(root,lineage,refresh):
 return [reject(lambda:ENV['checked_project_path']('../outside.json')),reject(lambda:ENV['checked_project_path']('/outside.json'))]
check('lineage_path_cannot_escape_project',path_escape)
def snapshot_cost(root,lineage,refresh):
 dest=root/'results/select_dynamic';dest.mkdir();outside=root/'retained_snapshot';outside.write_bytes(b'x'*1000);total=ENV['size_bytes']();ENV.update(FAILURE_HEADROOM_BYTES=0,CUMULATIVE_BYTES=total+99,STAGE_BYTES=10000)
 error=reject(lambda:ENV['write_blob'](dest/'new',b'x'*100));assert not (dest/'new').exists();return error
check('retained_snapshot_counts_toward_cumulative_preflight',snapshot_cost)
def old_target(root,lineage,refresh):
 dest=root/'results/select_dynamic';dest.mkdir();p=dest/'replace';p.write_bytes(b'oldxx');ENV.update(FAILURE_HEADROOM_BYTES=0,STAGE_BYTES=10)
 error=reject(lambda:ENV['write_blob'](p,b'newxxx'));assert p.read_bytes()==b'oldxx' and not list(dest.glob('.*.tmp'));return error
check('atomic_old_target_plus_new_payload_peak_is_charged',old_target)
def summary(root,lineage,refresh):
 dest=root/'results/select_dynamic';dest.mkdir();rows=[{'segment_work':1,'payload':'q'*8192}];ENV.update(FAILURE_HEADROOM_BYTES=0,STAGE_BYTES=len(ENV['json_bytes'](rows))+1)
 error=reject(lambda:ENV['finish'](dest,time.perf_counter(),rows));assert list(dest.iterdir())==[];return error
check('summary_and_completion_joint_preflight_before_either_write',summary)
def emergency(root,lineage,refresh):
 dest=root/'results/select_dynamic';dest.mkdir();ENV.update(STAGE_BYTES=12,FAILURE_HEADROOM_BYTES=10)
 err=reject(lambda:ENV['write_blob'](dest/'ordinary',b'123'));ENV['write_blob'](dest/'emergency',b'123',emergency=True);err2=reject(lambda:ENV['write_blob'](dest/'overflow',b'0123456789',emergency=True));return [err,err2]
check('failure_headroom_cannot_bypass_hard_cap',emergency)
# The actual immutable approval digests must be pinned in production, unlike the synthetic schema scaffold.
constants={}
for n in tree.body:
 if isinstance(n,ast.Assign):
  for target in n.targets:
   if isinstance(target,ast.Name) and target.id in ['V3_CLEARANCE_SHA256','RESOURCE_DECISION_SHA256']:
    constants[target.id]=ast.literal_eval(n.value)
assert constants['V3_CLEARANCE_SHA256']==digest(HERE/'original_v3/REVIEW_CLEARANCE.json')=='bad80ae10d79ec3291230250d65618c6bb453b7dda6efb10cca779f79a1b2210'
assert constants['RESOURCE_DECISION_SHA256']==digest(CONTROL/'reviews/HB02_STORAGE_DECISION.json')=='bed7fc9882d1c2e1731d53b8ebd4a10a206405ad050281ba2de5f72eba51ac14'
old=ast.parse((HERE/'original_v3/study.py').read_text());olddefs={n.name:n for n in old.body if isinstance(n,ast.FunctionDef)}
allowed={'write','signature','reviewed','size_bytes','begin','trial','finish','execute','validate_stage','freeze','evaluate','all_work','require_resolved_work'}
unchanged=[]
for name,node in olddefs.items():
 if name not in allowed:assert ast.dump(node)==ast.dump(PURE[name]),name;unchanged.append(name)
forecast=json.loads((HERE/'storage_forecast.json').read_text());assert forecast['cumulative_forecast_bytes']==forecast['current_nonresults_baseline_bytes']+sum(v['bytes'] for v in forecast['stages'].values());assert sum(v['trials'] for v in forecast['stages'].values())==248;assert forecast['cumulative_forecast_bytes']<2*1024**3 and all(v['bytes']<1024**3 for v in forecast['stages'].values())
result={'status':'passed','study_sha256':digest(SOURCE),'protocol_sha256':digest(HERE/'PROTOCOL.md'),'checks':CHECKS,'model_imports':0,'forward_or_fit_calls':0,'test_payload_access':False,'fixture_scaffold_source_sha256':digest(HERE/'selfcheck.py'),'unchanged_original_functions':unchanged,'production_pinned_hashes':constants,'forecast_sum_and_maximum_cohort_verified':True,'forecast_bytes':forecast['cumulative_forecast_bytes'],'forecast_is_not_a_mathematical_serialization_bound':True,'seconds':time.perf_counter()-tic}
(ROOT/'review/RESOURCE_AMENDMENT_AUDIT_v2.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
