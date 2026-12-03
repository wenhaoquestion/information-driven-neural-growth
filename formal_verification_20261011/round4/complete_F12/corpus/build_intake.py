"""Package already-inspected source text and metadata only; never import study code."""
from pathlib import Path
import hashlib
import json
import time

START = time.monotonic()
C = Path(__file__).resolve().parent
R = C.parents[3]
B = R / 'formal_verification_20261011'
D = R / 'research/continuous_20261012'
assert json.loads((D / 'CONTROL.json').read_text())['mode'] == 'active'
assert not (D / 'STOP').exists() and not (D / 'STOP.json').exists()

def sha(b):
    return hashlib.sha256(b).hexdigest()

def dump(name, value):
    (C / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def objsha(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())

def ref(rel):
    b = (R / rel).read_bytes()
    return {'path': rel, 'sha256': sha(b), 'bytes': len(b)}

manual_path = B / 'round4/manual_semantic_reviews.json'
manual = json.loads(manual_path.read_text())
coverage = json.loads((B / 'round4/corpus_coverage.json').read_text())
inventory = json.loads((B / 'round4/source_semantic_inventory.json').read_text())
assert len(manual['sources']) == 98
progress = json.loads((B / 'round4/audit_progress.json').read_text())
assert progress['frozen_source_lines_read_in_round4'] == 23908
assert progress['frozen_groups_fully_read_in_round4'] == 98
assert progress['frozen_path_copies_covered_in_round4'] == 144
assert sum(len(g['paths']) for g in coverage['frozen_groups'] if g['status']=='full_file_inventory_pass') == 144
baseline_files = ['manual_semantic_reviews.json', 'corpus_coverage.json',
                  'source_semantic_inventory.json', 'source_dependency_graph.json', 'audit_progress.json']
baseline = {'files': {}, 'full_read_groups': 98, 'full_read_paths': 144, 'full_read_lines': 23908,
            'source_objects_sha256': objsha(manual['sources']),
            'inventory_source_objects_sha256': objsha(inventory['sources']),
            'source_object_hash_encoding': 'UTF-8 JSON; ensure_ascii=False, sort_keys=True, separators=(comma,colon)',
            'historical_prefix_objects_must_remain_exactly_equal': True, 'canonical_mutations': 0}
for n in baseline_files:
    rel = 'formal_verification_20261011/round4/' + n
    z = ref(rel)
    baseline['files'][rel] = {k: z[k] for k in ['sha256', 'bytes']}
for rel in ['formal_verification_20261011/round4/complete_F11/corpus/MANIFEST.json',
            'formal_verification_20261011/round4/complete_F11/DELTA/MANIFEST.json',
            'research/continuous_20261012/reviews/F11_COORDINATOR_ACCEPTANCE.json']:
    z = ref(rel)
    baseline['files'][rel] = {k: z[k] for k in ['sha256', 'bytes']}
assert baseline['files'][str(manual_path.relative_to(R))]['sha256'] == '5bcf7c1468b4b3beb7262a149827ea7160928f25ad1d63ef12237d7ec5704183'
dump('BASELINE_BINDINGS.json', baseline)

PREFIX = 'SRC-F02-F12-'
def dep(x):
    return x if x.startswith(('SRC-', 'F0', 'EXT-')) else PREFIX + x

def segment(rel, a, b, key, title, classification, dependencies=(), notes='', hypotheses='', parents=()):
    raw = ''.join((C / 'sources' / rel).read_text().splitlines(keepends=True)[a-1:b])
    ds = [dep(d) for d in dependencies]
    return {'lines': [a,b], 'id': PREFIX + key, 'title': title, 'classification': classification,
            'dependencies': ds, 'parent_claim_ids': list(parents), 'hypotheses': hypotheses,
            'scope_notes': notes, 'complete_scoped_assertion': '', 'original_passage': raw,
            'passage_sha256': sha(raw.encode()),
            'review_status': 'full_source_context_read_only_no_kernel_credit',
            'formal_status': 'not_reviewed_against_lean',
            'dependency_roles': {d: 'source_definition_or_component_dependency_no_proof_transfer' for d in ds}}

E = 'phase2/manuscript/experiments.tex'
specs = [
 (1,12,'scope','Questions tested by sampled neural growth','scope_and_model_boundary',('SRC-F02-main-experiments-include',),
  'Actual fitted neurons are distinguished from representation states. Population theorems do not by themselves establish these empirical outcomes.'),
 (13,29,'model','Four parameter blocks and symmetric split','definition_and_model_identity',('SRC-F02-axis-model','SRC-F02-axis-split'),
  'Biases, input weights, output coefficients and common intercept are untied after growth. Zero-displacement preservation is a stated algebraic identity; positive displacement is a perturbation. Retraining does not imply a nested partition.'),
 (30,46,'controller','Residual-weighted curvature and information access','definition_and_controller_access',('model','SRC-F02-axis-splitting-expansion'),
  'The learned statistic sees inputs, residuals and parameters. Population curvature is a separately privileged diagnostic; normalized Gaussian direction is the uninformed control. Scalar activation entropy is not the implemented direction optimizer.'),
 (47,64,'regimes','Five synthetic regimes and checkpoint construction','empirical_protocol',('model','controller'),
  'Retain stationary four-state, rotated nuisance, sample-pretrained, random-start and no-signal regimes. The four-state population statement does not transfer to arbitrary trained checkpoints.'),
 (65,79,'optimization','Branch training, moment reset and clipping caveat','empirical_protocol_and_report',('regimes',),
  'n=256 or1024; disjoint equal-sized validation; epsilon=.6; separate30/300-step runs; Adam .02/.9/.999/1e-8; fresh moments for every branch. The saved maximum logit6.852 and clip inactivity are reported observations, not independently rechecked here. Shared helper implementation remains unread.'),
 (80,89,'inference','Paired seed inference and exact finite-population evaluation','empirical_inference_boundary',('optimization',),
  '64 seeds27100-27163 per configuration;1280 configurations. Student-t intervals use paired seed-level differences, are descriptive and lack multiplicity coverage. Finite inputs and conditional label law are integrated exactly in this bridge, unlike the later Gaussian probe.'),
 (90,100,'gate','Heuristic holdout gate and two-branch cost','empirical_protocol_and_scope',('optimization','inference'),
  'Accept paired mean validation improvement above1.96 standard errors. This is a normal-approximation heuristic, not a finite-sample safety theorem; it adds labels and a fitted continuation branch.'),
 (101,110,'capacity','Parameter counts and unequal controller overhead','resource_accounting',('model','controller'),
  'Parameter formula k(d+2)+1 gives d+3 to2d+5. Matrix O(nd^2), eigensolver O(d^3), random direction O(d). Equal architecture/data/updates does not equal controller compute.'),
 (111,127,'fixed-control','Fixed-width comparison and parameter-update proxy','resource_accounting',('capacity','optimization'),
  'Fixed width uses distinct random initialization. T+floor(P(d+3)/(2d+5)),P=0or100 is an operation-count proxy, not measured FLOPs or wall time. Additional validation labels belong only to gated comparisons.'),
 (128,136,'memory','Live branch memory and aggregate runtime','empirical_resource_report',('gate','fixed-control'),
  'Individual predictor size is not peak memory; candidates, continuation and optimizer state coexist. Oracle/comparator research costs are not free adaptation.85.53s is an aggregate historical report, not a per-method timing comparison.'),
 (137,143,'implementation-checks','Reported gradient and small-split diagnostics','empirical_or_computational_report',('model','SRC-F02-axis-splitting-expansion'),
  'Reported finite-difference error8.16e-11 and risk-ratio1.000000199 at1e-4 support implementation only. No diagnostic script or model was executed in this intake.'),
 (144,145,'bridge-table-include','Bridge table inclusion','include_contract',(),
  'The included table receives a complete separate read and all cells are retained.'),
 (146,159,'bridge-figure','Paired bridge contrast figure caption','empirical_figure_component',('inference','gate','capacity'),
  'Caption reviewed as text; figure pixels and result archives were not inspected. Extra gate labels and branch compute remain explicit.'),
 (160,174,'four-state-result','Short-budget direction advantage and long-budget erasure','empirical_result_with_scope',('regimes','inference','capacity'),
  'Preserve64/64 axis recovery and.00759820 immediate gain, plus30-step.656061/.668094 and300-step.649278/.649280 risks. This is a constructed-regime result subject to matrix-estimation cost, not persistent representational superiority.'),
 (175,184,'rotated-result','Rotated-input partial success and overfitting','empirical_result_with_scope',('regimes','inference'),
  'Retain44/64 versus61/64 immediate improvements; oracle comparison; shrinking30/300-step advantage; n256 longer-training risk.709556 to.722064 above log2. Negative cases are not dropped.'),
 (185,196,'pretraining-limit','Random and pretrained checkpoints limit generality','empirical_result_with_scope',('regimes','inference','SRC-F02-axis-uniform-local-min'),
  'Ordinary checkpoints lose reliable alignment; random-start30-step.694734 exceeds.694498 and300-step difference is unresolved. Finite-sample movement along neutral directions does not refute a local population statement at a specified point.'),
 (197,206,'null-gate-limit','Forced-growth harm and empirical gate rejections','empirical_result_with_scope',('regimes','gate'),
  'All immediate no-signal spectral splits are harmful. Acceptance0/64 atn1024 and1/64 atn256 is an observed finite suite, not universal safety. Continuation can itself overfit.'),
 (207,225,'aligned-feature','Audit repair from antisymmetric contrast to symmetric deformation','definition_and_research_history',('model',),
  'The original contrast is not the symmetric predictor deformation, so its failure cannot establish aligned-score failure. Exact initial logit deformation is fixed before fresh seeds; original runs are preserved.'),
 (226,237,'quantized-cmi','Three-bin scores and lossy conditioning boundary','definition_and_information_scope',('aligned-feature',),
  'Aligned features use empirical quantile bins; old contrast thresholds are-.08,.08. Entropy is the specified discrete histogram, not differential entropy. Three-bin current prediction is not full representation, and no Bayes-refitting guarantee follows.'),
 (238,247,'probe-evaluation','Disjoint samples and Monte Carlo input evaluation','empirical_protocol_and_scope',('quantized-cmi',),
  '512 train/512 labelled score/8192 held-out Gaussian inputs. Conditional Bernoulli labels are integrated but input expectation is Monte Carlo. Same-input minimum-risk evaluation oracle is optimistic and privileged, not an implementable or exact population optimizer.'),
 (248,271,'probe-design','Gaussian tasks, candidate fitting and resource controls','empirical_protocol_and_resource_accounting',('aligned-feature','probe-evaluation'),
  'Three teacher tasks; width2-to3;300pretrain/.025Adam;8 directions;delta.25;150poststeps. Trained validation fitsall8; CMI uses512 extra score labels, random none and entropy onlyinputs. Fixed width uses2/3 leading-width proxy, not exact parameter/FLOP matching.'),
 (272,280,'probe-seeds','Pilot changes and fresh-seed audit provenance','empirical_protocol_and_research_history',('probe-design',),
  'Pilot4seeds/250presteps differs from32seed/300presteps; old seeds17000-17031 and new aligned41000-41031 are distinct. No broad benchmark or universal rejection is supported. Fresh-seed precommitment is a source report, not independently reconstructed.'),
 (281,295,'teacher-parameters','Exact teacher matrix and Gaussian initialization','definition_and_model_specification',('probe-design',),
  'All twelve W entries, four biases, four output coefficients and initialization distributions are preserved in the raw passage. Shared helper source is not fully inspected in this tranche.'),
 (296,297,'aligned-table-include','Aligned information table inclusion','include_contract',(),
  'The included table receives a complete separate read and all cells are retained.'),
 (298,311,'aligned-figure','Fresh-seed information comparison figure caption','empirical_figure_component',('probe-evaluation','probe-design','probe-seeds'),
  'Paired32-seed intervals;8192held-outGaussian inputs; eight-candidate validation and fixed-width initialization/compute caveats. Text only; saved figure/data were not read.'),
 (312,328,'aligned-result','Unresolved aligned CMI and retained positive entropy control','empirical_result_with_scope',('probe-evaluation','probe-design','probe-seeds','quantized-cmi'),
  'Preserve all three paired aligned-minus-random intervals including nulls; localized entropy advantage.022459±.011681 excludeszero. This observed positive control does not establish invariant entropy validity or generalize to all information scores.'),
 (329,338,'forced-growth-limit','Continuation and selection-cost limitations','empirical_result_with_scope',('probe-design','aligned-result','aligned-feature'),
  'Width2continuation.529499 is below aligned growth.535339 on linear-null. Forced candidate selection does not decide whether to grow; trained validation is not a cheap score. Preserve the original adverse proxy audit.'),
 (339,349,'conclusion','Narrow mechanism bridge and explicit failure boundaries','empirical_conclusion_with_scope',('four-state-result','rotated-result','pretraining-limit','null-gate-limit','aligned-result','forced-growth-limit'),
  'Short-budget constructed-checkpoint benefit does not establish general autonomous architecture learning. The empirical conclusion is not promoted to a new theorem or full global dedup.'),
 (350,355,'resources-limit','Artifact availability and one-event limitation','empirical_resource_and_scope_report',('conclusion',),
  'Historical local NumPy/SciPy CPU and artifact availability are source reports. One structural decision per run does not establish repeated lifelong growth. No data/results/model execution was performed here.')
]

def source(rel, segs):
    b = (C / 'sources' / rel).read_bytes()
    assert b == (R / rel).read_bytes()
    groups = [g for g in coverage['frozen_groups'] if g['sha256'] == sha(b)]
    assert len(groups) == 1 and groups[0]['status'] == 'pending_individual_pass'
    paths = groups[0]['paths']
    assert all((R / p).read_bytes() == b for p in paths)
    return {'path': rel, 'sha256': sha(b), 'line_count': len(b.splitlines()),
            'read_scope': 'Every original line read, including protocol, formulas, empirical results, includes, table cells and all explicit limitations; source text only, no execution or raw-data access.',
            'exact_byte_paths': [{'path': p, 'sha256': sha(b), 'mapping': 'exact_bytes_same_group'} for p in paths],
            'segments': segs, 'source_record_credit': 0, 'proof_credit': 0}

sources = [source(E, [segment(E, *z) for z in specs])]
table_components = []
for rel, key, lastrow, include, deps in [
    ('phase2/manuscript/learning_tables.tex','bridge-table',16,'bridge-table-include',('inference','fixed-control','regimes')),
    ('phase2/manuscript/learning_aligned_table.tex','aligned-table',11,'aligned-table-include',('probe-evaluation','probe-design','probe-seeds'))]:
    ss = [segment(rel,1,8,key+'-columns','Caption, comparator and reported-risk columns','empirical_table_definition',(include,)+deps,
                  'Caption and complete parent source fix the evaluation, paired intervals and compute caveats. No raw-outcome verification.')]
    rawlines = (C / 'sources' / rel).read_text().splitlines()
    for line in range(9,lastrow+1):
        z = segment(rel,line,line,key+'-row-'+str(line-8),'Verbatim reported risk row','empirical_component_no_theorem_credit',(key+'-columns',),
                    'All printed cells are preserved, including sign and interval half-width. Rounded table means cannot reconstruct higher-precision paired differences. No theorem credit or raw-data reconstruction.')
        z['empirical_cells_verbatim'] = [x.strip() for x in rawlines[line-1].removesuffix('\\\\').strip().split('&')]
        ss.append(z)
    ss.append(segment(rel,lastrow+1,len(rawlines),key+'-closing','Table closing structure','layout'))
    sources.append(source(rel,ss))
    table_components.append({'path':rel, 'rows':lastrow-8, 'columns':7 if key=='bridge-table' else 6,
                             'all_cells_verbatim':True, 'source_record_credit':0, 'proof_credit':0})

provenance_sources = []
for rel in ['phase2/code/learning_summarize.py','phase2/code/plot_learning.py','phase2/code/learning_curvature_bridge.py']:
    b=(C/'sources'/rel).read_bytes()
    assert b==(R/rel).read_bytes()
    provenance_sources.append({'path':rel,'source_sha256':sha(b),'lines':[1,len(b.splitlines())],
        'original_passage':b.decode(),'passage_sha256':sha(b),
        'role':'entire_code_file_read_for_source_provenance_only_no_import_or_execution_no_manuscript_group_credit'})
provenance={'sources':provenance_sources,'execution_performed':False,'data_or_result_archives_read':False,
 'claims':[
  {'table':'phase2/manuscript/learning_tables.tex','generator':'phase2/code/plot_learning.py',
   'route':'plot_learning.py:5 calls summarize_bridge on learning_curvature_bridge64.json; learning_summarize.py:16-39 groups regime/ntrain/poststeps, computes seed means and paired spectral-minus-random t intervals, and writes CSV. plot_learning.py:10-17 renders the same in-memory summary at n1024, four selected regimes and30/300steps; no CSV read-back.',
   'support_lines':[[5,5],[10,17]],'summary_source_lines':[[13,14],[16,39]]},
  {'table':'phase2/manuscript/learning_aligned_table.tex','generator':'phase2/code/plot_learning.py',
   'route':'plot_learning.py:8 calls summarize_probe for learning_neural_aligned32.json. learning_summarize.py:73-82 groups32-seed tasks, computes selected/control risks and paired differences with stat:13-14. plot_learning.py:19-27 renders aligned/random/entropy/fixed-width means and the paired aligned-minus-random interval.',
   'support_lines':[[8,8],[19,27]],'summary_source_lines':[[13,14],[73,82]]}],
 'bridge_source_support':{'path':'phase2/code/learning_curvature_bridge.py','lines':[[14,34],[36,44],[49,100],[102,130]],
  'scope':'Source implements prescribed finite populations, input/residual eigenvector, heuristic paired holdout, branch calls, parameter proxies, and64seed loop. Imported helpers forward/loss/train/expand/init are outside this complete read.'},
 'unread_shared_helper_boundary':{'path':'phase2/code/learning_neural_probe.py','sha256':'9209527e825cdd5538c997c19d633b9227591388c8d36a76fb47fc3559b8f27c','line_start':1,'line_end':174,'read_in_this_tranche':False},
 'limitation':'Generator text establishes an explicit source route only. No current raw outcomes, historical execution hashes, clipping inactivity, optimizer helper behavior, neural fit or figure pixels were independently reconstructed. This is not full executable verification.'}

orientation_root='theory_line_20261011/round4/orientation_opt_v1/'
orientation_files=[]
for name in ['NOTE.md','SOURCE_INTERFACE.md','CLAIM_DISPOSITION.json','INDEPENDENT_REVIEW.md']:
    z=ref(orientation_root+name);z['line_count']=len((R/z['path']).read_bytes().splitlines())
    z.update({'semantic_content_read_in_F12':False,'read_scope':'metadata only: byte hash and line count','registration_credit':0,'proof_credit':0})
    orientation_files.append(z)
accept_ref=ref('research/continuous_20261012/reviews/ORIENTATION_OPT_COORDINATOR_ACCEPTANCE.json')
manifest_ref=ref(orientation_root+'MANIFEST_v1.json')
assert accept_ref['sha256']=='9b86cc600c0b2406947e2be9d8e0d0615a1d7bc54aac871538c64a99cb2ceaea'
assert manifest_ref['sha256']=='257d814b09e72559b06a6ed5c9ce227d90d8c64df729998dcb3848b721af2331'
orientation={'schema_version':1,'status':'explicit_intake_queue_pending_full_semantic_read_and_global_dedup',
 'claim_labels':['OP1','OP2','OP3','OP4'],'coordinator_manual_acceptance':accept_ref,'package_manifest':manifest_ref,
 'scientific_files_metadata_only':orientation_files,'core_four_files_total_lines':309,
 'reason':'After the required388-line Phase2 manuscript read only262 lines remained. The four core orientation scientific/interface/disposition/review files total309 lines, before prior source dependencies or genuine dedup. It was queued without skimming; the remaining allocation was used for257 lines of exact table/model provenance.',
 'accepted_scope_from_coordinator_metadata_only':[
  'OP1: special first-step coefficient optimum/equality under O3 assumptions.',
  'OP2: realizable counterexample for every finite tau to universal45-degree improvement.',
  'OP3: fixed-angle grid coefficient bound with baseline inclusion.',
  'OP4: finite-CE corollary under O2 fixed-old or zero-old-update assumptions, tau>0 and eta>=0.'],
 'caveats':['No controller or benchmark benefit.','No global finite-rate optimum or actual-rate CE reversal.','No floating-point certificate.','No new novelty clearance.','Manual source acceptance is not kernel acceptance.'],
 'source_semantic_pass_complete':False,'global_dedup_complete':False,'proposed_canonical_registrations':[],
 'registration_credit':0,'proof_credit':0,
 'next_precise_unread_boundary':{'path':orientation_root+'NOTE.md','sha256':orientation_files[0]['sha256'],'line_start':1,'line_end':182,'read_in_this_tranche':False}}
dump('ORIENTATION_INTAKE_QUEUE.json',orientation)

line_accounting={'full_source_lines':388,'unique_supporting_provenance_code_lines':257,'primary_total':645,
 'incidental_search_lines':0,'additional_incidental_lines':0,'conservative_total_max':645,'cap':650,
 'parent_reserved_source_lines':350,'whole_F12_cap':1000,'existing_parent_context_new_credit':0,
 'orientation_new_source_lines':0,'metadata_only_does_not_grant_semantic_credit':True,
 'unique_source_spans':[{'path':z['path'],'sha256':z['sha256'],'lines':[1,z['line_count']],'role':'full_manuscript'} for z in sources]+
   [{'path':z['path'],'sha256':z['source_sha256'],'lines':z['lines'],'role':'full_support_code_no_manuscript_credit'} for z in provenance_sources],
 'note':'All six source files were read completely. Repeated display of already-read text adds no unique lines. Filename/hash/line-count metadata, accepted historical semantic records and coordinator acceptance metadata are not new scientific source reads. No data/results archive read.'}
dump('LINE_ACCOUNTING.json',line_accounting)
prior=json.loads((B/'round4/complete_F11/corpus/STAGED_MANUAL_SOURCES.json').read_text())
candidates=prior['standalone_candidate_obligations']
for z in candidates:
    z['F12_disposition']='Explicitly retained pending global semantic dedup. Three empirical files and source-provenance reads neither establish global equivalence nor complete the unresolved whole-corpus denominator. No keyword lookup is treated as global dedup.'
next_boundary={'path':'phase3/manuscript/betting_followup_table.tex','sha256':'cb75d4f38839866e1fe6652c0f07b9a09cd7d404353349c02e19fcb53e810042','line_start':1,'line_end':14,'status':'pending_individual_pass','read_in_this_tranche':False,
 'reason':'Next small frozen empirical include; reuse accepted Phase3 parent semantic context and then read paired_table.tex:1-15 and results_table.tex:1-30 without assuming table-alone scientific completeness.'}
stage={'schema_version':1,'proposal_only':True,'sources':sources,'external_dependency_nodes':{},
 'comparison_evidence':[],'existing_parent_context':{'source':'phase2/manuscript/main.tex','segments':['SRC-F02-main-experiments-include','SRC-F02-main-trainable-bridge'],'new_source_lines':0,'historical_records_unchanged':True},
 'generated_table_provenance':provenance,'qualified_variants':[],'standalone_candidate_obligations':candidates,
 'orientation_intake_queue':{'path':'ORIENTATION_INTAKE_QUEUE.json','sha256':sha((C/'ORIENTATION_INTAKE_QUEUE.json').read_bytes()),'registration_credit':0,'proof_credit':0},
 'empirical_table_components':table_components,'recommended_immediate_new_canonical_records':[],
 'historical_baseline':{'full_read_groups':98,'full_read_paths':144,'full_read_lines':23908,'immutable':True,'manual_sha256':sha(manual_path.read_bytes())},
 'proposed_added_full_reads':{'groups':3,'paths':3,'lines':388},'proposed_totals_after_intake':{'groups':101,'paths':147,'lines':24296},
 'new_line_accounting':line_accounting,
 'live_priority_replacement':{'old_paths_already_complete':[x['path'] for x in sources],
   'new_paths':['phase3/manuscript/betting_followup_table.tex','phase3/manuscript/paired_table.tex','phase3/manuscript/results_table.tex'],
   'next_precise_unread_boundary':next_boundary,'do_not_edit_historical_snapshots':True},
 'remaining_frozen_pending_groups_after_proposed_intake':39,'unfrozen_initial_text_files_still_unresolved':809,
 'changed_original_source_hashes':[],'source_record_credit_applied':0,'proof_credit_applied':0,'canonical_mutations':0,
 'semantic_denominator_complete':False,
 'parent_intake_requirements':['Validate all six current source bytes and every raw span.','Keep the98 historical manual source objects and98 inventory source objects exactly unchanged; append only three manuscript groups.','Retain both explicit orientation intake queue and uniform-objective candidate pending genuine global dedup.','Apply zero original-record/proof credit to inventory and provenance components.','Keep39 frozen pending groups and809 unresolved unfrozen initial text files explicit; do not equate source index coverage with proof coverage.']}
known={s['id'] for a in inventory['sources'] for s in a['segments'] if 'id' in s}
known.update(s['id'] for a in manual['sources'] for s in a['segments'] if 'id' in s)
new_ids=[s['id'] for a in sources for s in a['segments']]
assert len(new_ids)==len(set(new_ids)) and not set(new_ids)&known
known.update(new_ids)
dangling=[{'id':s['id'],'dependency':d} for a in sources for s in a['segments'] for d in s['dependencies'] if d not in known]
stage['dependency_validation']={'segment_ids_unique':True,'all_dependencies_resolve':not dangling,'dangling':dangling}
assert not dangling
dump('STAGED_MANUAL_SOURCES.json',stage)

checks=[]
for a in sources:
    lines=(C/'sources'/a['path']).read_bytes().splitlines(keepends=True)
    cursor=1
    for z in a['segments']:
        first,last=z['lines'];assert first==cursor
        raw=b''.join(lines[first-1:last]);assert raw.decode()==z['original_passage'] and sha(raw)==z['passage_sha256']
        cursor=last+1;checks.append({'id':z['id'],'exact_span_passed':True})
    assert cursor==a['line_count']+1
for rel, old in baseline['files'].items():assert ref(rel)['sha256']==old['sha256']
assert len([g for g in coverage['frozen_groups'] if g['status']!='full_file_inventory_pass'])==42
assert len(coverage['unfrozen_initial_text_files'])==809
assert sum(x['line_count'] for x in sources)==388
assert sum(x['lines'][1] for x in provenance_sources)==257
assert sum(x.get('new_source_lines',0) for x in json.loads((C/'COMMAND_LEDGER.json').read_text())['commands'])==645
validation={'passed':True,'exact_segment_checks':checks,'complete_contiguous_line_coverage':True,
 'full_source_files':3,'support_code_files':3,'baseline98_unchanged':True,
 'baseline_inventory98_prefix_unchanged':True,'manuscript_lines':388,'supporting_code_lines':257,'total_new_lines':645,
 'table_rows':11,'all_table_cells_including_labels':74,'numeric_containing_table_cells':63,
 'numeric_tokens_in_table_cells':74,'numeric_count_convention':'Each +/- entry is one cell with two numbers; T counts as numeric. Labels and captions excluded from numeric counts.',
 'source_record_credit':0,'proof_credit':0,'canonical_mutations':0,'candidate_retained_pending':True,
 'orientation_retained_explicit_queue_zero_credit':True,'source_files_unchanged':True,'semantic_denominator_complete':False,
 'no_compiler_checker_data_or_model_execution':True}
dump('INTAKE_VALIDATION.json',validation)
(C/'README.md').write_text('''# F12 bounded semantic tranche

Proposal only: three fully read Phase2 manuscript groups add388 lines and3 paths. Parent intake would advance98/144/23908 to101/147/24296. Historical98 manual/inventory objects must remain identical. No source-record or proof credit is requested.

The29 continuous experiment passages and15 table passages preserve all388 manuscript lines, including11 rows, signs, interval widths, exact finite-input versus Gaussian Monte Carlo evaluation, heuristic gating, unequal data/compute, negative controls, optimizer-reset reports, entropy positive control and one-event scope.

Three complete supporting code reads add257 lines. Table generator routes are explicit; study modules were never imported or executed, and no data/results/figure pixels were read. The shared174-line learning_neural_probe.py remains unread, so optimizer/helper behavior and raw numerical correspondence are not certified.

Total645/650 newly inspected unique lines; parent retains350 of the whole1000-line allocation. Orientation OP1-OP4 remains an explicit metadata-bound intake queue: its309 core lines plus necessary context/dedup did not fit the remaining262 after manuscript reading. No scientific skim, registration, novelty clearance or proof credit is claimed. CAND-F10-uniform-objective-transfer remains pending genuine global semantic dedup.

Next frozen manuscript boundary is phase3/manuscript/betting_followup_table.tex:1-14, followed by paired_table.tex:1-15 and results_table.tex:1-30 with accepted parent context.39 frozen groups and809 unfrozen initial text files remain unresolved. Source inventory coverage is not proof coverage.

BASELINE_BINDINGS.json binds immutable accepted prefixes. INTAKE_VALIDATION.json checks raw spans, line totals, references and source byte stability. The manifest excludes itself and binds all delivery members. Only this corpus directory is written.
''')
ledger=json.loads((C/'COMMAND_LEDGER.json').read_text())
ledger['commands'].append({'label':'write_and_run_source_only_intake_packaging','conservative_seconds':2,'inner_seconds':time.monotonic()-START,'new_source_lines':0})
ledger['conservative_charged_seconds']=sum(z['conservative_seconds'] for z in ledger['commands'])
ledger['unique_new_source_lines']=645
ledger['metadata_control_caveat']='One historical-control glob aborted before source inspection; exact live CONTROL active/STOP absent was rechecked. Its failed command remains conservatively charged.'
dump('COMMAND_LEDGER.json',ledger)
files=[]
for p in sorted(C.rglob('*')):
    if p.is_file() and p.name!='MANIFEST.json':
        b=p.read_bytes();files.append({'path':str(p.relative_to(C)),'sha256':sha(b),'bytes':len(b)})
manifest={'schema_version':1,'immutable_delivery':True,'files':files,'total_files':len(files),'total_bytes':sum(z['bytes'] for z in files),
 'local_command_monotonic_seconds_recorded':sum(z.get('inner_seconds',0) for z in ledger['commands']),
 'conservative_charged_command_seconds':ledger['conservative_charged_seconds'],'local_command_budget_seconds':45,
 'new_source_lines':645,'conservative_new_lines_max':645,'source_line_cap':650,
 'manuscript_full_reads':{'groups':3,'paths':3,'lines':388},'canonical_mutations':0,'source_record_credit':0,'proof_credit':0,
 'semantic_denominator_complete':False,'baseline_manual_source_objects_sha256':baseline['source_objects_sha256'],
 'baseline_inventory_source_objects_sha256':baseline['inventory_source_objects_sha256']}
dump('MANIFEST.json',manifest)
print(json.dumps({'passed':True,'manifest_sha256':sha((C/'MANIFEST.json').read_bytes()),'files':len(files),
 'bytes':manifest['total_bytes'],'segments':len(checks),'new_source_lines':645,'conservative_seconds':ledger['conservative_charged_seconds']},indent=2))
