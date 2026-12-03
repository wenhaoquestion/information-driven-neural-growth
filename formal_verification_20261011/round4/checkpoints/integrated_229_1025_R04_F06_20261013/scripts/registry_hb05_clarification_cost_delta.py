#!/usr/bin/env python3
"""HB05 additive clarification overlay and exact five-claim cost intake.
Original claim objects and historical proposal/source bytes are immutable.
Re-running verifies the applied receipt without regenerating frozen artifacts.
"""
import hashlib, json, shutil
from datetime import datetime, timezone
from pathlib import Path
B=Path(__file__).resolve().parents[1]; R=B.parent
J=lambda p:json.loads(p.read_text())
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
S=lambda s:hashlib.sha256(s.encode()).hexdigest()
def W(p,x):
 p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def freeze(src,dest):
 dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists(): assert H(src)==H(dest),(src,dest)
 else: shutil.copyfile(src,dest)
 return {'original_path':str(src.relative_to(R)),'frozen_path':str(dest.relative_to(B)),'sha256':H(dest),'bytes':dest.stat().st_size}
def manifest(folder,extra):
 files=[{'path':str(p.relative_to(B)),'sha256':H(p),'bytes':p.stat().st_size} for p in sorted(folder.rglob('*')) if p.is_file() and p.name not in ['MANIFEST.json','APPLICATION_RECEIPT.json']]
 W(folder/'MANIFEST.json',{'schema_version':1,'created_utc':now,**extra,'files':files,'file_count':len(files),'total_bytes':sum(f['bytes'] for f in files)})
control=J(R/'research/continuous_20261012/CONTROL.json')
assert control['mode']=='active' and not any((R/'research/continuous_20261012'/s).exists() for s in ['STOP','STOP.json'])
C=B/'round4/source_clarifications/HB05_20261013_v1'; D=B/'round4/source_deltas/cost_20261013_v1'
regpath=B/'audit/claim_registry.json'; reg=J(regpath)
if (D/'APPLICATION_RECEIPT.json').exists():
 receipt=J(D/'APPLICATION_RECEIPT.json')
 for folder in [C,D]:
  for f in J(folder/'MANIFEST.json')['files']: assert H(B/f['path'])==f['sha256']
 old=J(D/'prior_registry.json'); by={c['id']:c for c in reg['claims']}
 assert all(by[c['id']]==c for c in old['claims'])
 for c in J(D/'claims.json')['claims']: assert by[c['id']]==c
 print(json.dumps({'already_applied':True,'receipt':str((D/'APPLICATION_RECEIPT.json').relative_to(B)),'source_records':len(reg['claims'])})); raise SystemExit
now=datetime.now(timezone.utc).isoformat(); old_bytes=regpath.read_bytes(); old_claims=reg['claims'].copy()
assert len(old_claims)==215,len(old_claims)
reviewdir=R/'research/continuous_20261012/reviews'
review=J(reviewdir/'HB05_27_ASSERTION_GROUPING_REVIEW.json')
source_delta=B/'round4/source_deltas/semantic_20261013_v1/claims.json'
assert H(source_delta)=='15b3b340629356a656090903cec5a0d68fdf7fd0d9765ef707a77fff04616258'
by={x['id']:x for x in old_claims}; original27=J(source_delta)['records']; assert len(original27)==27
assert all(by[c['id']]==c for c in original27)
reviewfiles=[]
for n in ['HB05_27_ASSERTION_GROUPING_REVIEW.md','HB05_27_ASSERTION_GROUPING_REVIEW.json','HB05_POPULATION_BRIDGE_SCOPE_CHECK.json','HB05_SEMANTIC_INVENTORY_AUDIT.md']:
 reviewfiles.append(freeze(reviewdir/n,C/'frozen_reviews'/n))
