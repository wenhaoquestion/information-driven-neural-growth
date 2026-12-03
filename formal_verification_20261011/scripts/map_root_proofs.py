from pathlib import Path
import re,json,hashlib
root=Path(__file__).resolve().parents[1];project=root.parent
spec={
'RetainedMoments':('phase4/new_research/evidence/manuscript/retained_theory.tex','F04-retained-theory-thm-ambiguity',31,'Deterministic finite-moment algebra and reconstruction components; no LP strong duality or statistical stopping theorem is assumed proved.'),
'FiniteHierarchy':('phase4/publication/finite/manuscript/sharp_source_mass.tex','F01-sharp-source-mass-thm-mass-bound',81,'Finite convex-risk and balancing dependencies; entropy perturbation, partition construction and asymptotic claims remain separate.'),
'FiniteEvidence':('phase3/manuscript/theory.tex','F03-theory-prop-movement',30,'Finite-input paired Bernoulli algebra or finite positive-alphabet KL inequality. Arbitrary-input conditional expectation and sequential stopping are not covered.'),
'PilotEnvelope':('additive_pilot_20261007/statistics/DERIVATION.md','F08-statistics-4',49,'Finite min/max and enclosure transfer or exact analytic exponential constants; does not prove Bernstein probability coverage or the actual oracle.'),
'PartitionEnumeration':('additive_pilot_20261007/statistics/DERIVATION.md','F08-statistics-1',15,'Complete/unique normal forms for four-state equivalence relations, at-most capacity filters, explicit refinement and strict kernel enumeration. A program equivalence proof to Python is not asserted.'),
'LogMoment':('phase4/publication/finite/manuscript/sharp_source_mass.tex','F01-sharp-source-mass-lem-log-moment',8,'Analytic logarithmic moment inequality on M>=1 and 0<=z<=M, including the continuous zero convention.'),
'Errata':('audit_20261007_phase8_10/reviews/stochastic_allcap_adjudication.md','F07-erratum-external-norm-line',70,'Counterexample to an external intermediate inequality, and corrected square bound; does not refute the external theorem.')}
items=[]
for module,(source,parent,line,scope) in spec.items():
 p=root/'lean/Project'/f'{module}.lean';s=p.read_text();ns=re.search(r'^namespace (\S+)',s,re.M).group(1)
 for mat in re.finditer(r'^(?:theorem|lemma) (\w+)\b',s,re.M):
  name=mat.group(1);ps=parent;src=source;ln=line;sc=scope
  if module=='RetainedMoments':
   if name in ['residual_witness_gain','residual_witness_feasible']:ps='F04-retained-theory-thm-lower';ln=104
   if name in ['historical_rectangle']:ps='F04-retained-theory-adaptive-transfer-with-historical-uncertainty';ln=172
   if name in ['indistinguishable_decision_impossible','two_state_model_valid','two_state_ambiguity_instance']:ps='F04-retained-theory-no-data-decision-obstruction';ln=56
  if module=='FiniteHierarchy':
   if name in ['exists_le_of_weighted_le','simultaneous_rounding']:
    ps='F07-unequal-weights-endpoint-lem-ext-rounding';src='phase9/research_20261007/manuscript/random_table_rounding.tex';ln=1;sc='Deterministic finite-table selection after expected ratio bounds. The random-channel representation and conditional Jensen bridge remain unformalized.'
  if module=='FiniteEvidence' and 'kl' in name:ps='F03-theory-thm-movement-lower';ln=170
  if module=='PilotEnvelope':
   if 'exponential' in name or name=='coverage_error_constant':ps='F08-statistics-3';ln=33
   if 'power' in name:ps='F08-statistics-5';ln=59
   if 'lipschitz' in name:ps='F08-statistics-2';ln=19
  if module=='Errata' and name=='bounded_amplitude_not_normalized':ps='F07-erratum-bounded-loss-fixed-scale';src='phase8/research_20261007_v2/PHASE8_DECISION_ZH.md';ln=42;sc='Scalar bounded-amplitude assumption permits smaller nonzero amplitudes; the full ratio-scaling theorem is not proved by this declaration.'
  if not (project/src).exists():src=source;ln=line
  items.append({'declaration':ns+'.'+name,'module':'Project.'+module,'lean_source':str(p.relative_to(project)),'lean_line':s[:mat.start()].count('\n')+1,'statement':s[mat.start():s.find(':= by',mat.end())].strip(),'original_parent_id':ps,'source':src,'source_line':ln,'source_sha256':hashlib.sha256((project/src).read_bytes()).hexdigest(),'scoped_claim':sc,'scoped_status':'awaiting_clean_build_and_axiom_audit','parent_status':'full_statement' if name=='scalar_logarithmic_moment' else 'partial_not_completed_by_this_subclaim','axiom_audit':'pending_parent_unified_audit','fidelity_review':'see audit/proof_critic.md; later modules pending independent review'})
(root/'proof_notes/root_mapping.json').write_text(json.dumps({'schema_version':1,'mapping_is_not_parent_completion':True,'declarations':items},indent=2,ensure_ascii=False)+'\n')
print(len(items))
