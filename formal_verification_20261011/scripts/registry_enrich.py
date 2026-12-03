#!/usr/bin/env python3
"""Append manually selected scope records and explicit scientific boundaries.

The selections below were read, not inferred from a successful regex match.
No proof status is promoted by this script.
"""
import ast
import hashlib
import json
import re
from pathlib import Path
from registry_build import ROOT,AUDIT,THEOREM,claim_from_match,sha,slug,family,write_json

P=AUDIT/'claim_registry.json'
r=json.loads(P.read_text()); claims=r['claims']; by={c['id']:c for c in claims}

def add_text(cid,path,start,end,title,kind='unnumbered_mathematical_claim',hypotheses=None,conclusion=None,notes=None,status='unformalized_source_statement'):
    if cid in by: return by[cid]
    full=(ROOT/path).read_text(); rows=full.splitlines(); body='\n'.join(rows[start-1:end])
    source={'path':path,'line_start':start,'line_end':end,'sha256':sha(full.encode()),'anchor':None}
    c={'id':cid,'family':cid.split('-')[0],'title':title,'kind':kind,'original_statement':body,'statement_sha256':sha(body.encode()),'canonical_source':source,'source_occurrences':[{**source,'mapping':'manually_selected_source_passage'}],'definitions':{'status':'passage_read','source_path':path,'context_line_start':1,'inherited_context_must_be_read':True},'hypotheses':{'status':'reviewed_scope_not_complete_formal_signature','items':hypotheses or [],'additional_preceding_hypotheses_possible':True},'conclusion':{'status':'reviewed_summary_with_verbatim_source','text':conclusion or body},'quantifier_order':{'status':'pending_formal_type_review','warning':'Preserve each source quantifier; review formula-versus-program scope separately.'},'dependencies':{'status':'manual_scope_links_incomplete','source_labels':[],'claim_ids':[],'unresolved_labels':[]},'source_proof':{'immediately_following_proof':None,'proof_sha256':None},'provenance_status':'current_unnumbered_or_contract','status':status,'lean':{'module':None,'declaration':None,'compilation_status':'not_attempted','axiom_status':'not_audited','transitive_axioms':None},'fidelity':{'status':'source_scope_reviewed_formal_statement_pending','reviewer':'corpus_registry','findings':notes or []},'paper':{'section':None,'label':None,'status':'unmapped'},'blocker':'Full formal type, proof, dependencies and independent statement-fidelity audit remain required.','supersedes':[],'superseded_by':[],'notes':notes or []}
    claims.append(c);by[cid]=c;return c

def section(cid,path,heading,title,**kwargs):
    lines=(ROOT/path).read_text().splitlines()
    start=next(i+1 for i,x in enumerate(lines) if x.startswith(heading))
    depth=len(heading)-len(heading.lstrip('#'))
    end=next((i for i in range(start,len(lines)) if re.match(r'^#{1,'+str(depth)+r'} ',lines[i])),len(lines)) if depth else len(lines)
    return add_text(cid,path,start,end,title,**kwargs)

# Every canonical environment was read. This is deliberately weaker than a
# formal-statement fidelity pass, which requires an actual Lean type.
for c in claims:
    if c['fidelity']['status']=='unreviewed':
        c['fidelity']={'status':'source_statement_read_context_review_pending','reviewer':'corpus_registry','findings':['Original theorem environment read; implicit definitions, complete quantifier elaboration and Lean correspondence are not yet certified.']}