clarified={
 'SRC-F09-recourse-population-realization':{
  'clarification':'For every finite-dimensional actual dictionary span V, y and resident features in V, random X with finite second moments and E[X X^T]=I_V, and arbitrary fixed real coefficients c, E[(<y,X>-sum c_u<u,X>)^2]=||y-sum c_u u||^2. Taking the infimum (or attained minimum) over c on both sides gives R_y(S). Equality to R_y(S) at a fixed c requires c to be a minimizing coefficient vector. In the source construction m>n>=2 and dim V=m+n-1; uniform X on the 2 dim(V) signed orthonormal basis vectors scaled by sqrt(dim V) is a bounded isotropic witness.',
  'impact':'Repairs the fixed-coefficient versus optimized-risk quantifier mismatch. Both the population expectation bridge and bounded actual-span witness remain pending. This does not refute or alter the already proved optimized Hilbert risk formula.',
  'required_conjuncts':['Second-moment identity on the actual dictionary span and square-integrability of all linear predictions.','Fixed-coefficient equality to unminimized residual squared.','Passage through minimization (and attainment if a min is written) to R_y(S); alternatively state optimality of c.','Bounded signed-basis probability construction, exact normalization, isotropy, and actual span dimension m+n-1.'],
  'status':'pending_source_quantifier_clarification','kernel_credit':0},
 'SRC-F09-recourse-telescope-scope':{
  'clarification':'Let F_0,...,F_T be a finite retained-state potential sequence with F_t>=0 and tau>0. Let A be the accepted transition indices and assume F_t-F_(t+1)>=tau for each t in A. Set U=sum over t not in A of max(F_(t+1)-F_t,0). Then |A| tau <= F_0-F_T+U <= F_0+U. In particular, if all uncounted retained-state transitions are nonincreasing, U=0 and |A|<=F_0/tau. Comparisons only against a potentially worsening continuation do not supply accepted drops relative to the actual preceding retained state.',
  'impact':'Makes the entire transition model explicit and retains the final potential. The original word requires is a scope caveat, not a sufficiency theorem or a newly refuted theorem. A failure example is a separate obligation, not a substitute for the valid telescope.',
  'required_conjuncts':['Finite path with every retained-state transition indexed, including uncounted continuation transitions.','Strictly positive tau and accepted-state drop measured from the actual preceding retained state.','Either all uncounted transitions nonincreasing or explicit total positive variation U.','Exact telescoping inequality retaining -F_T, followed by nonnegativity simplification.','Separate example showing a worsening continuation comparator alone is insufficient.'],
  'status':'pending_transition_model_clarification','kernel_credit':0}}
overlays=[]
for rr in review['records']:
 c=by[rr['id']]; assert c['statement_sha256']==rr['statement_sha256']==S(c['original_statement'])
 assert c['original_statement']==rr['original_statement']
 assert c['status']=='unformalized_source_statement'
 q={'id':c['id'],'original_statement_sha256':c['statement_sha256'],'original_statement':c['original_statement'],'original_source':c['canonical_source'],'original_source_context':c.get('source_context',rr.get('source_context',{})),
 'required_inherited_domain':rr['required_inherited_domain'],'all_conjuncts_and_limits':rr['conjuncts_and_limits'],
 'nonduplicate_reason':rr['nonduplicate_reason'],'compared_old_record_ids':rr['compared_old_record_ids'],
 'clarification': 'The original statement is unchanged; interpret it with the complete inherited domain and every conjunction recorded here.',
 'impact':'No proof credit and no parent closure transfer. All conjunctions must be discharged before this unchanged grouped record can close.',
 'required_conjuncts':[rr['conjuncts_and_limits']],'status':'pending_complete_domain_and_conjunction_obligations','kernel_credit':0}
 q.update(clarified.get(c['id'],{})); overlays.append(q)
assert len(overlays)==27
W(C/'clarifications.json',{'schema_version':1,'id':'HB05-CLARIFICATION-v1','created_utc':now,'original_delta_path':str(source_delta.relative_to(B)),'original_delta_sha256':H(source_delta),'preserves_all_original_claim_objects':True,'semantic_denominator_complete':False,'review_inputs':reviewfiles,'records':overlays,'source_record_count_added':0,'kernel_credit':0})
md=['# HB05 source clarification overlay','', 'All 27 original records, statements, source bytes and pending statuses remain unchanged. This versioned overlay supplies complete domain and conjunction obligations; it grants zero kernel credit. It is not a replacement statement or an assertion that the entire corpus is inventoried.','']
for q in overlays:
 md += ['## '+q['id'],'', '**Original SHA-256:** `'+q['original_statement_sha256']+'`','', '**Original statement**','',q['original_statement'],'','**Inherited domain:** '+q['required_inherited_domain'],'','**All conjuncts and limits:** '+q['all_conjuncts_and_limits'],'','**Clarification:** '+q['clarification'],'','**Impact:** '+q['impact'],'','**Status:** pending; zero kernel credit.','']
(C/'README.md').write_text('\n'.join(md))
manifest(C,{'id':'HB05-CLARIFICATION-v1','source_record_count_added':0,'original_records_preserved':27,'kernel_credit':0})
# Freeze exact five-claim interface and bounded supporting text/arithmetic artifacts.
T=R/'theory_line_20261011/round4/pilot_review'; interface=T/'FORMALIZATION_DELTA_COST_v1.md'
assert H(interface)=='86c9d339d1acded0f095d17797a5d1d246d1f656eada53ec7907c835dae85fb4'
files=[]
for name in ['FORMALIZATION_DELTA_COST_v1.md','COST_CROSSOVER_REVIEW.md','MECHANISM_NEXT_QUESTION.md','EVIDENCE_REVIEW_v1.md','cost_crossover_calculations.json','mechanism_ledger_audit.json']:
 p=T/name;files.append(freeze(p,D/'frozen_sources'/p.relative_to(R)))
