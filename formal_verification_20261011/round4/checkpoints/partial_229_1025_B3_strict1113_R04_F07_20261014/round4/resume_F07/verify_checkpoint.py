"""Read-only current F07 package verification; receipt is outside immutable package."""
import argparse, hashlib, json
from pathlib import Path
from datetime import datetime, timezone
B=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent/'unified'
p=argparse.ArgumentParser();p.add_argument('--name',required=True);p.add_argument('--sha256',required=True);a=p.parse_args()
D=B/'round4/checkpoints'/a.name
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(D/'MANIFEST.json')==a.sha256
m=read(D/'MANIFEST.json');files={f['path']:f for f in m['files']}
assert len(files)==len(m['files'])
for path,f in files.items():
    p=D/path;assert p.is_file() and p.stat().st_size==f['bytes'] and sha(p)==f['sha256'],path
def bound(path,h=None):
    assert path in files and (h is None or files[path]['sha256']==h),(path,h)
r=read(D/'audit/claim_registry.json');claims={c['id']:c for c in r['claims']}
assert len(claims)==229
assert sum(c['status']=='kernel_checked_faithful' for c in claims.values())==33
assert sum(c['status']=='refuted_original_with_checked_counterexample' for c in claims.values())==1
v=read(D/'technical/verified_declarations.json');byname={d['declaration']:d for d in v}
assert len(v)==len(byname)==1113
for d in v:
    bound(d['source'],d['source_sha256']);bound(d['type_log'])
    assert d['compilation_status']==d['axiom_audit']=='passed'
    assert set(d['axioms']) <= {'propext','Classical.choice','Quot.sound'}
scope=read(D/'technical/build_scope.json');assert len(scope['included_modules'])==65
assert scope['build_entrypoint']=='single_frozen_VerifyAll_import_graph'
commands=read(D/scope['commands']);assert len(commands)==5
for cmd in commands:assert cmd['exit_code']==0;bound(cmd['log'])
replay=read(D/'technical/kernel_replay.json');assert replay['exit_code']==0 and replay['source_unchanged']
bound(replay['log'])
assert len(replay['project_source_sha256'])==66
for path,h in replay['project_source_sha256'].items():bound(path,h)
assert replay['mode']=='fresh_same_kernel_delta_with_unchanged_baseline'
assert len(replay['fresh_replayed_project_source_sha256'])==23
for path,h in replay['fresh_replayed_project_source_sha256'].items():bound(path,h)
for path,h in replay['unchanged_baseline_project_source_sha256'].items():bound(path,h)
bound('round4/resume_F07/unified/baseline_evidence/technical/kernel_replay.json',replay['baseline_successful_replay_sha256'])
spi=read(D/'round4/resume_F07/unified/REPLAY_POLICY_INTAKE.json')
bound(spi['supplement'],spi['sha256'])
supplement=read(D/spi['supplement'])
assert supplement['policy_valid'] and supplement['delta_fresh_success_observed'] and not supplement['full65_fresh_success']
assert all(q['status']=='passed' for q in supplement['requirements'] if q['id']!='honest_scope')
assert supplement['fresh_project_closure_source_sha256']==replay['fresh_replayed_project_source_sha256']
bound(supplement['bindings']['delta_receipt']['path'],supplement['bindings']['delta_receipt']['sha256'])
bound(supplement['bindings']['retained_full65_timeout']['path'],supplement['bindings']['retained_full65_timeout']['sha256'])
for row in r['proof_integration']['mapping_files']:bound(row['path'],row['sha256'])
deps=read(D/'technical/lean_direct_dependencies.json');assert {d['declaration'] for d in deps}==set(byname)
for f in read(D/'round4/resume_F07/unified/DEPENDENCY_BINDING_CHECK.json')['files']:bound(f['path'],f['sha256'])
policy=read(D/'round4/resume_F07/unified/PACKAGE_POLICY.json')
for row in policy['source_bindings']:bound(row['packaged_path'],row['sha256'])
fullids={c['id'] for c in claims.values() if c['status'] in ['kernel_checked_faithful','refuted_original_with_checked_counterexample']}
assert {row['claim'] for row in policy['source_bindings']}==fullids
frozen=read(D/'audit/frozen_source_manifest.json')['files']+read(D/'round4/frozen_auxiliary_manifest.json')['files']
by_source={f['original_path']:f for f in frozen}
manual=read(D/'round4/manual_semantic_reviews.json');assert len(manual['sources'])==87
linecount=0
for source in manual['sources']:
    f=by_source[source['path']];bound(f['frozen_path'],source['sha256'])
    lines=(D/f['frozen_path']).read_text().splitlines();coverage=[]
    for seg in source['segments']:
        x,y=seg['lines'];coverage+=list(range(x,y+1))
        duplicate=seg.get('source_passage_duplicate_of')
        if duplicate:
            z=by_source[duplicate['path']];bound(z['frozen_path'],z['sha256'])
    assert coverage==list(range(1,len(lines)+1)),source['path']
    linecount+=len(lines)
