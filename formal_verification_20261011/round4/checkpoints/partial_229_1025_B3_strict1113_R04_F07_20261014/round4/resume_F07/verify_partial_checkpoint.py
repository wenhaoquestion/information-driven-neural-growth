"""Verify immutable partial package without treating strict build as a passed fresh replay."""
import argparse,hashlib,json
from pathlib import Path
from datetime import datetime,timezone
B=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent/'unified'
p=argparse.ArgumentParser();p.add_argument('--name',required=True);p.add_argument('--sha256',required=True);a=p.parse_args();D=B/'round4/checkpoints'/a.name
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(D/'MANIFEST.json')==a.sha256
m=read(D/'MANIFEST.json');files={x['path']:x for x in m['files']};assert len(files)==len(m['files'])
for name,f in files.items():assert (D/name).is_file() and (D/name).stat().st_size==f['bytes'] and sha(D/name)==f['sha256'],name
def bound(path,h=None):assert path in files and (h is None or files[path]['sha256']==h),(path,h)
r=read(D/'audit/claim_registry.json');claims={c['id']:c for c in r['claims']};assert len(claims)==229
assert sum(c['status']=='kernel_checked_faithful' for c in claims.values())==32
assert sum(c['status']=='refuted_original_with_checked_counterexample' for c in claims.values())==1
assert claims['F09-round4-B3']['status']!='kernel_checked_faithful'
for c in read(D/'round4/resume_F07/unified/before/audit/claim_registry.json')['claims']:
 for key in ['original_statement','statement_sha256','canonical_source','status']:assert claims[c['id']][key]==c[key]
 assert claims[c['id']].get('canonical_proof_source')==c.get('canonical_proof_source')
for row in r['proof_integration']['mapping_files']:bound(row['path'],row['sha256'])
active=read(D/'technical/verified_declarations.json');assert len(active)==1025
for d in active:bound(d['source'],d['source_sha256']);bound(d['type_log']);assert d['compilation_status']==d['axiom_audit']=='passed'
assert len(read(D/'technical/build_scope.json')['included_modules'])==61
historical=read(D/'technical/kernel_replay.json');assert historical['exit_code']==0 and historical['source_unchanged']
assert historical['started_utc']<'2026-10-14'
for name,h in historical['project_source_sha256'].items():bound(name,h)
bound(historical['log'])
assert sha(D/'technical/kernel_replay.json')==sha(D/'round4/resume_F07/unified/before/technical/kernel_replay.json')
policy=read(D/'round4/resume_F07/unified/PACKAGE_POLICY.json')
assert policy['canonical_complete_original_proofs']==32 and policy['new_source_promotions']==0 and not policy['fresh_F07_replay_success']
for row in policy['source_bindings']:bound(row['packaged_path'],row['sha256'])
fullids={c['id'] for c in claims.values() if c['status'] in ['kernel_checked_faithful','refuted_original_with_checked_counterexample']}
assert {x['claim'] for x in policy['source_bindings']}==fullids
P=D/'round4/resume_F07/unified/partial_attempt';staged=read(P/'technical/verified_declarations.json');byname={x['declaration']:x for x in staged};assert len(staged)==len(byname)==1113
for f in read(P/'MANIFEST.json')['files']:bound(f['staged_path'],f['sha256'])
for d in staged:
 bound(d['source'],d['source_sha256']);bound(d['type_log'])
 assert d['compilation_status']==d['axiom_audit']=='passed' and set(d['axioms'])<={'propext','Classical.choice','Quot.sound'}
scope=read(P/'technical/build_scope.json');assert len(scope['included_modules'])==65
commands=read(D/scope['commands']);assert len(commands)==5
for cmd in commands:assert cmd['exit_code']==0;bound(cmd['log'])
assert {d['declaration'] for d in read(P/'technical/lean_direct_dependencies.json')}==set(byname)
for target in ['replay','replay_delta']:
 receipt=read(D/f'round4/resume_F07/unified/{target}/kernel_replay_receipt.json');assert receipt['exit_code']==124 and receipt['source_unchanged'];bound(receipt['log'])
 for name,h in receipt['project_source_sha256'].items():
  if name=='lean/VerifyAll.lean':bound('round4/resume_F07/unified/partial_attempt/lean/VerifyAll.lean',h)
  else:bound(name,h)
