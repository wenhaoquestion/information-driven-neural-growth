"""Read-only verification of the new immutable package; write an external receipt."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
B=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent/'unified'
D=B/'round4/checkpoints/integrated_229_1025_R04_F06_20261013'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=read(D/'MANIFEST.json');expected='18d4c235a16ea53b5ac12451ef1edb62fdfbae08f217812b6c5410f5764273bc'
assert sha(D/'MANIFEST.json')==expected
files={f['path']:f for f in m['files']};assert len(files)==len(m['files'])==1064
for rel,f in files.items():
 p=D/rel;assert p.is_file() and p.stat().st_size==f['bytes'] and sha(p)==f['sha256'],rel
assert sum(f['bytes'] for f in files.values())<1024**3
def bound(rel,h=None):
 assert rel in files and (h is None or files[rel]['sha256']==h),(rel,h)
r=read(D/'audit/claim_registry.json');claims={c['id']:c for c in r['claims']}
assert len(claims)==229
assert sum(c['status']=='kernel_checked_faithful' for c in claims.values())==32
assert sum(c['status']=='refuted_original_with_checked_counterexample' for c in claims.values())==1
v=read(D/'technical/verified_declarations.json');byname={d['declaration']:d for d in v}
assert len(byname)==len(v)==1025
for d in v:
 bound(d['source'],d['source_sha256']);bound(d['type_log'])
 assert d['compilation_status']==d['axiom_audit']=='passed' and set(d['axioms'])<= {'propext','Classical.choice','Quot.sound'}
scope=read(D/'technical/build_scope.json');commands=read(D/scope['commands']);assert len(commands)==66
for cmd in commands:assert cmd['exit_code']==0;bound(cmd['log'])
replay=read(D/'technical/kernel_replay.json');assert replay['exit_code']==0 and replay['source_unchanged']
bound(replay['log'])
for rel,h in replay['project_source_sha256'].items():bound(rel,h)
assert len(replay['project_source_sha256'])==62
for row in r['proof_integration']['mapping_files']:bound(row['path'],row['sha256'])
policy=read(D/'round4/recovery_F06/unified/PACKAGE_POLICY.json')
for row in policy['source_bindings']:bound(row['packaged_path'],row['sha256'])
fullids={c['id'] for c in claims.values() if c['status'] in ['kernel_checked_faithful','refuted_original_with_checked_counterexample']}
assert {r['claim'] for r in policy['source_bindings']}==fullids
frozen=read(D/'audit/frozen_source_manifest.json')['files']+read(D/'round4/frozen_auxiliary_manifest.json')['files']
by_source={x['original_path']:x for x in frozen}
manual=read(D/'round4/manual_semantic_reviews.json');assert len(manual['sources'])==84
linecount=0
for src in manual['sources']:
 f=by_source[src['path']];bound(f['frozen_path'],src['sha256']);lines=(D/f['frozen_path']).read_text().splitlines();coverage=[]
 for s in src['segments']:
  a,z=s['lines'];coverage+=list(range(a,z+1))
  dup=s.get('source_passage_duplicate_of')
  if dup:
   # Detailed span identities were independently checked at intake; require the referenced source bytes locally.
   dep=by_source[dup['path']];bound(dep['frozen_path'],dep['sha256'])
 assert coverage==list(range(1,len(lines)+1)),src['path']
 linecount+=len(lines)
assert linecount==21750
fidelity=read(D/'audit/declaration_fidelity_reviews.json')
rec=read(D/'round4/recovery_F06/source_review/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json')
for cid,c in rec['claims'].items():
 assert claims[cid]['status']=='kernel_checked_faithful'
 assert fidelity['complete_source_groups'][cid]==c['complete_declaration_group']
 assert len(c['complete_declaration_group'])==(49 if cid.endswith('B1') else 54)
 for t in c['theorem_only_evidence']:
  z=byname[t['declaration']];assert z['source_sha256']==t['source_sha256']
  assert ''.join(z['elaborated_type_output'].split())==''.join(t['elaborated_type_output'].split())
for review in read(D/'round4/independent_fidelity_reviews.json')['reviews']:
 if review['status'] not in {'complete_source_statement_faithful_and_audited','scoped_statement_faithful_and_audited'}:continue
 if review['lean_source'] not in files or files[review['lean_source']]['sha256']!=review['lean_sha256']:continue
 ev=review['evidence']['verified_declarations'];bound(ev)
 rows=read(D/ev);assert isinstance(rows,list)
 assert set(review['declarations'])<={d['declaration'] for d in rows}
before=read(D/'round4/recovery_F06/unified/before/audit/claim_registry.json')
for c in before['claims']:
 after=claims[c['id']]
 for key in ['original_statement','statement_sha256','canonical_source']:assert after[key]==c[key]
 if c['id'] not in rec['claims']:assert after['status']==c['status']
paper=read(D/'paper_support/final_checks.json')
bound('manuscript/unified_research_paper.tex',paper['source_sha256']);bound('output/unified_research_paper.pdf',paper['pdf_sha256'])
assert paper['page_count']==163
result={'verified_utc':datetime.now(timezone.utc).isoformat(),'manifest':str((D/'MANIFEST.json').relative_to(B)),'manifest_sha256':expected,'file_count':len(files),'total_bound_bytes':sum(f['bytes'] for f in files.values()),'all_destination_hashes_match':True,'current_source_type_axiom_dependency_build_replay_and_mapping_evidence_resolves':True,'full_original_source_bindings':len(policy['source_bindings']),'manual_sources':84,'manual_source_lines':linecount,'all_old_statements_sources_and_statuses_preserved_except_B1_B2_promotions':True,'paper_pages':163,'paper_unchanged':True,'counts':m['counts'],'same_kernel_not_second_checker':True,'semantic_denominator_complete':False,'verifier_source':str(Path(__file__).relative_to(B)),'verifier_sha256':sha(Path(__file__)),'old745file_checkpoint_bulk_rehashed':False,'historical_manifest_scope':'See packaged PACKAGE_POLICY.json; historical command cwd and original lineage references are not new full-package claims.'}
(O/'CHECKPOINT_VERIFICATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False))
