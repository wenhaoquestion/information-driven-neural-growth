"""Freeze accepted baseline and exact CU source records; no canonical mutation."""
import datetime,gzip,hashlib,json,shutil
from pathlib import Path
F=Path(__file__).resolve().parent;B=F.parents[1];R=B.parent;P=B/'round4/complete_F15'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
C=R/'theory_line_20261011/round4/centered_utility_v1'
assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active'
assert not any((R/'research/continuous_20261012'/n).exists() for n in ['STOP','STOP.json'])
baseline=[]
paths=[d['path'] for d in read(P/'BEFORE.json')['canonical']]
paths+=['formal_verification_20261011/scripts/registry_render.py']
for rel in dict.fromkeys(paths):
 p=R/rel; q=F/'before'/(str(p.relative_to(B)).replace('/','__')+'.gz')
 assert not q.exists();q.write_bytes(gzip.compress(p.read_bytes(),mtime=0))
 baseline.append({'path':rel,'sha256':sha(p),'bytes':p.stat().st_size,'snapshot':str(q.relative_to(F))})
scope=read(B/'technical/build_scope.json')['included_modules'];assert len(set(scope))==80
olds=[{'path':str((B/'lean'/Path(*m.split('.')).with_suffix('.lean')).relative_to(R)),
 'sha256':sha(B/'lean'/Path(*m.split('.')).with_suffix('.lean'))} for m in scope]
bindings=[{'path':str((C/n).relative_to(R)),'sha256':sha(C/n)} for n in ['PROOF_NOTE.md','SOURCE_INTERFACE.md','DEDUP.md','SOURCE_PINS.json','MANIFEST_v1.json']]
write(F/'BEFORE.json',{'canonical':baseline,'lean_before':olds,'source_bindings':bindings,'F15_manifest_sha256':sha(P/'DELTA/MANIFEST.json'),'prior_ledgers_preserved':True})
for name in ['ENVIRONMENT_POLICY.json','PYTHON_ROLE_ENVIRONMENT.json']:
 shutil.copy2(P/name,F/name)
shutil.copy2(P/'source/supervisor.py',F/'source/supervisor.py')
runner=(P/'source/runner.py').read_text().replace('R04-F15-DG4-AND-CORPUS01','R04-F16-CU-SOURCE-BRIDGE01').replace('used+cap+45<=350','used+cap+15<=200')
(F/'source/runner.py').write_text(runner)
for name in ['prepare_audit.py','collect_audit.py']:
 s=(P/name).read_text().replace('complete_F15','complete_F16').replace('CenteredRowGauge','CenteredUtility')
 s=s.replace('One new non-independent DG4 bridge module and scoped wrapper; accepted EndpointSelection identity reused without rebuild','One new CU2 supplied-state bridge and scoped wrapper; accepted tanh/softmax/deletion/CE dependencies reused without rebuild')
 (F/name).write_text(s)
