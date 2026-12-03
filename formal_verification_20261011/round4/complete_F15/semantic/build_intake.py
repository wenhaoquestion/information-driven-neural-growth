"""Static F15 table/provenance intake; no research module import or execution."""
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal, localcontext
import collections
import csv
import hashlib
import io
import json
import time

started = time.monotonic()
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
ROUND = ROOT / 'formal_verification_20261011/round4'
PREFIX = 'phase4/publication/finite/'
TABLE = PREFIX + 'manuscript/numerical_table.tex'
RAW = PREFIX + 'results/quartet_all_partitions.json'
CSV = PREFIX + 'results/quartet_scaling.csv'
PLOT = PREFIX + 'code/plot_results.py'
GEN = PREFIX + 'code/quartet_experiment.py'
NEXT = 'phase9/research_20261007/manuscript/computational_checks.tex'
SELECTED = [16, 64, 256, 1024, 2048]
RAW_RANGES = [[2,38],[1106,1142],[2210,2246],[3314,3350],[3866,3902]]

def read(p):
    return json.loads(p.read_text())

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def digest(b):
    return hashlib.sha256(b).hexdigest()

def write(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n')

control = read(ROOT / 'research/continuous_20261012/CONTROL.json')
assert control['mode'] == 'active' and not (ROOT / 'research/continuous_20261012/STOP.json').exists()
admission = read(ROUND / 'complete_F15/ADMISSION.json')
assert admission['task_id'] == 'R04-F15-DG4-AND-CORPUS01' and admission['allocations_charged_in_full_seconds']['semantic'] == 100
canon_names = ['manual_semantic_reviews.json','source_semantic_inventory.json','source_dependency_graph.json','corpus_coverage.json','audit_progress.json']
canonical = {n:read(ROUND/n) for n in canon_names}
bindings = {n:sha(ROUND/n) for n in canon_names}
manual = canonical['manual_semantic_reviews.json']
inventory = canonical['source_semantic_inventory.json']
coverage = canonical['corpus_coverage.json']
assert len(manual['sources']) == len(inventory['sources']) == 104
assert not any(s['path'] == TABLE for s in manual['sources'])
group = next(g for g in coverage['frozen_groups'] if TABLE in g['paths'])
assert group['status'] == 'pending_individual_pass' and group['paths'] == [TABLE]
assert group['sha256'] == sha(ROOT/TABLE) == sha(ROOT/'formal_verification_20261011/audit/frozen_sources'/TABLE)
rows = list(csv.DictReader(io.StringIO((ROOT/CSV).read_text())))
lines = (ROOT/TABLE).read_bytes().splitlines(keepends=True)
rawlines = (ROOT/RAW).read_bytes().splitlines(keepends=True)
assert len(lines) == 16 and len(rows) == 15
checks = {'current_authorization_and_stop': True, 'accepted104_sources': True, 'table_one_pending_frozen_group': True, 'table16_full_lines': True}
details = []
raw_excerpts = []
for L, (lo, hi) in zip(SELECTED, RAW_RANGES):
    row = next(r for r in rows if int(r['L']) == L)
    raw = b''.join(rawlines[lo-1:hi])
    # Selected headers end in a comma before the uninspected partitions array.
    parsed = json.loads(raw.decode().rstrip().removesuffix(',') + '\n  }')
    assert parsed['row']['L'] == L
    cells = [row['L'],f"{float(row['log10_rare_mass']):.1f}"]+[f"{float(row[k]):.5f}" for k in ['total_price','randomized_total_price','stochastic_upper','baseline_over_opt3']]
    table_line = lines[6+SELECTED.index(L)].decode().rstrip('\n')
    checks[f'table_cells_L{L}'] = table_line == ' & '.join(cells) + '\\\\'
    checks[f'csv_raw_row_L{L}'] = all(str(parsed['row'][k]) == row[k] for k in row)
    with localcontext() as ctx:
        ctx.prec = 90
        hp_cells = [str(L), f"{Decimal(parsed['parameters']['w']).log10():.1f}"] + [f"{Decimal(parsed[k]):.5f}" for k in ['total_price','randomized_total_price','stochastic_upper']] + [f"{Decimal(parsed['baseline'])/Decimal(parsed['opt3']):.5f}"]
        upper = max(Decimal(parsed['stochastic_r2'])/(Decimal(parsed['baseline'])+Decimal(parsed['opt2'])), Decimal(parsed['stochastic_r3'])/(Decimal(parsed['baseline'])+Decimal(parsed['opt3'])))
        rel = abs(upper-Decimal(parsed['stochastic_upper']))/Decimal(parsed['stochastic_upper'])
        checks[f'raw_decimal_table_rounding_L{L}'] = hp_cells == cells
        checks[f'raw_upper_quotient_consistency_L{L}'] = rel < Decimal('1e-58')
        checks[f'sandwich_reported_L{L}'] = Decimal(parsed['randomized_total_price']) <= Decimal(parsed['stochastic_upper']) <= Decimal(parsed['total_price'])
    details.append({'L':L,'table_line':7+SELECTED.index(L),'cells_verbatim':cells,'csv_line':2+next(j for j,r in enumerate(rows) if int(r['L'])==L),'raw_span':[lo,hi],'upper_ratio_recorded_decimal_relative_difference':str(rel)})
    raw_excerpts.append({'path':RAW,'sha256':sha(ROOT/RAW),'lines':[lo,hi],'original_passage':raw.decode(),'passage_sha256':digest(raw),'parsed_selected_header':parsed,'complete_file_read':False})

parent = next(s for s in inventory['sources'] if s['path'] == PREFIX+'manuscript/main.tex')
context_ids = ['SRC-F01-main-stochastic-model','F01-main-lem-flat','F01-main-thm-main','F01-main-prop-randomized','F01-main-lem-stoch-lower','SRC-F01-two-table-joint-law','F01-main-prop-stoch-upper','SRC-F01-three-state-channel-feasibility','SRC-F01-stochastic-balanced-sandwich','SRC-F01-open-neighborhood-proof','SRC-F01-main-compute-scope','SRC-F01-main-enumeration-program','SRC-F01-main-precision-report','SRC-F01-mixture-polygon-rule','SRC-F01-main-sensitivity-table','SRC-F01-main-absolute-risk','SRC-F01-main-diagnostic-reports','SRC-F01-main-final-interpretation','SRC-F01-main-open-boundaries']
context = [s for s in parent['segments'] if s.get('id') in context_ids]
assert len(context) == len(context_ids)
checks['accepted_parent_sha_current'] = parent['sha256'] == sha(ROOT/parent['path'])
for s in context:
    a,b = s['lines']; passage=b''.join((ROOT/parent['path']).read_bytes().splitlines(keepends=True)[a-1:b])
    checks['parent_passage:'+s['id']] = passage.decode() == s['original_passage']

scope = ('Five historical deterministic finite-law numerical reports at L=16,64,256,1024,2048. '
 'The deterministic column uses total risk, including the Bayes baseline. The stochastic lower column is the finite mixture-hierarchy minimax value used by the random-function converse; the upper is the explicitly feasible 4-to-3-to-2 channel with half of D joining C. Neither column is a certified finite-L stochastic optimum. '
 'Source family: w=exp(-L), epsilon=w^2, c=(1-2w)/2, delta=sqrt(log(2)/L), weights(c,w,w,c), posteriors(epsilon,delta,1-delta,1-epsilon). '
 'All table cells are reproduced by string/number formatting from saved CSV, and selected saved high-precision values round to the same cells. The generator is read statically, not rerun. No formal arithmetic, exhaustive-minimization, precision-recalculation, or historical execution certificate is provided. '
 'The 60-digit serialization is distinct from binary64 CSV/display conversion; saved c may round to0.5, and these strings are not exact full-law reconstruction inputs. Very rare-state known-law ratios do not establish practical learnability, fixed-scale absolute damage, or neural training performance.')
segments = []
def segment(lo,hi,id,title,classification,deps=(),cells=None):
    raw=b''.join(lines[lo-1:hi]);s={'lines':[lo,hi],'id':id,'title':title,'classification':classification,'dependencies':list(deps),'parent_claim_ids':[],'hypotheses':'','scope_notes':scope if classification!='layout' else '', 'complete_scoped_assertion':'','original_passage':raw.decode(),'passage_sha256':digest(raw),'review_status':'full_source_context_read_only_no_kernel_credit','formal_status':'not_reviewed_against_lean','dependency_roles':{d:'accepted_context_or_table_component_no_proof_transfer' for d in deps}}
    if cells is not None:s.update(empirical_cells_verbatim=cells,reported_computational_row=True)
    segments.append(s)
column_id='SRC-F04-F15-numerical-columns'
segment(1,6,column_id,'Finite-law numerical table and column meanings','computational_table_column_contract',['SRC-F01-main-enumeration-program','SRC-F01-main-precision-report','SRC-F01-mixture-polygon-rule','SRC-F01-main-sensitivity-table','SRC-F01-main-absolute-risk'])
for d in details:segment(d['table_line'],d['table_line'],f"SRC-F04-F15-numerical-L{d['L']}",f"Verbatim computed values at L={d['L']}",'computational_component_no_theorem_credit',[column_id],d['cells_verbatim'])
segment(12,13,'SRC-F04-F15-numerical-body-end','Table body closing','layout')
segment(14,14,'SRC-F04-F15-numerical-caption','Total-risk and lower/upper/precision qualifications','computational_caption_and_scope',['SRC-F01-main-precision-report','SRC-F01-mixture-polygon-rule','F01-main-lem-stoch-lower','SRC-F01-three-state-channel-feasibility'])
segment(15,16,'SRC-F04-F15-numerical-closing','Table label and closing','layout')
source={'path':TABLE,'sha256':sha(ROOT/TABLE),'line_count':16,'read_scope':'Every line and all five rows/thirty numeric cells read with accepted parent context, complete direct generator source and selected saved-value provenance. Static source and recorded-output consistency only; no scientific program execution.','exact_byte_paths':[{'path':TABLE,'sha256':sha(ROOT/TABLE),'mapping':'exact_bytes_same_group'}],'segments':segments,'source_record_credit':0,'proof_credit':0}
priorids={s.get('id') for src in inventory['sources'] for s in src['segments']}
checks['nine_new_segments_unique'] = len(segments)==len({s['id'] for s in segments})==9 and not (priorids & {s['id'] for s in segments})
checks['dependencies_resolve'] = all(d in priorids|{column_id} for s in segments for d in s['dependencies'])
checks['full_once_coverage'] = [j for s in segments for j in range(s['lines'][0],s['lines'][1]+1)]==list(range(1,17))
checks['30_numeric_cells'] = sum(len(d['cells_verbatim']) for d in details)==30

source_reads=[]
for path,ranges,role,full in [(TABLE,[[1,16]],'new_frozen_manuscript_full_pass',True),(PLOT,[[1,79]],'source_generator_read_only',True),(GEN,[[1,160]],'source_numerical_evaluator_read_only',True),(CSV,[[1,16]],'saved_deterministic_math_output_read_only',True),(RAW,RAW_RANGES,'selected_saved_deterministic_math_output_read_only',False)]:
    data=(ROOT/path).read_bytes(); n=sum(b-a+1 for a,b in ranges)
    source_reads.append({'path':path,'sha256':digest(data),'lines':ranges,'unique_inspected_lines':n,'complete_file_read':full,'file_total_lines':len(data.splitlines()),'role':role,'manuscript_group_credit':int(path==TABLE),'prior_accepted_fullread_overlap':0,'prior_tranche_overlap_scope':'Not found in manual/inventory full-read sources or inspected F10-F14 LINE_ACCOUNTING ledgers; conservatively charge full inspected spans even if older unexamined ledgers contain overlap.','root_F15_overlap_lines':[[1,16]] if path==TABLE else [],'root_F15_overlap_unique':16 if path==TABLE else 0})
    if full:
        dest=OUT/'sources'/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
write('SELECTED_RAW_EVIDENCE.json',{'source_path':RAW,'source_sha256':sha(ROOT/RAW),'total_file_lines':len(rawlines),'selected_spans':raw_excerpts,'uninspected_lines':len(rawlines)-185,'numeric_source_is_deterministic_math_output_not_heldout_or_model':True})
line_ledger={'task':'R04-F15-DG4-AND-CORPUS01','source_spans':source_reads,'unique_semantic_inspected_lines':456,'allocation_new_line_cap':700,'new_inventory_lines':16,'root_reported_overlap_lines':16,'semantic_plus_root_table_union_lines':456,'other_root_source_lines_not_included':True,'whole_F15_cap':1000,'parent_reserved_root_cap':300,'prior_accepted_parent_context':{'path':parent['path'],'sha256':parent['sha256'],'segments':[{k:s[k] for k in ['id','lines']} for s in context],'overlap_status':'All these segments already appear with exact passages in accepted104-source inventory; no new unique source-line credit.','new_unique_lines':0},'additional_source_search_lines':0,'not_read':{'full_raw_partition_and_chain_arrays':True,'verification_json_and_reproduction_receipts':True,'sensitivity_csv':True,'plot_pixels':True},'note':'Whole-file bytes may be read for hash/location metadata without granting full semantic credit. Only explicit ranges inspected in raw JSON; no scientific source imported/executed. Root table16 must not be added twice.'}
write('LINE_ACCOUNTING.json',line_ledger)
baseline={'full_read_groups':104,'full_read_paths':150,'full_read_lines':24355,'immutable':True,'manual_sha256':bindings['manual_semantic_reviews.json']}
next_boundary={'path':NEXT,'sha256':sha(ROOT/NEXT),'line_start':1,'line_end':min(40,len((ROOT/NEXT).read_bytes().splitlines())),'status':'pending_individual_pass','read_in_this_tranche':False,'reason':'An explicit remaining frozen scientific include. Start from accepted parent context before substantive intake; choice is a proposed next boundary, not a narrowed corpus denominator.'}
provenance={'sources':[{'path':x,'source_sha256':sha(ROOT/x),'lines':[1,n],'original_passage':(ROOT/x).read_text(),'passage_sha256':sha(ROOT/x),'read_scope':'Complete static source read only; never imported or executed.','source_record_credit':0,'proof_credit':0} for x,n in [(PLOT,79),(GEN,160)]],'saved_outputs':[{'path':CSV,'sha256':sha(ROOT/CSV),'lines':[1,16],'full_read':True},{'path':RAW,'sha256':sha(ROOT/RAW),'ranges':RAW_RANGES,'full_read':False,'frozen_selected_evidence':'SELECTED_RAW_EVIDENCE.json'}],'routes':[{'table':TABLE,'generator':PLOT,'generator_lines':[23,34],'summary_source':GEN,'summary_lines':[[55,126],[132,155]],'route':'evaluate constructs exact-law values in mpmath; row converts summaries to float; write_csv saves15 rows; plot_results selects five L values and formats log10w to1 decimal, risk/ratio columns to5. High-precision JSON is independent saved provenance for these displayed values, not the renderer input.'}],'execution_performed':False,'training_or_model_payload_read':False,'saved_deterministic_math_outputs_read':True,'limitation':'Static source and saved-value consistency; no mpmath execution, proof certification, all-partition/full-chain recomputation, historic hash-bound runtime verification, or rerun precision checks.'}
uniform=inventory['F14_semantic_tranche']['candidate_obligations_pending_global_dedup']
orientation=inventory['pending_orientation_intake']
staged={'schema_version':1,'proposal_only':True,'sources':[source],'external_dependency_nodes':[],'comparison_evidence':[{'type':'byte_passage_and_saved_decimal_rendering','source':TABLE,'new_groups':1,'semantic_global_dedup_complete':False}],'existing_parent_context':[{'path':parent['path'],'sha256':parent['sha256'],'status':'accepted_context_reused_no_new_line_or_proof_credit','segments':context}],'generated_table_provenance':provenance,'standalone_candidate_obligations':uniform,'new_claim_candidates':[],'qualified_variants':[],'orientation_intake_queue':orientation,'empirical_table_components':[{'path':TABLE,'rows':5,'all_cells':30,'numeric_containing_cells':30,'all_rows_cells_reviewed':True,'evidence_type':'deterministic_finite_law_computation_not_learning_experiment'}],'historical_baseline':baseline,'proposed_added_full_reads':{'groups':1,'paths':1,'lines':16},'proposed_totals_after_intake':{'full_read_groups':105,'full_read_paths':151,'full_read_lines':24371},'new_line_accounting':line_ledger,'live_priority_replacement':{'old_paths_already_complete':[TABLE],'new_paths':[NEXT],'next_precise_unread_boundary':next_boundary,'do_not_edit_historical_snapshots':True},'remaining_frozen_pending_groups_after_proposed_intake':35,'unfrozen_initial_text_files_still_unresolved':809,'source_record_credit_applied':0,'proof_credit_applied':0,'recommended_immediate_new_canonical_records':[],'canonical_mutations':False,'semantic_denominator_complete':False,'parent_intake_requirements':['Independent read of table/caption, static generation route and exact saved-value checks.','Append exactly one source and its nine segments; preserve prior104 source objects and old dependency edges.','Keep orientation/uniform candidates and whole-corpus denominator pending.','Do not equate saved60-digit numerical outputs, rendering consistency or a component closure with a new original theorem.']}
write('STAGED_MANUAL_SOURCES.json',staged)
write('BASELINE_BINDINGS.json',{'historical_baseline':baseline,'canonical_bindings':bindings,'manual_source_objects_sha256':digest(json.dumps(manual['sources'],sort_keys=True,ensure_ascii=False).encode()),'inventory_source_objects_sha256':digest(json.dumps(inventory['sources'],sort_keys=True,ensure_ascii=False).encode()),'old_objects_not_copied':'Read from canonical bytes at bound SHA or existing immutable F14 accepted package; preserve original104 JSON values.'})
write('NUMERIC_PROVENANCE_CHECKS.json',{'task':'R04-F15-DG4-AND-CORPUS01','passed':all(checks.values()),'checks':checks,'failed_checks':[k for k,v in checks.items() if not v],'rows':details,'allowed_operations':'Python stdlib JSON/CSV/string/hash/Decimal arithmetic on saved fields only; no source module import, mpmath evaluation, learner or model execution.','claims':'Reported-row rendering and selected saved-value internal consistency; not certification of scientific source calculations.','elapsed_seconds':time.monotonic()-started})
assert all(checks.values()),[k for k,v in checks.items() if not v]
assert all(sha(ROUND/n)==h for n,h in bindings.items())
assert not (ROOT/'research/continuous_20261012/STOP.json').exists()
print(json.dumps({'passed':True,'checks':len(checks),'source_lines':456,'new_full_passes':1,'new_inventory_lines':16,'new_segments':len(segments),'proposed_totals':[105,151,24371],'elapsed_seconds':time.monotonic()-started}))
