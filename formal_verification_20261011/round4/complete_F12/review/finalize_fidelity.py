"""Independent review evidence binding; no Lean/checker/study execution."""
from pathlib import Path
import json
import hashlib
import re
import time

START=time.monotonic()
V=Path(__file__).resolve().parent
W=V.parent
B=W.parents[1]
R=B.parent
D=R/'research/continuous_20261012'
assert json.loads((D/'CONTROL.json').read_text())['mode']=='active'
assert not (D/'STOP').exists() and not (D/'STOP.json').exists()
def read(p):return json.loads(p.read_text())
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):return {'path':str(p.relative_to(R)),'sha256':hashfile(p),'bytes':p.stat().st_size}
def save(n,j):(V/n).write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')

original=read(W/'ORIGINAL_RECORD.json')
pre=read(W/'PRE_VERIFICATION_CLAUSE_MAP.json')
prelim=read(V/'PRELIMINARY_MODEL_REVIEW.json')
strict=read(W/'STRICT_AUDIT.json')
actual=read(W/'ACTUAL_DECLARATIONS.json')
theorems=read(W/'VERIFIED_THEOREMS.json')
defs=read(W/'AUDITED_DEFINITIONS.json')
direct=read(W/'DIRECT_DEPENDENCIES.json')
accepted=read(B/'technical/verified_declarations.json')
registry=read(B/'audit/claim_registry.json')
before=read(W/'BEFORE.json')
dg1=next(z for z in registry['claims'] if z['id']=='F09-round4-DG1')
assert dg1['status']=='kernel_checked_faithful'
assert strict['passed'] and strict['new_theorems']==70 and strict['definitions_not_theorem_credit']==23
assert strict['generated_structure_support_not_theorem_credit']==0
assert len(actual)==93 and len(theorems)==70 and len(defs)==23
names=[z['declaration'] for z in actual]
assert len(set(names))==93
amap={z['declaration']:z for z in actual}
tmap={z['declaration']:z for z in theorems}
dmap={z['declaration']:z for z in defs}
assert set(tmap).isdisjoint(dmap) and set(tmap)|set(dmap)==set(names)
assert all(amap[n]['value'] is None for n in tmap)
assert all(amap[n]['value'] is not None for n in dmap)
assert {z['declaration']:z['dependencies'] for z in direct}=={z['declaration']:z['dependencies'] for z in actual}
for z in theorems+defs:
    assert z['statement']==amap[z['declaration']]['actual_type']==z['elaborated_type_output']
    assert z['compilation_status']=='passed' and z['axiom_audit']=='passed'
    assert hashfile(B/z['source'])==z['source_sha256']
for z in strict['sources']:
    assert hashfile(B/z['path'])==z['sha256']
    if z['path'].startswith('lean/Project/'):
        assert prelim['reviewed_source_hashes'][str((B/z['path']).relative_to(R))]==z['sha256']
for z in strict['evidence']:assert hashfile(W/z['path'])==z['sha256']

rawlog=(W/'runs/root-axioms/stdout.log').read_text()
axiom_rows={}
for name,raw in re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]",rawlog):
    ax=[re.sub(r'\.\{[^}]*\}','',v.strip()) for v in raw.split(',') if v.strip()]
    assert name not in axiom_rows
    axiom_rows[name]=sorted(ax)
for name in re.findall(r"'([^']+)' does not depend on any axioms",rawlog):
    assert name not in axiom_rows
    axiom_rows[name]=[]
assert set(axiom_rows)==set(names)
allowed={'propext','Classical.choice','Quot.sound'}
assert set(a for axes in axiom_rows.values() for a in axes)==allowed
for z in theorems+defs:assert sorted(z['axioms'])==axiom_rows[z['declaration']]
assert not any(a.startswith(('sorryAx','Lean.ofReduceBool')) for axes in axiom_rows.values() for a in axes)

all_deps={d for z in actual for d in z['dependencies']}
old_f11=read(B/'round4/complete_F11/VERIFIED_THEOREMS.json')
necessary=[z for z in old_f11 if z['declaration'] in all_deps]
assert len(necessary)==8
accepted_by_name={z['declaration']:z for z in accepted}
assert len(accepted)==1235
for z in necessary:
    assert z['declaration'] in dg1['lean']['declaration']
    old=accepted_by_name[z['declaration']]
    assert old['statement']==z['statement'] and old['source_sha256']==z['source_sha256']
    assert hashfile(B/z['source'])==z['source_sha256']
    assert set(z['axioms'])<=allowed
f11actual={z['declaration']:z for z in read(B/'round4/complete_F11/ACTUAL_DECLARATIONS.json')}
for z in necessary:assert f11actual[z['declaration']]['actual_type']==z['statement']
dependency_refs=[{k:z[k] for k in ['declaration','module','source','line','source_sha256','statement','axioms','type_log','exact_export']} for z in necessary]
for z in dependency_refs:
    z['accepted_original_claim']='F09-round4-DG1'
    z['directly_referenced_by']=[a['declaration'] for a in actual if z['declaration'] in a['dependencies']]

