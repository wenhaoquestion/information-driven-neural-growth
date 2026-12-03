"""Prepare exact source inputs and explicit supplementary evidence for F06 closure."""
import json,hashlib,shutil
from pathlib import Path
from datetime import datetime,timezone
B=Path(__file__).resolve().parents[2];R=B.parent;O=Path(__file__).resolve().parent/'unified'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
plan=read(B/'round4/recovery_F06/b1/packaging_review/REQUIRED_ADDITIONS.json')
copies=[]
for row in plan['full_source_copy_map']:
 source=B/row['read_from'];target=B/row['package_as'];assert sha(source)==row['sha256']
 target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():assert sha(target)==row['sha256']
 else:shutil.copy2(source,target)
 assert sha(target)==row['sha256'];copies.append(row)
for row in plan['relocated_lineage_manifests']:
 source=B/row['read_from'];target=B/row['package_as'];assert sha(source)==row['sha256']
 target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():assert sha(target)==row['sha256']
 else:shutil.copy2(source,target)
 copies.append(row)
registry=read(B/'audit/claim_registry.json');full=[c for c in registry['claims'] if c['status'] in ['kernel_checked_faithful','refuted_original_with_checked_counterexample']]
assert len(full)==33
source_bindings=[]
for claim in full:
 for key in ['canonical_source','canonical_proof_source']:
  source=claim.get(key)
  if not source:continue
  original=source['path'];h=source['sha256'];target=B/'source_inputs'/original
  if not target.exists():
   candidates=[R/original,B/'audit/frozen_sources'/original]+list((B/'round4/source_deltas').glob('*/frozen_sources/'+original))
   candidate=next((p for p in candidates if p.is_file() and sha(p)==h),None)
   assert candidate is not None,(claim['id'],original,h)
   target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(candidate,target)
  assert sha(target)==h
  source_bindings.append({'claim':claim['id'],'kind':key,'original_path':original,'packaged_path':str(target.relative_to(B)),'sha256':h})
extras=set()
for name in plan['add_exact_existing_paths']:extras.add(B/name)
for name in ['audit/frozen_sources','round4/frozen_auxiliary_sources','round4/evidence_inputs','round4/delegated_semantic_reviews','round4/source_clarifications','round4/recovery_F06','source_inputs','provenance']:
 extras.update(p for p in (B/name).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
extras.update((B/'audit').glob('*source*.json'))
extras.update((B/'audit').glob('candidate_inventory*.jsonl'))
extras.update(B/'scripts'/name for name in ['registry_round4.py','registry_render.py'])
manifest=O/'EXTRA_PATHS.json';extras.discard(manifest)
assert all(p.is_file() and p.resolve().is_relative_to(B.resolve()) for p in extras)
policy={'created_utc':datetime.now(timezone.utc).isoformat(),'review_plan':'round4/recovery_F06/b1/packaging_review/REQUIRED_ADDITIONS.json','source_bindings':source_bindings,'relocated_lineage':copies,'choice':'Preserve all already-produced F06 evidence, including failed receipts, small private compiler artifacts and prior registry backups, rather than omit members of the newly accepted worker manifests. This finite closure is well below the 1 GiB stage allowance. No dependency cache or entire old checkpoint is copied.','lineage_boundary':'The relocated accepted993 manifest is historical provenance; its745 members are not claimed to be reproduced wholesale. Current active source/review/type/axiom/dependency/build/replay references are bound separately. Absolute command working directories and old checkpoint references remain historical execution metadata.','proof_scope':'32 exact original statements and1 exact checked refutation, not the whole project','semantic_denominator_complete':False,'external_checkpoints_referenced':[plan['baseline_manifest']],'additional_evidence_bytes':sum(p.stat().st_size for p in extras),'preserve_historical_failures':True}
write(O/'PACKAGE_POLICY.json',policy);extras.add(O/'PACKAGE_POLICY.json')
write(manifest,sorted(str(p.relative_to(B)) for p in extras))
print(json.dumps({'extra_files':len(extras),'extra_bytes':sum(p.stat().st_size for p in extras),'full_original_source_bindings':len(source_bindings),'extra_paths_sha256':sha(manifest)},ensure_ascii=False))
