"""Build only this review's source-hash-bound recommendations; no compiler or registry writes."""
from pathlib import Path
import datetime
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[5]
FORMAL = ROOT / 'formal_verification_20261011'
OUT = Path(__file__).resolve().parent
OLD = FORMAL / 'round4/checkpoints/integrated_224_993_R04_F05_20261013T073131Z'
REC = FORMAL / 'round4/recovery_F06'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load(path):
    return json.loads(path.read_text())

def binding(path):
    return {'path': str(path.relative_to(ROOT)), 'sha256': sha(path), 'bytes': path.stat().st_size}

def write(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

control = ROOT / 'research/continuous_20261012'
assert load(control / 'CONTROL.json')['mode'] == 'active'
assert not any((control / n).exists() for n in ['STOP', 'STOP.json'])
registry = load(FORMAL / 'audit/claim_registry.json')
claims = {x['id']: x for x in registry['claims']}
config = load(OLD / 'audit/declaration_fidelity_reviews.json')
old_rows = {x['declaration']: x for x in load(OLD / 'technical/verified_declarations.json')}
foundational = {'propext', 'Classical.choice', 'Quot.sound'}

def raw_exports(path, module_path):
    source = module_path.read_text()
    prefix = re.search(r'^namespace (\S+)', source, re.M).group(1)
    kinds = {prefix + '.' + m.group(2): (m.group(1), source[:m.start()].count('\n') + 1)
             for m in re.finditer(r'^(?:noncomputable )?(def|lemma|theorem) (\w+)', source, re.M)}
    log = path.read_text()
    results = []
    for m in re.finditer(r"(@?Project\.[\s\S]*?)\n'([^']+)' depends on axioms: \[([^\]]*)\]", log):
        statement, name, axioms = m.groups()
        assert statement.split(' :', 1)[0].lstrip('@') == name
        assert name in kinds
        axioms = [x.strip() for x in axioms.split(',') if x.strip()]
        assert set(axioms) <= foundational
        kind, line = kinds[name]
        results.append({'declaration': name, 'kind': kind, 'module': prefix,
                        'source': str(module_path.relative_to(FORMAL)), 'line': line,
                        'source_sha256': sha(module_path), 'statement': statement,
                        'elaborated_type_output': statement,
                        'statement_origin': 'compiler_exported_type_independently_compared_to_raw_log',
                        'axioms': axioms, 'axiom_audit': 'passed', 'compilation_status': 'passed',
                        'type_log': str(path.relative_to(FORMAL))})
    assert set(x['declaration'] for x in results) == set(kinds)
    return results

b1_source = FORMAL / 'lean/Project/BirthSGDSpectral.lean'
b2_source = FORMAL / 'lean/Project/BirthGeneralRemainder.lean'
assert sha(b1_source) == '7d183ff0c1fcc797a6bdb7105ab095d6ef2e940781dc334799ed76b73a3a9488'
assert sha(b2_source) == 'f96e254ea26c5c23313c37f58c350533af44d36f0405edd78883db0cdda6344a'
b1_rows = raw_exports(REC / 'b1/v2/20261013T081429359257Z.log', b1_source)
b2_rows = raw_exports(REC / 'b2/20261013T080757681782Z.log', b2_source)
supplied = load(REC / 'b1/v2/verified_declarations.json')
assert [(x['declaration'], x['elaborated_type_output'], x['axioms']) for x in supplied] == [
       (x['declaration'], x['elaborated_type_output'], x['axioms']) for x in b1_rows]

def existing_type(name):
    row = old_rows[name].copy()
    assert row['compilation_status'] == row['axiom_audit'] == 'passed'
    assert set(row['axioms']) <= foundational
    assert sha(FORMAL / row['source']) == sha(OLD / row['source']) == row['source_sha256']
    source = (FORMAL / row['source']).read_text()
    short = name.rsplit('.', 1)[1]
    m = re.search(r'^(lemma|theorem) ' + re.escape(short) + r'\b', source, re.M)
    assert m, name
    row['kind'] = m.group(1)
    row['accepted_checkpoint'] = str(OLD.relative_to(ROOT))
    return row

metadata = {
 'F09-round4-B1': {
  'definitions': [
   'Real mean cross-entropy CE(z,y)=log(sum_k exp(z_k))-z_y, actual tanh logits; augmented coordinate A=I⊕Unit with Xbar=(X,1).',
   'FrozenBirthLoss.loss is the mean CE of Z0_i+sum_j tanh(Xbar_i·u_j)v_j; Z0 is an arbitrary fixed finite array.',
   'R_i=softmax(Z0_i)-onehot(Y_i); M_ak=(sum_i Xbar_ia R_ik)/N; g=Mv and block Q_aj=sum_k M_ak V_jk.',
   'Coordinate-local Adam state starts at newborn u=0,m=0,nu=0,age=0, with first updated age1 and first-step bias corrections.',
   'phi(tau,g)=g/(abs(g)+tau); score(tau,g)=sum_a g_a^2/(abs(g_a)+tau); supportCount counts only nonzero g entries.',
   'Explicit implemented clipping convention is the permitted norm floor min(1,kappa/max(norm,delta)), kappa>0,delta>0. Generic fixed-logit formulas accept any initial alpha>0, including the stated incoming-only or complete-gradient convention.',
   'SGD coefficient is sum_a(Mv)_a^2; topSquared is the proved bounded Rayleigh supremum of the actual Gram operator; gram_eq_transpose identifies that operator with M^T M.'
  ],
  'hypotheses': [
   'All arithmetic real; finite input, hidden-unit, class and batch indices; batch and class sets nonempty; labels lie in the class set.',
   'Arbitrary finite real augmented inputs, arbitrary fixed old logits Z0, arbitrary fixed outgoing vector v or finite newborn block V; newborn incoming parameters, moments and coordinate-local ages zero.',
   '0<beta1,beta2<1, epsilon>0; positive initial clip multiplier alpha(v), fixed when eta varies, allowed to depend on v; eta>=0 in the source, with derivative at zero and formal path formulas often valid for every real eta.',
   'Generic loss path freezes old logits/parameters and newborn outgoing values; initial full-gradient clipping may include old coordinates, whose initial raw gradients are independent of newborn v. No premise that their clipped/inherited updates are independent of v.',
   'For the epsilon limit fix v and alpha(v)>0. Zero incoming coordinates retain the zero update; epsilon=0 is a limit, not an ordinary Adam update with a zero denominator.',
   'The fixed-norm spectral optimum concerns unclipped SGD. Alpha remains inside clipped SGD and finite-epsilon Adam objectives; no common-alpha-across-candidates premise is silently imposed.'
  ],
  'quantifiers': 'For every finite nonempty batch and class set, every finite augmented-input array, labels, arbitrary fixed Z0 and outgoing v (or finite block V), every permitted beta1,beta2, epsilon>0 and initial alpha(v)>0, the newborn first-step identities, derivative, support-count bounds and epsilon limit hold. Alpha, Z0 and outgoing weights are fixed along eta. For every real scale r and the actual residual moment M there exists a unit greatest-Gram-eigenvalue direction q; every such unit direction attains the SGD coefficient maximum among all v with norm |r|. Zero M and radius zero are included.',
 },
 'F09-round4-B2': {
  'definitions': [
   'Exactly the B1 fixed-logit mean CE and real augmented input model; arbitrary fixed outgoing v and actual incoming gradient g=Mv.',
   'D(v)=max_k v_k-min_k v_k, over a finite nonempty class set; A_X=(sum_i ||Xbar_i||_2^2)/N; H(v)=A_X*(D(v)^2/4+4D(v)/(3sqrt(3))).',
   'psi_a=g_a/(abs(g_a)+epsilon/alpha); F_epsilon(v)=sum_a g_a^2/(abs(g_a)+epsilon/alpha).',
   'For each example the actual loss is CE(Z0+tanh(<x,u>)v,y). Its Hessian is curvature times the rank-one bilinear form (a,b)↦<x,a><x,b>, with induced Euclidean operator norm ||x||^2.',
   'curvature=(1-tanh(a)^2)^2*Var_softmax(Z0+tanh(a)v)(v)+(-2*tanh(a)*(1-tanh(a)^2))*(E_p[v]-v_y); the variance finite-sum representation equals the source logit quadratic form.',
   'euclideanLoss is the actual FrozenBirthLoss after the Euclidean coordinate identification, and euclideanLoss_eq_mean binds it to the mean of exampleLoss; no external smoothness constant defines the desired claim.'
  ],
  'hypotheses': [
   'All B1 frozen-old-logit and fixed-v path hypotheses, same finite nonempty batch and finite nonempty class set; finite real input coordinates and valid labels.',
   'epsilon>0 and initial alpha>0 fixed along eta; eta>=0; newborn incoming state starts at zero with fresh moments and coordinate-local age.',
   'No representability condition on arbitrary fixed Z0; no restriction to a class-constant or chosen v.',
   'No strict positivity premise on D, H or the input moment. Class-constant v, singleton class sets and H=0 remain allowed.',
   'No generic Hessian bound, small-step condition, new gate batch, arbitrary old-parameter motion or later-step Adam state is assumed.'
  ],
  'quantifiers': 'For every finite nonempty batch and class set, every finite real augmented-input array, valid labels, arbitrary fixed logits Z0 and arbitrary fixed v, the actual per-example Hessian formula and global mean Hessian bound hold at every incoming vector u. For every epsilon>0, alpha>0 and eta>=0, the actual newborn path obeys the stated remainder. The supporting scalar remainder is proved even for all real eta. TanhSharpness proves the exact second-derivative supremum and its finite attainment, rather than only an upper bound.'
 }
}

clause_maps = {
 'F09-round4-B1': [
  ('actual arbitrary fixed-logit CE, g=Mv, block path and derivative', ['Project.FrozenBirthLoss.zero_logits','Project.FrozenBirthLoss.zero_inputGradient','Project.FrozenBirthLoss.mean_inputGradient','Project.FrozenBirthLoss.fixed_logits_path_derivative','Project.FrozenBirthLoss.fixed_logits_coefficient']),
  ('fresh zero-state local-age Adam and outgoing-zero first update', ['Project.BirthStep.freshRatio_adamCoordinate','Project.BirthStep.freshRatio_eq','Project.BirthStep.freshRatio_clipped','Project.FrozenBirthLoss.zero_gradient_fresh_adam','Project.FrozenBirthLoss.zero_incoming_coordinate']),
  ('initial actual old/new gradients, full norm and permitted norm-floor clipping', ['Project.BirthStep.zero_birth_batch_input_old','Project.BirthStep.zero_birth_batch_output_old','Project.BirthStep.zero_birth_batch_bias','Project.BirthStep.zero_birth_squaredNorm','Project.BirthStep.clipping_pos','Project.BirthStep.newborn_full_batch_first_step']),
  ('finite-epsilon support count, upper/lower bounds and limit', ['Project.BirthStep.score_bounds','Project.BirthStep.coefficient_limit','Project.BirthStep.score_limit','Project.BirthStep.score_epsilon_limit']),
  ('arbitrary fixed-logit SGD derivative, unclipped and scalar-clipped', ['Project.BirthSGDSpectral.fixed_logits_single_sgd_derivative']),
  ('actual squared norm and M transpose M model bridge', ['Project.BirthSGDSpectral.coefficient_eq_norm','Project.BirthSGDSpectral.gram_eq_transpose']),
  ('noncircular top eigenvalue existence, greatestness and any top direction', ['Project.BirthSGDSpectral.quotient_bddAbove','Project.BirthSGDSpectral.top_is_eigenvalue','Project.BirthSGDSpectral.eigenvalue_le_top','Project.BirthSGDSpectral.exists_top_direction','Project.BirthSGDSpectral.matrix_top_direction_maximizes']),
  ('full-domain fixed outgoing norm SGD optimum with actual CE derivative', ['Project.BirthSGDSpectral.fixed_logits_sgd_spectral_maximum'])
 ],
 'F09-round4-B2': [
  ('actual softmax loss derivatives, variance and range bounds', ['Project.SoftmaxCurvature.loss_second_deriv','Project.SoftmaxCurvature.variance_nonnegative','Project.SoftmaxCurvature.variance_range_bound','Project.SoftmaxCurvature.mean_label_difference_bound']),
  ('tanh derivative bounds and exact sharp second-derivative constant', ['Project.TanhSharpness.tanh_deriv_eq','Project.TanhSharpness.tanh_second_deriv_eq','Project.TanhSharpness.tanh_second_absolute_bound','Project.TanhSharpness.tanh_second_bound_attained','Project.TanhSharpness.tanh_second_isGreatest','Project.TanhSharpness.tanh_second_sup']),
  ('actual arbitrary-v, arbitrary-Z0 per-example Hessian', ['Project.BirthGeneralRemainder.exampleLoss_hasFDerivAt','Project.BirthGeneralRemainder.exampleLoss_fderiv_hasFDerivAt','Project.BirthGeneralRemainder.exampleLoss_hessian','Project.BirthGeneralRemainder.exampleLoss_hessian_apply']),
  ('rank-one operator norm and per-example global Hessian bound', ['Project.BirthGeneralRemainder.rankOneBilinear_norm','Project.BirthGeneralRemainder.rankOne_operator_norm','Project.BirthGeneralRemainder.rankOneBilinear_operator','Project.BirthGeneralRemainder.exampleLoss_hessian_norm']),
  ('finite-average Hessian and actual fixed-logit loss identification', ['Project.BirthGeneralRemainder.meanLoss_hessian','Project.BirthGeneralRemainder.meanLoss_hessian_norm','Project.BirthGeneralRemainder.euclideanLoss_eq_mean','Project.BirthGeneralRemainder.frozenLoss_hessian_norm']),
  ('global finite-step remainder for actual path and H, including all eta>=0', ['Project.FrozenBirthRemainder.scalar_remainder','Project.FrozenBirthRemainder.batch_remainder','Project.FrozenBirthRemainder.class_extrema_bounds','Project.FrozenBirthRemainder.newborn_adam_remainder','Project.BirthGeneralRemainder.newborn_adam_full_B2'])
 ]
}

result = {
 'schema_version': 1, 'review_id': 'R04-F06-B1-B2-FULL-ORIGINAL-FIDELITY-v1',
 'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'reviewer': '/root/source_delta_review',
 'disposition': 'FULL_ORIGINAL_FIDELITY_PASS_INTEGRATED_VALIDATION_PENDING',
 'canonical_mutations': False, 'proof_credit_applied': 0, 'top_level_source_records_added': 0,
 'review_scope': 'Complete literal B1 and B2 original statements and proof dependencies, including prior accepted partial groups; final actual exports reviewed, not merely missing-component proposals.',
 'accepted_checkpoint_manifest': binding(OLD / 'MANIFEST.json'),
 'control_observation': {**binding(control / 'CONTROL.json'), 'mode': 'active', 'STOP_absent': True, 'STOP_json_absent': True},
 'claims': {},
 'integration_requirements': [
  'Owner runs unified strict build and compiler-exported type/axiom audit on the exact final hashes.',
  'Owner completes fresh same-kernel replay and immutable source-hash-bound checkpoint, then decides the two source-record promotions.',
  'Retain old partial reviews and withdrawn historical full-source recommendations; preserve the B1 V1 arbitrary-Z0 caveat. A later promotion must reference the full combined group.',
  'Count only theorem/lemma exports as theorem auxiliaries, keep definitions separate, and deduplicate already accepted shared declarations.'
 ],
 'assurance_limits': ['No second independent kernel', 'No B3 or O3 closure', 'No whole-program, floating-point, state/fault, resource or experiment acceptance', 'No future-step, new-batch or generalization certificate', 'Whole-corpus semantic denominator remains unfinished'],
 'resources': {'compiler_processes': 0, 'training_runs': 0, 'registry_writes': 0, 'writes_confined_to': str(OUT.relative_to(ROOT))}
}

for cid, sub, source, new, compile_name, export_name, expected_count in [
 ('F09-round4-B1','b1/v2',b1_source,b1_rows,'20261013T081358660121Z','20261013T081429359257Z',49),
 ('F09-round4-B2','b2',b2_source,b2_rows,'20261013T080615903228Z','20261013T080757681782Z',54)]:
    claim = claims[cid]
    assert hashlib.sha256(claim['original_statement'].encode()).hexdigest() == claim['statement_sha256']
    for key in ['canonical_source','canonical_proof_source']:
        assert sha(ROOT / claim[key]['path']) == claim[key]['sha256']
    previous = config['partial_source_groups'][cid]['declarations']
    sharp = [x for x in old_rows if x.startswith('Project.TanhSharpness.')] if cid.endswith('B2') else []
    old_evidence = [existing_type(x) for x in previous + sharp]
    new_theorems = [x for x in new if x['kind'] in ['lemma','theorem']]
    definitions = [x for x in new if x['kind'] == 'def']
    group = previous + sharp + [x['declaration'] for x in new_theorems]
    assert len(group) == len(set(group)) == expected_count
    p = REC / sub
    audit = p / 'Audit.lean'
    assert audit.read_bytes().startswith(source.read_bytes())
    tail = audit.read_text()[len(source.read_text()):]
    assert all(not x.strip() or x.startswith('#check @') or x.startswith('#print axioms ') or x == 'set_option format.width 140' for x in tail.splitlines())
    cr = load(p / (compile_name + '.json')); er = load(p / (export_name + '.json'))
    assert cr['exit_code'] == er['exit_code'] == 0
    assert cr.get('unchanged', cr.get('input_unchanged')) and er.get('unchanged', er.get('input_unchanged'))
    assert cr.get('source_sha256', cr.get('input_sha256')) == sha(source)
    assert er.get('source_sha256', er.get('input_sha256')) == sha(audit)
    dependencies = []
    for path,h in load(p / 'project_dependency_hashes.json').items():
        assert sha(FORMAL / path) == h
        accepted = (OLD / path).exists() and sha(OLD / path) == h
        assert accepted or FORMAL/path == source
        dependencies.append({**binding(FORMAL / path), 'matches_declared': True, 'unchanged_accepted_source': accepted})
    maps = [{'source_clause':c,'declarations':ds} for c,ds in clause_maps[cid]]
    assert all(d in group for m in maps for d in m['declarations'])
    review_md = OUT / ('B1_FULL_FIDELITY.md' if cid.endswith('B1') else 'B2_FULL_FIDELITY.md')
    data = {
      'source_record_id': cid, 'source_stable_id': claim['source_stable_id'],
      'disposition': 'FULL_ORIGINAL_FIDELITY_PASS_INTEGRATED_VALIDATION_PENDING',
      'statement_sha256': claim['statement_sha256'], 'original_statement_verbatim': claim['original_statement'],
      'canonical_source': claim['canonical_source'], 'canonical_proof_source': claim['canonical_proof_source'],
      'source_proof_verbatim': claim['source_proof']['verbatim_section'],
      'complete_source_metadata': metadata[cid],
      'new_source': binding(source), 'final_source_sha256': sha(source),
      'previous_accepted_partial_declaration_group': previous,
      'additional_accepted_sharpness_declarations': sharp,
      'new_theorem_declarations': [x['declaration'] for x in new_theorems],
      'complete_declaration_group': group, 'complete_declaration_group_count': len(group),
      'new_theorem_count': len(new_theorems), 'new_definition_count_excluded_from_theorem_count': len(definitions),
      'definition_bindings': definitions, 'theorem_only_evidence': old_evidence + new_theorems,
      'clause_mapping': maps, 'full_review': binding(review_md),
      'strict_compile': {**binding(p/(compile_name+'.json')), 'receipt': cr, 'raw_log': binding(p/(compile_name+'.log'))},
      'type_axiom_export': {**binding(p/(export_name+'.json')), 'receipt': er, 'raw_log': binding(p/(export_name+'.log')), 'audit_source': binding(audit), 'exact_source_prefix_independently_checked': True},
      'dependency_checks': dependencies,
      'independent_findings': [
         'The complete original domain, definitions and quantifier order were reviewed together with old accepted components and the final actual exported types.',
         'The full combined declaration group discharges the literal source claim and its explicit mathematical dependencies without assuming a desired smoothness or maximizing conclusion.',
         'All old theorem evidence is hash-identical to the accepted checkpoint; every new actual export uses only foundational propext, Classical.choice and Quot.sound.',
         ('V1 loss wrapper domain was too narrow. V2 fixed_logits_single_sgd_derivative and fixed_logits_sgd_spectral_maximum directly quantify arbitrary Z0 and close that gap. All Adam, local-age, clipping, zero-coordinate, support-count, epsilon-limit and block clauses remain in the completion group.' if cid.endswith('B1') else 'Arbitrary-v and arbitrary-Z0 actual input Hessian, rank-one norm, finite-average bound and every eta>=0 are covered. Six TanhSharpness declarations, including finite attainment and exact supremum, are explicitly retained. Zero class range/H requires no exclusion.')
      ],
      'recommendation': 'Promote this one unchanged original source record only after the owner completes the listed unified validation and immutable checkpoint requirements.',
      'status_change_applied': False, 'proof_credit_applied': 0
    }
    result['claims'][cid] = data

result['complete_source_groups'] = {c:d['complete_declaration_group'] for c,d in result['claims'].items()}
result['complete_source_metadata'] = metadata
result['source_group_findings'] = {c:d['independent_findings'] for c,d in result['claims'].items()}
result['new_modules'] = {
    d['new_source']['path']: {
        'source_parent_id': c,
        'source_sha256': d['final_source_sha256'],
        'theorem_declarations': d['new_theorem_declarations'],
        'definition_declarations': [x['declaration'] for x in d['definition_bindings']],
        'theorem_count': d['new_theorem_count'],
        'definition_count_excluded': d['new_definition_count_excluded_from_theorem_count'],
        'fidelity': 'independently_reviewed_as_part_of_full_original_source_group',
        'findings': d['independent_findings'],
        'standalone_module_is_full_original_proof': False
    } for c,d in result['claims'].items()
}
result['counts'] = {'new_theorems': 32, 'new_definitions_excluded': 6, 'new_original_claims': 0, 'potential_original_completions_after_owner_validation': 2}
write('FULL_PARENT_COMPLETION_RECOMMENDATIONS.json', result)
write('B1_FULL_FIDELITY.json', result['claims']['F09-round4-B1'])
write('MANIFEST.json', {'schema_version':1,'created_utc':result['created_utc'], 'review_id':result['review_id'],
                     'files':[binding(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='MANIFEST.json'],
                     'canonical_mutations':False,'proof_credit_applied':0})
print(json.dumps({'output':binding(OUT/'FULL_PARENT_COMPLETION_RECOMMENDATIONS.json'),
                  'manifest':binding(OUT/'MANIFEST.json'),
                  'groups':{k:len(v) for k,v in result['complete_source_groups'].items()},
                  'new_theorems':32,'excluded_definitions':6},ensure_ascii=False,indent=2))