# Historical statement variants: preserve mathematical changes independently;
# harmless label/tag edits map to their reviewed canonical counterparts.
candidates=[json.loads(s) for s in (AUDIT/'candidate_inventory.jsonl').read_text().splitlines()]
variant_map=[]
for x in candidates:
    if x['kind']!='unmapped_theorem_environment': continue
    path=x['path'];body=x['text'];target=None;disposition=None
    title=(re.match(r'\\begin\{[^}]+\}\[([^\]]*)\]',body) or [None,None])[1]
    if 'almost surely finite under both laws' in body:
        target='F03-theory-stopped-kl-as-finite'
        if target not in by:
            add_text(target,'phase4/publication/evidence/manuscript/theory.tex',123,134,'Sequential change of measure with explicit finite stopping',hypotheses=['Finite observation alphabet; positive P and Q probabilities.','Common stopping rule almost surely finite under both laws; common nondistinguishing initial information.','Error levels require the preceding definition of b_alpha_beta and its separation assumptions.'],notes=['Later source explicitly adds almost-sure stopping under both laws, absent from the phase3 statement. Infinite expected sample size needs a separate extended-real convention.'])
        disposition='corrected_hypothesis_variant_preserved_separately'
    elif 'Finite endpoint slopes do not characterize' in body:
        target='F06-smooth-generator-thm-bounded-slope-historical'
        add_text(target,path,x['line_start'],x['line_end'],'Historical fixed smooth generator construction with varying masses',notes=['A distinct historical construction; equal-mass theorem is stronger in mass scope, but no checked implication or reindexing yet covers this exact asymptotic witness.'])
        disposition='distinct_historical_true_claim_unformalized'
    elif 'compatible-optimizer reduction survives weights' in body:
        target='F07-weighted-triple-compatible-optimizer'
        add_text(target,path,x['line_start'],x['line_end'],'Compatible weighted quartet optimizers: obstruction form',notes=['Auxiliary mathematical result outside final numbered source; retained because the compatible-optimizer reduction is used in the upper-bound proof.'])
        disposition='additional_auxiliary_lemma'
    elif 'Quantified polynomial obstruction' in body:
        target='F07-weighted-kernel-quantified-obstruction'
        add_text(target,path,x['line_start'],x['line_end'],'Quantified polynomial curvature-kernel obstruction',notes=['K, Q_0 and L are defined earlier in this source and are essential hypotheses; the displayed numeric implications alone are not the target.'])
        disposition='additional_auxiliary_lemma'
    else:
        # Titles plus read passage comparison establish the following variants.
        matches=[c for c in claims if c['title']==title and c['family']==x['family']]
        if title=='Stochastic upper bound only': matches=[c for c in claims if c['id']=='F07-degree-upper-stochastic-consequence-of-the-restriction-proof']
        if title=='Phase 8 endpoint lower bound': matches=[c for c in claims if c['id']=='F07-unequal-weights-endpoint-thm-ext-weightdegenerate']
        if len(matches)==1:
            target=matches[0]['id'];disposition='manually_reviewed_semantic_duplicate_or_weaker_version'
            occ={'path':path,'line_start':x['line_start'],'line_end':x['line_end'],'sha256':x['sha256'],'anchor':None,'mapping':disposition,'review_notes':'Compared original passage: labels/tags/phase references or already-present weaker clause differ; mathematical closure still awaits canonical proof.'}
            if not any(o['path']==path and o['line_start']==x['line_start'] for o in matches[0]['source_occurrences']):matches[0]['source_occurrences'].append(occ)
        else: disposition='pending_manual_semantic_mapping'
    variant_map.append({'candidate_id':x['id'],'path':path,'line_start':x['line_start'],'claim_id':target,'disposition':disposition})
write_json(AUDIT/'historical_statement_mappings.json',variant_map)

old=by['F03-theory-lem-stopped-kl'];old['provenance_status']='historical_hypothesis_clarification_required';old['superseded_by']=['F03-theory-stopped-kl-as-finite'];old['notes'].append('Later publication explicitly assumes N almost surely finite under both laws. Preserve original wording; do not silently add this assumption or claim a counterexample has been established.') if not old['notes'] else None
old=by['F01-main-thm-mass-bound'];new=by['F01-sharp-source-mass-thm-mass-bound'];old['provenance_status']='superseded_true_weaker_bound_unformalized';old['superseded_by']=[new['id']];new['supersedes']=[old['id']]
old['notes']=['The earlier 10(2+log(1/gamma)) bound is superseded by 2+2sqrt(3+log(1/gamma)); no checked implication currently discharges the old record.']

# Unnumbered mathematical content in the pilot: select every substantive
# derivation section, not merely displayed equations or the final certificate.
pilot='additive_pilot_20261007/theory/FIRST_PASS_THEORY.md'
for n,title in [(1,'Canonical proper-loss amplitude and full-domain normalization'),(2,'Affine curvature scaling and cancellation of peak height'),(3,'Exact additive optimum of the ideal four-state gadget'),(4,'Finite polynomial approximation and amplitude error envelopes'),(5,'Endpoint-family geometric upper bounds'),(6,'Certified logarithm series and rational numerical envelopes')]:
    section(f'F08-pilot-theory-{n}',pilot,f'## {n}.',title,hypotheses=['Known exact positive state masses; one fixed canonical proper loss per candidate; full report domain [0,1].','Interior: 0 < epsilon <= 1/16, with stated finite polynomial constraints. Endpoint: 0 < d <= 1/4.'],notes=['Exact rational computation is not a substitute for a proved analytic enclosure linking the numbers to the target.'])
