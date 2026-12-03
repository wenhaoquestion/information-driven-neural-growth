"""Close F07 source/review/log references without copying a historical checkpoint."""
import hashlib, json, shutil
from pathlib import Path
from datetime import datetime, timezone
B=Path(__file__).resolve().parents[2];R=B.parent;O=Path(__file__).resolve().parent/'unified'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active'
assert not any((R/'research/continuous_20261012'/s).exists() for s in ['STOP','STOP.json'])
registry=read(B/'audit/claim_registry.json')
full=[c for c in registry['claims'] if c['status'] in ['kernel_checked_faithful','refuted_original_with_checked_counterexample']]
assert len(full)==34
bindings=[]
for claim in full:
    for key in ['canonical_source','canonical_proof_source']:
        src=claim.get(key)
        if not src:continue
        target=B/'source_inputs'/src['path']
        if not target.exists():
            candidates=[R/src['path'],B/'audit/frozen_sources'/src['path'],B/'round4/resume_F07/source_inputs'/src['path']]+list((B/'round4/source_deltas').glob('*/frozen_sources/'+src['path']))
            source=next((p for p in candidates if p.is_file() and sha(p)==src['sha256']),None)
            assert source is not None,(claim['id'],src)
            target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
        assert sha(target)==src['sha256']
        bindings.append({'claim':claim['id'],'kind':key,'original_path':src['path'],'packaged_path':str(target.relative_to(B)),'sha256':src['sha256']})
extras={B/p for p in read(B/'round4/recovery_F06/unified/EXTRA_PATHS.json')}
for directory in ['round4/resume_F07','source_inputs']:
    extras.update(p for p in (B/directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
extras.update(B/'scripts'/n for n in ['registry_round4.py','registry_semantic_dispositions.py','registry_render.py'])
required=read(B/'round4/resume_F07/package_review/REVIEW.json')['required_final_path_assertions']
required=[p for p in required if p not in ['round4/resume_F07/unified/PACKAGE_POLICY.json','round4/resume_F07/unified/EXTRA_PATHS.json']]
required+=['round4/resume_F07/unified/DEFINITION_BINDING_CHECK.json','round4/resume_F07/unified/DEPENDENCY_BINDING_CHECK.json','round4/resume_F07/unified/replay/kernel_replay_receipt.json','round4/resume_F07/unified/replay_delta/kernel_replay_receipt.json','lean/VerifyBirthWitness.lean','round4/resume_F07/replay_policy_review/REPLAY_POLICY_SUPPLEMENT.json']
for name in required:
    p=B/name;assert p.is_file(),name
    extras.add(p)
manifest=O/'EXTRA_PATHS.json';extras.discard(manifest)
policy={'created_utc':datetime.now(timezone.utc).isoformat(),'source_bindings':bindings,'prior_checkpoint':{'manifest':'round4/checkpoints/integrated_229_1025_R04_F06_20261013/MANIFEST.json','sha256':'18d4c235a16ea53b5ac12451ef1edb62fdfbae08f217812b6c5410f5764273bc','immutable_unchanged':True,'copied_in_full':False},'choice':'Retain inherited active source/review evidence and all F07 attempts, final sources, actual type/axiom exports, command logs, independent fidelity review, semantic intake and resource evidence. Do not copy dependency caches or the entire historical F06 checkpoint.','historical_boundary':'Historical package manifests and execution working directories are provenance; current active proof, raw source, manual full-file coverage and compiler evidence are separately closed. Prior F06 checkpoints are not claimed to be independently rechecked in this batch.','proof_scope':'33 exact original statements and1 exact checked refutation; no whole-project completion','replay_scope':'Current strict65 build and1113 type/axiom/dependency audit; fresh VerifyBirthWitness replays22 project modules plus target including4 new modules and97 B3 declarations;61 unchanged prior modules preserve successful F06 baseline (18 additionally fresh,43 historical-only). Full65 fresh attempt timed out and remains retained; no full65 fresh success is claimed.','semantic_denominator_complete':False,'additional_files':len(extras),'additional_logical_bytes':sum(p.stat().st_size for p in extras),'storage_limit_bytes':536870912,'unknown_APFS_and_metadata_overhead':True,'paper_unchanged':True}
write(O/'PACKAGE_POLICY.json',policy);extras.add(O/'PACKAGE_POLICY.json')
assert all(p.is_file() and p.resolve().is_relative_to(B.resolve()) for p in extras)
write(manifest,sorted(str(p.relative_to(B)) for p in extras))
print(json.dumps({'extra_files':len(extras),'extra_logical_bytes':sum(p.stat().st_size for p in extras),'source_bindings':len(bindings),'extra_paths_sha256':sha(manifest)}))
