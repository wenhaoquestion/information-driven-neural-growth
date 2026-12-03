from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,gzip
R=Path.cwd();B=R/'formal_verification_20261011';W=B/'round4/integrate_F09';D=W/'DELTA'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
assert not (D/'MANIFEST.json').exists()
canon=[]
for rel in read(W/'CANONICAL_PATHS.json'):
 p=B/rel;q=D/'canonical'/(rel+'.gz');q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(gzip.compress(p.read_bytes(),mtime=0))
 canon.append({'path':str(p.relative_to(R)),'sha256':sha(p),'bytes':p.stat().st_size,'snapshot':str(q.relative_to(D)),'compression':'gzip','snapshot_sha256':sha(q)})
# Compact selected task evidence only. Historical packages and large source copies remain references.
for p in sorted(W.rglob('*')):
 if not p.is_file() or D in p.parents or any(x in p.relative_to(W).parts for x in ['before','render']):continue
 rel=p.relative_to(W)
 if str(rel).startswith('receipts/021_') or p.name in ['FINAL_CLOSURE.json','FINAL_FREEZE_VERIFICATION.json']:continue
 q=D/'evidence'/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes())
comp=read(W/'COMPOSITION.json');refs={v['path']:v for v in comp.values() if isinstance(v,dict) and 'path'in v and 'sha256'in v}
for rel in ['theory_line_20261011/round4/deletion_gauge/MANIFEST_v1.json','theory_line_20261011/round4/deletion_gauge/PROOF_NOTE.md','theory_line_20261011/round4/deletion_gauge/SOURCE_INTERFACE.md','research/continuous_20261012/reviews/F08_ENV03_FINAL_INTAKE.md','research/continuous_20261012/reviews/DELETE_GAUGE_COORDINATOR_DECISION_ZH.md','research/continuous_20261012/reviews/DELETE_GAUGE_INDEPENDENT_INTAKE.md','research/continuous_20261012/reviews/DELETE_GAUGE_INDEPENDENT_INTAKE.json','research/continuous_20261012/reviews/DELETE_GAUGE_PRIMARY_LITERATURE.md','formal_verification_20261011/round4/resume_F07/unified/MODULE_MANIFEST.json']:
 refs[rel]={'path':rel,'sha256':sha(R/rel)}
for v in read(B/'round4/replay_F08/env_recovery03/DELTA/MANIFEST.json')['external_immutable_references']:refs[v['path']]={'path':v['path'],'sha256':v['sha256']}
for v in refs.values():assert sha(R/v['path'])==v['sha256']
external_task=[]
for folder in ['before','render']:
 for p in sorted((W/folder).rglob('*')):
  if p.is_file():external_task.append({'path':str(p.relative_to(R)),'sha256':sha(p),'bytes':p.stat().st_size,'role':'retained_task_snapshot_or_visual_artifact'})
files=[{'path':str(p.relative_to(D)),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(D.rglob('*')) if p.is_file()]
m={'schema_version':1,'task':'R04-F09-INTEGRATE-B3-DG01','created_utc':datetime.now(timezone.utc).isoformat(),'disposition':'canonical_B3_composition_and_four_pending_DG_sources_with_updated_paper','counts':read(W/'FINAL_VALIDATION.json')['counts'],'paper':read(B/'paper_support/final_checks.json'),'canonical_bindings':canon,'files':files,'external_immutable_references':list(refs.values()),'external_task_artifacts':external_task,'self_excluded':True,'no_recursive_old_package_copy':True,'new_proof_runs':0,'semantic_denominator_complete':False,'global_research_gate':'not_met','global_full_formal_gate':'not_met'}
dump(D/'MANIFEST.json',m)
for f in files:assert sha(D/f['path'])==f['sha256'] and (D/f['path']).stat().st_size==f['bytes']
for x in canon:assert hashlib.sha256(gzip.decompress((D/x['snapshot']).read_bytes())).hexdigest()==x['sha256']
print(json.dumps({'manifest_sha256':sha(D/'MANIFEST.json'),'files':len(files),'bytes':sum(x['bytes'] for x in files),'canonical_bindings':len(canon),'external_old_references':len(refs),'external_task_artifacts':len(external_task)}))