local='additive_pilot_20261007/theory/LOCAL_GRADIENT_SUPPORT.md'
for key,head,title in [('definition','## 全域损失','Global loss oracle and affine entropy invariance'),('tail','## 更强的有限尾界','Finite Chebyshev-kernel tail and hinge error bounds'),('interval','## oracle','Outward rational entropy and slope oracle'),('width','## 对正式功效','Uniform oracle widths across all power-event cell means')]:
    section('F08-local-oracle-'+key,local,head,title,hypotheses=['The fixed interior n=2048 candidate and its public rational enclosures.','Local narrow widths apply only away from both hinge needles; global fallback must remain valid on every report.'])
stats='additive_pilot_20261007/statistics/DERIVATION.md'
for n,title in [(1,'Population additive target and finite minimax enumeration'),(2,'Uniform posterior Lipschitz bound from integrated curvature'),(3,'Simultaneous conditional Bernstein posterior rectangle'),(4,'Rectangle contrast enclosure and fixed-loss Type-I error'),(5,'Candidate-specific power for actual moving-center interval program'),(6,'Uniform report-error enclosure for data-chosen reports'),(7,'Candidate-specific KL testing necessity')]:
    section(f'F08-statistics-{n}',stats,f'## {n}.',title,hypotheses=['Known positive masses; loss and test fixed before confirmation labels; IID observable state/Bernoulli-label observations.','Coverage is for every posterior under the same fixed public mass/loss pair; power is only at the specified reference alternative.'],notes=['All 15 partitions and 39 compatible hierarchy pairs share one four-dimensional coverage event.','A valid confidence rectangle alone does not prove that a particular interval algorithm has power; section 5 controls the actual returned lower endpoint.'])
ideal='additive_pilot_20261007/theory/ideal_check/IDEAL_EXACT_PROOF_ZH.md'
add_text('F08-ideal-independent-proof',ideal,1,len((ROOT/ideal).read_text().splitlines()),'Independent ideal-gadget enumeration and analytic proof',notes=['Independent duplicate/supporting proof; keep exact source and do not count finite assertions as independent experiments.'])

# Phase 6 has only one numbered proposition but several consequential proofs.
p6='phase6/manuscript/theory.tex'
add_text('F05-p6-birth-and-direction',p6,81,122,'Zero-coefficient birth, rank-one risk polynomial and oracle direction',hypotheses=['Finite unit vector v, Gaussian centered quadratic model with independent zero-mean noise; intercept fixed.'],notes=['The scalar refit oracle is not the implemented factor-Adam update.'])
add_text('F05-p6-auc',p6,132,170,'Log-budget trapezoid weights and invariances',hypotheses=['Five strictly increasing positive budget caps; each risk from its own completed run.'],notes=['Weights sum to one and are unchanged by common positive budget scaling and logarithm base. Neither a continuum performance claim nor a runtime dominance theorem.'])
add_text('F05-p6-iut',p6,172,217,'Intersection-union Type-I control conditional on valid component tests',hypotheses=['Each component p-value is valid for its own null; no independence across comparisons required.'],notes=['This theorem does not certify the empirical t-test component calibration or exact finite-sample normality.'])