(D/'prior_registry.json').write_bytes(old_bytes)
W(D/'frozen_manifest.json',{'schema_version':1,'snapshot_utc':now,'files':files,'file_count':len(files),'bytes':sum(f['bytes'] for f in files),'mismatches':[]})
meta={
 'A1':(['Real affine coefficients; M real, or natural M with its declared lower admissible bound.','Positive c_B-c_A only in the division case; equal and reversed slopes remain separate.'],['Affine difference identity and strict crossover iff.','First admissible natural integer strictly above the ratio, including equality at integer boundaries.','Equal/reversed slopes and nonnegative-M intercept/slope dominance.','Exact reported rational substitutions 28/45 and conditional 20/39 with their distinct premises; future coefficients are not inferred.']),
 'A2':(['M>=0, S>=0, H_S>0, H_S=H_N+H_B and the exact conservative/incremental cost definitions.','M>0 for division; S>0 only for a strictly positive limiting gap.'],['Positive conservative-minus-dynamic gap.','Exact incremental plus declared sunk-cost reconciliation.','Per-fit identity and limit S.','Repeated discovery assumption and distinct alternative reuse policies preserved.']),
 'A3':(['Nonempty finite index set; S_i>0, D_i>rho S_i; weights nonnegative with strictly positive total.'],['Weighted difference strictly positive.','Weighted reference denominator strictly positive and ratio >rho.','Observed eight-pair scope, no changed frozen weights or unseen-seed guarantee.']),
 'A4':(['Disjoint nonnegative real components B,U,O; S>0,rho>0; D=B+U+O,T=rho S.','0<=r_U<=U,0<=r_O<=O,N>=0 with exact revised-cost definition.','U>0 for the required-saving fraction.'],['Cost-ceiling equivalence to removed-minus-new charges.','All-U-removal lower cost and failure condition.','All-O-removal required U fraction; negative bound is vacuous.','Further nonfit saving bound and residual allowance.','Source-ledger numeric substitutions, final-branch selection semantics, midpoint executed charges and no duplicate waiver retained as separate adapter obligations.']),
 'A5':(['Fixed finite trace of disjoint nonnegative charges; K exactly the specified continuation-winning waivers and R every retained entry.','Candidate family preserves retained entries and edit-winning implementations, removes at most K and adds N>=0.'],['Every member has C>=R+N>=R.','R>rho S excludes the target within precisely this family.','Any broader successful revision must save at least R-rho S+N additional retained cost.','Exact observed aggregate substitution and five-pass/three-fail scope; no causal trajectory, implementability, quality or universal controller inference.'])}
lines=interface.read_text().splitlines(keepends=True); records=[]
for key,(hyp,obligations) in meta.items():
 stable='R04-T02-'+key; cid='F10-round4-cost-'+key
 assert cid not in by
 start=next(i for i,l in enumerate(lines,1) if l.startswith('## '+stable+':'))
 end=next(i for i in range(start+1,len(lines)+1) if lines[i-1].startswith('## '))-1
 statement=''.join(lines[start-1:end]); src={'path':str(interface.relative_to(R)),'line_start':start,'line_end':end,'sha256':H(interface),'anchor':stable}
 c={'id':cid,'source_stable_id':stable,'family':'F10','title':lines[start-1].strip().split(': ',1)[1],'kind':'unnumbered_mathematical_claim','original_statement':statement,'statement_sha256':S(statement),'canonical_source':src,'source_occurrences':[{**src,'mapping':'complete_reviewed_interface_statement'}],
 'definitions':{'status':'full_interface_and_two_derivation_notes_read','source_paths':[str((T/n).relative_to(R)) for n in ['COST_CROSSOVER_REVIEW.md','MECHANISM_NEXT_QUESTION.md']]},
 'hypotheses':{'status':'complete_interface_domain_read','items':hyp,'additional_preceding_hypotheses_possible':False},'conclusion':{'status':'exact_interface_statement','text':statement},
 'quantifier_order':{'status':'source_reviewed_formal_signature_pending','text':'Universal deterministic algebra over the declared domain; recorded numerical substitutions are conditional instances with separate ledger-provenance premises.'},
 'dependencies':{'status':'human_read_pending_formalization','source_labels':[stable],'claim_ids':[],'unresolved_labels':[],'required_model_bridges':obligations},
 'source_proof':{'path':str(interface.relative_to(R)),'sha256':H(interface),'mathematical_status':'paper_derivation_read','kernel_status':'pending'},'provenance_status':'round4_versioned_cost_interface_delta','status':'unformalized_source_statement',
 'lean':{'module':None,'declaration':None,'compilation_status':'not_attempted','axiom_status':'not_audited','transitive_axioms':None},
 'fidelity':{'status':'complete_source_domain_read_formal_fidelity_pending','reviewer':'corpus_registry','findings':['All mathematical conjunctions and conditional arithmetic are retained. No observed coefficient validity, statistical coverage, learning quality or universal cost lower bound is proved by source registration.']},
 'paper':{'section':None,'label':None,'status':'unmapped'},'blocker':'All listed conjuncts, source definitions and any numerical ledger adapters remain kernel-pending.','supersedes':[],'superseded_by':[],
 'notes':['Elementary accounting identities; no new learning theorem.','Source-to-ledger fidelity and observed/future model quality remain separate evidence obligations.','Registering this whole paragraph does not erase its conditional numerical substitutions.'],
 'registry_delta':str((D/'claims.json').relative_to(B)),'dedup_review':{'status':'reviewed_existing_registry_titles_and_interface_scope','finding':'These five exact cost-interface groups were absent from the 215-record registry; elementary algebra may reuse existing lemmas, without merging distinct full source conditions.'}}
 records.append(c)