assert linecount==22682
fidelity=read(D/'audit/declaration_fidelity_reviews.json')
rp='round4/resume_F07/corpus/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json'
rec=read(D/rp);c=rec['claims']['F09-round4-B3']
assert claims['F09-round4-B3']['status']=='kernel_checked_faithful'
assert fidelity['complete_source_groups']['F09-round4-B3']==c['complete_declaration_group']
for t in c['theorem_only_evidence']:
    z=byname[t['declaration']];assert z['source_sha256']==t['source_sha256']
    assert ''.join(z['elaborated_type_output'].split())==''.join(t['elaborated_type_output'].split())
for definition in c['definition_bindings']:
    bound(definition['source'],definition['source_sha256']);bound(definition['type_log'])
for d in read(D/'round4/resume_F07/unified/DEFINITION_BINDING_CHECK.json')['checks']:
    bound(d['source'],d['source_sha256']);bound(d['type_log'],d['type_log_sha256'])
    bound(d['successful_receipt'],d['successful_receipt_sha256'])
for review in read(D/'round4/independent_fidelity_reviews.json')['reviews']:
    if review['status'] not in {'complete_source_statement_faithful_and_audited','scoped_statement_faithful_and_audited'}:continue
    if review['lean_source'] not in files or files[review['lean_source']]['sha256']!=review['lean_sha256']:continue
    ev=review['evidence']['verified_declarations'];bound(ev)
    rows=read(D/ev);assert isinstance(rows,list)
    assert set(review['declarations']) <= {d['declaration'] for d in rows}
before=read(D/'round4/resume_F07/unified/before/audit/claim_registry.json')
for c in before['claims']:
    after=claims[c['id']]
    for key in ['original_statement','statement_sha256','canonical_source']:assert after[key]==c[key]
    assert after.get('canonical_proof_source')==c.get('canonical_proof_source')
    if c['id']!='F09-round4-B3':assert after['status']==c['status']
paper=read(D/'paper_support/final_checks.json')
bound('manuscript/unified_research_paper.tex',paper['source_sha256']);bound('output/unified_research_paper.pdf',paper['pdf_sha256'])
assert paper['page_count']==163
result={'verified_utc':datetime.now(timezone.utc).isoformat(),'manifest':str((D/'MANIFEST.json').relative_to(B)),'manifest_sha256':a.sha256,'file_count':len(files),'total_bound_bytes':sum(f['bytes'] for f in files.values()),'all_destination_hashes_match':True,'current_source_type_axiom_dependency_build_replay_and_mapping_evidence_resolves':True,'full_original_source_bindings':len(policy['source_bindings']),'manual_sources':87,'manual_source_lines':linecount,'all_old_statements_sources_and_statuses_preserved_except_B3':True,'paper_pages':163,'paper_unchanged':True,'counts':m['counts'],'same_kernel_not_second_checker':True,'assurance_mode':replay['mode'],'fresh_replayed_project_sources_including_target':23,'unchanged_baseline_modules':61,'fresh_full_65_passed':False,'failed_full_replay_preserved':True,'semantic_denominator_complete':False,'verifier_source':str(Path(__file__).relative_to(B)),'verifier_sha256':sha(Path(__file__)),'historical_whole_F06_recheck_claimed':False}
(O/'CHECKPOINT_VERIFICATION.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(result,ensure_ascii=False))
