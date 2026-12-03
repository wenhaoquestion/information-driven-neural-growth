#!/usr/bin/env python3
"""Source-only independent intake. Never imports scientific code or edits registry."""
import ast
import copy
import difflib
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

START = time.monotonic()
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
FORMAL = ROOT / 'formal_verification_20261011'
CTL = ROOT / 'research/continuous_20261012'
R1 = ROOT / 'theory_line_20261011/round4/cost_contract_r1_review'
CHECKED = ROOT / 'theory_line_20261011/round4/adapter_cost_review'
FINAL = ROOT / 'experiment_line_20261011/round4/adapter'
DELTA = FORMAL / 'round4/source_deltas/cost_contract_r1_20261013_v1'

def read(p):
    return json.loads(p.read_text())

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def relative(p):
    return str(p.relative_to(ROOT))

def binding(p):
    return {'path': relative(p), 'sha256': sha(p), 'bytes': p.stat().st_size}

def write(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

control = read(CTL / 'CONTROL.json')
assert control['mode'] == 'active'
assert not any((CTL / n).exists() for n in ['STOP', 'STOP.json'])
assert next(w for w in control['workers'] if w['role'] == 'formal')['thread_id'] == '01a1343d-d22e-7ac1-82ff-2bb0b2f3f809'
handoff = FORMAL / 'round4/CORPUS_RECOVERY_HANDOFF_20261013.json'
assert sha(handoff) == '2fd12b42bb3a6b285d35dee76d9ec2a4e2778903b5d22d21cf7b6fa711bf4341'
assert read(handoff)['ownership_relinquished']
regpath = FORMAL / 'audit/claim_registry.json'
reg_hash = sha(regpath)
registry = read(regpath)
assert len(registry['claims']) == 224

manifest_checks = []
for path, expected in [
    (R1 / 'MANIFEST_R1.json', '88889f6fdeebbf72c403d983282a9b85711199a5142d28271b37a981eea1daf9'),
    (CHECKED / 'MANIFEST_v1.json', '0be2d6df5575fe8c9ee73690ca67ab45ce00979558e0bc0fe7ea2e4372c40908'),
    (DELTA / 'MANIFEST.json', '677173b1a41e05825dbb0acbc8e2b0f30248b777ab94f9e69a71e71ef379a69c'),
]:
    assert sha(path) == expected
    manifest = read(path)
    members = manifest['files']
    rows = []
    if isinstance(members, dict):
        pairs = [(path.parent / rel, h) for rel, h in members.items()]
    else:
        pairs = [(FORMAL / row['path'], row['sha256']) for row in members]
    for p, h in pairs:
        row = dict(binding(p), expected_sha256=h, matches=(sha(p) == h))
        assert row['matches']
        rows.append(row)
    manifest_checks.append(dict(binding(path), all_members_match=True, members=rows,
                                file_count=len(rows), bound_bytes=sum(r['bytes'] for r in rows)))

r1source = R1 / 'FORMAL_SOURCE_DELTA_R1.md'
checkedsource = CHECKED / 'FORMAL_SOURCE_DELTA_v1.md'
assert sha(r1source) == '0faa3f6716ac0ac39d1cdae2d914a17ddc8fa36da6df8aa2b7d0e63d8b218acc'
assert sha(checkedsource) == '3db49f77656ab10bcc9cdcfb5612cd1f19dc1a63e2adfcae947f26a1469db64a'
r1records = read(DELTA / 'claims.json')['records']
for record in r1records:
    src = record['canonical_source']
    lines = r1source.read_text().splitlines(keepends=True)
    text = ''.join(lines[src['line_start']-1:src['line_end']])
    assert record['original_statement'] == text
    assert hashlib.sha256(text.encode()).hexdigest() == record['statement_sha256']
    assert record['status'] == 'unformalized_source_statement'
    assert record['lean']['declaration'] is None

# Final version detection is deliberately limited to source/metadata, not the
# adapter's large retained model/output payload.
base = read(FINAL / 'MANIFEST_E03_v1.json')
add = read(FINAL / 'MANIFEST_HB08_ADDENDUM.json')
final_bindings = []
for name in ['costs.py', 'numerics.py', 'engine.py', 'durability.py', 'OPERATION_MAP.md', 'RESOURCE_BOUNDS.md', 'FORMAL_SOURCE_INTERFACE.md']:
    p = FINAL / name
    assert sha(p) == base['files'][name]
    old = CHECKED / ('delta_01/' + name)
    if not old.exists():
        old = CHECKED / ('snapshot/' + name)
    final_bindings.append(dict(binding(p), base_manifest_match=True,
        accepted_cost_review_source=binding(old) if old.exists() else None,
        same_bytes_as_accepted_cost_review=sha(p) == sha(old) if old.exists() else None))
for name, expected in add['files'].items():
    assert sha(FINAL / name) == expected

patch_checks = []
for name, patchname in [('engine.py', 'HB08_ENGINE_DELTA.patch'), ('durability.py', 'HB08_DURABILITY_DELTA.patch')]:
    old = CHECKED / 'delta_01' / name
    new = FINAL / name
    actual = ''.join(difflib.unified_diff(old.read_text().splitlines(keepends=True), new.read_text().splitlines(keepends=True),
        fromfile=relative(old), tofile=relative(new)))
    assert actual == (FINAL / patchname).read_text()
    patch_checks.append(dict(binding(FINAL / patchname), exact_diff=True))

def numerical_calls(path):
    tree = ast.parse(path.read_text())
    result = {}
    # Qualify nested functions so source-order equality is not hidden by a
    # whole-file multiset; this is still a static observation, not path proof.
    def visit(node, prefix=''):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                visit(child, prefix + '.' + child.name)
            else:
                if isinstance(child, ast.Call) and isinstance(child.func, ast.Attribute) and isinstance(child.func.value, ast.Name) and child.func.value.id == 'num':
                    result.setdefault(prefix, []).append(ast.dump(child, include_attributes=False))
                visit(child, prefix)
    visit(tree)
    return result

old_calls = numerical_calls(CHECKED / 'delta_01/engine.py')
new_calls = numerical_calls(FINAL / 'engine.py')
assert old_calls == new_calls

lines = checkedsource.read_text().splitlines(keepends=True)
def occurrence(start, end, anchor):
    statement = ''.join(lines[start-1:end])
    return statement, dict(path=relative(checkedsource), line_start=start, line_end=end,
        sha256=sha(checkedsource), anchor=anchor)

specs = [
    dict(suffix='C1', span=(5,14), title='checked common and structural expressions',
        dependencies=['F10-round4-contract-C1', 'F10-round4-contract-C2', 'F10-round4-contract-R1-C1a', 'F10-round4-contract-R1-C2a'],
        hypotheses=[
            'Frozen d=36,c=6,N=3102,G=662,V=671,batch=128,constant schedule,120 epochs,checkpoint period5; valid positive integer widths and valid proposal dimensions in the bound cost source.',
            'Exactly24 full128-row minibatches and one30-row minibatch per epoch, with one epoch-entry preamble;25 checkpoint calls include epoch0.',
            'Declared arithmetic/scan/copy/metadata proxy and actual accepted delta operation map, including checked inputs/state/intermediates/reductions; no hardware-work or floating reassociation interpretation.',
            'Proposal1<=k<=min(c,d)=6; physical one-unit removal h>=2. The stated removal polynomial denotes copy_state(h,h-1), not the complete norm/admission/refit event.',
            'Tail-invariant reuse additionally requires nonnegative monotone valid-width charges, correct ledger/base reservation, and exactly the same actual widths in reservation, successful charge and extra-ledger increment.'
        ], conclusions=[
            'E(h)=963036h+800192;I(h)=872h+346412;Q(h)=64014h+149926;O(h)=64851h+151949;U=15575.',
            'S(h)=I(h)+120(E(h)+15575)+25Q(h)+O(h)=117230393h+102138551.',
            'Pg(h,k)=289030h+1885520+26k^2+84k; copy_state(h,h-1)=2450h-264 under valid dimensions.',
            'Finite-sum partition and expression substitution must preserve the defined operation map; no replacement of floating reductions or proof that proxy conventions equal hardware work.',
            'Old conditional reservation result may be reused only under all original hypotheses plus matching actual-width charge/reservation/extra accounting. Initial snapshot mismatch is historical and repaired only in the accepted bound delta.'
        ]),
    dict(suffix='C2', span=(15,28), title='complete cohort envelopes',
        dependencies=['F10-round4-checked-cost-C1', 'F10-round4-contract-C2'],
        hypotheses=[
            'Exact frozen main shape, constant120-epoch schedule,period5, q=1 screening, all screened widths<=48; candidate starts8 with at most three grow4 events and one-unit deletion, hence candidate and matched scratch widths<=20.',
            'Successful per-call charges obey the checked functions and accepted bound operation map; complete mandatory epochs,checkpoint0/5/.../120,and selected output are charged.',
            'Screened event reserves cached ranking plus full fallback, at most four structural alternatives, and the stated 10-epoch/5-edit/6-gate/two-survivor branch envelope.',
            'Exactly four screened, four capped candidate and four selected-width-matched scratch fits; no retries or additional fits; incomplete calls are handled conservatively, not relabeled as successful whole-cohort work.',
            'Candidate cap=floor(115*S(16)/100) is prospective operational policy; it does not imply the selected-width scientific ratio or quality conditions.',
            'All-unit endpoints use2<=h<=20,one shared continuation numerical clone,all h physical deletions,two shared streams,and fixed immediate/recovered CE endpoints with bookkeeping; selected-state journal loading is not an extra numerical clone.',
            'Exactly eight candidate/scratch utility models; complete failure-free cohort is required, but favorable feasibility is not. Any extra numerical clone/branch/fit requires a changed bound.'
        ], conclusions=[
            'Screened block=10E(48)+5copy_bound(48)+Pg(48,5)+Rc(48,48)+Rf(48,48)+6L(48)+Fs([48,48])+Ss(4)+T(48)=1242166913.',
            'Screened fit bound I(8)+120U+24 blocks+25Q(48)+O(48)=29898058047.',
            'Candidate cap=2274498564;scratch S(20)=2446746411;four of each of the three arms give138477212088.',
            'Utility(h)=2054384h^2+1832495h+1778845 for all valid h>=2 under the specified endpoints/call map.',
            'Positive coefficients give Utility(h)<=860182345 for2<=h<=20; eight models<=6881458760.',
            'Branch cardinalities, expansion and monotonicity remain proof obligations; these envelopes imply neither useful units, empirical success,wall time,storage bounds,numerical failure recovery nor whole-program correctness.'
        ])
]
template = next(c for c in registry['claims'] if c['id'] == 'F10-round4-contract-C1')
newrecords = []
for spec in specs:
    stable = 'R04-E03-COST-T01-' + spec['suffix']
    statement, source = occurrence(*spec['span'], stable)
    c = copy.deepcopy(template)
    c.update(id='F10-round4-checked-cost-' + spec['suffix'], source_stable_id=stable,
        title=stable + ' — ' + spec['title'], kind='conditional_versioned_cost_obligation',
        original_statement=statement, statement_sha256=hashlib.sha256(statement.encode()).hexdigest(),
        canonical_source=source, source_occurrences=[dict(source, mapping='exact_full_source_section')],
        definitions={'status':'accepted_frozen_context_read','shared_preamble':''.join(lines[:4]),
            'source_paths':[relative(CHECKED / p) for p in ['FORMAL_SOURCE_DELTA_v1.md','delta_01/costs.py','delta_01/engine.py','delta_01/numerics.py','delta_01/OPERATION_MAP.md','COST_MAPPING_REVIEW.md','FINAL_DELTA_CAP_RECHECK.md','COST_DISPOSITION_v1.md']]},
        hypotheses={'status':'full_conditional_domain_recorded','items':spec['hypotheses']},
        conclusion={'status':'exact_frozen_original_with_full_conjunction','text':statement,'all_conjuncts':spec['conclusions']},
        quantifier_order={'status':'source_reviewed_signature_pending','text':'For every valid integer shape/width/branch object in the explicitly fixed main-shape domain satisfying the complete operation-map assumptions; no assertion over arbitrary numerical programs or empirical paths.'},
        dependencies={'status':'source_reviewed_kernel_pending','claim_ids':spec['dependencies'],'source_labels':[stable],'unresolved_labels':[],
            'required_model_bridges':spec['hypotheses']},
        source_proof={'path':relative(CHECKED / 'COST_DISPOSITION_v1.md'),'sha256':sha(CHECKED / 'COST_DISPOSITION_v1.md'),
            'mathematical_status':'independent_source_scalar_review_accepted_conditional','kernel_status':'pending'},
        provenance_status='HB08_accepted_historical_cost_delta_only',status='unformalized_source_statement',
        lean={'module':None,'declaration':None,'compilation_status':'not_attempted','axiom_status':'not_audited','transitive_axioms':None},
        fidelity={'status':'independent_source_scope_reviewed_formal_fidelity_pending','reviewer':'recovery_F06/source_delta_review','findings':spec['conclusions']},
        paper={'section':None,'label':None,'status':'unmapped'},
        blocker='Original conditional sum/branch/model-map obligations remain kernel pending. Later final engine/durability are outside HB08 cost acceptance and need the separate affected-source disposition.',
        supersedes=[],superseded_by=[],refines=['F10-round4-contract-C1'] if spec['suffix']=='C1' else [],
        notes=['Preserve all old cost versions,failures and original C1-C3 obligations unchanged.','No formal completion credit,scalar rerun,software acceptance or resource clearance is created.','Do not promote the static unchanged num.* AST observation into successful-call reachability or filesystem correctness.'],
        registry_delta=relative(OUT / 'PROPOSED_RECORDS.json'),
        dedup_review={'status':'independent_224_record_review','finding':'New checked-cost source version introduces changed coefficients and/or complete cohort branch envelope. Two source records only; tail and selected-width reuse create no additional top-level theorem.'})
    newrecords.append(c)

reuse_text, reuse_source = occurrence(29,41,'Versioned reuse of the selected-width condition')
reuse = [
    {'target_claim_id':'F10-round4-contract-C2','source_occurrence':dict(occurrence(13,13,'conditional-tail-reuse')[1],mapping='versioned_conditional_reuse_not_identical_formula'),
     'text':occurrence(13,13,'conditional-tail-reuse')[0], 'new_record':False, 'status_change':False,
     'required_condition':'Use every original nonnegativity/monotonicity/ledger/reservation assumption and same actual widths in reservation,successful charge and extra increment.'},
    {'target_claim_id':'F10-round4-contract-C3','source_occurrence':dict(reuse_source,mapping='versioned_coefficient_instantiation_not_identical_formula'),
     'text':reuse_text,'new_record':False,'status_change':False,
     'coefficients':{'S_h':117230393,'S_constant':102138551,'O_h':64851,'O_constant':151949,
         'positive_denominator':13475010095,'subtracted_numerator_constant':11730738465},
     'required_condition':'Integer completed pre-output T and permitted positive integer h,S(h)>0; fixed scalar path. Preserve original source/coefficients and ratio-of-cohort-means policy. No checkpoint-selection manipulation.'}
]
for term in ['R04-E02-R1-THEORY-C1a','R04-E02-R1-THEORY-C2a','R04-E03-COST-T01-C1','R04-E03-COST-T01-C2','117230393','2054384']:
    assert not any(term in json.dumps(c) for c in registry['claims'])
for c in r1records + newrecords:
    assert c['id'] not in {r['id'] for r in registry['claims']}

assert 115*117230393 - 100*64851 == 13475010095
assert 115*102138551 - 100*151949 == 11730738465
assert 4*(29898058047+2274498564+2446746411) == 138477212088
assert 2054384*20**2+1832495*20+1778845 == 860182345
assert 8*860182345 == 6881458760
assert 872+120*963036+25*64014+64851 == 117230393
assert 346412+120*(800192+15575)+25*149926+151949 == 102138551

write('PROPOSED_RECORDS.json', {'schema_version':1,'canonical_mutation':False,
    'baseline_registry':binding(regpath),'new_source_records':4,'kernel_completion_credit':0,
    'expected_after_all_four':228,'r1_records_exact_existing_package':r1records,
    'checked_cost_records':newrecords,'versioned_reuse_updates':reuse,
    'application_order':['Apply original two R1 records unchanged after owner checks.','Freeze accepted checked-cost source version and apply exactly C1/C2 as source-only obligations.','Append version-qualified reuse evidence to existing C2/C3 without replacing their original statements or adding records.'],
    'later_code_acceptance_inferred':False})

evidence_paths = [handoff, CTL/'CONTROL.json', CTL/'COLLABORATION_PROTOCOL_EN.md', CTL/'AUTHORIZATION.md',
    CTL/'reviews/HB07_R1_THEORY_FINAL_INTAKE.json',CTL/'reviews/HB08_COST_PACKAGE_INTAKE.json',
    CTL/'reviews/HB08_CHECKED_COST_POLICY_EN.md',R1/'FORMAL_SOURCE_DELTA_R1.md',CHECKED/'FORMAL_SOURCE_DELTA_v1.md',
    DELTA/'claims.json',DELTA/'MANIFEST.json',FINAL/'MANIFEST_E03_v1.json',FINAL/'MANIFEST_HB08_ADDENDUM.json',
    FINAL/'HB08_FINAL_BINDING.md',CTL/'status/theory.json',CTL/'status/experiments.json']
for p in evidence_paths:
    dest = OUT/'frozen_inputs'/relative(p)
    dest.parent.mkdir(parents=True, exist_ok=True)
    content = p.read_bytes()
    if dest.exists():
        assert dest.read_bytes()==content
    else:
        dest.write_bytes(content)

report = {'schema_version':1,'review_id':'R04-F06-SOURCE-DELTA-REVIEW-v1',
    'created_utc':datetime.now(timezone.utc).isoformat(),'reviewer':'/root/source_delta_review',
    'recommendation':'ACCEPT_SOURCE_ONLY_R1_TWO_RECORDS_AND_HISTORICAL_CHECKED_COST_TWO_RECORDS_WITH_VERSIONED_REUSE',
    'canonical_mutation':False,'proof_credit':0,'semantic_denominator_complete':False,
    'scope':'Independent source/hash/statement/dedup review only; no compiler, numerical/scalar diagnostic replay,model/data read or final-program acceptance.',
    'control':{'mode':control['mode'],'STOP_absent':True,'formal_owner':'01a1343d-d22e-7ac1-82ff-2bb0b2f3f809','old_corpus_relinquished':True},
    'baseline':{'registry':binding(regpath),'records':224,'full_original_proofs':30,'checked_refutations':1,'unfinished':193,'scoped_declarations':993},
    'manifest_checks':manifest_checks,'source_identity':[binding(r1source),binding(checkedsource)],
    'coordinator_disposition':{
        'R1':'HB07_R1_THEORY_FINAL_INTAKE accepts completed final R1 source correction; corroborates HB06 implementation-only decision; no real-data fit clearance.',
        'checked':'HB08_COST_PACKAGE_INTAKE accepts conditional_operation_map_and_bound_delta_only; live_later_sources_accepted=false.',
        'policy':'HB08 prospective checked cost policy adopts main-shape fixed16 reference and .15/1.15 caps only subject to final exact binding; scientific criteria and synthetic limits unchanged.',
        'references':[binding(CTL/'reviews'/n) for n in ['HB07_R1_THEORY_FINAL_INTAKE.json','HB08_COST_PACKAGE_INTAKE.json','HB08_CHECKED_COST_POLICY_EN.md']]},
    'dedup':{'R1_new':2,'checked_new':2,'selected_width_reuse_new':0,'tail_invariant_reuse_new':0,'existing_records_preserved':224,
        'expected_after_R1_only':226,'expected_after_both_packages':228,'completion_count_change':0,
        'finding':'No exact IDs or new coefficient signatures occur in registry224. R1 refines C1/C2; checked C1 is a new cost version; checked C2 is full cohort/utility envelope. Original C1-C3 and floating-interface R1 are retained, not superseded.'},
    'final_adapter_boundary':{'base_manifest':binding(FINAL/'MANIFEST_E03_v1.json'),'addendum':binding(FINAL/'MANIFEST_HB08_ADDENDUM.json'),
        'base_payloads_not_rehashed':True,'selected_text_members_checked':final_bindings,'all_addendum_members_match':True,
        'exact_retained_patches':patch_checks,'num_call_AST_by_qualified_function_equal':True,
        'num_call_AST_scope':'Read-only static equality of ordered num.* call expressions by qualified function. This cannot establish dynamic call cardinality, runtime guards,all accepted inputs or full-program correctness.',
        'later_engine_changes':'Enrolled fixture/scratch prerequisites,stage metadata,ledger reconciliation,secondary-exception handling.',
        'later_durability_changes':'Fresh per-exclusive-operation size snapshot,own atomic write accounting and invalidation on failure. Journal/filesystem assumptions and IO guarantees are separately reviewed.',
        'later_source_review_state':read(CTL/'status/theory.json').get('state'),
        'separate_review_directory':'theory_line_20261011/round4/adapter_final_delta_review',
        'current_final_acceptance':'NOT established by this source-only review or the historical HB08 cost intake.',
        'complete_three_arm_plus_utility_verified':base.get('complete_three_arm_plus_utility_end_to_end_passed')},
    'proposed_records':binding(OUT/'PROPOSED_RECORDS.json'),
    'evidence':[binding(p) for p in evidence_paths],
    'next_action':'Sole formal owner may apply two existing R1 records and freeze/register two historically accepted checked-cost obligations with the attached exact scope. Obtain separate final-delta disposition before attaching final-program applicability. All remain unformalized.',
    'resources':{'compiler_workers':0,'scientific_code_imports':0,'training_runs':0,'diagnostic_replays':0,
        'hash_ast_authoring_wall_seconds':time.monotonic()-START,'resource_note':'This is source metadata overhead, not fitting proxy work; earlier reading/authoring overhead was not exhaustively metered.'}}
assert sha(regpath)==reg_hash
assert read(CTL/'CONTROL.json')['mode']=='active' and not any((CTL/n).exists() for n in ['STOP','STOP.json'])
write('SOURCE_DELTA_REVIEW.json',report)
print(json.dumps({'review':binding(OUT/'SOURCE_DELTA_REVIEW.json'),'proposed':binding(OUT/'PROPOSED_RECORDS.json'),
    'accepted_manifest_members':[x['file_count'] for x in manifest_checks],'registry_unchanged':True,'new_records_proposed':4,'proof_credit':0}))
