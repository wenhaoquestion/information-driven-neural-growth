"""Regenerate the delegated proof-to-source map; authoritative global status is separate."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'formal_verification_20261011'
SOURCES={
 'structural':'theory_line_20261011/manuscript/structural_recourse.tex',
 'adam':'theory_line_20261011/round2/manuscript/finite_adam_deletion.tex',
 'experiment':'experiment_line_20261011/round3/FORMALIZATION_INTERFACE.md',
 'paired':'theory_line_20261011/round3/research/COUPLED_PROOF.md'}
MODULES={
 'StructuralRecourse':('Project.Structural','F09-structural-recourse-thm-exchange','structural',r'\label{thm:exchange}',
   'Exact rational-risk replacement/global-optimum algebra. Dictionary realization remains a separate obligation.'),
 'StructuralLeastSquares':('Project.Structural','F09-structural-recourse-lem-risk','structural',r'\label{lem:risk}',
   'Attained minimum over every coefficient vector of the residualized Gram quadratic; squared-norm identification and dictionary construction remain separate.'),
 'StructuralAtomic':('Project.Structural','F09-structural-recourse-thm-path','structural',r'\label{thm:path}',
   'Count paths cross every old-count cut despite backtracking; zero-risk count paths need the full union and an explicit path attains it. The positive-risk B_w formula remains separate.'),
 'OptimizerMoments':('Project.Optimizer','F09-finite-adam-deletion-thm-bound','adam',r'\label{thm:bound}',
   'True moment recurrences, inherited state and zero-variance compatibility, clipped-coordinate bounds and finite displacement. Real arithmetic only.'),
 'OptimizerReachability':('Project.Optimizer','F09-finite-adam-deletion-thm-bound','adam',r'\label{thm:bound}',
   'Full finite scalar local-age Adam coordinate radius sum min(A_t,B_t), arbitrary bounded coordinate gradients, valid initial moments, positive denominators. Includes canonical initial ratio theorem.'),
 'OptimizerLossBoxes':('Project.Optimizer','F09-adam-nonlinear-enclosure','adam',r'For a row $x$',
   'Real nonlinear propagation through all trainable tanh-network coordinates; exact four-corner bilinear and gap-CE boxes, with end-to-end parameter-box-to-CE assembly.'),
 'StructuralNetwork':('Project.Network','F10-interface-state','experiment','## State, counts, birth, and deletion',
   'Real formula only, excluding Python correspondence, shape/state transformation implementation, and floating-point execution.'),
 'StructuralPairedDecisions':('Project.Paired','F09-round3-C3','paired','### R3-C3:',
   'Conditional deterministic round3 algebra. Future-gradient/curvature assumptions are not established properties of the learner.')}
OVERRIDES={
 'query_error_preserves_gap':('F09-structural-recourse-prop-stability','structural','Similarly, if every queried support risk'),
 'cached_deletion':('F10-interface-ablation','experiment','## Ablation identity and numerical fallback'),
 'cross_entropy_shift':('F10-interface-forward','experiment','## Model and empirical objective'),
 'deletion_competitiveness':('F09-adam-threshold','adam',r'\label{eq:threshold}'),
 'lower_bound_rejection':('F09-finite-adam-deletion-thm-bound','adam',r'\label{eq:reject}'),
 'prefix_curvature_estimate_counterexample':('F09-round3-C3','paired','It is only an estimate:'),
}
RISK_NAMES={'risk_den_pos','risk_nonneg','risk_pos','mixed_equals_deletion','mixed_risk_pos','compact_risk_zero','old_risk_zero','mixed_zero_iff'}
for name in RISK_NAMES:OVERRIDES[name]=('F09-structural-recourse-lem-risk','structural',r'\label{lem:risk}')
for name in ['common_shift_gain','common_shift_order','common_shift_statistic','common_shift_mean_score']:
 OVERRIDES[name]=('F09-round3-C0','paired','### R3-C0:')
for name in ['growth_statistic_interval','growth_gate_endpoints']:
 OVERRIDES[name]=('F09-round3-C4','paired','### R3-C4:')
for name in ['refit_or_discard_regret','improving_incumbent_preserves_discard']:
 OVERRIDES[name]=('F09-round3-C5','paired','### R3-C5:')
items=[]
for mod,(ns,parent,key,anchor,scope) in MODULES.items():
 p=BASE/'lean'/'Project'/(mod+'.lean'); text=p.read_text()
 for match in re.finditer(r'^(lemma|theorem)\s+(\w+)',text,re.M):
  name=match.group(2); end=text.find(':= by',match.start())
  pid,skey,sanchor=OVERRIDES.get(name,(parent,key,anchor))
  source=ROOT/SOURCES[skey]; source_text=source.read_text(); source_offset=source_text.find(sanchor)
  if source_offset<0: raise RuntimeError((name,sanchor))
  item={'declaration':ns+'.'+name,'module':'Project.'+mod,
   'lean_source':str(p.relative_to(ROOT)),'lean_line':text[:match.start()].count('\n')+1,
   'lean_source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
   'statement':text[match.start():end].strip(),'original_parent_id':pid,
   'source':SOURCES[skey],'source_line':source_text[:source_offset].count('\n')+1,
   'source_anchor':sanchor,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
   'scoped_claim':scope,'scoped_status':'compiled',
   'parent_status':'partial_not_automatically_completed_by_this_subclaim',
   'axiom_audit':'parent_unified_audit_pending','fidelity_review':'self_review_complete; independent_review_by_corpus_registry_in_progress',
   'dependency_modules':re.findall(r'^import (.+)$',text,re.M)}
  if name=='duplicated_activation_split': item['provenance']='Supporting lemma of linear-readout algebra; not a separately asserted experimental theorem.'
  if mod=='StructuralPairedDecisions' and pid=='F09-round3-C3':
   item['scoped_claim']='Sharp secant error for arbitrary discrete trajectories satisfying the stated curvature bound (shifted prefix [0,h]); quadratic attainment, constant second difference, prefix estimator equality and nonnegative CE interval transfer. No operational certification of future curvature.'
  if name=='prefix_curvature_estimate_counterexample': item['scoped_claim']='Concrete unrestricted real sequence d0=d1=d2=0,d3=1, with T=2,h1=h2=h=K=1: prefix curvature estimate and proposed radius are zero, next second difference and actual secant forecast error are one. All time/denominator domains are positive. This refutes using the observed prefix estimator as a general future bound, not the conditional secant theorem or actual-network reachability.'
  if name=='growth_statistic_interval': item['scoped_claim']='Scalar endpoint assembly only. The SE perturbation/projection contraction bound is a separate uncompleted premise, not credited as C4 completion.'
  if name=='refit_or_discard_regret': item['scoped_claim']='Selected menu membership, eligibility and per-eligible-candidate regret under completed-set minimum and sound discard floor assumptions. Includes no actual estimator validity or Python controller correspondence.'
  items.append(item)
unresolved=[
 'Hilbert dictionary construction, orthonormality and squared-residual identification with coefficientEnergy',
 'Full Gram eigenvalues and condition-number claims',
 'Exact minimum replacement gap and target perturbation projection estimate',
 'General positive atomic-path minimax B_w formula and discrete convex floor/ceiling evaluation',
 'Fresh conditional statistical audit and telescope',
 '42-step initialized-state Adam witness: state construction, nonlinear induction box, exact quantitative bounds, and abstract input-stream realization',
 'Vector-state concatenation/slicing, gradient formulas, scalar count/work code linkage, eligibility/tie program semantics',
 'R3-C1 coupled Adam history-norm perturbation and surrogate construction',
 'R3-C2/C2a coupled contrast-radius formulation (different from the proved round2 four-corner box)',
 'R3-C4 mean and SE interval construction from endpoint rectangles and centering-projection contraction',
 'All NumPy floating-point rounding guarantees, empirical outcomes, and future-curvature or residual-envelope availability']
obj={'schema_version':2,'date':'2026-10-11','mapping_is_not_parent_completion':True,
 'scope':'Delegated structural, optimizer, experimental formula and round3 paired-decision proofs; all theorem declarations listed, while definitions are dependency objects.',
 'declarations':items,'unresolved_original_targets':unresolved}
(BASE/'proof_notes'/'structural_mapping.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
print(f'{len(items)} public proof declarations mapped across {len(MODULES)} modules')
