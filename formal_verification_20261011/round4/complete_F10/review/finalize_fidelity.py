#!/usr/bin/env python3
"""Metadata-only independent O3 review packaging; never invokes Lean or a checker."""
import time
START = time.monotonic()
import datetime, hashlib, json, re, sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
W = OUT.parent
ROOT = OUT.parents[3]
B = ROOT/'formal_verification_20261011'
LEDGER = OUT/'FIDELITY_COMMAND_LEDGER.jsonl'
prior = [json.loads(s) for s in LEDGER.read_text().splitlines()]
assert sum(r['elapsed_monotonic_seconds'] for r in prior) < 50
result = 'failed'

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text())
def write(p, x): p.write_text(json.dumps(x, ensure_ascii=False, indent=2)+'\n')
def binding(p): return {'path':str(p.relative_to(ROOT)), 'sha256':sha(p), 'bytes':p.stat().st_size}
def norm(s): return ' '.join(s.split())
def names(prefix, suffixes): return ['Project.'+prefix+'.'+s for s in suffixes.split()]

try:
    control_dir = ROOT/'research/continuous_20261012'
    control = read(control_dir/'CONTROL.json')
    assert control['mode']=='active'
    assert not any((control_dir/n).exists() for n in ('STOP','STOP.json','STOP.md'))
    audit = read(W/'STRICT_AUDIT.json')
    assert audit['passed'] and audit['new_theorems']==52 and audit['definitions_not_theorem_credit']==15
    strict_bindings=[]
    for row in audit['sources']:
        p=B/row['path']; assert sha(p)==row['sha256'], row
        strict_bindings.append(binding(p))
    receipts=[]
    for row in audit['evidence']:
        p=W/row['path']; assert sha(p)==row['sha256'],row
        strict_bindings.append(binding(p))
        if p.name=='RECEIPT.json':
            r=read(p)
            assert r['returncode']==0 and r['success'] and r['process_reaped'] and r['group_absent'],r
            assert r['elapsed_seconds']<=r['cap_seconds'],r
            receipts.append({**binding(p),'command':r['command'],'elapsed_seconds':r['elapsed_seconds'],
                             'cap_seconds':r['cap_seconds'],'returncode':r['returncode'],
                             'process_reaped':True,'group_absent':True})
    decls=read(W/'DECLARATIONS.json'); actual=read(W/'ACTUAL_DECLARATIONS.json')
    thms=read(W/'VERIFIED_THEOREMS.json'); defs=read(W/'AUDITED_DEFINITIONS.json')
    direct=read(W/'DIRECT_DEPENDENCIES.json')
    byname={d['declaration']:d for d in actual}
    dm={d['declaration']:d for d in decls}
    depmap={d['declaration']:d['dependencies'] for d in direct}
    assert len(dm)==len(decls)==len(byname)==len(actual)==67
    assert len(thms)==52 and len(defs)==15
    assert {d['declaration'] for d in thms+defs}==set(dm)==set(depmap)
    allowed={'propext','Classical.choice','Quot.sound'}
    raw=(W/'runs/root-axioms/stdout.log').read_text()
    parsed={}
    for name,aa in re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]",raw):
        parsed[name]={re.sub(r'\.\{[^}]*\}', '',a.strip()) for a in aa.split(',') if a.strip()}
    for name in re.findall(r"'([^']+)' does not depend on any axioms",raw): parsed[name]=set()
    assert set(parsed)==set(dm), (len(parsed),len(dm))
    for d in thms+defs:
        name=d['declaration']; a=byname[name]
        assert norm(d['statement'])==norm(a['actual_type'])==norm(d['elaborated_type_output']),name
        assert set(d['axioms'])==parsed[name] and set(d['axioms'])<=allowed,name
        assert d['compilation_status']=='passed' and d['axiom_audit']=='passed',name
        assert d['source_sha256']==dm[name]['source_sha256']==sha(B/d['source']),name
        assert set(depmap[name])==set(a['dependencies']),name
        if d['kind']=='def': assert a['value'],name
    assert all(d['kind'] in ('theorem','lemma') for d in thms)
    assert all(d['kind']=='def' for d in defs)

    old=read(B/'technical/verified_declarations.json')
    oldmap={d['declaration']:d for d in old}
    existing_names=(
      names('BirthWitnessGeometry','q₁_centered q₂_centered orthonormal zero_residual actual_moment input_moment basis_expansion')+
      names('BirthWitnessModel','old_state_logits old_raw_gradient_zero source_proposal_scale_one source_norm_floor_bounds')+
      names('BirthWitnessSpectral','gram_basis gram_projections gram_eigenvalues source_proposal_eq source_left_gram_eq source_positive_singular_values source_unique_top_direction')+
      names('OrthogonalBirthControl','birth_logits birth_rawGradient birth_norm rotate_projector rotate_linear_combinations normalized_fresh blockScore_epsilon_limit')+
      names('OrthogonalBirthRemainder','frame_rotate newborn_block_hessian_norm newborn_block_adam_remainder rotated_newborn_adam_remainder')+
      names('TanhSharpness','tanh_second_absolute_bound'))
    oldrefs=[]
    for name in existing_names:
        d=oldmap[name]
        assert d['source_sha256']==sha(B/d['source']),name
        assert d['axiom_audit']=='passed' and d['compilation_status']=='passed',name
        assert set(d['axioms'])<=allowed,name
        oldrefs.append({k:d[k] for k in ('declaration','module','source','source_sha256','statement','axioms','type_log')})
    registry=read(B/'audit/claim_registry.json')
    accepted=[]
    for d in registry['claims']:
        if d['id'] in ('F09-round4-B3','F09-round4-O1','F09-round4-O2'):
            assert d['status']=='kernel_checked_faithful',d['id']
            accepted.append({'id':d['id'],'status':d['status'],'fidelity_status':d['fidelity']['status']})
    assert len(accepted)==3
    original=read(W/'ORIGINAL_RECORD.json')
    canonical=original['canonical_source']; p=ROOT/canonical['path']
    assert sha(p)==canonical['sha256']
    span=''.join(p.read_text().splitlines(keepends=True)[canonical['line_start']-1:canonical['line_end']])
    assert span==original['original_statement']
    assert hashlib.sha256(span.encode()).hexdigest()==original['statement_sha256']
    proof=original['source_proof']; assert sha(ROOT/proof['path'])==proof['sha256']
    for sec in proof['sections']:
        text=''.join((ROOT/proof['path']).read_text().splitlines(keepends=True)[sec['line_start']-1:sec['line_end']])
        assert text==sec['verbatim']

    G='OrientationWitnessGeometry'; M='OrientationWitnessModel'; H='OrientationWitnessBounds'
    clause_groups=[
        names(M,'initial_coordinates initial_extends_old initial_variance initial_logits initial_rawGradient'),
        names(G,'frame_D orthogonal_Q rotation_determinant frame_rotated')+names(H,'same_projector same_span same_unit_scale source_svd_directions'),
        names(G,'g_eq actual_incoming_D actual_incoming_rotated gRot_rotate gRot_eq gradient_squaredNorm')+names(M,'newGradient_eq initial_rawGradient actual_gradient_norm source_floor_factor_one clipping_inactive')+names(H,'complete_norms complete_norms_below_five'),
        names(M,'after_full_state after_incoming after_outgoing after_bias fresh_zero_step after_old_coordinate_states after_ages_and_clock positive_denominators complete_step_loss'),
        names(G,'score_D score_rotated score_strict score_zero score_limits'),
        names(G,'score_gap_lower epsilon_score_gap phi_square_le_one phi_norm_bounds')+names(H,'update_norms'),
        names(H,'curvature_bound actual_hessian_bound initial_loss actual_remainder combined_remainder_strict'),
        names(H,'frozen_loss_gap source_complete_step_loss source_adam_strict_CE_gap')]
    explanations=[
        'The exact B3 inputs/labels/zero logits and old one-neuron state are reused; initial is birth oldState v with hidden index Unit ⊕ Fin 2. All newborn moments and local ages are zero and the inherited state is explicitly preserved.',
        'The two unit-major outgoing rows are q1,q2; rotate implements paper column multiplication DQ. Q is orthogonal with determinant one. Projector, span and individual unit norms agree. The accepted sourceProposal/sourceLeftGram bridge and complete spectrum identify the actual unaugmented source SVD directions; the omitted augmented bias row is zero. The clipped old outgoing-norm proposal scale is exactly one.',
        'G and GQ are computed from the actual residual moment. Unit-major arrays are the transpose of the displayed paper matrices. The complete raw norm includes all old incoming/outgoing/output-bias coordinates and is sqrt(5) in each branch. With positive floor 10^-300 and threshold 5 the actual multiplier min(1,5/max(norm,floor)) is one.',
        'The complete update uses actual batch CE gradients and local-age Adam. Vanishing old gradients and memories imply zero old parameter displacement and zero outgoing/bias displacement; ages and global clock still advance from zero to one. The actual evaluation CE is proved equal to the fixed-old block loss, not assumed. Positive epsilon establishes valid denominators.',
        'The exact rational/radical score identities hold; strict advantage is universally quantified over every real tau>=0. Values 3 and 3sqrt(2) at zero have proved continuous limits. Zero is a score extension, not an epsilon-zero optimizer run with zero denominators.',
        'At epsilon=1/100000000 the coefficient advantage is analytically >31/25. Coordinatewise phi bounds yield squared update norms <=2 and <=4. No measured or floating-point inequality is used.',
        'Accepted O2 gives the actual global Hessian and all-eta remainder. With actual A_X=16 and s=1 the Hessian constant is <26. The new fixed-rate combined error is strictly <78*(3/1000)^2. No externally assumed smoothness bound remains.',
        'The no-premise exported endpoint compares complete ordinary Adam updates at beta1=9/10,beta2=999/1000,epsilon=1/100000000,rate=3/1000 and full clip threshold 5 with floor 10^-300. The exact CE gap exceeds 1509/500000=.003018.']
    source_ranges=[[122,137],[139,147],[129,150],[137,137],[150,159],[159,164],[168,214],[216,222]]
    prem=read(W/'PRE_VERIFICATION_CLAUSE_MAP.json')
    clause_map=[]
    for i,(pre,group,explain,sr) in enumerate(zip(prem['clauses'],clause_groups,explanations,source_ranges),1):
        assert all(n in byname for n in group)
        clause_map.append({'clause_id':f'O3-{i}','source_clause':pre['clause'],'source_proof_lines':sr,
            'status':'passed','declarations':group,'finding':explain,'undischarged_hypotheses':[]})

    findings=[
       'PASS: full registered original interface lines 32–44, including all eight required clauses, is preserved without added endpoint premises.',
       'PASS: all three complete new source modules were read and compared with their actual exported types; all 15 definition bodies were inspected. Definitions receive no theorem credit.',
       'PASS: source-to-model links include the exact residual batch, augmented bias coordinate, source unaugmented SVD, source clipped scale, full gradient norm, floor-clipping, actual Adam state and actual CE.',
       'The complete declaration group is a conjunction of 52 new theorem/lemma exports and the explicitly selected accepted dependencies; it is not a claim that the endpoint theorem alone contains every source clause.',
       'The source proof also derives a bound for arbitrary eta>0. Its route is retained by generic accepted O2 remainder plus the current generic model equality and eta-independent score/norm bounds. No new standalone universal-eta theorem export or separate original proof credit is asserted.',
       'Generic intermediate lemmas allow broader real parameters through Lean total division; the actual endpoint uses positive epsilon, proper beta values, fresh ages and proved positive denominators, so it does not rely on a zero-denominator interpretation.',
       'This is an admissible exact-real initialized two-unit example. It does not assert saved-run reachability, floating-point equivalence, empirical frequency, four/five/eight-unit performance, gate improvement, future-refit ordering or generalization.',
       'This independent review performs no compiler, checker, replay, numerical experiment or canonical mutation. Strict/type/axiom evidence has passed; successful authorized scoped fresh replay and coordinator intake are still required before original-status promotion.'
    ]
    module_bindings={}
    for module in sorted({d['module'] for d in decls}):
        dd=[d for d in decls if d['module']==module]
        module_bindings[module]={'source':dd[0]['source'],'source_sha256':dd[0]['source_sha256'],
            'theorem_declarations':[d['declaration'] for d in dd if d['kind']!='def'],
            'definitions':[d['declaration'] for d in dd if d['kind']=='def'],
            'all_source_lines_read':True,'actual_types_reviewed':True,'actual_definition_bodies_reviewed':True}
    definition_bindings=[]
    for d in defs:
        a=byname[d['declaration']]
        definition_bindings.append({**d,'actual_type':a['actual_type'],'actual_body':a['value'],'kind_excluded_from_theorem_count':True})
    sources=[binding(ROOT/canonical['path']),binding(ROOT/proof['path'])]
    sources += [binding(B/x['source']) for x in module_bindings.values()]
    sources += [binding(B/path) for path in sorted({d['source'] for d in oldrefs})]
    sources += [binding(ROOT/'theory_line_20261011/round4/FORMALIZATION_INTERFACE.md')]
    source_metadata={
        'canonical_source':canonical,'statement_sha256':original['statement_sha256'],
        'original_statement_verbatim':original['original_statement'],'source_proof':proof,
        'definitions':{'status':'reviewed_against_actual_compiler_types_and_bodies','domain':'Exact real arithmetic; finite N=C=3, augmented input dimension3, one old Unit and two fresh Fin2 units; tanh mean softmax CE; actual complete local-age Adam.'},
        'hypotheses':{'status':'fully_discharged_for_concrete_endpoint','items':['Explicit B3 initialized batch/model; two appended fresh units with D or DQ; source hyperparameters beta1=.9,beta2=.999,epsilon=1e-8,clip5,normfloor1e-300,rate=.003.'],'additional_preceding_hypotheses_possible':False},
        'quantifier_order':{'status':'matched_to_exports','text':'One explicit initialized network and two specified orientations; for every real tau>=0 strict score comparison; fixed positive-epsilon complete-step CE endpoint with no hypotheses.'},
        'conclusion':{'status':'matched','text':'Equal outgoing subspace, scale and width with equal full clipping norm; F_tau(GQ)>F_tau(G) for every real tau>=0; actual complete-step CE(D)-CE(DQ)>1509/500000 at source hyperparameters.'}}
    claim={'complete_declaration_group':[d['declaration'] for d in thms]+existing_names,
           'new_theorem_declarations':[d['declaration'] for d in thms],
           'theorem_only_evidence':thms,'definition_bindings':definition_bindings,
           'module_bindings':module_bindings,'clause_mapping':clause_map,
           'complete_source_metadata':source_metadata,'original_statement_verbatim':original['original_statement'],
           'statement_sha256':original['statement_sha256'],'canonical_source':canonical,
           'full_original_pass':True,'findings':findings}
    report={'schema':'F10-independent-original-fidelity-v1','claim_id':'F09-round4-O3',
        'reviewer':'source_delta_review','full_original_pass':True,
        'recommendation':'Source/type/axiom fidelity PASS; eligible for the authorized scoped fresh replay. Promote the one original only after that replay passes and independent coordinator intake.',
        'fresh_replay_observed_by_this_review':False,'original_credit_granted_by_this_review':0,
        'required_remaining_gates':['Successful authorized scoped fresh replay with all required target/source/object/environment bindings intact.','Independent coordinator intake before canonical promotion.'],
        'reviewed_source_hashes':sources,'clause_map':clause_map,
        'existing_dependency_refs':oldrefs,'accepted_prerequisite_claims':accepted,
        'existing_dependency_evidence':binding(B/'technical/verified_declarations.json'),
        'accepted_registry_binding':binding(B/'audit/claim_registry.json'),
        'axiomset':sorted(allowed),'axiom_audit':{'all_67_public_declarations_checked_against_raw_log':True,'unexpected_axioms':[],'sorryAx_present':False},
        'export_bindings':{'strict_audit':binding(W/'STRICT_AUDIT.json'),'bound_sources_and_evidence':strict_bindings,
            'theorem_count':52,'definition_count':15,'actual_types_match_verified_records':True,
            'direct_dependencies_match_actual_exports':True,'definition_body_export_present_and_reviewed':True},
        'strict_receipts':receipts,'findings':findings,'claims':{'F09-round4-O3':claim},
        'command_budget':{'limit_seconds':50,'ledger':'FIDELITY_COMMAND_LEDGER.jsonl','separate_from_semantic_budget':True,
            'compiler_checker_build_training_experiment_commands':0}}
    write(OUT/'FINAL_FIDELITY.json',report)
    md='''# Independent full-original O3 fidelity review

**PASS for the full registered source statement.** The frozen three-module implementation matches interface lines 32–44 and all eight clauses. Original promotion remains conditional on the authorized scoped fresh replay and independent coordinator intake. This review grants no proof credit and executes no compiler or checker.

The exact three-example tanh/mean-CE batch is connected to `birth oldState v`, the complete raw gradient, the floor-clipped local-age Adam update, and actual evaluation CE. The two-dimensional source SVD and source scale are included through accepted B3 declarations. The full raw norms are both √5; threshold 5 with floor 10⁻³⁰⁰ therefore yields multiplier one. Old parameter displacements vanish by the actual zero gradient/memory initialization; ages and clock advance to one.

The score comparison holds for every real τ≥0. Zero is justified as a continuous score limit, not a zero-denominator Adam step. At positive ε=10⁻⁸, the coefficient gap exceeds 31/25, the update squared norms are bounded by 2 and 4, and the derived Hessian constant is below 26. The final exported theorem has no hypotheses and gives the complete-step CE gap >1509/500000 at β₁=.9, β₂=.999 and η=.003.

The source proof's general η>0 argument remains available by composing the accepted all-η block remainder, current generic complete-step model equality, and η-independent coefficient/norm bounds. No new standalone universal-η export or additional original claim is asserted. The promotion target is precisely the registered fixed-rate endpoint together with its explicit source clauses.

All 52 theorem/lemma types and all 15 definition types/bodies were inspected. Machine checks bind every strict-audit artifact, compare exported types and direct dependencies, match the raw axiom log, and verify six successful, reaped, within-cap strict/type/export receipts. Only `propext`, `Classical.choice` and `Quot.sound` occur. Definitions are excluded from theorem credit. The exact original source bytes and both source-proof sections match the preserved registry record.

The JSON contains the eight-clause map, complete declaration group, selected accepted dependencies, all new theorem-only evidence, definition bodies, source hashes, receipt hashes and immutable source metadata. It preserves the exact-real, initialized two-unit scope and makes no saved-run, floating-point, gate, later-refit or empirical performance claim.
'''
    (OUT/'FINAL_FIDELITY.md').write_text(md)
    result='passed'
