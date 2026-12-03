#!/usr/bin/env python3
"""Independent read-only B3 source/export review. Writes only this directory."""
import hashlib, json, pathlib, re
from datetime import datetime, timezone

OUT = pathlib.Path(__file__).resolve().parent
FORMAL = OUT.parents[3]
ROOT = FORMAL.parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def info(p): return {'path':str(p.relative_to(ROOT)), 'sha256':sha(p), 'bytes':p.stat().st_size}
def read(p): return json.loads(p.read_text())
def save(name,obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def norm(s): return ' '.join(s.split())
control=ROOT/'research/continuous_20261012/CONTROL.json'
assert read(control)['mode']=='active'
assert not (control.parent/'STOP').exists() and not (control.parent/'STOP.json').exists()
accepted=FORMAL/'round4/checkpoints/integrated_229_1025_R04_F06_20261013'
prefix='round4/resume_F07/'
mods=['Project.BirthWitnessGeometry','Project.BirthWitnessSpectral','Project.BirthWitnessModel','Project.BirthWitnessBounds']
hashes=['cb3766064bfc517f8e820544fa8fc0f363790eb18c3846bb5b98c17aafea3535','65a9f34200ce8c515a63185c2af26bc63d90d58906545b831accf88432ee0552','ac87e47ccc64143fd406c955663d89bd8c509e3834b0669421e6d2b90da5756a','329827f3093e364350e4a2d2f9341e2a461026fd388c53792df73dc5b917c4e3']
geometry_log=prefix+'geometry/attempt_20261014T055332104599Z/compiler.log'
model_log=prefix+'model_bounds/attempt_06/build.log'
geometry_defs=prefix+'geometry/attempt_20261014T055504834242Z/compiler.log'
model_defs=prefix+'model_bounds/attempt_07/build.log'
unified_log=prefix+'unified/build/axiom_audit.log'
verified=read(FORMAL/'technical/verified_declarations.json'); assert len(verified)==1113
V={x['declaration']:x for x in verified}; assert len(V)==1113
oldV={x['declaration']:x for x in read(accepted/'technical/verified_declarations.json')}
frozen=read(FORMAL/(prefix+'unified/MODULE_MANIFEST.json'))
frozenM={x['module']:x for x in frozen['modules']}
assert len(frozenM)==65
assert sha(FORMAL/(prefix+'unified/MODULE_MANIFEST.json'))=='8811f18264a93cf2a449969b89a934d5ecdfc8824542fb1edb664555f17d2926'
commands=read(FORMAL/(prefix+'unified/build/build_commands.json'))
assert len(commands)==5 and all(x['exit_code']==0 for x in commands)
allowed={'propext','Classical.choice','Quot.sound'}
def receipt_and_prefix(log,name):
    t=(FORMAL/log).read_text()
    pattern=r"(?m)^'"+re.escape(name)+r"' (?:depends on axioms: \[([\s\S]*?)\]|does not depend on any axioms)"
    matches=list(re.finditer(pattern,t)); assert len(matches)==1,(name,len(matches))
    m=matches[0]
    raw=(m.group(1) or '').strip()
    axioms=[re.sub(r'\.\{[^}]+\}','',x.strip()) for x in raw.split(',') if x.strip()]
    assert set(axioms)<=allowed,(name,axioms)
    start=list(re.finditer(r'(?m)^(?:(?:theorem|def) )?@?'+re.escape(name)+r'(?=[\s:])',t[:m.start()]))
    assert start,name
    return t[start[-1].start():m.start()].strip(),axioms,m.end(),t

new=[]; definitions=[]; workers=[]; bindings={}; source_decl_names={}
for mod,h in zip(mods,hashes):
    src=FORMAL/('lean/'+mod.replace('.','/')+'.lean'); assert sha(src)==h
    assert frozenM[mod]['source_sha256']==h
    local_theorems=[]; local_defs=[]
    for i,line in enumerate(src.read_text().splitlines(),1):
        m=re.match(r'^(?:noncomputable )?(theorem|lemma|def)\s+(\S+)',line)
        if m:
            name=mod+'.'+m.group(2).rstrip(':')
            (local_defs if m.group(1)=='def' else local_theorems).append((name,i))
    assert [n for n,_ in local_theorems]==frozenM[mod]['declarations']
    for n,i in local_theorems:
        d=V[n]; assert d['source_sha256']==h and d['line']==i and d['module']==mod
        assert d['compilation_status']=='passed' and d['axiom_audit']=='passed'
        actual,ax,_,_=receipt_and_prefix(unified_log,n)
        assert norm(actual)==norm(d['elaborated_type_output'])==norm(d['statement'])
        assert ax==d['axioms']; assert d['type_log']==unified_log
        worker_log=geometry_log if mod in mods[:2] else model_log
        wt,wa,_,_=receipt_and_prefix(worker_log,n)
        assert set(wa)==set(ax)
        workers.append({'declaration':n,'module':mod,'source_sha256':h,'type_log':worker_log,'raw_actual_type_or_print':wt,'axioms':wa,'independent_parse':'passed','comparison_note':'Worker #print or binder-style #check and unified forall-style #check are separately retained; no false byte-equality claim across printer modes.'})
        new.append(n)
    for n,i in local_defs:
        log=geometry_defs if mod in mods[:2] else model_defs
        before,ax,end,t=receipt_and_prefix(log,n)
        if mod in mods[:2]:
            assert before.startswith('def '+n)
            body=before; actual_type=None
        else:
            body_start=re.search(r'(?m)^def '+re.escape(n)+r'(?=[\s:])',t[end:]); assert body_start
            body_start=end+body_start.start()
            nxt=re.search(r'(?m)^Project\.',t[body_start+1:])
            body=t[body_start:body_start+1+nxt.start() if nxt else len(t)].strip()
            actual_type=before
        definitions.append({'declaration':n,'module':mod,'kind':'def','excluded_from_theorem_count':True,'source':str(src.relative_to(FORMAL)),'line':i,'source_sha256':h,'type_log':log,'elaborated_type_output':actual_type,'kernel_definition':body,'statement_origin':'actual_compiler_print_body'+('_and_check_type' if actual_type else '_no_separate_check_type_exported'),'axioms':ax,'axiom_audit':'passed','compilation_status':'passed'})
    bindings[mod]={'source':str(src.relative_to(FORMAL)),'source_sha256':h,'declarations':[n for n,_ in local_theorems],'definitions':[n for n,_ in local_defs],'theorem_count':len(local_theorems),'definition_count_excluded':len(local_defs),'findings':[]}
assert len(new)==88 and len(set(new))==88 and len(definitions)==29
assert [bindings[x]['theorem_count'] for x in mods]==[19,20,27,22]
assert [bindings[x]['definition_count_excluded'] for x in mods]==[11,4,9,5]
assert not set(new)&set(oldV)
old_names=['Project.NeuralGradients.network_crossEntropy_hasDerivAt','Project.NeuralGradients.batchLoss_hasDerivAt','Project.FrozenBirthLoss.mean_inputGradient','Project.FrozenBirthRemainder.batch_remainder','Project.BirthStep.score_bounds','Project.BirthStep.coefficient_lower','Project.OrdinaryDuplicationWitness.fresh_parameter','Project.OrdinaryDuplicationWitness.clippedGradient_inactive','Project.DuplicationConjugacy.positive_epsilon_denominators']
for n in old_names:
    assert V[n]['source_sha256']==oldV[n]['source_sha256']==sha(FORMAL/V[n]['source'])
    assert norm(V[n]['statement'])==norm(oldV[n]['statement'])
    actual,ax,_,_=receipt_and_prefix(unified_log,n)
    assert norm(actual)==norm(V[n]['statement']) and ax==V[n]['axioms']
group=old_names+new
evidence=[dict(V[n],kind='theorem',evidence_origin='current_unified_actual_type_and_axiom_log_independently_parsed',prior_accepted=n in old_names) for n in group]
assert len(group)==97
registry=read(FORMAL/'audit/claim_registry.json')
records=registry.get('records',registry.get('claims',[]))
c=next(x for x in records if x['id']=='F09-round4-B3')
assert c['statement_sha256']=='5d48bff68e4a1370937a8e144c80a2e791317bfcd8aa116dfc2caf4166db5276'
assert hashlib.sha256(c['original_statement'].encode()).hexdigest()==c['statement_sha256']
sources=[]
for key,verbatim in [('canonical_source',c['original_statement']),('canonical_proof_source',c['source_proof']['verbatim_section'])]:
    b=c[key]; frozen_src=FORMAL/(prefix+'source_inputs/'+b['path']); live_src=ROOT/b['path']
    assert sha(frozen_src)==sha(live_src)==b['sha256']
    raw=''.join(frozen_src.read_text().splitlines(keepends=True)[b['line_start']-1:b['line_end']])
    assert raw==verbatim,(key,len(raw),len(verbatim))
    sources.append(dict(b,frozen_copy=str(frozen_src.relative_to(FORMAL)),whole_file_read=True,total_lines=len(frozen_src.read_text().splitlines())))
strict_paths=[prefix+'geometry/attempt_20261014T054747425564Z/receipt.json',prefix+'geometry/attempt_20261014T055246824717Z/receipt.json',prefix+'geometry/attempt_20261014T055332104599Z/receipt.json',prefix+'geometry/attempt_20261014T055504834242Z/receipt.json',prefix+'model_bounds/attempt_03/RECEIPT.json',prefix+'model_bounds/attempt_05/RECEIPT.json',prefix+'model_bounds/attempt_06/RECEIPT.json',prefix+'model_bounds/attempt_07/RECEIPT.json']
strict=[]
for p in strict_paths:
    d=read(FORMAL/p); assert d['exit_code']==0
    assert d.get('source_unchanged',d.get('source_unchanged_during_check')) is True
    strict.append({'binding':info(FORMAL/p),'receipt':d})
worker_manifests=[]
for part in ['geometry','model_bounds']:
    directory=FORMAL/(prefix+part); mf=directory/'MANIFEST.json'; d=read(mf)
    for f in d['files']:
        assert sha(directory/f['path'])==f['sha256']
        assert (directory/f['path']).stat().st_size==f['bytes']
    worker_manifests.append(dict(info(mf),all_manifest_files_rehashed=True,file_count=len(d['files'])))
deps=read(FORMAL/'technical/lean_direct_dependencies.json')
dep_index={x.get('declaration',x.get('name')):x for x in deps}
assert all(n in dep_index for n in new)
save('WORKER_ACTUAL_THEOREM_EXPORTS.json',workers)
save('DEFINITION_BINDINGS.json',definitions)
save('UNIFIED_THEOREM_EVIDENCE.json',evidence)
save('INPUT_BINDINGS.json',{'original_sources':sources,'module_manifest':info(FORMAL/(prefix+'unified/MODULE_MANIFEST.json')),'actual_verified_declarations':info(FORMAL/'technical/verified_declarations.json'),'raw_unified_type_log':info(FORMAL/unified_log),'unified_build_commands':info(FORMAL/(prefix+'unified/build/build_commands.json')),'direct_dependencies':info(FORMAL/'technical/lean_direct_dependencies.json'),'worker_manifests':worker_manifests,'strict_receipts':strict,'raw_worker_logs':[info(FORMAL/p) for p in [geometry_log,model_log,geometry_defs,model_defs]],'accepted_checkpoint_manifest':info(accepted/'MANIFEST.json')})
metadata={
 'definitions':[
  'Real mean cross-entropy log(sum exp logits)-label logit, tanh hidden units, augmented input coordinate (x1,x2,1), actual residual softmax(logits)-onehot(label).',
  'N=C=3, labels=id on Fin3; q1=(1,-1,0)/sqrt2, q2=(1,1,-2)/sqrt6, q0=(1,1,1)/sqrt3, vStar=(2q1+q2)/sqrt5; inputs=(-6q1,-3q2,1).',
  'oldState has one unit with all incoming parameters zero, outgoing row q0 and output bias zero. initial(v) appends one unit with zero incoming and outgoing v; every coordinate first/second moment, local age and global clock is zero.',
  'The actual CE residual moment is M=Xbar^T R/3 with rows 2q1,q2,0. normSq=sum of coordinate squares; gram=M^T M. The rectangular sourceProposal=R^T X/3 has shape 3x2 and sourceLeftGram=sourceProposal*sourceProposal^T equals the same outgoing Gram operator.',
  'sourceProposalScale=min(2,max(1/20,sqrt(normSq q0)))=1 for the one old outgoing row. sourceNormFloor=1/10^300. sourceAfter applies actual all-parameter Adam to the actual full gradient, clipping min(1,5/max(norm,sourceNormFloor)).',
  'Adam uses beta1=9/10, beta2=999/1000, epsilon=1/100000000, rate=3/1000, fresh-coordinate first-step bias corrections and every local age 0 to1. Source bias/state clock are carried through the append.',
  'updateVector(v)=gradient(v)/(abs(gradient(v))+epsilon), since clipping is proved inactive for both candidates. D(v)=max class coordinate-min class coordinate; H(v)=16*(D(v)^2/4+4D(v)/(3sqrt3)).'
 ],
 'hypotheses':[
  'This is the specified finite, signed synthetic three-example initialization, with one old unit and one appended unit. No data distribution, stored trajectory, random initializer, default4/8 proposal menu or inherited nonzero optimizer history is assumed.',
  'For spectral and L1 optimization clauses v ranges over all real Fin3 vectors, including q0 components; spectral uniqueness uses normSq(v)=1 and the L1 maximum uses normSq(v)<=1.',
  'All actual optimizer parameters are the fixed source constants. Generic helper statements retain beta<1 or norm<=5 premises where needed; endpoint source_adam_strict_CE_gap has no undischarged premise.',
  'The full-step/frozen-step equality is derived from actual zero old and outgoing gradients in this instance. It is not assumed for arbitrary inherited states.',
  'Positive epsilon remains in every denominator; zero gradient coordinates have zero displacement. Parameter constancy does not mean optimizer state constancy: ages and clock increment.'
 ],
 'quantifiers':'There exists the explicitly defined initialized three-class, three-example, two-feature tanh network and two equal-source-scale newborn choices q1 and vStar for which one complete source-parameter Adam step has CE(q1)-CE(vStar)>384/1000000. In the same instance the spectral assertions quantify over every nonzero eigenvector and every unit outgoing vector, with unique top direction +/-q1; the L1 assertion quantifies over every vector in the complete unit ball and is attained by vStar. All finite-step constants are specialized to eta=3/1000 and epsilon=1/100000000.',
 'source_claim_dependencies':['F09-round4-B1','F09-round4-B2'],
 'scope_limits':['No actual numerical implementation, finite-precision or whole-code equivalence claim.','No later refit, later Adam step or generalization claim.','No deterministic library SVD sign-selection claim; q1 is an allowed leading direction and uniqueness is up to sign.','The rectangular source proposal has two positive singular values2 and1; zero is the third eigenvalue of its outgoing Gram/augmented M, not an extra rectangular singular-value entry.']
}
cl=[]
def clause(cid,text,module,names,finding):
    ns=[module+'.'+n for n in names.split()]; assert set(ns)<=set(group)
    cl.append({'clause_id':cid,'original_clause':text,'declarations':ns,'finding':finding,'status':'full_literal_clause_supported'})
clause('B3-01','Explicit q1,q2,q0,vStar and actual residual/M/incoming gradients.','Project.BirthWitnessGeometry','q₁_centered q₂_centered orthonormal vStar_unit zero_softmax zero_residual actual_moment actual_incoming gradient_q₁ gradient_vStar candidate_norms','Actual softmax CE residual and augmented moment are derived; no arbitrary matrix is substituted.')
clause('B3-02','All three singular values2,1,0; unique leading q1 up to sign; L2 values4 and17/5.','Project.BirthWitnessSpectral','gram_formula gram_basis gram_eigenvalues singular_values gradient_norm_formula gradient_norm_max unique_top_direction actual_gram gram_energy unit_top_gram_direction','The q0 basis direction is present; no centered-subspace restriction. Geometry.gradient_norms supplies both concrete squared norms.')
clause('B3-03','Omitting the zero bias row preserves the source outgoing singular direction.','Project.BirthWitnessSpectral','source_proposal_eq source_left_gram_eq source_left_gram_singular_squares source_positive_singular_values source_unique_top_direction','The 3x2 source proposal is explicitly derived from residuals and unaugmented inputs; its left Gram equals augmented M^T M.')
clause('B3-04','max over ||v||2<=1 of ||Mv||1=sqrt5, attained at vStar.','Project.BirthWitnessSpectral','l1_formula l1_unit_ball_bound l1_vStar l1_unit_ball_optimum','Full Fin3 unit ball, not just q1/q2 plane. Parseval includes q0; Geometry candidate norm plus Bounds.l1_gradients gives L1(q1)=2.')
clause('B3-05','Specified old model, fresh append, all old and new outgoing gradients zero, source outgoing scale1.','Project.BirthWitnessModel','old_state_logits initial_extends_old initial_coordinates initial_variance initial_logits old_raw_gradient_zero initial_rawGradient zero_old_and_outgoing_gradients source_proposal_scale_one','Full coordinate states are fresh; actual rawGradient equality identifies every block, including balanced output bias.')
clause('B3-06','Clip5 inactive for both actual full gradients, including source norm floor.','Project.BirthWitnessModel','actual_gradient_norm norms_below_five clipping_inactive source_norm_floor_bounds source_floor_factor_one source_clipping_inactive floor_after_eq_after','Full norms are2 andsqrt(17/5). Positive floor1/10^300 is bounded by5, proving the source multiplier equals1.')
clause('B3-07','Full ordinary Adam first step and frozen-newborn path coincide here.','Project.BirthWitnessModel','after_full_state after_incoming after_outgoing after_bias complete_step_loss after_ages_and_clock initial_evaluationCE','Parameter displacements and actual CE are derived from full update; old/new-outgoing parameters stay fixed, local ages/clock become1.')
clause('B3-08','Source beta, positive epsilon, eta and positive denominators.','Project.BirthWitnessBounds','source_hyperparameters source_denominators_positive source_complete_step_loss','sourceAfter expands to beta1=.9,beta2=.999,epsilon=1e-8,eta=.003 with clip5 and source floor; actual raw-gradient update, not an optimizer oracle.')
clause('B3-09','L1 values2,sqrt5 and positive-epsilon coefficient gap >=sqrt5-2-2epsilon>.236.','Project.BirthWitnessBounds','l1_gradients epsilon_score_gap_lower positive_epsilon_score_gap','No epsilon=0 substitution; accepted coefficient_lower and score_bounds preserve actual finite-epsilon fractions.')
clause('B3-10','A_X=16; exact D and H values, H(q1)<26,H(vStar)<23.','Project.BirthWitnessBounds','candidate_intervals width_values width_squares width_positive class_range_eq_width class_range_values curvature_exact curvature_bounds','Actual extrema are proved for all class coordinates and linked to classRange; Geometry.input_moment supplies16.')
clause('B3-11','Squared update norms<=1,2; initial CElog3 and combined remainder<36eta^2.','Project.BirthWitnessBounds','phi_square_le_one update_norms initial_loss actual_remainder combined_remainder_strict','Accepted actual batch_remainder is instantiated with actual input/residual and derived ranges/H; no Hessian or remainder premise remains.')
clause('B3-12','Full actual CE difference>.236eta-36eta^2=.000384.','Project.BirthWitnessBounds','frozen_loss_gap complete_ordinary_adam_loss_gap source_adam_strict_CE_gap','Endpoint has no hypotheses and refers to actual evaluationCE(sourceAfter), with both norm<=5 premises concretely discharged.')
findings=[
 'All clauses of both complete original passages, including the proof-only full-unit-ball L1 maximum, are supported by the conjunction of the reviewed declarations and actual definitions.',
 'The explicit-source computation derives residuals, old-gradient zeros and full-gradient norm; no arbitrary-stream or assumed-gradient model replaces actual tanh/CE training.',
 'Spectral uniqueness is proved over every unit Fin3 vector, including q0. The omitted bias row is proved zero through the actual sourceProposal/Gram identity.',
 'The source outgoing clamp is evaluated to1, source clip5 and norm floor are explicit, and the actual full source-parameter Adam state is connected to the frozen-path loss.',
 'The source phrase old updates are zero means parameter displacements. The reviewed state correctly advances all local ages and global clock; it does not freeze optimizer state.',
 'Finite positive epsilon, exact H/range constants, strict combined remainder and final384/1000000 CE gap are all separate checked claims with the final endpoint hypothesis-free.',
 'B1/B2 are existing dependency claims. Only9 direct accepted derivative/update/remainder bridges are repeated in this completion group; their accepted source hashes and actual types are unchanged.',
 'All88 new public theorem exports and29 definition exports were independently parsed from worker rawlogs; the97 theorem group was matched against current unified compiler types/axioms. Definitions are not counted as theorems.',
 'The geometry worker initial changed-source attempt is excluded as evidence; only final unchanged-source strict receipts and the unified frozen manifest are bound here. Historical attempts remain in the worker manifest.',
 'No open literal-source gap found. Completion remains conditional on the parent fresh same-kernel replay and immutable integration/checkpoint; this review applies zero canonical status changes and zero proof credit.'
]
for mod in mods:
    bindings[mod]['findings']=[x['finding'] for x in cl if any(n.startswith(mod+'.') for n in x['declarations'])]
    bindings[mod]['unified_type_log']=unified_log
claim={
 'source_record_id':c['id'],'source_stable_id':c['source_stable_id'],
 'disposition':'FULL_ORIGINAL_FIDELITY_PASS_UNIFIED_STRICT_PASS_FRESH_REPLAY_REQUIRED',
 'original_statement_verbatim':c['original_statement'],'statement_sha256':c['statement_sha256'],
 'canonical_source':c['canonical_source'],'canonical_proof_source':c['canonical_proof_source'],
 'source_proof_verbatim':c['source_proof']['verbatim_section'],'complete_source_metadata':metadata,
 'module_bindings':bindings,'final_source_sha256':dict(zip(mods,hashes)),
 'previous_accepted_partial_declaration_group':[], 'additional_accepted_dependency_declarations':old_names,
 'new_theorem_declarations':new,'complete_declaration_group':group,'complete_declaration_group_count':97,
 'new_theorem_count':88,'new_definition_count_excluded_from_theorem_count':29,
 'definition_bindings':definitions,'theorem_only_evidence':evidence,'clause_mapping':cl,
 'independent_findings':findings,'open_source_gaps':[],
 'full_review':{'whole_original_files_read':sources,'complete_four_lean_files_read':True,'new_endpoints_actual_export_reviewed':True,'historical_accepted_bridges_revalidated':True,'reviewer_compiler_commands':0},
 'strict_compile':{'passed':True,'frozen_module_manifest':info(FORMAL/(prefix+'unified/MODULE_MANIFEST.json')),'commands':info(FORMAL/(prefix+'unified/build/build_commands.json'))},
 'type_axiom_export':{'passed':True,'public_theorems':88,'definitions_excluded':29,'unified_group_theorems':97,'allowed_axioms':sorted(allowed),'raw_log':info(FORMAL/unified_log),'verified_declarations':info(FORMAL/'technical/verified_declarations.json')},
 'dependency_checks':{'direct_dependencies_export':info(FORMAL/'technical/lean_direct_dependencies.json'),'all_new_theorems_present':True,'source_claims':['F09-round4-B1','F09-round4-B2'],'accepted_bridges_source_and_type_unchanged':True},
 'recommendation':'Accept complete literal B3 source fidelity for these exact four frozen modules and the97-theorem conjunction. Parent may promote the existing claim only after fresh same-kernel replay and unified freeze pass. Do not add another canonical source record, count definitions, or extend this result to the wider numerical code interface.',
 'status_change_applied':False,'proof_credit_applied':0
}
out={
 'schema_version':1,'review_id':'R04-F07-B3-FULL-ORIGINAL-FIDELITY-v1','created_utc':datetime.now(timezone.utc).isoformat(),
 'reviewer':'/root/source_delta_review','disposition':claim['disposition'],'canonical_mutations':False,'proof_credit_applied':0,'top_level_source_records_added':0,
 'review_scope':'Complete literal B3 original interface and proof, common actual-model definitions and all four new modules, actual worker exports and current unified actual types/axioms; noncompiling independent review.',
 'accepted_checkpoint_manifest':info(accepted/'MANIFEST.json'),
 'control_observation':dict(info(control),mode='active',STOP_absent=True,STOP_json_absent=True,resume_id='RESUME01'),
 'claims':{c['id']:claim},'complete_source_groups':{c['id']:group},'complete_source_metadata':{c['id']:metadata},'source_group_findings':{c['id']:findings},
 'new_modules':bindings,'module_bindings':bindings,
 'integration_requirements':['Fresh parent same-kernel replay passes for the identical frozen65-module manifest.','Parent rechecks all source/type/definition hashes, integrates only the existing F09-round4-B3 record and preserves historical findings.','Freeze aggregate evidence and checkpoint before treating review as integrated proof credit.'],
 'assurance_limits':metadata['scope_limits']+['Review does not itself apply canonical or coordinator acceptance.'],
 'counts':{'new_modules':4,'new_public_theorems':88,'new_definitions_excluded':29,'previously_accepted_direct_bridges':9,'complete_group_theorems':97,'new_source_records':0,'proof_credit_applied':0},
 'resources':{'reviewer_compiler_commands':0,'training_runs':0,'canonical_writes':0,'output_directory':str(OUT.relative_to(ROOT))}
}
save('FULL_PARENT_COMPLETION_RECOMMENDATIONS.json',out)
save('CHECKS.json',{'passed':True,'raw_worker_public_theorem_count':88,'raw_worker_definition_count':29,'unified_theorem_type_and_axiom_matches':97,'accepted_bridge_source_type_matches':9,'immutable_worker_manifests_valid':worker_manifests,'whole_original_source_hashes_and_passages_match':True,'final_module_hashes_match':True,'definition_theorem_credit':0,'source_gaps':[],'fresh_replay_gate':'parent must validate separately'})
(OUT/'REVIEW.md').write_text('''# B3 full-original source fidelity review

**Recommendation:** the complete original B3 statement and proof are supported by the exact frozen four-module conjunction. Unified strict build and actual type/axiom exports pass. The parent must require its fresh same-kernel replay and frozen integration before applying proof credit.

The complete group contains **97 theorem/lemma declarations**: 88 new public theorems and 9 unchanged previously accepted derivative, Adam and remainder bridges. The 29 definitions are separately bound to actual compiler print bodies and never counted as theorems. One existing source claim, `F09-round4-B3`, is covered; no new canonical record is proposed.

The review includes the complete original interface and proof passages, with the exact original statement hash `5d48bff68e4a1370937a8e144c80a2e791317bfcd8aa116dfc2caf4166db5276`. It also covers the common actual-model definitions and all four complete Lean files. The raw worker exports and current unified exports are independently parsed and bound in the machine-readable recommendation.

The spectral proof includes the third basis direction q0 and every unit outgoing vector, yielding unique top direction +/-q1. The L1 optimum sqrt5 is proved over the full three-dimensional unit ball. The rectangular3x2 source proposal and augmented3x3 moment are distinguished and linked by their outgoing Gram operators.

The actual model derives softmax residuals, full raw gradients, zero old/outgoing parameter displacements and source proposal scale1. Clip5 with positive norm floor1/10^300 is explicitly inactive for both choices. The source betas.9/.999, epsilon1e-8 and rate.003 are bound to the complete ordinary Adam update. Local ages and clock advance to1; parameter constancy is not state constancy.

The actual input moment16, exact class ranges and H constants, positive-epsilon coefficient gap>.236, update norms and strict combined remainder<36eta^2 lead to the hypothesis-free actual CE endpoint greater than384/1000000. The generic frozen-old restriction is removed only through the proved zero parameter displacements in this specified initialization.

No literal source gap remains on the frozen hashes. The result is a real-arithmetic counterexample at a specified signed synthetic initialization. It asserts no stored-run occurrence, random-initializer reachability, default4/8-unit menu result, finite-precision correctness, generalization, later refit or later optimizer step. The wider code interface remains separate.

The review ran no compiler or experiment and modified no registry, theorem, paper or shared audit. The corpus package in the parent directory remains unchanged. The earlier geometry attempt whose source changed during checking is not used as evidence; final stable receipts and unified source bindings are used.
''')
files=[]
for p in sorted(OUT.rglob('*')):
    if p.is_file() and p.name!='MANIFEST.json': files.append({'path':str(p.relative_to(OUT)),'sha256':sha(p),'bytes':p.stat().st_size})
save('MANIFEST.json',{'review_id':out['review_id'],'created_utc':datetime.now(timezone.utc).isoformat(),'files':files,'file_count':len(files),'logical_bytes':sum(x['bytes'] for x in files),'canonical_writes':0,'proof_credit_applied':0,'source_record_additions':0})
print(json.dumps({'recommendations':info(OUT/'FULL_PARENT_COMPLETION_RECOMMENDATIONS.json'),'manifest':info(OUT/'MANIFEST.json'),'counts':out['counts']},ensure_ascii=False,indent=2))
