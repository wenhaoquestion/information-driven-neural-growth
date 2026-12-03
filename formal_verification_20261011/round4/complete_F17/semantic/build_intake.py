"""F17 static coordinate-experiment intake. No research imports or execution."""
from pathlib import Path
from decimal import Decimal, localcontext
import csv, hashlib, io, json, re, time

START=time.monotonic()
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
ROUND=ROOT/'formal_verification_20261011/round4'
BASE='phase9/research_20261007/'
EXP=BASE+'research/experiments/'
SOURCE=BASE+'manuscript/coordinate_experiment.tex'
PARENT=BASE+'manuscript/coordinate_obstructions.tex'
NEXT=BASE+'research/adversarial/coordinate_obstructions.tex'
MAIN=EXP+'code/check_coordinate_obstruction.py'
INDEP=EXP+'code/independent_coordinate_check.py'
RESULT=EXP+'results/coordinate_obstruction.json'
CSV=EXP+'results/coordinate_obstruction.csv'
IR=EXP+'results/coordinate_independent_mp.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dh(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_text())
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
c=load(ROOT/'research/continuous_20261012/CONTROL.json')
assert c['mode']=='active' and not (ROOT/'research/continuous_20261012/STOP.json').exists()
a=load(ROUND/'complete_F17/ADMISSION.json');assert a['task_id']=='R04-F17-CU1-AND-REGISTRY01' and a['allocations_charged_in_full_seconds']['semantic']==50
names=['manual_semantic_reviews.json','source_semantic_inventory.json','source_dependency_graph.json','corpus_coverage.json','audit_progress.json']
canon={n:load(ROUND/n) for n in names};hashes={n:sha(ROUND/n) for n in names}
manual,inv,coverage=canon[names[0]],canon[names[1]],canon[names[3]]
assert len(manual['sources'])==len(inv['sources'])==106
raw=(ROOT/SOURCE).read_bytes();lines=raw.splitlines(keepends=True)
assert len(lines)==61 and dh(raw)=='94821466f241bffd24f548061284e64bd362449d5819055c5a992c4c79557f49'
g=next(x for x in coverage['frozen_groups'] if SOURCE in x['paths'])
assert g['status']=='pending_individual_pass' and g['paths']==[SOURCE] and g['sha256']==dh(raw)
assert sha(ROOT/'formal_verification_20261011/audit/frozen_sources'/SOURCE)==dh(raw)
assert not any(s['path']==SOURCE for s in manual['sources'])
spec=[(SOURCE,61,'new_frozen_manuscript_full_pass'),(MAIN,65,'static_numerical_source'),(INDEP,43,'static_independent_source'),(CSV,9,'saved_finite_math_summary'),(RESULT,222,'saved_finite_math_results'),(IR,41,'saved_finite_math_results')]
spans=[]
for path,n,role in spec:
    b=(ROOT/path).read_bytes();assert len(b.splitlines())==n
    p=OUT/'sources'/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    spans.append({'path':path,'sha256':dh(b),'lines':[[1,n]],'unique_inspected_lines':n,'file_total_lines':n,'complete_file_read':True,'role':role,'new_manuscript_group_credit':int(path==SOURCE),'prior_accepted_source_overlap':'No prior full-file inventory entry; charge all these F17-inspected lines conservatively, without inferring global first-ever reading.','root_reported_overlap':0})
