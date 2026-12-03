"""Bind the F07 stable delta before the single aggregate strict build."""
import hashlib, json, re, shutil
from pathlib import Path
from datetime import datetime, timezone

B = Path(__file__).resolve().parents[2]
R = B.parent
O = Path(__file__).resolve().parent / 'unified'
O.mkdir(exist_ok=True)
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')

assert read(R/'research/continuous_20261012/CONTROL.json')['mode'] == 'active'
assert not any((R/'research/continuous_20261012'/n).exists() for n in ['STOP', 'STOP.json'])
assert not (O/'MODULE_MANIFEST.json').exists()
baseline = B/'round4/checkpoints/integrated_229_1025_R04_F06_20261013'
assert sha(baseline/'MANIFEST.json') == '18d4c235a16ea53b5ac12451ef1edb62fdfbae08f217812b6c5410f5764273bc'
scope = read(B/'technical/build_scope.json')
assert len(scope['included_modules']) == 61
for module in scope['included_modules']:
    p = Path('lean')/Path(*module.split('.')).with_suffix('.lean')
    assert sha(B/p) == sha(baseline/p), str(p)
assert sha(B/'manuscript/unified_research_paper.tex') == '5695176d8643b364da7dad881883e7ab17cf26a64b1dcd9165877c8bc4d3c8f4'
assert sha(B/'output/unified_research_paper.pdf') == '8743ea93d57e313fdc2ae4176a26ea73ba21344ade660cad941db3d71dd48c48'
for p in list((B/'technical').glob('*.json')) + [B/'audit/claim_registry.json', B/'audit/declaration_fidelity_reviews.json', B/'proof_notes/round4_mapping.json', B/'round4/independent_fidelity_reviews.json', B/'lean/VerifyAll.lean', B/'lean/AxiomAudit.lean', B/'lean/DependencyAudit.lean']:
    dest = O/'before'/p.relative_to(B)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(p, dest)
new = ['Project.BirthWitnessGeometry', 'Project.BirthWitnessSpectral', 'Project.BirthWitnessModel', 'Project.BirthWitnessBounds']
entries, declarations = [], []
for module in scope['included_modules'] + new:
    p = B/'lean'/Path(*module.split('.')).with_suffix('.lean')
    s = p.read_text()
    ns = re.search(r'^namespace (\S+)', s, re.M).group(1)
    names = [ns+'.'+name for name in re.findall(r'^(?:theorem|lemma) (\w+)\b', s, re.M)]
    entries.append({'module': module, 'source': str(p.relative_to(B)), 'source_sha256': sha(p), 'declarations': names})
    declarations += names
assert len(declarations) == len(set(declarations))
write(O/'MODULE_MANIFEST.json', {'created_utc': datetime.now(timezone.utc).isoformat(), 'modules': entries, 'declarations': declarations, 'unchanged_prior_modules': 61, 'new_modules': len(new), 'prior_checkpoint_sha256': sha(baseline/'MANIFEST.json'), 'proof_credit_before_full_fidelity_review': 0, 'global_scope_complete': False})
print(json.dumps({'modules': len(entries), 'declarations': len(declarations), 'manifest_sha256': sha(O/'MODULE_MANIFEST.json')}))