finally:
    elapsed=time.monotonic()-START
    row={'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
         'command':['python3',str(Path(__file__).resolve())]+sys.argv[1:],
         'elapsed_monotonic_seconds':elapsed,
         'cumulative_monotonic_seconds':sum(r['elapsed_monotonic_seconds'] for r in prior)+elapsed,
         'result':result,'compiler_checker_build_training_experiment_commands':0}
    with LEDGER.open('a') as f:f.write(json.dumps(row)+'\n')
    if result=='passed':
        files=['FINAL_FIDELITY.json','FINAL_FIDELITY.md','fidelity_reader.py','finalize_fidelity.py','FIDELITY_COMMAND_LEDGER.jsonl']
        manifest={'schema':'independent-review-immutable-manifest-v1','files':[binding(OUT/n) for n in files],
            'fidelity_command_seconds':row['cumulative_monotonic_seconds'],'limit_seconds':50,
            'compiler_checker_build_training_experiment_commands':0}
        write(OUT/'FIDELITY_MANIFEST.json',manifest)
        print(json.dumps({'full_original_pass':True,'final_fidelity_sha256':sha(OUT/'FINAL_FIDELITY.json'),
            'manifest_sha256':sha(OUT/'FIDELITY_MANIFEST.json'),'measured_command_seconds':row['cumulative_monotonic_seconds']},ensure_ascii=False))
    print('COMMAND_LEDGER',json.dumps(row))
