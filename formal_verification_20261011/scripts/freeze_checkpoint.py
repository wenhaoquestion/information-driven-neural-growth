#!/usr/bin/env python3
"""Freeze a verified stable scope with all referenced integrated command logs."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, hashlib, json, shutil

B = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--name', required=True)
parser.add_argument('--scope-note', help='Explicit checkpoint scope; use to distinguish staged partial evidence from accepted proof credit')
parser.add_argument('--extra-paths-file', help='JSON list of additional existing files, relative to the formal workspace')
a = parser.parse_args()
D = B / 'round4/checkpoints' / a.name
assert not D.exists(), 'Immutable checkpoint already exists'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
r = read(B/'audit/claim_registry.json')
scope = read(B/'technical/build_scope.json')
verified = read(B/'technical/verified_declarations.json')
replay = read(B/'technical/kernel_replay.json')
paper_checks = read(B/'paper_support/final_checks.json')
assert sha(B/'manuscript/unified_research_paper.tex') == paper_checks['source_sha256']
assert sha(B/'output/unified_research_paper.pdf') == paper_checks['pdf_sha256']
assert replay['exit_code'] == 0 and replay['source_unchanged']
assert all(sha(B/p) == h for p,h in replay['project_source_sha256'].items())
assert all(d['compilation_status']=='passed' and d['axiom_audit']=='passed'
           and sha(B/d['source'])==d['source_sha256'] for d in verified)
assert len(verified) == r['proof_integration']['strict_scoped_declarations']
assert len(verified) == r['proof_integration']['auxiliary_declaration_count']
assert all(sha(B/m['path']) == m['sha256'] for m in r['proof_integration']['mapping_files']), 'Mapping changed since canonical integration'
commands_path = B/scope['commands']
commands = read(commands_path)
assert all(c['exit_code']==0 for c in commands)
paths = {B/d['source'] for d in verified}
paths.update(B/'lean'/f for f in ['VerifyAll.lean','AxiomAudit.lean','DependencyAudit.lean','lakefile.toml','lean-toolchain','lake-manifest.json'])
paths.update(p for p in (B/'technical').glob('*.json'))
paths.update(B/'audit'/f for f in ['claim_registry.json','declaration_fidelity_reviews.json','lean_proof_dependency_graph.json','DASHBOARD.md','UNFINISHED_IDS.txt'])
paths.update((B/'proof_notes').glob('*mapping.json'))
paths.update((B/'round4').glob('*.json'))
paths.update((B/'round4').glob('*.jsonl'))
paths.update((B/'round4').glob('*.md'))
paths.add(B/'technical/ASSURANCE.md')
paths.update(commands_path.parent.glob('*'))
paths.add(B/replay['log'])
paths.update(B/'scripts'/f for f in ['build_verify.py','replay_kernel.py','audit_modules.py','check_module.py','registry_integrate.py','registry_round4_integration.py','registry_render.py','freeze_checkpoint.py'])
# Bind independent review evidence, including actual exported-type and axiom logs.
for review in read(B/'round4/independent_fidelity_reviews.json')['reviews']:
    if review['status'] not in {'complete_source_statement_faithful_and_audited','scoped_statement_faithful_and_audited'}:continue
    source=B/review['lean_source']
    if source not in paths or sha(source)!=review['lean_sha256']:continue
    ev=B/review['evidence']['verified_declarations']
    paths.update(ev.parent.glob('*'))
paths.update((B/'round4/source_deltas').rglob('*'))
paths.update((B/'round4/source_delta_proposals').rglob('*'))
# The conventional paper has its own visual/source-fidelity checkpoint as well.
paths.update(B/'paper_support'/f for f in ['core.tex','optimizer_controls.tex','block_orientation.tex','core_bibliography.json','assemble.py','mappings.json','assembly_diagnostics.json','final_checks.json'])
paths.update((B/'paper_support').glob('landsat_*'))
paths.update((B/'paper_support/landsat_visual').glob('*.png'))
paths.add(B/'paper_support/additional_locations.json')
paths.add(B/'scripts/reconcile_paper_locations.py')
paths.update([B/'manuscript/unified_research_paper.tex',B/'output/unified_research_paper.pdf'])
if a.extra_paths_file:
    extra_manifest=B/a.extra_paths_file
    extras=read(extra_manifest)
    assert isinstance(extras,list) and len(extras)==len(set(extras))
    paths.add(extra_manifest)
    for name in extras:
        p=B/name
        assert p.is_relative_to(B) and p.resolve().is_relative_to(B.resolve()) and p.is_file(), name
        paths.add(p)
files=[]
for p in sorted(paths):
    if not p.is_file():continue
    rel=p.relative_to(B);before=sha(p);dest=D/rel;dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(p,dest)
    assert sha(dest)==before==sha(p), f'Changed while copying: {p}'
    files.append({'path':str(rel),'sha256':before,'bytes':dest.stat().st_size})
# Every command receipt and the fresh replay receipt must resolve inside this package.
packaged={f['path'] for f in files}
assert all(c['log'] in packaged for c in commands)
assert replay['log'] in packaged
full=[c['id'] for c in r['claims'] if c['status']=='kernel_checked_faithful']
refuted=[c['id'] for c in r['claims'] if c['status']=='refuted_original_with_checked_counterexample']
manifest={'schema_version':2,'created_at_utc':datetime.now(timezone.utc).isoformat(),
 'scope':a.scope_note or 'Current stable proof modules, actual declarations, independent original-source reviews, all integrated command/type/dependency/replay logs, and conventional paper. Excludes listed proof work in progress.',
 'counts':{'registered_source_claims':len(r['claims']),'full_source_proofs':len(full),'checked_refutations':len(refuted),'unfinished':len(r['claims'])-len(full)-len(refuted),'checked_scoped_declarations':len(verified),'stable_modules':len(scope['included_modules'])},
 'full_source_claims':full,'checked_refutations':refuted,
 'semantic_denominator_complete':False,
 'excluded_in_progress':sorted(set(scope['explicitly_excluded_in_progress']) |
     {'Project.'+p.stem for p in (B/'lean/Project').glob('*.lean')
      if 'Project.'+p.stem not in scope['included_modules']}),
 'fresh_replay_assurance':replay['assurance'],'integrated_command_logs_self_contained':True,
 'extra_paths_file':a.extra_paths_file,
 'paper_pages':read(B/'paper_support/final_checks.json')['page_count'],'files':files}
(D/'MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'manifest':str((D/'MANIFEST.json').relative_to(B)), 'sha256':sha(D/'MANIFEST.json'),'counts':manifest['counts'],'files':len(files)},ensure_ascii=False))