assert sum(x['unique_inspected_lines'] for x in spans)==441<=450
result=load(ROOT/RESULT);ir=load(ROOT/IR);rows=result['rows'];csvrows=list(csv.DictReader(io.StringIO((ROOT/CSV).read_text())))
ms=[4,8,16,32,64,128,256,512]
checks={'live_control_and_stop':True,'baseline106_sources':True,'frozen61line_onegroup_onepath':True,
 'main_source_binding':result['code_sha256']==sha(ROOT/MAIN),
 'independent_source_binding':ir['source_sha256']==sha(ROOT/INDEP),
 'eight_order192_rows':len(rows)==8 and [r['m'] for r in rows]==ms and all(r['quadrature_order']==192 for r in rows),
 'csv_json_exact_fields':len(csvrows)==8 and all(all(str(r[k])==v for k,v in cr.items()) for r,cr in zip(rows,csvrows)),
 'degree_and_eta_fields':all(r['curvature_degree']==4*r['m']-4 and r['eta']==1e-3/r['m']**4 for r in rows),
 'rounded_partition_product_consistent_within_1e_minus15':all(abs(r['partition_product_lower']/(r['partition_forward_D_over_V']*r['partition_inverse_V_over_D'])-1)<1e-15 for r in rows),
 'stored_normalized_optimum_min':all(r['normalized_OPT2']==min(r['normalized_D01'],r['normalized_D12'],r['normalized_D02']) for r in rows),
 'price_field_is_hardcoded_analytic_context':all(r['three_state_hierarchy_price']==1.0 for r in rows) and "'three_state_hierarchy_price':1.0" in (ROOT/MAIN).read_text(),
 'independent_m4_m16_only':[r['m'] for r in ir['rows']]==[4,16] and ir['mpmath_dps']==100}
max_two=max(r['relative_two_order_discrepancy'] for r in rows)
max_ind=max(v for r in ir['rows'] for v in r['relative_errors'].values())
checks['main_reported_2_89e15_rounding']=f'{max_two:.2e}'=='2.89e-15'
checks['independent_2_25e15_is_upward_display']=2.24e-15<max_ind<2.25e-15
error_comparisons=[]
with localcontext() as ctx:
    ctx.prec=90
    for rr in ir['rows']:
        actual=next(r for r in rows if r['m']==rr['m'])
        for k,s in rr['values_60digits'].items():
            val=Decimal(s);err=abs(Decimal(str(actual[k]))-val)/val
            saved=Decimal(str(rr['relative_errors'][k]));reldiff=abs(err-saved)/saved
            checks[f'saved_independent_error_m{rr["m"]}_{k}']=reldiff<Decimal('1e-13')
            error_comparisons.append({'m':rr['m'],'field':k,'recomputed_from_saved_values':str(err),'saved_relative_error':str(saved),'relative_consistency_difference':str(reldiff)})

selected=[4,16,64,256,512];table=[]
def sig6(v):
    d=Decimal(str(v));return d.quantize(Decimal(1).scaleb(d.adjusted()-5))
for line,m in zip(range(23,28),selected):
    cells=[s.strip() for s in lines[line-1].decode().strip().removesuffix('\\\\').split('&')]
    r=next(x for x in rows if x['m']==m)
    sci=re.fullmatch(r'\$([\d.]+)\\times10\^\{(-?\d+)\}\$',cells[3]);assert sci
    d=Decimal(sci.group(1))*Decimal(10)**int(sci.group(2))
    checks[f'table_four_cells_m{m}']=int(cells[0])==m and int(cells[1])==r['curvature_degree'] and Decimal(cells[2])==sig6(r['partition_product_lower']) and d==sig6(r['normalized_OPT2'])
    table.append({'line':line,'m':m,'cells_verbatim':cells,'recorded_product':r['partition_product_lower'],'recorded_normalized_opt2':r['normalized_OPT2']})

parent=next(s for s in inv['sources'] if s['path']==PARENT)
ids={f'SRC-F07-F06-P9-01-{n:02d}' for n in [7,10,*range(12,24)]}
contexts=[s for s in parent['segments'] if s.get('id') in ids]
assert len(contexts)==14
checks['accepted_parent_source_hash']=parent['sha256']==sha(ROOT/PARENT)
plines=(ROOT/PARENT).read_bytes().splitlines(keepends=True)
for s in contexts:
    lo,hi=s['lines'];checks['accepted_parent_passage:'+s['id']]=b''.join(plines[lo-1:hi]).decode()==s['original_passage']