# Independent initialized-state vs executed-continuation distinctions.
adam='theory_line_20261011/round2/manuscript/finite_adam_deletion.tex'
add_text('F09-adam-threshold',adam,38,42,'Deletion competitiveness against continuation alone',hypotheses=['Finite real empirical losses; q deleted units; continuation always eligible; lexicographic narrower-width tie rule.'],conclusion='Delta <= min(0.002,0.001 q) is equivalent to eligibility and no worse score than continuation; another eligible candidate can still win.')
add_text('F09-adam-nonlinear-enclosure',adam,82,96,'Parameter-box propagation through tanh and cross-entropy',hypotheses=['Every real parameter coordinate lies in its declared finite interval; nonempty finite class set and valid label.'],notes=['No independence among coordinates assumed. NumPy endpoints are not proved outward-rounded.'])
add_text('F09-structural-target-scaling', 'theory_line_20261011/manuscript/structural_recourse.tex',200,201,'Target-energy scaling of the structural price',notes=['Unbounded width ratio at fixed lambda uses target energy m; normalizing target energy divides the admissible price by m.'])
add_text('F09-structural-reachability', 'theory_line_20261011/manuscript/structural_recourse.tex',203,206,'Static greedy avoidance and late-library reachability',notes=['The trap is state-conditioned. A greedy learner with the complete library can choose the compact group immediately. Late revelation is an explicit separate premise.'])

# Experimental formulas are encoded as idealized mathematical contracts;
# program-level and floating-point correspondence is a separate open obligation.
interface='experiment_line_20261011/round3/FORMALIZATION_INTERFACE.md'
for key,heading,title in [('forward','## Model and empirical objective','Tanh model, stable cross-entropy and accuracy tie semantics'),('state','## State, counts, birth, and deletion','Shape, allocated parameter/state-byte counts, birth and synchronized deletion'),('gradient','## Gradient and local-age Adam update','Mean-CE gradient and coordinate-age clipped Adam recurrence'),('streams','## Streams and candidate menu','Width-independent data permutations and structural action menu'),('ablation','## Ablation identity and numerical fallback','Exact cached ablation identity and engineering fallback semantics'),('selection','## Final structural selection and screening','Eligibility, deterministic lexicographic choice and screen limitations'),('work','## Declared resource functionals','Declared integer work functionals and accounting exclusions'),('discovery','## Architecture comparison and discovery-cost definitions','Conditional architecture comparison and amortized discovery cost')]:
    section('F10-interface-'+key,interface,heading,title,kind='mathematical_program_contract',hypotheses=['Valid finite array shapes; real arithmetic for algebraic identities; finite loss vectors and N > 1 for empirical SE.','Byte formula assumes float64 p/m/v and int64 ages/IDs/births; it excludes other memory.'],notes=['Formula proof does not certify NumPy floating-point execution, operation-order equivalence, generalization, empirical speed or rank preservation.'])

def code_contract(path,name,key,title,notes):
    t=(ROOT/path).read_text();tree=ast.parse(t)
    node=next(n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name)
    return add_text(key,path,node.lineno,node.end_lineno,title,kind='program_contract_source',notes=notes)
controller='experiment_line_20261011/round2/code/controller.py'
for name,title in [('forward','Forward dimensions and logits'),('losses','Stable mean-cross-entropy source correspondence'),('gradients','CE gradient tensor identities'),('adam','Clipped local-coordinate-age Adam'),('grow','Function-preserving birth with preserved retained state'),('remove','Synchronized dense deletion and retained-state identity'),('select_candidate','Eligibility and lexicographic tie policy'),('train','Charged-fit-step budget guard'),('batches','Width-independent seeded minibatch permutation')]:
    c=code_contract(controller,name,'F10-code-'+name,title,['Program body preserved for correspondence work; no claim of floating-point or whole-program correctness.'])
    c['dependencies']['claim_ids']=['F10-interface-'+({'forward':'forward','losses':'forward','gradients':'gradient','adam':'gradient','grow':'state','remove':'state','select_candidate':'selection','train':'work','batches':'streams'}[name])]
code_contract('experiment_line_20261011/round2/stage_a/code/cached_rank.py','rank_units_cached','F10-code-cached-ranking','Cached ablation ranking and complete legacy fallback',['The tolerance is an engineering rule, not a proved universal roundoff enclosure. Float64 results with gaps above tolerance are not mathematically certified to preserve all score orderings.'])

