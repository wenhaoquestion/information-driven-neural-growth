"""Prepare bounded static F16 semantic intake; never import research programs."""
from pathlib import Path
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
import time

START=time.monotonic()
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
ROUND=ROOT/'formal_verification_20261011/round4'
BASE='phase9/research_20261007/'
SOURCE=BASE+'manuscript/computational_checks.tex'
NEXT=BASE+'manuscript/coordinate_experiment.tex'
WEIGHT=BASE+'research/experiments/code/check_weighted_reduction.py'
ASYM=BASE+'research/prior_art/check_exact_asymmetry.py'
IND=BASE+'research/experiments/code/check_indicator_bridge.py'
WR=BASE+'research/experiments/results/weighted_reduction_exact.json'
AR=BASE+'research/prior_art/exact_asymmetry_check.json'
IR=BASE+'research/experiments/results/indicator_bridge_exact.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dh(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_text())
def save(name,x):(OUT/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
control=load(ROOT/'research/continuous_20261012/CONTROL.json')
assert control['mode']=='active' and not (ROOT/'research/continuous_20261012/STOP.json').exists()
admission=load(ROUND/'complete_F16/ADMISSION.json')
assert admission['task_id']=='R04-F16-CU-SOURCE-BRIDGE01' and admission['allocations_charged_in_full_seconds']['semantic']==50
names=['manual_semantic_reviews.json','source_semantic_inventory.json','source_dependency_graph.json','corpus_coverage.json','audit_progress.json']
canonical={n:load(ROUND/n) for n in names};hashes={n:sha(ROUND/n) for n in names}
manual=canonical[names[0]];inv=canonical[names[1]];coverage=canonical[names[3]]
assert len(manual['sources'])==len(inv['sources'])==105
raw=(ROOT/SOURCE).read_bytes();lines=raw.splitlines(keepends=True)
assert len(lines)==49 and dh(raw)=='2f800e958541ed9f8ed4feb6290c7cf352e396120b175cd8a75babcec8e2ee3f'
group=next(g for g in coverage['frozen_groups'] if SOURCE in g['paths'])
assert group['status']=='pending_individual_pass' and group['paths']==[SOURCE] and group['sha256']==dh(raw)
assert sha(ROOT/'formal_verification_20261011/audit/frozen_sources'/SOURCE)==dh(raw)
assert not any(s['path']==SOURCE for s in manual['sources'])

# Only these selected receipt byte ranges are semantically inspected.
spec=[(SOURCE,[[1,49]],True,'frozen_manuscript_full_pass'),(WEIGHT,[[1,62]],True,'direct_static_script'),(ASYM,[[1,57]],True,'direct_static_script'),(IND,[[1,43]],True,'direct_static_script'),(WR,[[1,14],[254,257]],False,'selected_saved_summary'),(AR,[[1,9]],False,'selected_saved_summary'),(IR,[[1,46]],True,'saved_summary_complete')]
spans=[];excerpts=[]
for path,ranges,full,role in spec:
    b=(ROOT/path).read_bytes();ls=b.splitlines(keepends=True)
    spans.append({'path':path,'sha256':dh(b),'lines':ranges,'unique_inspected_lines':sum(z-a+1 for a,z in ranges),'file_total_lines':len(ls),'complete_file_read':full,'role':role,'new_manuscript_group_credit':int(path==SOURCE),'root_F16_overlap_lines':[[1,49]] if path==SOURCE else [],'root_F16_overlap_unique':49 if path==SOURCE else 0,'prior_overlap':'Conservatively charged as newly inspected; accepted parent-context overlaps listed separately. No earlier full inventory credit inferred from provenance indexing.'})
    if full:
        p=OUT/'sources'/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    else:
        for a,z in ranges:
            piece=b''.join(ls[a-1:z]);excerpts.append({'path':path,'sha256':dh(b),'lines':[a,z],'original_passage':piece.decode(),'passage_sha256':dh(piece),'whole_file_semantically_read':False})
assert sum(s['unique_inspected_lines'] for s in spans)==284
save('SELECTED_RECEIPT_EVIDENCE.json',{'source_spans':excerpts,'limitation':'Summary fields only; conflict examples and34 extremizer rows are not read. Metadata parsing/location/hash reads are not full-array semantic inspection.'})
wl=(ROOT/WR).read_text().splitlines();al=(ROOT/AR).read_text().splitlines()
# Assemble only already inspected scalar/summary fields, without reading array contents.
wr=json.loads('\n'.join(wl[:13])+ '\n'+ '\n'.join(wl[253:]))
ar=json.loads('\n'.join(al[:8]).rstrip().removesuffix(',')+'\n}')
ir=load(ROOT/IR)
checks={'control_active_stop_absent':True,'accepted105_sources':True,'source_full49_frozen_hash':True,'one_group_one_path':True,
 'prior40_was_partial_boundary':inv['next_unprocessed_segment']['line_end']==40,
 'weighted_report_script_hash':wr['code_sha256']==sha(ROOT/WEIGHT),
 'asymmetry_report_script_hash':ar['script_sha256']==sha(ROOT/ASYM),
 'asymmetry_report_theorem_hash':ar['theorem_sha256']==sha(ROOT/BASE/'research/prior_art/exact_polynomial_asymmetry.tex'),
 'indicator_report_script_hash':ir['code_sha256']==sha(ROOT/IND),
 'weighted_saved_counts':wr['source_instances']==378 and wr['partition_counts']==[7,6,18] and wr['kernel_checks']==12993,
 'weighted_loop_cardinality':9*7*6==wr['source_instances'],
 'weighted_exact_price_saved_float':float(Fraction(wr['maximum_observed_price']))==wr['maximum_observed_price_float'],
 'weighted_paper_decimal':f"{float(Fraction(wr['maximum_observed_price'])):.10f}"=='2.8153017180',
 'asymmetry_report34':ar['instances']==34==17*2,
 'asymmetry_approximately_5_44e_14':5.43e-14 < ar['max_relative_error'] < 5.44e-14,
 'indicator_counts':(ir['finite_populations'],ir['population_oracle_states_checked'],ir['split_transitions_checked'],ir['unrestricted_one_unit_bayes_fits'])==(27,108,81,27),
 'indicator_static_loop_cardinalities':(3*3*3,3*3*3*4,3*3*3*3)==(27,108,81),
 'indicator_birth_saved_values':ir['birth_only_example']['excess_before']==ir['birth_only_example']['excess_after_copied_birth']=='1/16' and ir['birth_only_example']['new_flat_optimum']=='0'}
want={'SRC-F07-F06-P9-02-18','F07-exact-polynomial-asymmetry-eq-p9-exact-asymmetry','F07-weighted-four-state-upper-thm-weighted-sharp','SRC-F07-weighted9-contiguous','SRC-F07-weighted9-conflict','SRC-F07-weighted9-kernels','SRC-F07-weighted9-kernel-ratios','SRC-F07-indicator-network','F07-finite-indicator-bridge-prop-p9-nontransfer'}
context=[]
for src in inv['sources']:
    selected=[s for s in src['segments'] if s.get('id') in want and src['path'].startswith(BASE+'manuscript/')]
    if selected:
        checks['parent_hash:'+src['path']]=src['sha256']==sha(ROOT/src['path'])
        source_lines=(ROOT/src['path']).read_bytes().splitlines(keepends=True)
        for s in selected:
            a,z=s['lines'];checks['parent_passage:'+s['id']]=b''.join(source_lines[a-1:z]).decode()==s['original_passage']
        context.append({'path':src['path'],'sha256':src['sha256'],'status':'exact_accepted_parent_context_no_new_line_credit','segments':selected})
assert sum(len(x['segments']) for x in context)==len(want)

common=('Historical finite computational report, not a new proof. Direct scripts read statically and selected saved summary fields inspected; no scientific script import, rerun, raw-array reconstruction, environment reproduction or execution-log verification. Current script hashes agree with reported bindings, which does not authenticate historical execution. No neural training, generalization, global stochastic optimum, finite-range asymptotic certification or degree-envelope estimate is inferred. ')
weighted=(common+'Fraction arithmetic applies to the explicit nine squared-polynomial-plus1/1000 curvatures, seven point grids and six positive weight vectors; raw weights need common normalization for a probability law, which cancels in hierarchy ratios.378 instances and7/6/18 partition/chain counts are finite-source scope.12,993 kernel checks and the exact maximum100923125182291/35848067202225 are reported results; full conflict array and runtime remain unreviewed. No exhaustive scientific replay occurred.')
asym=(common+'The code tests even/odd degree2m or2m+1 for m=0..16 with shifted Legendre/Jacobi nodes and a Gauss-Legendre integration rule; tolerance1e-9. Receipt max5.4337641440124887e-14 is below the text’s approximate5.44e-14, not a certified interval or a newly recomputed maximum.34 per-degree records remain unread; root routines/environment are unverified.')
indicator=(common+'Three curvatures x three posterior tuples x three normalized weight vectors give27 finite populations; four nested partitions give108 oracle states and81 transitions. One-unit Bayes reports use known posteriors and unrestricted weights; copied-birth excess1/16 versus new-flat0 is a recorded exact algebraic example, not a fitted learner or finite-sample guarantee. The fully read receipt additionally retains an ordinary-gradient counterexample; no extra original/proof credit follows.')
segments=[]
def add(a,z,id,title,kind,deps,scope):
    b=b''.join(lines[a-1:z]);segments.append({'lines':[a,z],'id':id,'title':title,'classification':kind,'dependencies':deps,'parent_claim_ids':[],'hypotheses':'','complete_scoped_assertion':'','scope_notes':scope,'original_passage':b.decode(),'passage_sha256':dh(b),'review_status':'full_source_context_read_only_no_kernel_credit','formal_status':'not_reviewed_against_lean','dependency_roles':{d:'accepted_source_context_or_report_component_no_proof_transfer' for d in deps}})
add(1,6,'SRC-F09-F16-compute-scope','Finite calculation and non-certification scope','computational_report_scope',['SRC-F07-F06-P9-02-18'],common)
add(7,10,'SRC-F09-F16-weighted-enumeration','Exact finite partition/hierarchy enumeration','computational_protocol',['SRC-F07-weighted9-contiguous','SRC-F07-weighted9-conflict'],weighted)
add(11,18,'SRC-F09-F16-weighted-results','Reported378 instances,12993 kernel checks and finite maximum','computational_report_unverified_execution',['SRC-F09-F16-weighted-enumeration','SRC-F07-weighted9-kernels','SRC-F07-weighted9-kernel-ratios'],weighted)
add(19,22,'SRC-F09-F16-asymmetry-domain','Explicit even/odd extremizer consistency domain','computational_protocol',['F07-exact-polynomial-asymmetry-eq-p9-exact-asymmetry'],asym)
add(23,28,'SRC-F09-F16-asymmetry-results','Reported34 floating-point checks and noninterval qualification','computational_report_unverified_execution',['SRC-F09-F16-asymmetry-domain'],asym)
add(29,30,'SRC-F09-F16-coordinate-include','Separate coordinate experiment include remains pending','include_contract',[],common+'coordinate_experiment.tex content was not read; this include does not grant its full-file coverage.')
add(31,34,'SRC-F09-F16-indicator-counts','Finite oracle state and transition reports','computational_report_unverified_execution',['SRC-F07-indicator-network'],indicator)
add(35,40,'SRC-F09-F16-indicator-nontransfer','Copied-birth example and nontraining scope','computational_report_with_theorem_context',['SRC-F09-F16-indicator-counts','F07-finite-indicator-bridge-prop-p9-nontransfer'],indicator)
add(41,44,'SRC-F09-F16-bundle-provenance','Claimed source bundle and evidence locations','reproducibility_claim_not_fully_verified',[],common+'Specific source/result files were inspected; the full bundle, execution logs, environment and input-hash closure were not audited.')
add(45,49,'SRC-F09-F16-proof-independence','Analytic proof independence and build-reading boundary','scope_and_nonclaim',['SRC-F09-F16-compute-scope'],common+'No build or installation was attempted; source statement that earlier phases need no modification is preserved, not an execution certification.')
source={'path':SOURCE,'sha256':dh(raw),'line_count':49,'read_scope':'Every49 source lines read, including the separate pending coordinate include and final reproducibility boundary. Three direct scripts fully read; two saved-result summaries partially read and one fully read. No program execution or proof credit.','exact_byte_paths':[{'path':SOURCE,'sha256':dh(raw),'mapping':'exact_bytes_same_group'}],'segments':segments,'source_record_credit':0,'proof_credit':0}
oldids={s.get('id') for src in inv['sources'] for s in src['segments']}
newids={s['id'] for s in segments}
checks['ten_noncolliding_segments']=len(segments)==len(newids)==10 and not oldids.intersection(newids)
checks['exact_full_once_coverage']=[j for s in segments for j in range(s['lines'][0],s['lines'][1]+1)]==list(range(1,50))
checks['all_dependencies_resolve']=all(d in oldids|newids for s in segments for d in s['dependencies'])
checks['unique284_under500']=sum(x['unique_inspected_lines'] for x in spans)==284<=500
checks['old105_sources_unchanged']=all(sha(ROUND/n)==h for n,h in hashes.items())

ledger={'task':'R04-F16-CU-SOURCE-BRIDGE01','source_spans':spans,'unique_semantic_inspected_lines':284,'allocation_new_line_cap':500,'full_source_lines':49,'unique_supporting_provenance_code_lines':162,'selected_recorded_output_lines':73,'primary_total':284,'conservative_total_max':284,'new_inventory_lines':49,'root_reported_overlap_lines':49,'semantic_plus_root_manuscript_union_lines':284,'whole_F16_cap':1000,'parent_reserved_root_cap':500,'other_root_source_lines_not_included':True,'prior40_boundary_correction':'F15 next boundary1-40 was an explicit partial unread window, not file length or full-read credit. Actual file49 and unchanged hash established here.','prior_accepted_parent_context':[{'path':x['path'],'sha256':x['sha256'],'segments':[{'id':s['id'],'lines':s['lines']} for s in x['segments']],'new_unique_lines':0} for x in context],'additional_incidental_source_lines':0,'unread_boundaries':[{'path':WR,'ranges':[[15,253]],'reason':'Conflict example array contents not inspected.'},{'path':AR,'ranges':[[10,249]],'reason':'All34 row values and ending structure not inspected; summary max not independently reconstructed.'},{'path':NEXT,'ranges':[[1,len((ROOT/NEXT).read_bytes().splitlines())]],'reason':'Separate manuscript include entirely unread.'}],'no_scientific_program_import_or_run':True}
save('LINE_ACCOUNTING.json',ledger)
baseline={'full_read_groups':105,'full_read_paths':151,'full_read_lines':24371,'immutable':True,'manual_sha256':hashes[names[0]]}
next_boundary={'path':NEXT,'sha256':sha(ROOT/NEXT),'line_start':1,'line_end':len((ROOT/NEXT).read_bytes().splitlines()),'total_file_lines':len((ROOT/NEXT).read_bytes().splitlines()),'status':'pending_individual_pass','read_in_this_tranche':False,'reason':'Explicit separate include at computational_checks.tex:29. No content read; next intake should inspect source and direct provenance under a new bound.'}
tranche=inv['F14_semantic_tranche']
provenance={'sources':[{'path':p,'source_sha256':sha(ROOT/p),'lines':[1,n],'original_passage':(ROOT/p).read_text(),'passage_sha256':sha(ROOT/p),'read_scope':'Complete static source read only, never imported/executed.','source_record_credit':0,'proof_credit':0} for p,n in [(WEIGHT,62),(ASYM,57),(IND,43)]],'saved_result_evidence':[{'path':s['path'],'sha256':s['sha256'],'ranges':s['lines'],'full_read':s['complete_file_read']} for s in spans if 'saved' in s['role']],'routes':[{'source_lines':[7,18],'script':WEIGHT,'results':WR},{'source_lines':[19,28],'script':ASYM,'results':AR},{'source_lines':[31,40],'script':IND,'results':IR}],'execution_performed':False,'training_or_model_payload_read':False,'selected_saved_finite_math_results_read':True,'limitation':'Source/summary consistency only; uninspected conflict/extremizer arrays, execution logs, environment/input closure, precision certification and scientific reproduction remain pending.'}
staged={'schema_version':1,'proposal_only':True,'sources':[source],'external_dependency_nodes':[],'comparison_evidence':[{'type':'exact_source_and_saved_summary_bindings','new_groups':1,'semantic_global_dedup_complete':False}],'existing_parent_context':context,'generated_table_provenance':provenance,'standalone_candidate_obligations':tranche['candidate_obligations_pending_global_dedup'],'new_claim_candidates':[],'qualified_variants':[],'orientation_intake_queue':inv['pending_orientation_intake'],'empirical_table_components':[],'computational_report_components':[{'path':SOURCE,'segments':10,'complete_source_lines':49,'new_independent_original_credit':0,'new_proof_credit':0}],'historical_baseline':baseline,'proposed_added_full_reads':{'groups':1,'paths':1,'lines':49},'proposed_totals_after_intake':{'full_read_groups':106,'full_read_paths':152,'full_read_lines':24420},'new_line_accounting':ledger,'live_priority_replacement':{'old_paths_already_complete':[SOURCE],'new_paths':[NEXT],'next_precise_unread_boundary':next_boundary,'do_not_edit_historical_snapshots':True},'remaining_frozen_pending_groups_after_proposed_intake':34,'unfrozen_initial_text_files_still_unresolved':809,'source_record_credit_applied':0,'proof_credit_applied':0,'recommended_immediate_new_canonical_records':[],'canonical_mutations':False,'semantic_denominator_complete':False,'parent_intake_requirements':['Independent review of49 lines and static/summary provenance.','Append one source and ten components without changing previous105 objects or claiming newly verified original theorems.','Preserve source-only and execution/precision limitations, OP1-OP4 queue, uniform candidate and all remaining frozen/unfrozen sources.']}
save('STAGED_MANUAL_SOURCES.json',staged)
save('BASELINE_BINDINGS.json',{'historical_baseline':baseline,'canonical_bindings':hashes,'manual_source_objects_sha256':dh(json.dumps(manual['sources'],sort_keys=True,ensure_ascii=False).encode()),'inventory_source_objects_sha256':dh(json.dumps(inv['sources'],sort_keys=True,ensure_ascii=False).encode()),'old_objects_not_copied':'Preserve prior105 JSON source values; compare using bound baseline/accepted F15 package.'})
save('INTAKE_VALIDATION.json',{'task':'R04-F16-CU-SOURCE-BRIDGE01','passed':all(checks.values()),'checks':checks,'failed_checks':[k for k,v in checks.items() if not v],'reported_summary_values':{'weighted':wr,'asymmetry':ar,'indicator':ir},'scope':'Static source and inspected saved-summary consistency, not numerical execution or proof audit.','asymmetry_wording_note':'5.4337641440124887e-14 is below stated approximate5.44e-14; nearest3-significant-digit rounding would be5.43e-14. Preserve actual saved value and do not assert exact equality to5.44.','elapsed_seconds':time.monotonic()-START})
assert all(checks.values()),[k for k,v in checks.items() if not v]
assert not (ROOT/'research/continuous_20261012/STOP.json').exists()
print(json.dumps({'passed':True,'checks':len(checks),'new_source_lines':284,'full_pass_lines':49,'segments':10,'proposed_totals':[106,152,24420],'elapsed_seconds':time.monotonic()-START}))
