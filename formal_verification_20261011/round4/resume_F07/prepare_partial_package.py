"""Package accepted historical scope together with explicitly unaccepted F07 partial proof evidence."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime,timezone
B=Path(__file__).resolve().parents[2];R=B.parent;W=Path(__file__).resolve().parent;O=W/'unified'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active'
assert not any((R/'research/continuous_20261012'/s).exists() for s in ['STOP','STOP.json'])
closure=read(O/'PARTIAL_CLOSURE.json');assert not closure['fresh_F07_replay_passed']
r=read(B/'audit/claim_registry.json');full=[c for c in r['claims'] if c['status'] in ['kernel_checked_faithful','refuted_original_with_checked_counterexample']];assert len(full)==33
bindings=[]
for c in full:
 for key in ['canonical_source','canonical_proof_source']:
  src=c.get(key)
  if not src:continue
  p=B/'source_inputs'/src['path'];assert p.is_file() and sha(p)==src['sha256'],(c['id'],key)
  bindings.append({'claim':c['id'],'kind':key,'original_path':src['path'],'packaged_path':str(p.relative_to(B)),'sha256':src['sha256']})
review_path=W/'replay_policy_review/REPLAY_POLICY_SUPPLEMENT.json';review=read(review_path)
assert not review['acceptance'] and not review['delta_fresh_success_observed']
assert review['status']=='NOT_SATISFIED_PARTIAL_DELTA_TIMEOUT'
for f in read(W/'replay_policy_review/MANIFEST.json')['files']:
 p=W/'replay_policy_review'/f['path'];assert p.stat().st_size==f['bytes'] and sha(p)==f['sha256']
write(O/'PARTIAL_REVIEW_INTAKE.json',{'created_utc':datetime.now(timezone.utc).isoformat(),'source_fidelity_review':{'path':'round4/resume_F07/corpus/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json','sha256':'8ea6c4ee805862bd4d5e3204b0fe1b03e6c312151b501e7bbd2a924475477f1b','disposition':'Conditional source-fidelity recommendation preserved; fresh replay requirement unmet'},'replay_review':{'path':str(review_path.relative_to(B)),'sha256':sha(review_path),'acceptance':False,'requirements_parent_read':True,'all_manifest_files_rehashed':True},'new_source_promotions':0})
extras={B/p for p in read(B/'round4/recovery_F06/unified/EXTRA_PATHS.json')}
for directory in ['round4/resume_F07','source_inputs']:
 extras.update(p for p in (B/directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
extras.update(B/'scripts'/n for n in ['registry_round4.py','registry_semantic_dispositions.py','registry_render.py'])
extras.update(B/'lean/Project'/('BirthWitness'+n+'.lean') for n in ['Geometry','Spectral','Model','Bounds'])
extras.add(B/'lean/VerifyBirthWitness.lean')
extras.discard(O/'EXTRA_PATHS.json')
policy={'created_utc':datetime.now(timezone.utc).isoformat(),'disposition':'accepted_baseline_plus_auditable_partial','canonical_complete_original_proofs':32,'canonical_scoped_declarations':1025,'canonical_stable_modules':61,'source_bindings':bindings,'staged_modules':65,'staged_scoped_declarations':1113,'new_source_promotions':0,'fresh_F07_replay_success':False,'retained_failed_replays':2,'historical_replay':'technical/kernel_replay.json is unchanged successful F06 evidence. It does not establish a new F07 replay. Current generated .olean caches are not accepted baseline replay evidence.','original_F06_manifest_sha256':'18d4c235a16ea53b5ac12451ef1edb62fdfbae08f217812b6c5410f5764273bc','historical_boundary':'Inherited source/review/log evidence is retained; F06 immutable checkpoint is not copied wholesale or claimed re-run. Failed F07 receipts, current partial actual types/dependencies and generated import sources are separately staged.','storage_limit_bytes':536870912,'unknown_APFS_and_metadata_overhead':True,'paper_unchanged':True,'semantic_denominator_complete':False,'unexecuted_success_plans':'round4/resume_F07/UNEXECUTED_PROMOTION_PLANS.json'}
write(O/'PACKAGE_POLICY.json',policy);extras.add(O/'PACKAGE_POLICY.json')
assert all(p.is_file() and p.resolve().is_relative_to(B.resolve()) for p in extras)
write(O/'EXTRA_PATHS.json',sorted(str(p.relative_to(B)) for p in extras))
forecast={'created_utc':datetime.now(timezone.utc).isoformat(),'existing_new_logical_bytes':read(W/'RESOURCE_SNAPSHOT.json')['storage']['logical_bytes'],'extra_files':len(extras),'extra_bytes':sum(p.stat().st_size for p in extras),'additional_standard_freezer_reservation_bytes':48*1024**2,'metadata_reservation_bytes':16*1024**2,'limit_bytes':512*1024**2}
forecast['conservative_forecast_bytes']=forecast['existing_new_logical_bytes']+forecast['extra_bytes']+forecast['additional_standard_freezer_reservation_bytes']+forecast['metadata_reservation_bytes']
assert forecast['conservative_forecast_bytes']<forecast['limit_bytes']
write(O/'STORAGE_FREEZE_ADMISSION.json',forecast)
# Add the admission itself to the immutable package.
names=read(O/'EXTRA_PATHS.json');names.append(str((O/'STORAGE_FREEZE_ADMISSION.json').relative_to(B)));write(O/'EXTRA_PATHS.json',sorted(set(names)))
print(json.dumps(forecast))
