"""Write bounded scientific/audit closure and exact retained compiler charges."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
B=Path(__file__).resolve().parents[2];R=B.parent;O=Path(__file__).resolve().parent/'unified'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
integration=read(O/'INTEGRATION_RECEIPT.json');replay=read(B/'technical/kernel_replay.json')
assert integration['complete_original_proofs']==32 and replay['exit_code']==0
charges=[]
for sub in ['b1','b1/v2','b2']:
 for p in (O.parent/sub).glob('*.json'):
  d=read(p)
  if isinstance(d,dict) and isinstance(d.get('command'),list) and 'elapsed_seconds' in d:
   charges.append({'receipt':str(p.relative_to(B)),'receipt_sha256':sha(p),'command':d['command'],'elapsed_seconds':d['elapsed_seconds'],'exit_code':d['exit_code']})
assert len(charges)==22
commands=read(O/'build/build_commands.json')
charges += [{'receipt':str((O/'build/build_commands.json').relative_to(B)),'command_index':i,'command':d['command'],'elapsed_seconds':d['elapsed_seconds'],'exit_code':d['exit_code']} for i,d in enumerate(commands)]
charges.append({'receipt':'technical/kernel_replay.json','receipt_sha256':sha(B/'technical/kernel_replay.json'),'command':replay['command'],'elapsed_seconds':replay['elapsed_seconds'],'exit_code':replay['exit_code']})
resources={'created_utc':datetime.now(timezone.utc).isoformat(),'scope':'This F06 batch retained compiler/build/replay command wall durations; sum is not elapsed calendar time or CPU billing. Failed attempts included; copied receipts deduplicated.','commands':len(charges),'successful':sum(c['exit_code']==0 for c in charges),'failed_preserved':sum(c['exit_code']!=0 for c in charges),'command_wall_seconds_sum':sum(c['elapsed_seconds'] for c in charges),'max_concurrent_compiler_workers_admitted':2,'training_seconds':0,'paid_compute':False,'dependency_rebuild_requested':False,'charges':charges}
write(O/'COMPILER_RESOURCES.json',resources)
record={'task_id':'R04-F06-FRESH-RECOVERY','created_utc':datetime.now(timezone.utc).isoformat(),'bounded_closure':'Unified B1/B2 original-source proofs and already-produced semantic/source-delta evidence','counts':{k:integration[k] for k in ['source_records','complete_original_proofs','checked_refutations','unfinished','strict_scoped_declarations','stable_modules']},'new_full_originals':['F09-round4-B1','F09-round4-B2'],'new_theorems':32,'definitions_excluded_from_theorem_count':6,'registered_source_delta_count':5,'registered_source_delta_ids':['F10-round4-contract-R1-C1a','F10-round4-contract-R1-C2a','F10-round4-checked-cost-C1','F10-round4-checked-cost-C2','SRC-F03-complementarity-ridge'],'source_semantic_inventory':{'full_byte_distinct_sources':84,'exact_byte_copies':128,'lines':21750,'new_full_sources':12,'new_lines':3021,'new_spans':305,'global_denominator_complete':False},'validation':{'strict_commands':len(commands),'strict_command_exit_codes':sorted(set(c['exit_code'] for c in commands)),'same_kernel_replay_seconds':replay['elapsed_seconds'],'same_kernel_replay_exit_code':replay['exit_code'],'project_source_hashes_unchanged':len(replay['project_source_sha256']),'independently_implemented_second_kernel':False,'full_review':'round4/recovery_F06/source_review/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json'},'paper':{'changed':False,'pages':163,'tex_sha256':sha(B/'manuscript/unified_research_paper.tex'),'pdf_sha256':sha(B/'output/unified_research_paper.pdf'),'new_compile_or_visual_review_claimed':False},'compiler_command_wall_seconds_sum':resources['command_wall_seconds_sum'],'failures_retained':resources['failed_preserved'],'research_gate':'not_met','full_formal_gate':'not_met','resume_obligations':['196 registered source records remain unfinished; preserve B3/O3 and all other gaps','Whole-corpus semantic denominator, pending global dedup/domain obligations, unnumbered derivations and unreviewed source files remain incomplete','Cost contracts are conditional mathematical source obligations, not whole-program/floating-point/hardware certificates','No experiment or autonomous neural growth superiority conclusion follows from this proof batch'],'pause':{'request_id':'SLEEP01','instruction':'Finish current then stop','new_research_work_started_after_pause':False,'explicit_human_resume_required':True,'scheduler':'Paused by coordinator; no automatic restart'},'checkpoint_status':'Ready for immutable freeze and final hash/reference verification'}
assert record['paper']['tex_sha256']=='5695176d8643b364da7dad881883e7ab17cf26a64b1dcd9165877c8bc4d3c8f4'
assert record['paper']['pdf_sha256']=='8743ea93d57e313fdc2ae4176a26ea73ba21344ade660cad941db3d71dd48c48'
write(O/'CLOSURE_REPORT.json',record)
md=f'''# R04-F06 bounded completion and pause

B1 and B2 now have complete original-source proof groups after independent full-statement review, a unified strict build, actual type/axiom/dependency audit, and fresh same-kernel replay. B1 includes arbitrary fixed logits and the actual SGD spectral comparison; B2 includes arbitrary outgoing vectors, the actual input Hessian/rank-one norm, the exact tanh second-derivative supremum, and every nonnegative step size. The prior narrow B1 V1 wrapper and all failed checks remain recorded.

The registry has229 source records:32 complete faithful original proofs,1 checked exact counterexample, and196 unfinished. The61 stable modules contain1025 audited theorem/lemma declarations,32 new this batch. Six new definitions are documented separately. No original statement or source hash was replaced, and every earlier completed/refuted status was preserved. There is no whole-project completion percentage because the semantic denominator remains incomplete.

The source-only intake covers12 further sources,3021 lines and305 spans, bringing the full-file inventory to84 byte-distinct sources,128 exact copies and21750 lines. The five new canonical records are two R1 cost envelopes, two checked-operation envelopes and one ridge assertion, all still unproved. Distinct unsigned versus signed models, finite-stopping qualifications, and the stale-betting stochastic proof obligations stay separate. Already-reviewed Phase3 local dispositions and the explicit strong-law/crossing dependency are saved.

All66 unified commands passed. Fresh replay returned0 after{replay['elapsed_seconds']:.6f} seconds and checked62 unchanged project source hashes. This uses the same Lean kernel, not an independently implemented second checker. Retained compiler/build/replay charges sum to{resources['command_wall_seconds_sum']:.6f} command-wall seconds, including{resources['failed_preserved']} failed attempts; no training or paid compute ran.

The conventional163-page paper and its PDF are unchanged at their previously accepted hashes. No new paper compilation or visual audit is claimed. This batch does not prove Python/floating-point execution, empirical quality/size/total-cost advantages, B3/O3, or global scientific acceptance.

The human's SLEEP01 request controls closure: finish this current package, then stop. No new corpus batch, proof task, paper expansion or peer research assignment starts. The scheduler is already paused; resumption requires a later explicit human instruction. The exact remaining obligations, command receipts and source bindings are in the adjacent JSON records. The immutable package hash and final reference verification will be recorded outside the package after freezing.
'''
(O/'CLOSURE_REPORT.md').write_text(md)
print(json.dumps({'counts':record['counts'],'commands':resources['commands'],'command_wall_seconds_sum':resources['command_wall_seconds_sum'],'failed_preserved':resources['failed_preserved'],'pause_after_freeze':True}))
