"""Apply only independently approved exact metadata bytes, then verify canonical state."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import gzip, hashlib, json, time

F=Path(__file__).resolve().parent;B=F.parents[1];R=B.parent;C=R/'research/continuous_20261012'
def read(p):return json.loads(Path(p).read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def ref(p):return {'path':str(Path(p).relative_to(R)),'sha256':sha(Path(p).read_bytes())}
def put(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def active():
 assert read(C/'CONTROL.json')['mode']=='active'
 assert not any((C/n).exists() for n in ['STOP','STOP.json'])
def raw(c,side):
 p=R/c[side+'_snapshot']['path'];compressed=p.read_bytes()
 assert sha(compressed)==c[side+'_snapshot']['sha256']
 b=gzip.decompress(compressed);assert sha(b)==c[side+'_sha256'];return b

start=time.monotonic();active()
assert not (F/'APPLICATION_RECEIPT.json').exists()
manifest_path=F/'CANDIDATE_MANIFEST_v2.json';manifest=read(manifest_path)
review_path=F/'review/REVIEW.json';review=read(review_path)
assert review['passed'] is True
assert review['candidate_manifest_sha256']==sha(manifest_path.read_bytes())
assert review['independent_of_normalization_author'] is True
assert review['scientific_execution_performed'] is False
changes=manifest['changes'];by_path={c['path']:c for c in changes}
assert len(changes)==10
for c in changes:assert sha((R/c['path']).read_bytes())==c['before_sha256']
baseline=read(F/'BEFORE_BINDINGS.json')
for c in baseline['bindings']:assert sha((R/c['path']).read_bytes())==c['sha256']
f19=B/'round4/fair_F19';f19manifest=read(f19/'MANIFEST.json')
assert sha((f19/'MANIFEST.json').read_bytes())=='cc585b0b7e373fba9c78ca772e87e030ea866e041e9bc7d36e753489c5ebb2ed'
for b in f19manifest['files']:assert sha((R/b['path']).read_bytes())==b['sha256']
assert sha((f19/'PROTOCOL_DESIGN_REVIEW.json').read_bytes())=='8edeadb4b8014fc05632c79ebfa6685518e703b73f47cd6396c4453e00ce25d9'
design=R/'theory_line_20261011/round4/fair_fixed_comparison_v1/DESIGN_MANIFEST_v1.json'
assert sha(design.read_bytes())=='7640379967ba244c1e4ff6a1b010df853a56ca60cac13c5b86c396e5f373af58'
afterbytes={c['path']:raw(c,'after') for c in changes}
# Check STOP immediately before the bounded ten-file replacement; write in place to avoid
# a transient second uncompressed 17MB inventory. Compressed before snapshots retain rollback bytes.
active()
for c in changes:(R/c['path']).write_bytes(afterbytes[c['path']])
post_control=read(C/'CONTROL.json')['mode']
post_stop=any((C/n).exists() for n in ['STOP','STOP.json'])
for c in changes:assert sha((R/c['path']).read_bytes())==c['after_sha256']
for c in baseline['bindings']:
 expected=by_path[c['path']]['after_sha256'] if c['path'] in by_path else c['sha256']
 assert sha((R/c['path']).read_bytes())==expected

inv=read(B/'round4/source_semantic_inventory.json');manual=read(B/'round4/manual_semantic_reviews.json')
coverage=read(B/'round4/corpus_coverage.json');progress=read(B/'round4/audit_progress.json');graph=read(B/'round4/source_dependency_graph.json')
before={Path(c['path']).name:json.loads(raw(c,'before')) for c in changes if c['path'].endswith('.json')}
assert inv['sources'][:-1]==before['source_semantic_inventory.json']['sources']
assert manual['sources'][:-1]==before['manual_semantic_reviews.json']['sources']
normalized=read(F/'NORMALIZED_RECORD_v2.json')
assert inv['sources'][-1]==manual['sources'][-1]==normalized
assert inv['partial_sources']==manual['partial_sources']==inv['partial_staged_obligations']==[]
assert inv['partial_staged_counts']=={}
full=[g for g in coverage['frozen_groups'] if g['status']=='full_file_inventory_pass']
hashes={s['sha256'] for s in inv['sources']};paths={p for g in full for p in g['paths']}
assert hashes=={g['sha256'] for g in full}
counts=[len(hashes),len(paths),sum(s['line_count'] for s in inv['sources'])]
assert counts==[108,154,24695]
assert len(inv['sources'])==len(full)==108
assert sum(g['status']=='pending_individual_pass' for g in coverage['frozen_groups'])==32
assert inv['staged_counts']==dict(Counter(s['classification'] for s in inv['staged_obligations']))==progress['staged_obligations']
assert inv['next_unprocessed_segment'] is None and manual['next_priority_paths']==[]
assert progress['partial_semantic_coverage']=={'source_entries':0,'path_entries':0,'reviewed_unique_lines':0,'segments':0}
assert [n for s in normalized['segments'] for n in range(s['lines'][0],s['lines'][1]+1)]==list(range(1,215))
for s in normalized['segments']:
 assert sha(s['original_passage'].encode())==s['passage_sha256']
assert inv['semantic_denominator_complete'] is False and progress['semantic_denominator_complete'] is False
claims=read(B/'audit/claim_registry.json')['claims']
proofs=sum(c['status']=='kernel_checked_faithful' for c in claims)
refutations=sum(c['status']=='refuted_original_with_checked_counterexample' for c in claims)
components=sum(c['status']=='kernel_checked_faithful_component' for c in claims)
partition=[len(claims),proofs,refutations,components,len(claims)-proofs-refutations-components]
assert partition==[242,38,1,4,199]
for b in f19manifest['files']:assert sha((R/b['path']).read_bytes())==b['sha256']
put(F/'APPLICATION_RECEIPT.json',{'passed':True,'applied_at_utc':datetime.now(timezone.utc).isoformat(),
 'candidate_manifest':ref(manifest_path),'independent_review':ref(review_path),'metadata_files_applied':10,
 'exact_after_hashes':[{'path':c['path'],'sha256':c['after_sha256']} for c in changes],
 'current_full_semantics':counts,'current_partial_semantic_lines':0,'pending_frozen_groups':32,
 'partition':partition,'old_full_source_objects_unchanged':107,
 'old_partial_exact_history_preserved':ref(F/'RETIRED_PARTIAL_HISTORY_v2.json'),
 'frozen_F19_payload_files_unchanged':108,'frozen_F19_design_gate_unchanged':True,
 'frozen_theory_design_manifest_unchanged':True,'paper_and_registry_unchanged':True,
 'model_RNG_Lean_fresh_test_or_validator_executions':0,
 'post_mutation_control_mode':post_control,'post_mutation_live_stop':post_stop,
 'elapsed_seconds':time.monotonic()-start})
print(json.dumps({'passed':True,'files_applied':10,'semantics':counts,'partial_lines':0,'partition':partition,
 'stop_after_mutation':post_stop,'control_after_mutation':post_control}))