assert original['id']==pre['original']=='F09-round4-DG2'
assert original['statement_sha256']==pre['statement_sha256']=='564292d13bf09c42a7ddf81e31834c04e9e4bf0fbe0be775bd4d38b654ee676e'
assert hashlib.sha256(original['original_statement'].encode()).hexdigest()==original['statement_sha256']
source=original['canonical_source'];proof=original['source_proof']
for z in [source,proof]:assert hashfile(R/z['path'])==z['sha256']
raw=''.join((R/source['path']).read_text().splitlines(keepends=True)[source['line_start']-1:source['line_end']])
assert raw==original['original_statement']
raw=''.join((R/proof['path']).read_text().splitlines(keepends=True)[proof['line_start']-1:proof['line_end']])
assert raw==proof['verbatim_section'] and hashlib.sha256(raw.encode()).hexdigest()==proof['passage_sha256']
ledger=read(W/'SOURCE_READ_LEDGER.json')
assert ledger['new_root_unique_lines']==199
assert read(W/'corpus/LINE_ACCOUNTING.json')['primary_total']==645
for z in ledger['source_code_reads']:assert hashfile(R/z['path'])==z['sha256']
for z in before['canonical']:
    if z['path'].endswith(('audit/claim_registry.json','technical/verified_declarations.json')):
        assert hashfile(R/z['path'])==z['sha256']

receipts=[]
for z in strict['evidence']:
    if z['path'].endswith('/RECEIPT.json'):
        receipt=read(W/z['path'])
        assert receipt['returncode']==0 and receipt['success'] and receipt['process_reaped'] and receipt['group_absent']
        assert '-DwarningAsError=true' in receipt['command']
        receipts.append({'binding':ref(W/z['path']),'success':True,'process_reaped':True,'group_absent':True,'command':receipt['command'],'elapsed_seconds':receipt['elapsed_seconds']})
assert len(receipts)==6

def group(ns,*short):return ['Project.'+ns+'.'+x for x in short]
clause_groups={
 'physical_model':group('StableIdDeletion','physicalDelete_incoming','physicalDelete_outgoing','physicalDelete_bias','physicalDelete_clock','physicalDelete_metadata','survivor_strict_order','every_other_position_survives'),
 'stable_id':group('StableIdDeletion','survivor_ne_removed','survivor_ids_injective','removed_id_absent','survivor_ids_exact','locateId_spec','locateId_unique','locateId_of_position','locateId_rowTranslate','deleteById_of_position','deleteById_removed_absent','deleteById_survivor_alignment'),
 'validity':group('StableIdDeletion','physicalDelete_variance','physicalDelete_ages','physicalDelete_natural_valid','physicalDelete_source_valid','deleteById_natural_valid','deleteById_source_valid')+group('DeletionSource','branch_natural_valid','branch_source_valid','branch_metadata'),
 'delete_translate':group('StableIdDeletion','physicalDelete_rowTranslate','deleteById_rowTranslate'),
 'branches':group('DeletionEndpoints','fullContinuation_translate','recoveredBranch_translate','recoveredById_translate')+group('DeletionSource','branch_metadata'),
 'row_endpoints':group('DeletionEndpoints','evaluation_size_positive','rowCE_translate','deleted_rowCE_translate','continued_rowCE_translate','recovered_rowCE_translate','four_row_endpoints','deletedById_rowCE_translate','recoveredById_rowCE_translate','four_stableId_row_endpoints'),
 'vectors_means':group('DeletionEndpoints','meanCE_eq_rowMean','meanCE_translate','immediateRows_translate','recoveredRows_translate','immediateMeans_translate','recoveredMeans_translate','immediateMean_correct_reference','recoveredMean_correct_reference','stableImmediateRows_translate','stableRecoveredRows_translate','stableImmediateMeans_translate','stableRecoveredMeans_translate','stableImmediateMean_correct_reference','stableRecoveredMean_correct_reference')+group('DeletionSource','four_endpoint_means','all_id_effects'),
 'protocol_domain':group('DeletionSource','development_batch_count','development_recovery_steps','fixture_recovery_steps','development_batch_starts','fixture_batch_starts','development_batches_nonempty','development_batches_bounded','development_last_batch','branch_step_domain','branch_next_steps_admitted','dg2_finite_natural','dg2_finite_source','dg2_two_epoch_endpoint')}
