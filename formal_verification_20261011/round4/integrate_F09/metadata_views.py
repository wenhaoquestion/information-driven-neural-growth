from pathlib import Path
from datetime import datetime,timezone
import json,gzip,hashlib
R=Path.cwd();B=R/'formal_verification_20261011';W=B/'round4/integrate_F09'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def backup(rel):
 p=B/rel;t=W/'before'/(rel.replace('/','__')+'.gz')
 if not t.exists():
  data=p.read_bytes();t.write_bytes(gzip.compress(data,mtime=0));a=read(W/'BEFORE.json');a.append({'path':rel,'sha256':sha(p),'bytes':len(data),'backup':str(t.relative_to(W))});dump(W/'BEFORE.json',a)
now=datetime.now(timezone.utc).isoformat();dg=read(W/'review/dg_registry.json');r=read(B/'audit/claim_registry.json');b3=read(B/'round4/resume_F07/corpus/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json')['claims']['F09-round4-B3']
backup('round4/independent_fidelity_reviews.json');p=B/'round4/independent_fidelity_reviews.json';j=read(p)
j['F09_B3_compositional_acceptance']={'accepted_utc':now,'source_id':'F09-round4-B3','statement_sha256':b3['statement_sha256'],'complete_group':b3['complete_declaration_group'],'module_bindings':b3['module_bindings'],'definition_bindings':b3['definition_bindings'],'definitions_receive_theorem_credit':False,'independent_full_review':'round4/resume_F07/corpus/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json','later_replay_intake':'../research/continuous_20261012/reviews/F08_ENV03_FINAL_INTAKE.json','accepted_composition':'technical/kernel_replay.json','historical_reviews_unchanged':True};dump(p,j)
backup('round4/source_semantic_inventory.json');p=B/'round4/source_semantic_inventory.json';j=read(p)
j['current_registered_overlay']={'generated_utc':now,'registry':'audit/claim_registry.json','records':233,'complete_originals':33,'refuted':1,'unfinished':199,'source_delta':'round4/integrate_F09/DG_SOURCE_DELTA.json','source_delta_sha256':sha(W/'DG_SOURCE_DELTA.json'),'scope':'Historical source passes and their accepted179-record baseline remain unchanged. Four pending DG records supplement that incomplete inventory; no full-file coverage credit is added.'}
j['next_priority_paths']=dg['corpus_update']['next_priority_paths'];j['next_unprocessed_segment']=dg['corpus_update']['next_segment'];dump(p,j)
backup('round4/source_dependency_graph.json');p=B/'round4/source_dependency_graph.json';j=read(p)
for c in dg['records']:
 for d in c['dependencies']['claim_ids']:j['edges'].append({'dependent':c['id'],'prerequisite':d,'relation':'source_argument_dependency_not_kernel_proof','source':c['canonical_source']})
j['F09_component_relations']=[{'id':c['id'],'relationship':c['original_component_relationship']} for c in dg['records']];dump(p,j)
p=B/'round4/audit_progress.json';j=read(p);j['next_unresolved_sources']=[dg['corpus_update']['next_segment']];j['next_task']=dg['corpus_update']['next_task'];dump(p,j)
# Keep the historical detailed progress body, explicitly label it and supply current fields.
p=B/'round4/AUDIT_PROGRESS.md';backup('round4/AUDIT_PROGRESS.md');text=p.read_text();head='''# Current semantic and proof integration progress

Current registered sources:233; complete original statements:33; checked refutations:1; unfinished registered records:199. Accepted scoped declarations:1113 across65 modules. Only B3 gained original completion; DG1-DG4 remain pending. The historical229-record set has195 unfinished records. Semantic denominator complete:false. Both global gates:not_met.

The historical full-file pass remains87 distinct byte groups,131 path copies and22682 lines. F09's complete reading of the DG proof/interface supports the separate source delta; it does not increase those historical inventory counters.

Next unprocessed segment: `phase4/new_research/evidence/manuscript/neural_table.tex:1-35`, SHA256 `29894272c3cf227469acefe6967411c19b48b8a7805b29a4af4e7bf874f1266f`. Its include/caption context is `neural_experiments.tex:226-233`. Review generated-table provenance and empirical scope without recomputation. O3 is a separate next proof proposal; no new proof was attempted here.

The detailed prior inventory below is historical. Current exact sources/counts are in `audit_progress.json`, `source_semantic_inventory.json`'s current_registered_overlay, and `integrate_F09/DG_SOURCE_DELTA.json`. An empty old per-pass unresolved list is not project completion.

---

''';p.write_text(head+text)
nexts={'created_utc':now,'new_proof_work_performed':False,'proof_proposal':read(W/'O3_NEXT_PROPOSAL.json'),'semantic_corpus_proposal':dg['corpus_update'],'global_research_gate':'not_met','global_full_formal_gate':'not_met'};dump(W/'NEXT_TASKS.json',nexts)
(B/'round4/NEXT_CLOSURES.md').write_text('# Next separately scoped work\n\n1. Complete the full original O3 finite-step initialized Adam witness with all source/model bridges; no sublemma-only completion credit. Exact source and statement hash: `integrate_F09/NEXT_TASKS.json`.\n2. Read and semantically classify `phase4/new_research/evidence/manuscript/neural_table.tex:1-35`, preserving include/caption provenance and distinguishing empirical report from mathematical proof.\n\nDG1-DG4 remain pending source records. Their source registration and manual paper proof do not count as formal completions. The whole-project semantic denominator and both global gates remain open.\n')
print('Updated semantic overlay, current progress, dependency relations, exact continuation and integration review pointers.')