# Explicit historical false/withdrawn interpretations; these never disappear
# through deduplication or by replacing them with corrected formula records.
scale='phase8/research_20261007_v2/PHASE8_DECISION_ZH.md'
ss=(ROOT/scale).read_text().splitlines();i=next(i+1 for i,x in enumerate(ss) if '固定损失尺度' in x)
c=add_text('F07-erratum-bounded-loss-fixed-scale',scale,i,i,'Withdrawn bounded-loss implies fixed-scale interpretation',kind='withdrawn_interpretation',status='refuted_original_pending_formal_counterexample',conclusion='An upper bound on loss values does not fix a positive absolute scale.',notes=['Accepted historical RE-01 correction: positive rescaling preserves boundedness and all hierarchy ratios while shrinking absolute excess risks. Original source unchanged.'])
c['correction_source']='audit_20261007_phase8_10/corrections/PHASE8_SCALE_ERRATUM_ZH.md'
oldreport='experiment_line_20261011/REPORT.md';ol=(ROOT/oldreport).read_text().splitlines();hits=[i+1 for i,x in enumerate(ol) if ('allocated' in x.lower() and 'nonzero' in x.lower())]
c=add_text('F10-erratum-allocated-nonzero',oldreport,hits[0],hits[0],'Withdrawn equality of dense allocated and nonzero parameter counts',kind='withdrawn_empirical_claim',status='refuted_original_empirical_counterexample',conclusion='Dense allocated count and nonzero count differ in 30 of 54 preserved pilot models.',notes=['Recorded counterexample has 1735 allocated and 1703 nonzero parameters. Frozen arrays, not a theorem about all models, establish the empirical correction. No historical data changed.'])
c['correction_source']='experiment_line_20261011/round2/ERRATUM.md'

# Additional unnumbered arguments and stable Round 3 interface claims.
add_text('F06-sketch-fd-storage-corollary','phase7/manuscript/sketch.tex',41,51,'Frequent Directions query-tail and declared real-coordinate storage corollary',hypotheses=['Frobenius-isometric symmetric vectorization p=d(d+1)/2; n>0; integers 0<=k<ell<=p; norm(B)<=R, with Sy and Hbar stored exactly.'],conclusion='Classical matrix-sketch tail bound transfers to uniform residual-query error R||A-A_k||_F^2/[2n(ell-k)] with ell*p+2p stored real coordinates plus count/workspace.',notes=['Approximate query result, not a new sketch algorithm, population-risk theorem or exact-query dimension lower bound. Matrix-sketch lower bounds do not automatically restrict to polynomial feature rows.'])
add_text('F07-fixed-weight-comparison','phase8/research_20261007_v2/manuscript/unequal_weights_endpoint.tex',14,39,'Fixed positive weights preserve the degree envelope with weight-dependent constants',hypotheses=['Positive probability vectors p,q; constants 0<ell<=u and ell*q_i<=p_i<=u*q_i; same finite source locations and strictly convex generator.','Hierarchy ratios are evaluated only where the relevant flat costs are positive; zero-cost branches require the source conventions.'],conclusion='ell D_q(W)<=D_p(W)<=u D_q(W), hence (ell/u)rho_q<=rho_p<=(u/ell)rho_q; for every fixed positive four-state vector p the envelope is Theta_p(r/log r).',notes=['The constants depend on the fixed positive masses. This does not give a uniform bound when the minimum mass vanishes with degree.'])
add_text('F07-endpoint-features-insufficient','phase8/research_20261007_v2/manuscript/curvature_hierarchy.tex',406,414,'Infinite flatness and persistent endpoint nonmonotonicity do not suffice for divergence',hypotheses=['gtilde(0)=0 and gtilde(x)=exp(-1/x)(2+sin(x^-3)) for x>0; a twice-integrated generator; four equal positive masses.'],conclusion='gtilde is smooth and flat at zero, positive in the interior and persistently nonmonotone; g0<=gtilde<=3g0 yields the uniform all-capacity price bound 384.',notes=['This is a counterexample to sufficiency of two necessary features, not a classification of all smooth generators.'])
add_text('F07-erratum-external-norm-line','audit_20261007_phase8_10/reviews/stochastic_allcap_adjudication.md',70,77,'External intermediate square inequality is false; project replacement is independent',kind='refuted_external_intermediate_claim',status='refuted_original_pending_formal_counterexample',conclusion='(2a+b)^2<=4a^2+2b^2 is false at a=b=1. This does not refute the cited final clustering lemma.',notes=['Source review records a legal one-dimensional geometry with intermediate sums 18 and 12; nearest whole-cell assignment still costs 10, below 12.','The project proves 3V+2 target independently and does not rely on the false line.'])
section('F10-round3-fixed-training-search',interface,'## Round 3 fixed-training, stopping, and search definitions','Fixed schedules, resumed Adam, lexicographic checkpoint search and charged budget',kind='mathematical_program_contract',hypotheses=['Fixed valid inherited network shapes and finite metrics; fixed fit/development splits, schedules, width/rate menus and specified tie order.'],notes=['Schedules, deterministic selection and resource accounting are proof targets; empirical calibration, quality, floating-point safety and new confirmation are not consequences.','Reused pilot seeds and exposed tests are not independent fresh confirmation; conditional-width fitting must preserve its discovery dependency.'])
r3='theory_line_20261011/round3/FORMALIZATION_INTERFACE.md'
for key,title,extra in [
 ('C0','Common continuation shift preserves midpoint ranking and eligibility',['Unconditional real finite-vector identity for fixed widths. Does not prove a general impossibility for continuation-aware predictors.']),
 ('C1','Conditional coupled finite-Adam trajectory perturbation',['Requires a valid simultaneous future gradient residual envelope A at every time/coordinate; a prefix defect does not supply A. Initial actual/surrogate states and ages agree; continuation/candidate states need not agree.']),
 ('C2','Conditional nonlinear endpoint CE enclosure',['Requires actual endpoint coordinate error arrays. Includes hidden-feature movement and class contrasts; outward floating-point rounding remains separate.']),
 ('C3','Sharp conditional paired-loss secant remainder',['Requires all discrete curvatures on the complete prefix-to-endpoint range bounded by C_i. A measured two-prefix secant difference is not such a bound.']),
 ('C4','Exact-controller growth and deletion eligibility intervals',['Requires simultaneous valid per-example endpoint loss intervals, central vector within them, N>=2; strict growth and weak deletion inequalities retained.']),
 ('C5','Abstain/refit conditional local endpoint regret',['Requires sound score lower bounds/ineligibility and exact completed eligible incumbent; discarded branches bounded against incumbent at their discard times. Score regret does not prove tie-selected branch identity or later trajectory quality.'])]:
    c=section('F09-round3-'+key,r3,'### R3-'+key+' —',title,hypotheses=extra,notes=extra)
    c['source_stable_id']='R3-'+key
    c['dependencies']['status']='manually_reviewed_conditional_dependency_routes'
    c['dependencies']['claim_ids']={'C0':[],'C1':[],'C2':[],'C3':[],'C4':[],'C5':[]}[key]
    c['dependencies']['alternative_input_routes']={'C2':['F09-round3-C1 may supply endpoint bounds'],'C4':['F09-round3-C2 or F09-round3-C3 may supply intervals'],'C5':['F09-round3-C4 may supply sound eligibility certificates']}.get(key,[])
    c['source_proof']['path']='theory_line_20261011/round3/research/COUPLED_PROOF.md'
    c['source_proof']['sha256']=sha((ROOT/c['source_proof']['path']).read_bytes())