assert set(clause_groups)=={z['id'] for z in pre['clauses']}
assert set(x for g in clause_groups.values() for x in g)==set(tmap)
clauses=[]
for p in pre['clauses']:
    finding=next(z['finding'] for z in prelim['clause_map'] if z['id']==p['id'])
    clauses.append({'id':p['id'],'original_obligation':p['obligation'],'full_fidelity_pass':True,
                    'finding':finding,'declarations':clause_groups[p['id']],
                    'actual_type_evidence':'round4/complete_F12/ACTUAL_DECLARATIONS.json'})

new_names=list(tmap)
dep_names=[z['declaration'] for z in necessary]
complete=new_names+dep_names
assert len(complete)==len(set(complete))==78
checks={'passed':True,'raw_axiom_log_rows':len(axiom_rows),'no_axiom_rows':sum(not x for x in axiom_rows.values()),
        'actual_type_rows':93,'authored_new_theorems':70,'definition_rows_excluded_from_theorem_credit':23,
        'generated_structure_rows':0,'new_theorems_covered_by_eight_clause_map':70,
        'necessary_accepted_DG1_theorems':8,'complete_group_size':78,'all_direct_dependencies_match_exports':True,
        'all_reviewed_Lean_hashes_match_final_strict_audit':True,'strict_evidence_hashes_match':True,
        'all_six_strict_receipts_successful_reaped':True,'accepted_DG1_membership_and_types_match':True,
        'source_statement_exact_raw_match':True,'source_proof_exact_raw_match':True,
        'old_canonical_registry_and1235_export_rows_unchanged_at_review':True,
        'only_axioms':sorted(allowed),'new_corpus_source_lines':0,'whole_F12_source_unique_lines':844}
save('EXPORT_FIDELITY_CHECKS.json',checks)

report={'schema':'F12-DG2-independent-full-fidelity-v1','claim_id':'F09-round4-DG2',
 'reviewer':{'agent':'/root/corpus_f11','independent_of_all_Lean_authorship':True,'role':'semantic/source-model and actual-export reviewer'},
 'full_original_pass':True,'recommendation':'Full original DG2 fidelity passes; permit the separately authorized single scoped fresh replay. Promote DG2 only after fresh/runtime/canonical integration gates pass.',
 'fresh_replay_observed_by_this_review':False,'original_credit_granted_by_this_review':0,
 'required_remaining_gates':['One authorized scoped fresh replay succeeds with guard/runtime evidence.','Root canonical integration and independent post-integration review preserve all unaffected originals, prior exports and historical semantic prefixes.'],
 'original_statement':original['original_statement'],'statement_sha256':original['statement_sha256'],
 'original_record_binding':ref(W/'ORIGINAL_RECORD.json'),
 'original_source_bindings':[source,{k:proof[k] for k in ['path','sha256','line_start','line_end','passage_sha256']}],
 'pre_verification_clause_map_binding':ref(W/'PRE_VERIFICATION_CLAUSE_MAP.json'),
 'reviewed_source_hashes':strict['sources']+[{'path':'lean/Project/GaugeTranslationSource.lean','sha256':hashfile(B/'lean/Project/GaugeTranslationSource.lean')}],
 'source_model_bridge_binding':ref(W/'SOURCE_MODEL_BRIDGE.md'),
 'source_code_read_scope':{'frozen_ledger':ref(W/'SOURCE_READ_LEDGER.json'),'reread_already_charged_root_lines':199,
   'new_unique_corpus_lines':0,'whole_F12_current_unique_lines':844,'full_files_not_claimed':True,
   'accepted_DG1_source_context_reused':True,'source_execution_or_data_reads':False},
 'clause_map':clauses,
 'source_conventions':[
  'SourceState wraps the accepted actual six-class tanh/softmax-CE model. Fin d plus Unit incoming represents independent W and hidden bias; outgoing V and output bias remain separate.',
  'Physical slicing pulls whole parameter/first-moment/second-moment/age Coordinates. IDs and birth markers survive in increasing original order; output bias,clock,nextId are unchanged.',
  'NaturalValid ID injectivity makes the original-ID locator unique. IDs are not renumbered, deletions are not sequential, and deleted moments are not reset.',
  'Each full/deleted/translated branch is independently iterated from its own immutable initial state using the same prescribed SourceBatch stream. No trajectory assumes its own desired translation conclusion.',
  'The selected reference and one common full continuation are distinct. Immediate effects subtract selected CE; recovered effects subtract that common continued full CE.',
  'A fixed finite nonempty evaluation batch is built into SourceBatch. Complete function equalities range over every original ID and every evaluation row, then the means.',
  'Natural horizons are unrestricted finite K; literal source int64 validity uses initial clock+K<=2^63-1 at every prefix. Metadata bounds and next-step admission survive every deletion. No born<=clock premise is introduced.',
  'The accepted ordinary coordinate-age Adam model includes all-four-block clipping and source constants; no zero-sum condition on Adam updates is assumed.',
  'The two-epoch3102/128 protocol is50 updates, with a final30-row minibatch; the two-row fixture is2. Abstract invariance quantifies over any prescribed actual batches; no dataset, permutation realization or numerical run is needed.',
  'The source correspondence retains independent unaliased storage and exact-real finite-array scope. It is not a float64/runtime refinement, arbitrary-alias safety, reachability, selector invariance, equal-work, utility, cross-ID equality or immediate-equals-recovered claim.'],
 'existing_dependency_refs':dependency_refs,
 'accepted_prerequisite_claims':[{'claim_id':'F09-round4-DG1','status':'kernel_checked_faithful','selected_theorems':dep_names}],
 'existing_dependency_evidence':[ref(B/'technical/verified_declarations.json'),ref(B/'audit/claim_registry.json'),
   ref(B/'round4/complete_F11/ACTUAL_DECLARATIONS.json'),ref(B/'round4/complete_F11/review/FINAL_FIDELITY.json'),
   ref(D/'reviews/F11_COORDINATOR_ACCEPTANCE.json'),ref(B/'round4/complete_F11/DELTA/MANIFEST.json')],
 'accepted_registry_binding':{'before_snapshot':ref(W/'BEFORE.json'),'accepted_decl_count':1235,
   'existing_selected_theorems':8,'new_theorems_not_originals':70},
 'axiomset':sorted(allowed),'axiom_audit':{'status':'passed','raw_log':ref(W/'runs/root-axioms/stdout.log'),
   'public_rows_checked':93,'no_axiom_rows':7,'forbidden_or_unexpected_axioms':[],'only_standard_axioms':True},
 'export_bindings':[ref(W/n) for n in ['STRICT_AUDIT.json','ACTUAL_DECLARATIONS.json','VERIFIED_THEOREMS.json','AUDITED_DEFINITIONS.json','DIRECT_DEPENDENCIES.json']],
 'strict_receipts':receipts,'findings':{'blocking_findings':[],'all_original_clauses_preserved':True,
   'definitions_and_abbreviations_are_model_support_only':True,'generated_private_proof_helpers_not_authored_theorem_credit':True,
   'no_extra_hypotheses':True,'full_source_statement_not_surrogate_only':True},
 'claims':{'F09-round4-DG2':{'full_original_pass':True,'complete_declaration_group':complete,
   'new_authored_theorem_group':new_names,'selected_existing_dependency_group':dep_names,'group_size':78,
   'new_authored_theorems':70,'inherited_declarations':8,'definition_support_rows':23,'generated_structure_support_rows':0,
   'statement_sha256':original['statement_sha256'],'full_scope_preserved':True,'no_extra_hypotheses':True,
   'original_credit_after_remaining_gates':1,'DG1_additional_credit':0,'DG3_credit':0,'DG4_credit':0}},
 'preliminary_review_preserved':ref(V/'PRELIMINARY_MODEL_REVIEW.json'),
 'export_fidelity_checks':ref(V/'EXPORT_FIDELITY_CHECKS.json')}