rec=read(D/'round4/resume_F07/corpus/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json')['claims']['F09-round4-B3'];assert not rec['open_source_gaps'] and len(rec['complete_declaration_group'])==97
for t in rec['theorem_only_evidence']:
 x=byname[t['declaration']];assert x['source_sha256']==t['source_sha256'] and ''.join(x['elaborated_type_output'].split())==''.join(t['elaborated_type_output'].split())
assert len(rec['definition_bindings'])==29
for d in rec['definition_bindings']:bound(d['source'],d['source_sha256']);bound(d['type_log'])
review=read(D/'round4/resume_F07/replay_policy_review/REPLAY_POLICY_SUPPLEMENT.json')
assert not review['acceptance'] and not review['delta_fresh_success_observed'] and review['status']=='NOT_SATISFIED_PARTIAL_DELTA_TIMEOUT'
for f in read(D/'round4/resume_F07/replay_policy_review/MANIFEST.json')['files']:bound('round4/resume_F07/replay_policy_review/'+f['path'],f['sha256'])
manual=read(D/'round4/manual_semantic_reviews.json');assert len(manual['sources'])==87
frozen=read(D/'audit/frozen_source_manifest.json')['files']+read(D/'round4/frozen_auxiliary_manifest.json')['files'];bysource={f['original_path']:f for f in frozen};nlines=0
for source in manual['sources']:
 f=bysource[source['path']];bound(f['frozen_path'],source['sha256']);lines=(D/f['frozen_path']).read_text().splitlines();coverage=[]
 for seg in source['segments']:
  x,y=seg['lines'];coverage+=list(range(x,y+1))
  if seg.get('source_passage_duplicate_of'):
   z=bysource[seg['source_passage_duplicate_of']['path']];bound(z['frozen_path'],z['sha256'])
 assert coverage==list(range(1,len(lines)+1));nlines+=len(lines)
assert nlines==22682
paper=read(D/'paper_support/final_checks.json');bound('manuscript/unified_research_paper.tex',paper['source_sha256']);bound('output/unified_research_paper.pdf',paper['pdf_sha256']);assert paper['page_count']==163
resources=read(D/'round4/resume_F07/RESOURCE_SNAPSHOT.json');assert resources['commands']==24 and resources['failed_commands_retained']==9 and abs(resources['current_command_wall_seconds']-1739.5631546280347)<1e-6
assert all(c['source_id']!='F09-round4-B3' for c in read(D/'round4/resume_F07/O3_DEPENDENCY_GRAPH.json')['complete_prerequisites'])
result={'verified_utc':datetime.now(timezone.utc).isoformat(),'manifest':str((D/'MANIFEST.json').relative_to(B)),'manifest_sha256':a.sha256,'file_count':len(files),'total_bound_bytes':sum(f['bytes'] for f in files.values()),'all_destination_hashes_match':True,'canonical_counts':m['counts'],'partial_strict_modules':65,'partial_strict_declarations':1113,'partial_B3_source_fidelity':'passed conditional on unmet replay gate','fresh_F07_replay_passed':False,'retained_failed_replays':2,'new_original_promotions':0,'historical_active_replay_preserved':True,'current_olean_cache_accepted_as_baseline_replay':False,'source_records_status_statements_and_bindings_unchanged':True,'manual_sources':87,'manual_source_lines':22682,'paper_pages':163,'paper_unchanged':True,'source_denominator_complete':False,'verifier_source':str(Path(__file__).relative_to(B)),'verifier_sha256':sha(Path(__file__))}
(O/'CHECKPOINT_VERIFICATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))