lines=(C/'PROOF_NOTE.md').read_text().splitlines(keepends=True)
spans=[(5,15),(16,53),(54,59),(60,76)]
roles=['supporting_exact_CE_identity','bounded_independent_counterexample','dependent_observation_corollary','additional_general_magnitude_bound']
dependencies=[['F09-round4-DG2'],['F09-round4-DG3','F09-round4-DG4'],['F09-round4-CU2'],['F09-round4-CU1']]
scope_text=''.join(lines[76:]);interface=(C/'SOURCE_INTERFACE.md').read_text();dedup=(C/'DEDUP.md').read_text()
claims=[]
for i,((lo,hi),role,deps) in enumerate(zip(spans,roles,dependencies),1):
 original=''.join(lines[lo-1:hi]);cid=f'F09-round4-CU{i}'
 source={'path':str((C/'PROOF_NOTE.md').relative_to(R)),'sha256':sha(C/'PROOF_NOTE.md'),'line_start':lo,'line_end':hi,'anchor':f'CU{i}'}
 claim={'id':cid,'source_stable_id':f'CU{i}','family':'F09','title':lines[lo-1].strip().lstrip('# ').strip(),'kind':'unnumbered_mathematical_claim','original_statement':original,'statement_sha256':hashlib.sha256(original.encode()).hexdigest(),'canonical_source':source,'canonical_proof_source':source,'source_occurrences':[{**source,'mapping':'exact_full_source_section'}],
 'definitions':{'status':'full_frozen_source_context_read_formal_bridge_pending','items':[interface,scope_text],'source_path':str((C/'SOURCE_INTERFACE.md').relative_to(R)),'source_sha256':sha(C/'SOURCE_INTERFACE.md'),'source_package_manifest_sha256':sha(C/'MANIFEST_v1.json'),'source_model_bridge':'round4/complete_F16/registration/SOURCE_CONTEXT.json','implementation_correspondence_claimed':False},
 'hypotheses':{'status':'exact_complete_source_section_and_common_scope','items':[original,interface,scope_text],'additional_preceding_hypotheses_possible':False},
 'conclusion':{'status':'exact_full_source_section','text':original},
 'quantifier_order':{'status':'source_read_formal_pending','text':original},
 'dependencies':{'status':'bounded_local_source_relationships_read_formal_pending','claim_ids':deps,'source_labels':[f'CU{i}'],'unresolved_labels':[],'required_model_bridges_status':'pending_full_statement'},
 'source_proof':{**source,'verbatim_section':original,'passage_sha256':hashlib.sha256(original.encode()).hexdigest(),'mathematical_status':'frozen_source_proof_and_coordinator_scope_accepted','kernel_status':'pending'},
 'provenance_status':'R04_F16_frozen_CU_full_source_intake','status':'pending_formalization','lean':{'module':[],'declaration':[],'compilation_status':'pending','axiom_status':'pending'},'fidelity':{'status':'source_read_formal_pending'},'paper':{'status':'not_integrated','warning':'Existing167-page paper unchanged; registration does not imply manuscript or kernel completion.'},
 'notes':['Exact full section is preserved with the complete shared scope/interface.','No external novelty or exhaustive corpus dedup assertion.','CU2 is pairwise reversal only; all six other IDs have smaller positive damage, so no global argmin reversal.'],
 'blocker':'Full source-clause theorem and independent fidelity review pending.',
 'original_component_relationship':{'role':role,'independent_original_completion_eligible':i==2,'independent_original_completion_credit':0,'pending':True,'basis':'Frozen DEDUP attributes the bounded project contribution to the explicit same-output counterexample and missing-information interpretation. CU1 and CU4 remain separate supporting assertions; CU3 is a direct CU2 corollary. Zero separate credit does not mean CU4 follows from CU2 or that elementary statements automatically duplicate earlier proofs.','source_dedup_sha256':sha(C/'DEDUP.md'),'full_statement_must_be_proved_separately':True}}
 claims.append(claim)
assert len({c['id'] for c in claims})==4
write(F/'registration/CLAIMS.json',claims)
write(F/'registration/SOURCE_CONTEXT.json',{'source_interface':interface,'source_interface_sha256':sha(C/'SOURCE_INTERFACE.md'),'common_scope':scope_text,'local_dedup':dedup,'local_dedup_sha256':sha(C/'DEDUP.md'),'only_CU2_independent_credit_eligible':True,'CU4_not_implied_by_CU2':True,'global_dedup_complete':False,'source_bindings':bindings})
entries=[]
for n in ['PROOF_NOTE.md','SOURCE_INTERFACE.md','DEDUP.md']:
 p=C/n;entries.append({'path':str(p.relative_to(R)),'sha256':sha(p),'ranges':[[1,len(p.read_text().splitlines())]],'charged_lines':len(p.read_text().splitlines())})
for n,sp in [('source/e07_numerics.py',[(76,110),(242,320)]),('source/e07_engine.py',[(16,19),(199,234),(484,502)])]:
 p=C/n;entries.append({'path':str(p.relative_to(R)),'sha256':sha(p),'ranges':sp,'charged_lines':sum(hi-lo+1 for lo,hi in sp)})
total=284+sum(e['charged_lines'] for e in entries);assert total<=1000
write(F/'SOURCE_READ_LEDGER.json',{'semantic_ledger':{'path':'semantic/LINE_ACCOUNTING.json','sha256':sha(F/'semantic/LINE_ACCOUNTING.json')},'semantic_unique_lines':284,'root_manuscript49_already_in_semantic_union':True,'root_source_context':entries,'conservative_tranche_total':total,'limit':1000,'new_inventory_lines':49,'reviewer_and_author_same_spans_add_no_unique_lines':True,'existing_Lean_source_review':'Previously accepted formal sources reused, new authored Lean is separately reviewed; no extra manuscript inventory credit.','no_new_OP1_OP4_source_reads':True})
write(F/'registration/MANIFEST.json',{'files':[{'path':p.name,'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted((F/'registration').iterdir()) if p.name!='MANIFEST.json'],'full_source_records':4,'prior_records_preserved':233,'pending_registration_partition':[237,37,1,1,198],'completed_by_registration':0})
print(json.dumps({'snapshot_files':len(baseline),'old_modules':len(olds),'new_pending_records':4,'source_line_union':total}))