rl=read(V/'REVIEW_COMMAND_LEDGER.json')
rl['commands'].append({'label':'final_independent_fidelity_binding_and_report','conservative_seconds':2,'inner_seconds':time.monotonic()-START,'new_corpus_source_lines':0})
rl['conservative_charged_seconds']=sum(z['conservative_seconds'] for z in rl['commands'])
assert rl['conservative_charged_seconds']<=65
rl['remaining_command_seconds']=65-rl['conservative_charged_seconds']
save('REVIEW_COMMAND_LEDGER.json',rl)
report['command_budget']={'cap_seconds':65,'charged_seconds':rl['conservative_charged_seconds'],'remaining_seconds':rl['remaining_command_seconds'],
                          'compiler_checker_fresh_commands_executed_by_reviewer':0,'new_corpus_source_lines':0}
save('FINAL_FIDELITY.json',report)
members=[ref(V/n) for n in ['PRELIMINARY_MODEL_REVIEW.json','EXPORT_FIDELITY_CHECKS.json','FINAL_FIDELITY.json','REVIEW_COMMAND_LEDGER.json','finalize_fidelity.py']]
save('FIDELITY_MANIFEST.json',{'schema_version':1,'files':members,'total_bytes':sum(z['bytes'] for z in members),
                            'independent_full_original_pass':True,'canonical_mutations':0,'original_credit_granted':0})
print(json.dumps({'full_original_pass':True,'group_size':78,'new_theorems':70,'accepted_dependencies':8,
                  'final_review_sha256':hashfile(V/'FINAL_FIDELITY.json'),'manifest_sha256':hashfile(V/'FIDELITY_MANIFEST.json'),
                  'charged_seconds':rl['conservative_charged_seconds'],'remaining_seconds':rl['remaining_command_seconds']},indent=2))
