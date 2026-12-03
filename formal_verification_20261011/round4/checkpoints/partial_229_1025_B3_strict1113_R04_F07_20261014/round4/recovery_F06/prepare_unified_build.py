"""Freeze the exact two-module proof delta before unified strict build."""
import hashlib,json,re,shutil
from pathlib import Path
from datetime import datetime,timezone
B=Path(__file__).resolve().parents[2];R=B.parent;O=Path(__file__).resolve().parent/'unified';O.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active' and not (R/'research/continuous_20261012/STOP.json').exists()
assert not (O/'MODULE_MANIFEST.json').exists()
baseline=B/'round4/checkpoints/integrated_224_993_R04_F05_20261013T073131Z'
assert sha(baseline/'MANIFEST.json')=='743bc925a9c6ac514613115e5609bfc267ed9f7212c17dce1eff438b87545360'
scope=read(B/'technical/build_scope.json');assert len(scope['included_modules'])==59
for module in scope['included_modules']:
 p=Path('lean')/Path(*module.split('.')).with_suffix('.lean')
 assert sha(B/p)==sha(baseline/p),str(p)
assert sha(B/'manuscript/unified_research_paper.tex')=='5695176d8643b364da7dad881883e7ab17cf26a64b1dcd9165877c8bc4d3c8f4'
assert sha(B/'output/unified_research_paper.pdf')=='8743ea93d57e313fdc2ae4176a26ea73ba21344ade660cad941db3d71dd48c48'
for p in list((B/'technical').glob('*.json'))+[B/'audit/claim_registry.json',B/'audit/declaration_fidelity_reviews.json',B/'proof_notes/round4_mapping.json',B/'round4/independent_fidelity_reviews.json',B/'lean/VerifyAll.lean',B/'lean/AxiomAudit.lean',B/'lean/DependencyAudit.lean']:
 dest=O/'before'/p.relative_to(B);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
mods=scope['included_modules']+['Project.BirthSGDSpectral','Project.BirthGeneralRemainder'];entries=[];declarations=[]
for module in mods:
 p=B/'lean'/Path(*module.split('.')).with_suffix('.lean');s=p.read_text();ns=re.search(r'^namespace (\S+)',s,re.M).group(1)
 names=[ns+'.'+name for name in re.findall(r'^(?:theorem|lemma) (\w+)\b',s,re.M)]
 entries.append({'module':module,'source':str(p.relative_to(B)),'source_sha256':sha(p),'declarations':names});declarations+=names
assert len(declarations)==len(set(declarations))
write(O/'MODULE_MANIFEST.json',{'created_utc':datetime.now(timezone.utc).isoformat(),'modules':entries,'declarations':declarations,'unchanged_prior_modules':59,'new_modules':2,'prior_checkpoint_sha256':sha(baseline/'MANIFEST.json'),'proof_credit_before_full_fidelity_review':0,'global_scope_complete':False})
print(json.dumps({'modules':len(mods),'declarations':len(declarations),'manifest_sha256':sha(O/'MODULE_MANIFEST.json')}))
