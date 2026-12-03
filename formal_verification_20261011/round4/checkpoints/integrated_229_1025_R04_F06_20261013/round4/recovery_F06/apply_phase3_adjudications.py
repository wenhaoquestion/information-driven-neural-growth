"""Retain one new penalized-domain source and three qualified consequences."""
import copy,hashlib,json,shutil
from pathlib import Path
from datetime import datetime,timezone
B=Path(__file__).resolve().parents[2];R=B.parent;D=B/'round4/source_deltas/phase3_ridge_20261013_v1'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active' and not (R/'research/continuous_20261012/STOP.json').exists()
reviewp=B/'round4/recovery_F06/source_review/PHASE3_DEDUPE_REVIEW.json'
assert sha(reviewp)=='5f011ebc67a6560dae3c3a366174ea18332255f9584f36e1387950989bebcc57'
review=read(reviewp);rp=B/'audit/claim_registry.json';reg=read(rp);mp=B/'round4/manual_semantic_reviews.json';manual=read(mp);ap=B/'round4/standalone_adjudications.json';ad=read(ap)
assert len(reg['claims'])==228 and not (D/'APPLICATION_RECEIPT.json').exists()
D.mkdir(parents=True,exist_ok=True)
for p in [rp,mp,ap]:shutil.copyfile(p,D/('before_'+p.name))
now=datetime.now(timezone.utc).isoformat();parent='F03-complementarity-complementary-actions-under-a-per-feature-charge'
base=copy.deepcopy(next(c for c in reg['claims'] if c['id']==parent));added=[]
for a in review['adjudications']:
 assert a['id'] not in {x['id'] for x in ad['adjudications']}
 raw=B/'audit/frozen_sources'/a['source_path'];assert sha(raw)==a['source_sha256']
 start,end=a['lines'];passage=''.join(raw.read_text().splitlines(keepends=True)[start-1:end]);assert passage==a['original_passage'] and hashlib.sha256(passage.encode()).hexdigest()==a['passage_sha256']
 ann=next(s for r in manual['sources'] for s in r['segments'] if s.get('id')==a['id'])
 ann['classification']='independent_source_assertion_registered_pending' if a['canonical_record_recommended'] else 'derived_source_obligation_with_explicit_domain_qualification'
 ann['adjudication']={'disposition':a['disposition'],'reason':a['reason'],'required_bridges':a['required_bridges'],'source_qualifications':a['source_qualifications'],'review':str(reviewp.relative_to(B)),'review_sha256':sha(reviewp),'global_dedup_complete':False}
 ann['scope_notes']+=' '+a['reason']+' '+' '.join(a['source_qualifications'])
 ann['dependencies']=list(dict.fromkeys(ann.get('dependencies',[])+a['parent_ids']))
 ad['adjudications'].append({'id':a['id'],'source_path':a['source_path'],'lines':a['lines'],'status':'individually_adjudicated_in_reviewed_corpus','disposition':a['disposition'],'equivalent_or_consequence_of':a['parent_ids'],'reason':a['reason'],'required_bridges':a['required_bridges'],'source_qualifications':a['source_qualifications'],'global_dedup_complete':False,'canonical_record_added':a['canonical_record_recommended'],'reviewed_utc':now,'review':str(reviewp.relative_to(B)),'review_sha256':sha(reviewp)})
 if not a['canonical_record_recommended']:continue
 c=copy.deepcopy(base);src={'path':a['source_path'],'sha256':a['source_sha256'],'line_start':start,'line_end':end,'anchor':'unnumbered penalized complementary-pair calculation'}
 c.update(id=a['id'],title='Penalized complementary-pair optimum and coefficient norms',kind='unnumbered_extended_model_source_assertion',original_statement=passage,statement_sha256=a['passage_sha256'],canonical_source=src,source_occurrences=[dict(src,mapping='exact_original_passage')],definitions={'status':'source_context_read','source_path':a['source_path'],'context_lines':[10,54],'items':['Independent centered standard Gaussians U,V,E; target Y=V+sigma E; features U±epsilon V; affine least-squares decoder and outgoing coefficient penalty.']},hypotheses={'status':'explicit_domain_qualification_pending_faithful_formalization','items':['0<epsilon<1 and finite real sigma.','rho>=0 is implicit in penalty language and must be retained as an explicit qualification; unrestricted real rho is not claimed.']},conclusion={'status':'verbatim_original_with_required_bridges','text':passage,'required_bridges':a['required_bridges']},quantifier_order={'status':'source_scope_reviewed_kernel_pending','text':'For every source model and nonnegative penalty rho, global optimization over all real affine decoder coefficients; zero intercept and antisymmetry must be derived.'},dependencies={'status':'source_reviewed_kernel_pending','claim_ids':[parent],'required_model_bridges':a['required_bridges'],'unresolved_labels':[],'source_labels':[]},source_proof={'path':a['source_path'],'sha256':a['source_sha256'],'lines':[45,54],'status':'written argument requires global affine optimum bridge'},provenance_status='versioned_full_source_semantic_extension',status='unformalized_source_statement',fidelity={'status':'independent_source_scope_reviewed_formal_fidelity_pending','reviewer':'recovery_F06/source_delta_review','findings':[a['reason']]+a['source_qualifications']},paper={'section':[],'label':[],'status':'unmapped_pending_source_passage_mapping'},blocker='Prove centered Gaussian affine risk, global penalized optimum, exact coefficient norms, and clarify implicit nonnegative penalty domain. No automatic proof credit from unpenalized parent.',supersedes=[],superseded_by=[],notes=a['source_qualifications'],registry_delta=str((D/'claims.json').relative_to(B)))
 added.append(c)
assert len(added)==1;reg['claims']+=added
write(D/'claims.json',{'delta_id':'R04-F06-PHASE3-RIDGE-v1','prepared_utc':now,'records':added,'proof_credit':0,'review_sha256':sha(reviewp)})
source=B/'audit/frozen_sources/phase3/manuscript/complementarity.tex';dest=D/'frozen_sources/phase3/manuscript/complementarity.tex';dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)
reg.setdefault('source_claim_deltas',[]).append({'id':'R04-F06-PHASE3-RIDGE-v1','path':str((D/'claims.json').relative_to(B)),'sha256':sha(D/'claims.json'),'snapshot_utc':now,'source_records_added':1,'source_record_ids':[added[0]['id']],'paper_review_not_kernel':True})
reg['latest_registered_source_cutoff_utc']=now;ad['reviewed_utc']=now;ad['scope']='Individual adjudications in reviewed source corpus; includes four independently reviewed Phase3 passages. This is not an exhaustive semantic denominator.'
write(rp,reg);write(mp,manual);write(ap,ad)
write(D/'MANIFEST.json',{'created_utc':now,'delta_id':'R04-F06-PHASE3-RIDGE-v1','files':[{'path':str(p.relative_to(B)),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(D.rglob('*')) if p.is_file()],'source_records_added':1,'proof_credit':0})
write(D/'APPLICATION_RECEIPT.json',{'applied_utc':now,'previous_records':228,'new_records':1,'total_records':229,'full_original_proofs':30,'refutations':1,'unfinished':198,'proof_credit_added':0,'registry_sha256':sha(rp),'manifest_sha256':sha(D/'MANIFEST.json'),'derived_dispositions':3,'semantic_denominator_complete':False})
print(json.dumps({'registered':229,'full':30,'refuted':1,'unfinished':198,'derived_dispositions':3,'independent_penalized_domain':1}))