section('F09-round3-scope-correction',r3,'## 5. Corrected Round 2 scope','Executed-continuation interface and actual-gradient reachability correction',kind='scope_correction',notes=['The old initialized-state obstruction is retained with its original restricted observation interface. It does not transfer to already-executed continuation observations, and actual network gradient-history reachability remains open.'])
# Repair exact source ranges of earlier manual selections without silently
# replacing a changed statement: retain the previous source identity as history.
for cid,path,a,b in [
 ('F03-theory-stopped-kl-as-finite','phase4/publication/evidence/manuscript/theory.tex',123,134),
 ('F09-adam-threshold','theory_line_20261011/round2/manuscript/finite_adam_deletion.tex',38,42),
 ('F09-adam-nonlinear-enclosure','theory_line_20261011/round2/manuscript/finite_adam_deletion.tex',82,96),
 ('F09-structural-target-scaling','theory_line_20261011/manuscript/structural_recourse.tex',200,201),
 ('F09-structural-reachability','theory_line_20261011/manuscript/structural_recourse.tex',203,206)]:
    c=by[cid]; full=(ROOT/path).read_text();body='\n'.join(full.splitlines()[a-1:b])
    if c['original_statement']!=body:
        c.setdefault('source_selection_history',[]).append({'source':c['canonical_source'],'original_statement':c['original_statement'],'reason':'Corrected source passage boundaries; no historical file edited.'})
        source={'path':path,'line_start':a,'line_end':b,'sha256':sha(full.encode()),'anchor':None}
        c['canonical_source']=source;c['original_statement']=body;c['statement_sha256']=sha(body.encode());c['source_occurrences']=[{**source,'mapping':'manually_selected_source_passage'}]

