"""Record exact completed F07 scope, charges, and the unadmitted dependent O3 work."""
import hashlib, json, subprocess, sys
from pathlib import Path
from datetime import datetime, timezone
B=Path(__file__).resolve().parents[2];R=B.parent;W=Path(__file__).resolve().parent;O=W/'unified'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active'
assert not any((R/'research/continuous_20261012'/s).exists() for s in ['STOP','STOP.json'])
integration=read(O/'INTEGRATION_RECEIPT.json')
replay=read(B/'technical/kernel_replay.json')
assert integration['complete_original_proofs']==33 and replay['exit_code']==0
subprocess.run([sys.executable,str(W/'resource_snapshot.py')],check=True,cwd=B)
resources=read(W/'RESOURCE_SNAPSHOT.json')
assert resources['current_command_wall_seconds']<=1800
assert len(read(B/'technical/verified_declarations.json'))==1113
corpus=read(W/'CORPUS_INTAKE.json')
commands=read(O/'build/build_commands.json')
review_path=W/'corpus/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json'
review=read(review_path)
supplement_path=W/'replay_policy_review/REPLAY_POLICY_SUPPLEMENT.json'
supplement=read(supplement_path)
failed_full=read(O/'replay/kernel_replay_receipt.json')
assert failed_full['exit_code']==124
assert replay['mode']=='fresh_same_kernel_delta_with_unchanged_baseline'
assert len(replay['fresh_replayed_project_source_sha256'])==23
graph_path=W/'O3_DEPENDENCY_GRAPH.json'
graph=read(graph_path)
graph['prior_admission_graph_sha256']=sha(graph_path)
graph['at_utc']=datetime.now(timezone.utc).isoformat()
graph['status']='B3_O1_O2_complete_O3_specific_four_nodes_unproved'
graph['complete_prerequisites'].append({'source_id':'F09-round4-B3','status':'kernel_checked_faithful_owner_integrated_coordinator_intake_pending','declarations':review['claims']['F09-round4-B3']['complete_declaration_group'],'evidence':'round4/resume_F07/unified/INTEGRATION_RECEIPT.json','evidence_sha256':sha(O/'INTEGRATION_RECEIPT.json')})
graph['pending']=[n for n in graph['pending'] if n.get('source_id')!='F09-round4-B3']
graph['admission_decision']={'decision':'No O3 compiler/proof batch admitted after complete B3 closure','remaining_command_wall_seconds':resources['remaining_seconds'],'reservation_for_additional_two_unit_proof_attempts_seconds':350,'reservation_for_following_unified_checks_seconds':850,'required_reserved_total_seconds':1200,'reason':'A second dependent complete original requires its own actual two-newborn state proof and a further unified build/fresh replay. The remaining one-batch allowance cannot reserve those costs. Preserve the exact unmet graph instead of promoting O3 from generic or one-newborn results. This is a resource admission judgment, not a mathematical runtime lower bound.','new_O3_compiler_commands':0}
graph['smallest_next_action']='Prove the exact two-newborn newGradient value for birth oldState ![q1,q2], then the exact Q frame and full-state CE bridge; see O3_NEXT_LEMMA_PLAN.md.'
write(graph_path,graph)
now=datetime.now(timezone.utc).isoformat()
closure={'task_id':'R04-F07-B3-CORPUS-01','created_utc':now,'authorization':'RESUME01 supersedes SLEEP01; completed one bounded assignment','counts':{k:integration[k] for k in ['source_records','complete_original_proofs','checked_refutations','unfinished','strict_scoped_declarations','stable_modules']},'new_full_originals':['F09-round4-B3'],'new_theorems':88,'new_definitions_separately_reviewed_not_counted':29,'complete_B3_group_declarations':len(review['claims']['F09-round4-B3']['complete_declaration_group']),'source_statement_preserved':True,'B3_scope':'Exact specified real-arithmetic three-class, three-example initialized tanh/softmax CE model; fresh one-neuron birth; actual residual/gradients, source proposal scale, clip5 norm-floor convention, positive1e-8 epsilon and source betas/rate; strict full ordinary Adam CE gap >0.000384. Full singular-direction and unit-ball L1 claims included.','source_inventory':{k:corpus[k] for k in ['full_distinct_sources','full_source_lines','exact_byte_copies','new_source_lines','new_spans','canonical_records_added']},'validation':{'strict_commands':len(commands),'strict_command_exit_codes':sorted({c['exit_code'] for c in commands}),'strict_command_wall_seconds':sum(c['elapsed_seconds'] for c in commands),'fresh_same_kernel_replay_seconds':replay['elapsed_seconds'],'fresh_replay_exit_code':replay['exit_code'],'assurance_mode':replay['mode'],'aggregate_source_bindings':len(replay['project_source_sha256']),'fresh_replayed_project_sources_including_target':len(replay['fresh_replayed_project_source_sha256']),'unchanged_baseline_modules':len(replay['unchanged_baseline_project_source_sha256']),'fresh_full_65_passed':False,'failed_full_replay_seconds':failed_full['elapsed_seconds'],'failed_full_replay_exit_code':failed_full['exit_code'],'replay_policy_supplement':str(supplement_path.relative_to(B)),'replay_policy_supplement_sha256':sha(supplement_path),'second_independent_kernel':False,'independent_full_review':str(review_path.relative_to(B)),'independent_full_review_sha256':sha(review_path)},'resources':{'prior_F06_command_wall_seconds':resources['prior_command_wall_seconds'],'new_F07_command_wall_seconds':resources['current_command_wall_seconds'],'retained_failed_compiler_commands':resources['failed_commands_retained'],'commands':resources['commands'],'max_global_compiler_workers':2,'source_mutation_overlap_incident_preserved':'round4/resume_F07/geometry/INCIDENT.json','new_artifact_limit_bytes':536870912,'final_after_freeze_accounting':'External FINAL_CLOSURE.json and RESOURCE_SNAPSHOT.json after freeze; APFS/metadata overhead remains unknown','training_commands':0,'paid_compute':False,'dependency_rebuild_requested':False},'O3':{'complete':False,'dependency_graph':'round4/resume_F07/O3_DEPENDENCY_GRAPH.json','next_lemma_plan':'round4/resume_F07/O3_NEXT_LEMMA_PLAN.md','remaining_nodes':len(graph['pending']),'additional_batch_not_admitted':True},'paper':{'changed':False,'pages':163,'tex_sha256':sha(B/'manuscript/unified_research_paper.tex'),'pdf_sha256':sha(B/'output/unified_research_paper.pdf'),'new_compile_or_visual_review_claimed':False},'research_gate':'not_met','full_formal_gate':'not_met','semantic_denominator_complete':False,'coordinator_intake':'pending; owner-integrated proof count is not coordinator acceptance','assurance_limits':review['assurance_limits'],'checkpoint_state':'Ready for immutable freeze; final manifest/hash/reference and storage checks follow outside package'}
assert closure['paper']['tex_sha256']=='5695176d8643b364da7dad881883e7ab17cf26a64b1dcd9165877c8bc4d3c8f4'
assert closure['paper']['pdf_sha256']=='8743ea93d57e313fdc2ae4176a26ea73ba21344ade660cad941db3d71dd48c48'
write(O/'CLOSURE_REPORT.json',closure)
(O/'CLOSURE_REPORT.md').write_text(f'''# R04-F07 bounded completion

The exact original B3 finite-positive-epsilon CE counterexample is complete in the owner-integrated scope after independent original-source review, unified strict build, actual type/axiom/dependency audit and a fresh same-kernel replay of its complete new dependency closure combined with the unchanged successful F06 baseline. The proof derives the actual specified data, residual and initialized network, zero old parameter displacements, unit source proposal scale, complete clipping and source Adam constants. Its final all-parameter CE difference is strictly greater than0.000384. The source's full singular-direction uniqueness and unit-ball L1 optimum are included; the old optimizer ages/clock advance despite zero parameter displacements.

The unchanged229-record registry now has33 complete original proofs,1 checked exact refutation and195 unfinished records. The65 stable modules contain1113 audited public theorems/lemmas. This batch adds88 theorem declarations and separately reviews29 definitions; its complete B3 group includes9 previously accepted direct bridges. Auxiliary counts do not add original source records. Coordinator intake remains pending.

The source-only batch adds three whole files,932lines and94contiguous segments, bringing the inventory to87 byte-distinct full sources,131 exact copies and22682lines. It adds no canonical source record or proof credit. The whole-corpus denominator remains incomplete. Binary sigmoid/Brier versus multiclass CE models, reset versus persistent/global-counter Adam, positive-margin gate scope and fixed-pair/released-data evidence remain distinct.

All five aggregate strict commands passed. The attempted fresh full65 replay timed out after{failed_full['elapsed_seconds']:.6f}seconds (exit124). The bounded fresh VerifyBirthWitness replay passed after{replay['elapsed_seconds']:.6f}seconds and covers22 project modules plus its target (23 source files), including all four new modules and all97 B3 group declarations. The prior61 modules remain byte-identical to the successful F06 baseline;18 of them are also freshly replayed dependencies and43 rely on the preserved historical replay. The current aggregate build binds65 modules plus VerifyAll (66 source hashes). No fresh full65 pass is claimed. An independent supplemental review checks this combined assurance scope. This is the same Lean kernel, not an independently implemented second checker. All new recorded compiler/build/replay commands total{resources['current_command_wall_seconds']:.6f}seconds, including{resources['failed_commands_retained']} failed checks. The first source-mutated Geometry check supplies no final-source assurance; its overlap incident and both charges are retained, with later stable checks and the unified replay supplying final evidence. Global compiler workers never exceeded two.

O3 remains unproved. Its B3/O1/O2 prerequisites are now complete, but its exact two-newborn state, frame/rotation, all-finite-tau score comparison and actual finite CE witness still need their own proofs. The remaining bounded budget cannot reserve a second full proof/build/replay cycle. The exact dependency graph and smallest next actual-model lemma are saved.

The163-page paper and PDF are unchanged. No experiment, training, held-out-data access, floating-point/Python execution certificate or empirical superiority claim was introduced. Both global acceptance gates remain unmet. The new immutable checkpoint and external final closure bind the exact delivered scope and measured storage.
''')
print(json.dumps({'counts':closure['counts'],'new_command_wall_seconds':resources['current_command_wall_seconds'],'remaining_seconds':resources['remaining_seconds'],'O3_remaining_nodes':len(graph['pending'])}))