common=('Historical finite coordinate-comparison report. K_m is a lower bound on all-partition comparison constants C/c for the declared three-state source, not a hierarchy-price lower bound. Actual all-capacity hierarchy price1 comes from the accepted analytic three-state argument; the script assigns1.0 rather than numerically deriving that theorem. '
 'The explicit finite eta=1e-3/m^4 and tested m values do not certify the asymptotic choice or a uniform finite-rate statement. All six provenance/result files were fully inspected; neither scientific program was imported or run. Current code hashes match saved report bindings, without authenticating historical execution. No interval certificate, training, generalization or global stochastic optimization claim.')
precision=(common+'The main script compares six fields at quadrature orders96 and192; only192 rows and the per-row maximum relative discrepancy are stored here. The aggregate maximum2.886579864025407e-15 rounds to2.89e-15. The independent recurrence/antiderivative/adaptive-integration report covers A_left,A_right,B_left,B_right at m4/16 with100-digit arithmetic; it does not recompute tiny weighted partition costs. Its stored maximum2.242245000717682e-15 is below the text2.25e-15, but nearest3-significant rounding is2.24e-15. Saved-error consistency is checked from stored60digit values; numerical integration and execution are not rerun.')
segs=[]
def add(lo,hi,id,title,kind,deps=(),scope=common,cells=None):
    b=b''.join(lines[lo-1:hi]);s={'lines':[lo,hi],'id':id,'title':title,'classification':kind,'dependencies':list(deps),'parent_claim_ids':[],'hypotheses':'','complete_scoped_assertion':'','scope_notes':scope,'original_passage':b.decode(),'passage_sha256':dh(b),'review_status':'full_source_context_read_only_no_kernel_credit','formal_status':'not_reviewed_against_lean','dependency_roles':{d:'accepted_context_or_computational_component_no_proof_transfer' for d in deps}}
    if cells is not None:s.update(empirical_cells_verbatim=cells,reported_computational_row=True)
    segs.append(s)