# Review notes are precise scope controls, not substitute mathematical premises.
family_notes={
 'F01':['All source masses are strictly positive and normalized when interpreted as probabilities. Empty cells are omitted. Shannon logarithms are natural.','Hierarchy ratios require positive flat denominators; cost-inequality versions separately cover zero optima. General proper-loss endpoint results concern excess risk, not automatically total risk.'],
 'F02':['Population loss and observation-interface restrictions are essential. Indistinguishability of (activation,label,residual) is not indistinguishability when input-residual moments are observed.','High-order joint asymptotics require p(t) tending to zero and the specified finite-radius domain; fixed positive weights and variable weights are different regimes.'],
 'F03':['Audit data must be fresh conditionally on the full pre-audit history. Frozen predictions and predictable error allocations are required.','Brier loss is the scalar (Y-p)^2; the paired difference lies in [-1,1]. Independent observation cost is not training work.'],
 'F04':['Finite known state masses, retained linear moments and specified error vector define the ambiguity set.','The full exact ambiguity theorem includes primal feasibility, attained LP dual equality, and the L1-distance characterization. One direction or an assumed separation witness does not finish the theorem.'],
 'F05':['Gaussian centered quadratic population model, symmetric matrices, and independent fresh test inputs are separate from empirical factor-Adam training.','Sample reuse invalidates fresh-block conditional unbiasedness; retained label moment S_n minus B is not generally the empirical residual S_n-T_n(B)-c Hbar/2.'],
 'F06':['Bayes risks and fitted risks have different quantifiers; infima need not be attained without additional assumptions.','Continuous-summary dimension concerns every empirical residual query at fixed known n; it is not a trajectory memory theorem or a population-risk theorem.'],
 'F07':['Keep fixed generator, fixed positive weights, equal weights, arbitrary degree-dependent weights and arbitrary source sizes distinct. Constants and thresholds must have the source dependence.','Phase10 only concerns the last two capacities (N-2,N-1). Restricted indicator leaves are not unconstrained neural width.'],
 'F08':['Known masses, fixed public loss and IID state-label observations are essential; confirmation arrays and one-shot locks must not be regenerated.','Uniform Type-I error is over the entire posterior class for one fixed p/loss; the 80% power claim is candidate-specific for the actual interval program.'],
 'F09':['Fixed-feature exact-refit results do not describe freely trained hidden features. The full dictionary union is dependent.','The Adam witness varies an initialized first moment. Actual CE-training-history reachability is not established; the executed continuation losses differ.'],
 'F10':['Real-arithmetic function preservation and score algebra do not certify floating-point evaluation or measured performance.','Operation proxies and ndarray byte counts are accounting definitions, not hardware FLOPs, RSS, or total scientific-development cost.'],
}
for c in claims:
    for n in family_notes.get(c['family'],[]):
        if n not in c['notes']:c['notes'].append(n)

write_json(P,r)
write_json(AUDIT/'manual_scope_review.json',{'reviewer':'corpus_registry','reviewed':'All 133 canonical assertion environments, the 28 unmatched assertion occurrences, selected complete pilot derivations, full current round3 experiment and theory interfaces, controller core, structural manuscript and finite-Adam target/proofs; scoped Lean modules recorded separately.','status':'partial_source_scope_review_not_formal_fidelity','theorem_alias_check':{'all_declared_names':['corollary','definition','lemma','proposition','remark','theorem'],'all_used_assertion_environment_occurrences':400,'unexpected_aliases':[]},'uncertainties':['All consequential inline prose across 16k+ lines has not yet been fully classified.','Independent scoped Lean reviews are hash-bound in declaration_fidelity_reviews.json; only those with matching current kernel evidence may be promoted.','Dependencies inferred from references are not a completed mathematical proof DAG.']})
print(json.dumps({'registry_records':len(claims),'historical_mappings':len(variant_map),'unresolved_variant_mappings':sum(v['claim_id'] is None for v in variant_map)}))
