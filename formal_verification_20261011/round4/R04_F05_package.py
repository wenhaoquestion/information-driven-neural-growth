from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,subprocess,sys
B=Path('/Users/question/Desktop/信息论驱动的神经元分裂和结构自适应/formal_verification_20261011')
ROOT=B.parent
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
control=read(ROOT/'research/continuous_20261012/CONTROL.json')
assert control['mode']=='active' and not (ROOT/'research/continuous_20261012/STOP.json').exists()
status=read(B/'round4/R04_F05_INTEGRATION_STATUS.json')
replay=read(B/'technical/kernel_replay.json')
assert replay['exit_code']==0 and replay['source_unchanged']
assert read(B/'technical/build_scope.json')['frozen_module_manifest']=='round4/R04_F05_FROZEN_SCOPE.json'
registry=read(B/'audit/claim_registry.json')
assert len(registry['claims'])==224
assert registry['proof_integration']['strict_scoped_declarations']==993
assert registry['proof_integration']['strict_source_verified']==30
assert len(registry['auxiliary_declarations'])==993
stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
name='integrated_224_993_R04_F05_'+stamp
staging='_staging_'+name
receipt=subprocess.run([sys.executable,str(B/'scripts/freeze_checkpoint.py'),'--name',staging],cwd=ROOT,text=True,capture_output=True)
assert receipt.returncode==0,(receipt.stdout,receipt.stderr)
S=B/'round4/checkpoints'/staging;D=B/'round4/checkpoints'/name
manifest=read(S/'MANIFEST.json');filemap={x['path']:x for x in manifest['files']}
extra=set()
# Keep the exact pre-build review/registry bytes, not only their hashes.
extra.update((B/status['integrated_log_directory']/'prebuild_inputs').rglob('*'))
extra.update((B/status['integrated_log_directory']/'preintegration_inputs').rglob('*'))
# Preserve textual canonical source snapshots and their provenance manifests.
extra.update((B/'audit/frozen_sources').rglob('*'))
extra.update((B/'audit').glob('frozen_source*'))
extra.update((B/'audit').glob('source_snapshot_delta*'))
extra.update((B/'round4/pending_fidelity_reviews').glob('*.json'))
extra.update((B/'round4/pending_fidelity_reviews').glob('*.md'))
extra.update(B/'logs'/f for f in ['R04_F05_unified_build_driver.log','R04_F05_kernel_driver.log','R04_F05_registry_integrate.log','R04_F05_registry_render.log'])
extra.update(B/'audit'/f for f in ['CLAIM_REGISTRY.md','dependency_graph.json','dependency_graph.dot'])
extra.add(B/'scripts/registry_cost_contract_delta.py')
# Full-parent source texts: exact frozen source identity or the declared unavailable historical state.
source_receipts=[]
for c in registry['claims']:
 if c['status']!='kernel_checked_faithful':continue
 src=c['canonical_source'];p=ROOT/src['path'];expected=src['sha256']
 if p.is_file() and sha(p)==expected:
  rel=Path('source_inputs')/src['path'];q=S/rel;q.parent.mkdir(parents=True,exist_ok=True)
  shutil.copy2(p,q);assert sha(q)==expected==sha(p)
  filemap[str(rel)]={'path':str(rel),'sha256':expected,'bytes':q.stat().st_size}
  source_receipts.append({'claim_id':c['id'],'original_path':src['path'],'source_sha256':expected,'checkpoint_path':str(rel),'status':'exact_current_frozen_bytes_copied'})
 else:
  candidates=[x for x in (B/'audit/frozen_sources').rglob('*')if x.is_file() and x.name==Path(src['path']).name and sha(x)==expected]
  assert candidates,('missing exact full-parent source bytes',c['id'],src['path'],expected)
  p=candidates[0];extra.add(p)
  source_receipts.append({'claim_id':c['id'],'original_path':src['path'],'source_sha256':expected,'checkpoint_path':str(p.relative_to(B)),'status':'exact_historical_frozen_bytes_copied'})
for p in sorted(extra):
 if not p.is_file():continue
 rel=str(p.relative_to(B));h=sha(p);q=S/rel;q.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(p,q);assert sha(q)==h==sha(p)
 filemap[rel]={'path':rel,'sha256':h,'bytes':q.stat().st_size}
# Write a packaging receipt inside the staging directory before finalizing it.
packaging={'task_id':'R04-F05','created_utc':datetime.now(timezone.utc).isoformat(),'method':'Existing freeze_checkpoint validations followed by additional exact prebuild inputs, historical source bytes and read-only full-parent source copies; final staging directory renamed atomically.','freeze_command':[sys.executable,str(B/'scripts/freeze_checkpoint.py'),'--name',staging],'freeze_exit_code':receipt.returncode,'freeze_stdout':receipt.stdout.strip(),'source_parent_inputs':source_receipts,'paper_unchanged':{'source_sha256':read(B/'paper_support/final_checks.json')['source_sha256'],'pdf_sha256':read(B/'paper_support/final_checks.json')['pdf_sha256'],'new_compilation_or_visual_review_claimed':False},'same_kernel_replay':True,'separately_implemented_kernel':False}
pp=S/'round4/R04_F05_PACKAGING_RECEIPT.json';pp.write_text(json.dumps(packaging,indent=2,ensure_ascii=False)+'\n')
filemap[str(pp.relative_to(S))]={'path':str(pp.relative_to(S)),'sha256':sha(pp),'bytes':pp.stat().st_size}
manifest.update(task_id='R04-F05',created_at_utc=datetime.now(timezone.utc).isoformat(),scope='Frozen59-module/993-declaration proof scope with224 registered source records; full current-source reviews, actual strict/type/axiom/dependency receipts, fresh same-kernel replay, unchanged previously reviewed paper bytes, and exact full-parent source texts. Root BirthWitness and SmallSourceHierarchy drafts excluded.',files=sorted(filemap.values(),key=lambda x:x['path']),prior_accepted734_manifest={'path':'round4/checkpoints/integrated_188_734_20261013T0552Z/MANIFEST.json','sha256':'3c0cbe368e5d5e5b6b2b36b237854e6cadc138cfb6a3d03e2a912114ec7ab0bb','files_reverified':329,'modified':False},new_full_source_claims=read(B/'round4/R04_F05_SCOPE_COMPARISON.json')['expected_new_full'],paper_scope='Byte-identical retention of the accepted163-page manuscript/PDF; no new compile or visual-review credit.',full_source_inputs_self_contained=True)
(S/'MANIFEST.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
assert not D.exists()
S.rename(D)
# Read each byte record from the finalized immutable path. Never amend it afterward.
for x in manifest['files']:
 p=D/x['path'];assert p.is_file() and p.stat().st_size==x['bytes'] and sha(p)==x['sha256'],x['path']
result={'manifest':str((D/'MANIFEST.json').relative_to(B)),'manifest_sha256':sha(D/'MANIFEST.json'),'counts':manifest['counts'],'files':len(manifest['files']),'all_packaged_bytes_reverified':True,'full_source_inputs':len(source_receipts),'new_full_source_claims':manifest['new_full_source_claims'],'paper_assets_modified':False,'accepted734_unchanged':True}
(B/'round4/R04_F05_CHECKPOINT_VERIFICATION.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(result,indent=2,ensure_ascii=False))