add(1,16,'SRC-F09-F17-coordinate-design','Finite polynomial/source comparison and analytic hierarchy distinction','computational_protocol_with_existing_theorem_context',['SRC-F07-F06-P9-01-07','SRC-F07-F06-P9-01-15','SRC-F07-F06-P9-01-16','SRC-F07-F06-P9-01-19','SRC-F07-F06-P9-01-21','SRC-F07-F06-P9-01-22'])
add(17,22,'SRC-F09-F17-coordinate-columns','m,curvature degree,comparison product and normalized flat-cost columns','computational_table_column_contract',['SRC-F09-F17-coordinate-design'])
for t in table:add(t['line'],t['line'],f'SRC-F09-F17-coordinate-m{t["m"]}',f'Verbatim reported finite values at m={t["m"]}','computational_component_no_theorem_credit',['SRC-F09-F17-coordinate-columns'],cells=t['cells_verbatim'])
add(28,29,'SRC-F09-F17-coordinate-table-end','Table-body closing','layout',scope='')
add(30,36,'SRC-F09-F17-coordinate-normalization','Curvature normalization preserves ratios and analytic price1','computational_caption_and_scope',['SRC-F07-F06-P9-01-10','SRC-F07-F06-P9-01-12','SRC-F07-F06-P9-01-14','SRC-F07-F06-P9-01-22'],scope=common+'The source divides costs by m^4+m^2; transformed variances scale by the same positive factor. This is source/accepted-theorem context, not newly certified numerical curvature maximization.')
add(37,43,'SRC-F09-F17-coordinate-two-orders','Observed two-order stability and small absolute costs','computational_precision_report_not_certificate',['SRC-F09-F17-coordinate-columns'],scope=precision)
add(44,52,'SRC-F09-F17-coordinate-independent','Limited expanded-polynomial consistency report','computational_precision_report_not_certificate',['SRC-F07-F06-P9-01-12','SRC-F07-F06-P9-01-16'],scope=precision)
add(53,61,'SRC-F09-F17-coordinate-figure','Figure reference and scope; pixels/renderer unread','include_contract_and_computational_caption',['SRC-F09-F17-coordinate-design','SRC-F09-F17-coordinate-normalization'],scope=common+'Figure renderer26lines and PDF/image pixels were not inspected; plotted curve/caption fidelity is pending. Five table rows are matched directly to saved quantities; no exact table-generation route is claimed.')
source={'path':SOURCE,'sha256':dh(raw),'line_count':61,'read_scope':'Every61 manuscript lines and20 printed table cells read. Both numerical sources and three finite-result files completely read within441lines; no scientific program execution, figure-renderer read or proof credit.','exact_byte_paths':[{'path':SOURCE,'sha256':dh(raw),'mapping':'exact_bytes_same_group'}],'segments':segs,'source_record_credit':0,'proof_credit':0}
oldids={s.get('id') for src in inv['sources'] for s in src['segments']};newids={s['id'] for s in segs}
checks['12_new_unique_segments']=len(segs)==len(newids)==12 and not oldids.intersection(newids)
checks['full61_once']=[j for s in segs for j in range(s['lines'][0],s['lines'][1]+1)]==list(range(1,62))
checks['dependencies_resolve']=all(d in oldids|newids for s in segs for d in s['dependencies'])
checks['20_table_cells']=sum(len(t['cells_verbatim']) for t in table)==20
checks['441_lines_within450']=sum(x['unique_inspected_lines'] for x in spans)==441<=450
checks['old106_canonical_objects_untouched']=all(sha(ROUND/n)==h for n,h in hashes.items())
baseline={'full_read_groups':106,'full_read_paths':152,'full_read_lines':24420,'immutable':True,'manual_sha256':hashes[names[0]]}
next_boundary={'path':NEXT,'sha256':sha(ROOT/NEXT),'line_start':1,'line_end':40,'total_file_lines':len((ROOT/NEXT).read_bytes().splitlines()),'status':'pending_individual_pass','read_in_this_tranche':False,'reason':'Related frozen historical adversarial source remains pending. This1-40 boundary is a partial initial window of214lines, not whole-file coverage. Compare against accepted manuscript context before any duplicate/variant disposition.'}
ledger={'task':'R04-F17-CU1-AND-REGISTRY01','source_spans':spans,'unique_semantic_inspected_lines':441,'allocation_new_line_cap':450,'full_source_lines':61,'unique_supporting_provenance_code_lines':108,'saved_output_lines':272,'primary_total':441,'conservative_total_max':441,'new_inventory_lines':61,'root_reported_reserved_source_lines':353,'semantic_plus_reported_root_reserved_union_max':794,'whole_F17_cap':1000,'root_additional_proof_source_lines_not_included':True,'prior_accepted_parent_context':{'path':PARENT,'sha256':parent['sha256'],'segments':[{'id':s['id'],'lines':s['lines']} for s in contexts],'new_unique_lines':0},'unread_boundaries':[{'path':EXP+'code/render_coordinate_figure.py','ranges':[[1,26]],'reason':'Not required to match printed table records; figure renderer not inspected.'},{'path':NEXT,'ranges':[[1,214]],'reason':'Entire historical source unread.'}],'unsupplied_or_uninspected_execution_evidence':['96-order raw field arrays are not present in the inspected result; source stores192rows and discrepancies only.','Scientific execution logs, original command binding, original environment/OS/runtime provenance and figure pixels remain unverified.'],'new_scientific_program_runs':0,'additional_incidental_source_lines':0}
save('LINE_ACCOUNTING.json',ledger)
provenance={'sources':[{'path':p,'source_sha256':sha(ROOT/p),'lines':[1,n],'original_passage':(ROOT/p).read_text(),'passage_sha256':sha(ROOT/p),'read_scope':'Full static source read only; no import/execution.','source_record_credit':0,'proof_credit':0} for p,n in [(MAIN,65),(INDEP,43)]],'saved_result_evidence':[{'path':p,'sha256':sha(ROOT/p),'ranges':[[1,n]],'full_read':True} for p,n in [(CSV,9),(RESULT,222),(IR,41)]],'routes':[{'manuscript_lines':[1,43],'source':MAIN,'result':RESULT,'csv':CSV,'scope':'Main source writes eight192-order rows plus two-order discrepancy; five printed rows match saved fields with six-significant-digit display. Exact handwritten/table generator not asserted.'},{'manuscript_lines':[44,52],'source':INDEP,'result':IR,'scope':'Four interval quantities for m4/16 only; independent source reads main result, stores60digit values and relative differences. No partition-cost recomputation.'}],'execution_performed':False,'saved_finite_math_outputs_read':True,'model_or_training_payload_read':False,'limitation':precision}
staged={'schema_version':1,'proposal_only':True,'sources':[source],'external_dependency_nodes':[],'comparison_evidence':[{'type':'source_saved_results_and_table_value_consistency','new_groups':1,'semantic_global_dedup_complete':False}],'existing_parent_context':[{'path':PARENT,'sha256':parent['sha256'],'status':'accepted_context_reused_no_new_line_credit','segments':contexts}],'generated_table_provenance':provenance,'standalone_candidate_obligations':inv['F14_semantic_tranche']['candidate_obligations_pending_global_dedup'],'new_claim_candidates':[],'qualified_variants':[],'orientation_intake_queue':inv['pending_orientation_intake'],'empirical_table_components':[{'path':SOURCE,'rows':5,'all_cells':20,'numeric_containing_cells':20,'all_rows_cells_reviewed':True,'evidence_type':'historical_finite_mathematical_computation_no_new_proof'}],'historical_baseline':baseline,'proposed_added_full_reads':{'groups':1,'paths':1,'lines':61},'proposed_totals_after_intake':{'full_read_groups':107,'full_read_paths':153,'full_read_lines':24481},'new_line_accounting':ledger,'live_priority_replacement':{'old_paths_already_complete':[SOURCE],'new_paths':[NEXT],'next_precise_unread_boundary':next_boundary,'do_not_edit_historical_snapshots':True},'remaining_frozen_pending_groups_after_proposed_intake':33,'unfrozen_initial_text_files_still_unresolved':809,'source_record_credit_applied':0,'proof_credit_applied':0,'recommended_immediate_new_canonical_records':[],'canonical_mutations':False,'semantic_denominator_complete':False,'parent_intake_requirements':['Independent source/table/provenance review; preserve precision maxima and scope distinctions.','Append one source/twelve segments while preserving106 old source objects and existing candidate/orientation references.','Do not promote numerical reports, hardcoded analytic price or source consistency into original/proof completion.']}
save('STAGED_MANUAL_SOURCES.json',staged)
save('BASELINE_BINDINGS.json',{'historical_baseline':baseline,'canonical_bindings':hashes,'manual_source_objects_sha256':dh(json.dumps(manual['sources'],sort_keys=True,ensure_ascii=False).encode()),'inventory_source_objects_sha256':dh(json.dumps(inv['sources'],sort_keys=True,ensure_ascii=False).encode()),'old_objects_not_copied':'Preserve106 prior JSON values against bound baseline/accepted F16 immutable package.'})
save('INTAKE_VALIDATION.json',{'task':'R04-F17-CU1-AND-REGISTRY01','passed':all(checks.values()),'checks':checks,'failed_checks':[k for k,v in checks.items() if not v],'table_rows':table,'main_two_order_reported_max':max_two,'independent_reported_max':max_ind,'independent_error_recalculations_from_saved_values':error_comparisons,'scope':'Read/recorded-value arithmetic only; no numerical quadrature execution or proof credit.','precision_note':'Text2.25e-15 is an upward presentation of saved2.242245000717682e-15, nearest3significant2.24e-15. Source/header unchanged; retain this distinction.','elapsed_seconds':time.monotonic()-START})
assert all(checks.values()),[k for k,v in checks.items() if not v]
assert not (ROOT/'research/continuous_20261012/STOP.json').exists()
print(json.dumps({'passed':True,'checks':len(checks),'source_lines':441,'segments':len(segs),'edges':sum(len(s['dependencies']) for s in segs),'proposed_totals':[107,153,24481],'elapsed_seconds':time.monotonic()-START}))
