"""Prepare compressed canonical metadata candidates; no canonical writes or research."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import copy, gzip, hashlib, json, time

start=time.monotonic()
F=Path(__file__).resolve().parent
B=F.parents[1]
R=B.parent
C=R/'research/continuous_20261012'
def read(p): return json.loads(Path(p).read_text())
def sha(b): return hashlib.sha256(b).hexdigest()
def data(x): return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
def put(p,x): Path(p).write_bytes(data(x))
def ref(p): return {'path':str(Path(p).relative_to(R)),'sha256':sha(Path(p).read_bytes())}
assert read(C/'CONTROL.json')['mode']=='active'
assert not any((C/n).exists() for n in ['STOP','STOP.json'])
assert not (F/'CANDIDATE_MANIFEST_v2.json').exists()
now=datetime.now(timezone.utc).isoformat()
target='phase9/research_20261007/research/adversarial/coordinate_obstructions.tex'
target_hash='2b7556bea8f30f567c14450f4600664c47421b052a43ca3abaf8eeaeeb6f016e'
frozen=B/'audit/frozen_sources'/target
source=frozen.read_bytes()
assert sha(source)==sha((R/target).read_bytes())==target_hash
parts=source.decode().splitlines(keepends=True)
assert len(parts)==214
stage_path=B/'round4/fair_F19/semantic/STAGED_MANUAL_REVIEW.json'
assert sha(stage_path.read_bytes())=='0c124e59abb7a18ee6e0ab3ec48d4609e5c62319c503996df821a6069ff92a2d'
stage=read(stage_path)
accept_path=C/'reviews/FAIR01_HB02_F19_COORDINATOR_ACCEPTANCE.json'
accept=read(accept_path)
assert accept['semantic_intake']['full_file_semantic_read_acceptable']
intake_path=C/'reviews/FAIR01_HB02_F19_INTAKE.json'
assert sha(intake_path.read_bytes())=='5a96d9453c3b05f69710b29714eb9acdde81f67eee4b44483772a88e51b11bc8'
evidence={'F19_staged_manual_review':ref(stage_path),'F19_coordinator_acceptance':ref(accept_path),
          'F19_independent_intake':ref(intake_path),'F19_source_binding':ref(B/'round4/fair_F19/semantic/SOURCE_BINDINGS.json'),
          'F18_partial_manifest':ref(B/'round4/complete_F18/semantic/MANIFEST.json')}
put(F/'EVIDENCE_BINDINGS_v2.json',evidence)
manual=read(B/'round4/manual_semantic_reviews.json')
inv=read(B/'round4/source_semantic_inventory.json')
graph=read(B/'round4/source_dependency_graph.json')
coverage=read(B/'round4/corpus_coverage.json')
progress=read(B/'round4/audit_progress.json')
before_objects={k:copy.deepcopy(x) for k,x in [('manual',manual),('inventory',inv),('graph',graph),('coverage',coverage),('progress',progress)]}
partial=copy.deepcopy(manual['partial_sources'])
assert len(partial)==1 and partial==inv['partial_sources']
old=partial[0]
assert old['path']==target and old['sha256']==target_hash and old['reviewed_intervals']==[[1,40]]
assert old['segments']==inv['partial_staged_obligations']
assert len(old['segments'])==5
parent=next(s for s in inv['sources'] if s['path']=='phase9/research_20261007/manuscript/coordinate_obstructions.tex')
assert parent['sha256']!=target_hash
old_ids={s['id'] for s in old['segments']}
history={'retired_at_utc':now,'reason':'F19 full source/direct-context reading independently accepted; F20 canonical registration supersedes live partial boundary.',
 'partial_sources':copy.deepcopy(partial),'partial_staged_obligations':copy.deepcopy(inv['partial_staged_obligations']),
 'partial_staged_counts':copy.deepcopy(inv['partial_staged_counts']),
 'partial_semantic_coverage':copy.deepcopy(progress['partial_semantic_coverage']),
 'F18_partial_semantic_tranche':copy.deepcopy(manual['F18_partial_semantic_tranche']),
 'old_next_unprocessed_segment':copy.deepcopy(inv['next_unprocessed_segment']),
 'old_next_task':manual['next_task'],
 'partial_dependency_edges':copy.deepcopy([e for e in graph['edges'] if e.get('dependent') in old_ids])}
assert len(history['partial_dependency_edges'])==6
put(F/'RETIRED_PARTIAL_HISTORY_v2.json',history)
history_ref=ref(F/'RETIRED_PARTIAL_HISTORY_v2.json')

# Source bytes are sliced mechanically from the already accepted snapshot, not reread as new research.
segments=copy.deepcopy(old['segments'])
for s in segments:
 s.update(review_status='accepted_full_source_context_read_no_proof_credit',full_source_read=True,
          normalization_evidence=evidence,historical_partial_record=history_ref)
 s['historical_scope_notes_F18']=s['scope_notes']
 s['scope_notes']='Historical F18 segment-local review boundary (retained for provenance): '+s['scope_notes']+' F20 normalization: that partial-reading boundary is superseded by the coordinator-accepted F19 read of target1-214 and direct context. This individual passage retains its original fragment/duplicate scope; no proof credit or recursive dependency closure is implied.'
 s['exact_byte_occurrences']=[target]
 s['lean_mapping']=[];s['paper_mapping']=[]
 s['lean_disposition']='Source semantics only; no faithful proof or component completion is inferred.'
 s['paper_disposition']='Manuscript and PDF unchanged.'
 s['normalization_note']='The original passage classification and ID are retained; fragment labels concern this passage, not the now-complete source read.'
tail=[
 ('inverse-proof-tail',[41,56],1,['SRC-F07-F06-P9-01-10','SRC-F07-F06-P9-01-02']),
 ('forward-obstruction',[57,112],2,['SRC-F07-F06-P9-01-11','SRC-F07-F06-P9-01-12','SRC-F07-F06-P9-01-13','SRC-F07-F06-P9-01-14','SRC-F07-F06-P9-01-02']),
 ('same-generator',[113,166],3,['SRC-F07-F06-P9-01-15','SRC-F07-F06-P9-01-16','SRC-F07-F06-P9-01-17','SRC-F07-F06-P9-01-18']),
 ('same-source-transfer',[167,196],4,['SRC-F07-F06-P9-01-19','SRC-F07-F06-P9-01-20','SRC-F07-F06-P9-01-21','SRC-F07-F06-P9-02-09']),
 ('hierarchy-price-one',[197,203],5,['SRC-F07-F06-P9-01-22','SRC-F07-F06-P9-02-13','SRC-F07-F06-P9-02-14','SRC-F07-F06-P9-02-16']),
 ('scope',[204,214],6,['SRC-F07-F06-P9-01-23','SRC-F07-F06-P9-02-20']),
]
for name,(lo,hi),index,deps in tail:
 reviewed=stage['records'][index]
 passage=''.join(parts[lo-1:hi])
 segments.append({'id':'SRC-F09-F20-adversarial-'+name,'lines':[lo,hi],
  'title':reviewed['kind'],'classification':'human_reviewed_semantic_passage_duplicate',
  'dependencies':deps,'parent_claim_ids':[],
  'hypotheses':reviewed['statement_and_hypotheses'],'scope_notes':reviewed['manual_review'],
  'accepted_F19_segment_id':reviewed['id'],'original_passage':passage,'passage_sha256':sha(passage.encode()),
  'source':{'path':target,'sha256':target_hash,'frozen_path':str(frozen.relative_to(R)),'line_start':lo,'line_end':hi},
  'review_status':'accepted_full_source_context_read_no_proof_credit','formal_status':'not_reviewed_against_lean',
  'full_source_read':True,'standalone_registry_candidate':False,'source_record_credit':0,'proof_credit':0,
  'exact_byte_occurrences':[target],'lean_mapping':[],'paper_mapping':[],
  'lean_disposition':'Previously read duplicate-source obligation; no kernel proof or global dependency closure.',
  'paper_disposition':'Manuscript and PDF unchanged.','normalization_evidence':evidence,
  'dependency_roles':{d:'accepted_parent_or_direct_context_no_proof_transfer' for d in deps}})
assert [n for s in segments for n in range(s['lines'][0],s['lines'][1]+1)]==list(range(1,215))
for s in segments:
 lo,hi=s['lines'];assert s['original_passage']==''.join(parts[lo-1:hi])
 assert s['passage_sha256']==sha(s['original_passage'].encode())
all_before_ids={s['id'] for src in inv['sources'] for s in src['segments'] if 'id' in s}
assert not all_before_ids.intersection(s['id'] for s in segments)
assert all(d in all_before_ids for s in segments for d in s['dependencies'])
record={'path':target,'sha256':target_hash,'line_count':214,
 'read_scope':'All214lines and required direct context read in F19; accepted by FAIR01-HB02. F20 mechanically normalizes those accepted passages only; no new mathematical-source reading.',
 'reviewed_intervals':[[1,214]],'unread_intervals':[],'reviewed_line_count':214,
 'full_file_semantic_inventory_pass':True,'mathematical_correctness_certified':False,
 'frozen_path':str(frozen.relative_to(R)),'exact_byte_copy_paths':[target],
 'segments':segments,'source_record_credit':0,'proof_credit':0,
 'normalization_evidence':evidence,'retired_partial_history':history_ref,
 'content_group_rule':'Exact whole-file SHA-256 defines group identity. Semantically duplicated parent passages do not merge unequal whole-file byte groups or earn claim credit.',
 'parent_source_context':{'path':parent['path'],'sha256':parent['sha256'],'relation':'different_bytes_semantic_parent_not_full_file_alias'},
 'recursive_dependency_closure':False}
put(F/'NORMALIZED_RECORD_v2.json',record)
for obj in [manual,inv]:
 obj['sources'].append(copy.deepcopy(record));obj['partial_sources']=[]
 obj['retired_partial_semantic_history_F20']=history_ref
 obj['next_priority_paths']=[]
manual['next_task']='No additional source research is allocated by F20; broader raw-array/precision/OP1-OP4/global-dedup obligations remain pending future bounded selection.'
inv['partial_staged_obligations']=[];inv['partial_staged_counts']={}
inv['staged_obligations']+=copy.deepcopy(segments)
inv['staged_counts']=dict(Counter(s['classification'] for s in inv['staged_obligations']))
inv['next_unprocessed_segment']=None
inv['generated_utc']=now
inv['current_registered_overlay']['generated_utc']=now
for edge in graph['edges']:
 if edge.get('dependent') in old_ids:
  edge['historical_relation']=edge['relation']
  edge['relation']='full_source_local_comparison_or_parent_context'
  edge['retired_partial_evidence']=history_ref
for s in segments[5:]:
 for d in s['dependencies']:
  graph['edges'].append({'dependent':s['id'],'prerequisite':d,'relation':'accepted_parent_or_direct_context_no_proof_transfer','source':s['source'],'proof_transfer':False})
target_group=next(g for g in coverage['frozen_groups'] if g['sha256']==target_hash)
assert target_group['paths']==[target] and target_group['status']=='pending_individual_pass'
prior_group=copy.deepcopy(target_group)
target_group.update(status='full_file_inventory_pass',reviewed_path=target,reviewed_intervals=[[1,214]],unread_intervals=[],
 partial_reviewed_line_count=0,full_review_evidence=evidence,retired_partial_history=history_ref)
target_group.pop('partial_review_manifest')
coverage['generated_utc']=now
def totals(inv_obj,cov_obj):
 sources=inv_obj['sources'];groups=[g for g in cov_obj['frozen_groups'] if g['status']=='full_file_inventory_pass']
 hashes=[s['sha256'] for s in sources]
 assert len(hashes)==len(set(hashes))==len(groups)
 assert set(hashes)=={g['sha256'] for g in groups}
 paths={p for g in groups for p in g['paths']}
 assert sum(len(g['paths']) for g in groups)==len(paths)
 for s in sources:
  g=next(g for g in groups if g['sha256']==s['sha256'])
  sp=s.get('exact_byte_copy_paths')
  if sp is None:sp=[p['path'] if isinstance(p,dict) else p for p in s['exact_byte_paths']]
  assert set(sp)==set(g['paths']),(s['path'],sp,g['paths'])
 return {'full_source_groups':len(groups),'full_path_copies':len(paths),'full_source_lines':sum(s['line_count'] for s in sources),
         'pending_frozen_groups':sum(g['status']=='pending_individual_pass' for g in cov_obj['frozen_groups'])}
before=totals(before_objects['inventory'],before_objects['coverage']);after=totals(inv,coverage)
assert before=={'full_source_groups':107,'full_path_copies':153,'full_source_lines':24481,'pending_frozen_groups':33}
assert after=={'full_source_groups':108,'full_path_copies':154,'full_source_lines':24695,'pending_frozen_groups':32}
tranche={'task_id':'R04-F20-SEMANTIC-NORMALIZE01','accepted_read_evidence':evidence,
 'normalized_record':ref(F/'NORMALIZED_RECORD_v2.json'),'retired_partial_history':history_ref,
 'before':before,'after':after,'full_delta':{'groups':1,'paths':1,'lines':214},
 'retired_live_partial_lines':40,'line_arithmetic':'24481+214=24695; prior40 are a subset of214, never add214+40.',
 'new_source_claims':0,'independent_original_credit':0,'component_credit':0,'new_scientific_read_lines':0,
 'partition':[242,38,1,4,199],'semantic_denominator_complete':False}
for obj in [manual,inv,graph,coverage,progress]:obj['F20_semantic_normalization']=copy.deepcopy(tranche)
progress.update(updated_utc=now,task='R04-F20-SEMANTIC-NORMALIZE01',
 frozen_groups_fully_read_in_round4=after['full_source_groups'],frozen_path_copies_covered_in_round4=after['full_path_copies'],
 frozen_source_lines_read_in_round4=after['full_source_lines'],pending_frozen_exact_byte_groups=after['pending_frozen_groups'],
 partial_semantic_coverage={'source_entries':0,'path_entries':0,'reviewed_unique_lines':0,'segments':0},
 staged_obligations=copy.deepcopy(inv['staged_counts']),next_unresolved_sources=[],next_task=manual['next_task'])
assert manual['sources'][:-1]==before_objects['manual']['sources']
assert inv['sources'][:-1]==before_objects['inventory']['sources']
assert inv['staged_obligations'][:-len(segments)]==before_objects['inventory']['staged_obligations']
for k in ['staged_counts','current_registered_overlay']:pass
assert inv['semantic_denominator_complete'] is False and coverage['semantic_denominator_complete'] is False and progress['semantic_denominator_complete'] is False
reconcile={'before':before,'after':after,'exact_group_target_before':prior_group,'exact_group_target_after':target_group,
 'unchanged_existing_full_source_objects':107,'old_full_staged_obligations':len(before_objects['inventory']['staged_obligations']),
 'old_flattened_source_segments':sum(len(s['segments']) for s in before_objects['inventory']['sources']),
 'note':'The preexisting flattened-source2151 versus staged-obligation2038 populations are preserved, not silently rebuilt; only11 target entries append to each relevant array.',
 'new_target_segments':len(segments),'after_full_staged_obligations':len(inv['staged_obligations']),
 'new_target_ids':[s['id'] for s in segments],'old_partial_ids_retained':sorted(old_ids),
 'old_partial_edges_reclassified':6,'new_tail_context_edges':sum(len(s['dependencies']) for s in segments[5:]),
 'unrelated_source_candidates_orientation_and_old_tranches_preserved':True,
 'partition':[242,38,1,4,199],'original_credit':0,'component_credit':0,
 'additional_mathematical_source_reading':False,'source_slicing_is_metadata_normalization_only':True}
put(F/'COUNT_RECONCILIATION_v2.json',reconcile)

payloads={
 'round4/manual_semantic_reviews.json':data(manual),'round4/source_semantic_inventory.json':data(inv),
 'round4/source_dependency_graph.json':data(graph),'round4/corpus_coverage.json':data(coverage),
 'round4/audit_progress.json':data(progress),
}
paragraph=('F20 normalizes the coordinator-accepted full214-line coordinate_obstructions source from F19. '
 'Full semantic coverage is108 exact-byte groups/154 paths/24695 source lines; the previous live40-line partial entry is retired to explicit history and is not added twice. '
 'All107 previously full source objects remain unchanged.32 frozen groups and809 initial unfrozen files remain pending. '
 'Read completion is not a faithful proof, new original/component credit, or recursive/global dependency closure. '
 'Partition242=38+1+4+199,83 modules/1466 declarations and167-page paper remain unchanged; both global gates remain not_met. '
 'F20 performs metadata normalization only, with no additional source research or scientific execution. '
 'Raw arrays, numerical reproduction/precision, OP1-OP4 and global dedup remain unresolved.')
for rel in ['README_ZH.md','REPRODUCE.md','technical/ASSURANCE.md']:
 text=(B/rel).read_text();paras=text.split('\n\n')
 matches=[j for j,p in enumerate(paras) if p.startswith('Semantic intake is only coordinate_obstructions.tex')]
 assert len(matches)==1;paras[matches[0]]=paragraph
 text='\n\n'.join(paras).replace('Coordinator intake is pending and both global gates remain not_met.',
 'F18 composition is coordinator-accepted; both global gates remain not_met.')
 text=text.replace('## Current composition: F18 owner complete, coordinator intake pending',
 '## Current composition: accepted F18 proof scope and F20 semantic normalization')
 text+='\nF20 metadata evidence: `round4/semantic_F20/`; separate600 commandsecond allowance charged conservatively, including120 closure. Historical F18 resource figures above remain historical. F13-F19 charges, failures and rejected F19 message are preserved. No old allowance is reused.\n'
 payloads[rel]=text.encode()
dash=(B/'audit/DASHBOARD.md').read_text().splitlines()
block=['## Semantic source coverage','',
 'Full-file semantic inventory: **108 exact-byte groups / 154 paths / 24695 lines**; active partial coverage: **0 lines**. Pending frozen groups: **32**. The retired F18 partial40 is included once within the accepted214-line F20 target, with its history preserved. These are source-read counts, not faithful proof credit or a complete semantic denominator.',
 '', 'Evidence: `../round4/semantic_F20/COUNT_RECONCILIATION_v2.json` and `../round4/audit_progress.json`.', '']
dash[6:6]=block;payloads['audit/DASHBOARD.md']=('\n'.join(dash)+'\n').encode()
renderer=(B/'scripts/registry_render.py').read_text()
anchor="lines += [f'| {k} | {v} |' for k,v in sorted(counts.items())]"
assert renderer.count(anchor)==1
insert='''# The semantic-read view is separate from registry proof counts.
semantic_path=BASE/'round4/audit_progress.json'
if semantic_path.exists():
 semantic=json.loads(semantic_path.read_text())
 if 'F20_semantic_normalization' in semantic:
  a={'full_source_groups':semantic['frozen_groups_fully_read_in_round4'],'full_path_copies':semantic['frozen_path_copies_covered_in_round4'],'full_source_lines':semantic['frozen_source_lines_read_in_round4'],'pending_frozen_groups':semantic['pending_frozen_exact_byte_groups']}
  lines[6:6]=['## Semantic source coverage','',f"Full-file semantic inventory: **{a['full_source_groups']} exact-byte groups / {a['full_path_copies']} paths / {a['full_source_lines']} lines**; active partial coverage: **{semantic['partial_semantic_coverage']['reviewed_unique_lines']} lines**. Pending frozen groups: **{a['pending_frozen_groups']}**. The retired F18 partial40 is included once within the accepted214-line F20 target, with its history preserved. These are source-read counts, not faithful proof credit or a complete semantic denominator.",'','Evidence: `../round4/semantic_F20/COUNT_RECONCILIATION_v2.json` and `../round4/audit_progress.json`.','']
'''
payloads['scripts/registry_render.py']=renderer.replace(anchor,insert+anchor).encode()

changes=[]
for rel,new in payloads.items():
 oldbytes=(B/rel).read_bytes()
 for name,blob in [('before',oldbytes),('after',new)]:
  dest=F/(name+'_v2')/(rel+'.gz');dest.parent.mkdir(parents=True,exist_ok=True)
  dest.write_bytes(gzip.compress(blob,mtime=0))
 changes.append({'path':str((B/rel).relative_to(R)),'before_sha256':sha(oldbytes),'after_sha256':sha(new),
  'before_bytes':len(oldbytes),'after_bytes':len(new),
  'before_snapshot':ref(F/'before_v2'/(rel+'.gz')),'after_snapshot':ref(F/'after_v2'/(rel+'.gz'))})
put(F/'CANDIDATE_MANIFEST_v2.json',{'task_id':'R04-F20-SEMANTIC-NORMALIZE01','prepared_at_utc':now,'canonical_mutated':False,
 'changes':changes,'normalized_record':ref(F/'NORMALIZED_RECORD_v2.json'),'count_reconciliation':ref(F/'COUNT_RECONCILIATION_v2.json'),
 'retired_history':history_ref,'preparation_script':ref(Path(__file__)),
 'independent_review_required_before_application':True,'expected_after':after,
 'registry_and_paper_unchanged':True,'new_original_or_component_credit':0,
 'new_file_bytes':sum(p.stat().st_size for p in F.rglob('*') if p.is_file()),
 'positive_canonical_size_delta_bytes':sum(max(0,c['after_bytes']-c['before_bytes']) for c in changes),
 'metadata_preparation_elapsed_seconds':time.monotonic()-start})
print(json.dumps({'candidate_sha256':sha((F/'CANDIDATE_MANIFEST_v2.json').read_bytes()),'changed_metadata_files':len(changes),'after':after,'target_segments':len(segments)}))