W(D/'claims.json',{'schema_version':1,'snapshot_utc':now,'delta_id':'R04-T02-COST-v1','previous_source_count':215,'new_source_claim_count':5,'claims':records,'kernel_status_all':'pending','semantic_denominator_complete':False})
manifest(D,{'id':'R04-T02-COST-v1','source_records_added':5,'kernel_credit':0})
reg['claims']+=records
reg.setdefault('source_clarification_deltas',[]).append({'id':'HB05-CLARIFICATION-v1','path':str((C/'clarifications.json').relative_to(B)),'sha256':H(C/'clarifications.json'),'manifest':str((C/'MANIFEST.json').relative_to(B)),'manifest_sha256':H(C/'MANIFEST.json'),'source_records_added':0,'records_covered':27,'kernel_credit':0,'original_records_unchanged':True})
reg.setdefault('source_claim_deltas',[]).append({'id':'R04-T02-COST-v1','path':str((D/'claims.json').relative_to(B)),'sha256':H(D/'claims.json'),'frozen_manifest':str((D/'frozen_manifest.json').relative_to(B)),'snapshot_utc':now,'source_records_added':5,'source_record_ids':[c['id'] for c in records],'paper_review_not_kernel':True,'prior215_checkpoint':str((D/'prior_registry.json').relative_to(B))})
reg['latest_registered_source_cutoff_utc']=now
assert reg['claims'][:215]==old_claims
W(regpath,reg)
W(B/'round4/latest_semantic_delta_proposal.json',{'status':'applied_pending_source_delta','canonical_changed':True,'source_record_count_added':27,'applied_manifest':'round4/source_deltas/semantic_20261013_v1/MANIFEST.json','manifest_sha256':H(B/'round4/source_deltas/semantic_20261013_v1/MANIFEST.json'),'application_receipt':'round4/source_deltas/semantic_20261013_v1/APPLICATION_RECEIPT.json','historical_proposal':'round4/source_deltas/semantic_20261013_v1/accepted_proposal.json','historical_proposal_unchanged':True,'clarification_manifest':str((C/'MANIFEST.json').relative_to(B)),'kernel_credit':0})
receipt={'id':'HB05-CLARIFICATION-and-R04-T02-COST-v1','applied_utc':now,'original215_records_exactly_preserved':True,'original27_delta_sha256_unchanged':H(source_delta),'prior_registry_sha256':S(old_bytes.decode()),'result_registry_sha256':H(regpath),'clarification_manifest_sha256':H(C/'MANIFEST.json'),'cost_manifest_sha256':H(D/'MANIFEST.json'),'source_records':len(reg['claims']),'fully_verified_original_claims':sum(c['status']=='kernel_checked_faithful' for c in reg['claims']),'checked_refutations':sum(c['status']=='refuted_original_with_checked_counterexample' for c in reg['claims']),'unfinished':sum(c['status'] not in ['kernel_checked_faithful','refuted_original_with_checked_counterexample'] for c in reg['claims']),'audited_auxiliary_declarations':len(reg['auxiliary_declarations']),'proof_credit_added':0,'semantic_denominator_complete':False,'frozen_cost_sources':len(files),'frozen_cost_bytes':sum(f['bytes'] for f in files),'mismatches':[]}
W(D/'APPLICATION_RECEIPT.json',receipt)
W(B/'round4/HB05_RECOVERY_STATUS.json',receipt)
print(json.dumps(receipt,ensure_ascii=False))
