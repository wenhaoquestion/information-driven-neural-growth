"""Register the historically accepted conditional cost source, never later code."""
import copy,hashlib,json,shutil
from pathlib import Path
from datetime import datetime,timezone
B=Path(__file__).resolve().parents[2];R=B.parent
T=R/'theory_line_20261011/round4/adapter_cost_review'
D=B/'round4/source_deltas/checked_cost_20261013_v1'
P=B/'round4/recovery_F06/source_review'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
ctl=read(R/'research/continuous_20261012/CONTROL.json')
assert ctl['mode']=='active' and not (R/'research/continuous_20261012/STOP.json').exists()
assert next(w for w in ctl['workers'] if w['role']=='formal')['thread_id']=='01a1343d-d22e-7ac1-82ff-2bb0b2f3f809'
assert sha(T/'MANIFEST_v1.json')=='0be2d6df5575fe8c9ee73690ca67ab45ce00979558e0bc0fe7ea2e4372c40908'
assert sha(T/'FORMAL_SOURCE_DELTA_v1.md')=='3db49f77656ab10bcc9cdcfb5612cd1f19dc1a63e2adfcae947f26a1469db64a'
assert sha(P/'PROPOSED_RECORDS.json')=='ddd0fd30fc9ecebdc00da4bd8b90d4d1b131c31e010bd7b8ca1ba074c143d6f1'
proposal=read(P/'PROPOSED_RECORDS.json');records=proposal['checked_cost_records'];regp=B/'audit/claim_registry.json';reg=read(regp)
assert len(reg['claims'])==226
assert not any(c['id'] in {q['id'] for q in reg['claims']} for c in records)
assert not (D/'APPLICATION_RECEIPT.json').exists()
now=datetime.now(timezone.utc).isoformat();frozen=[]
for rel,h in {**read(T/'MANIFEST_v1.json')['files'],'MANIFEST_v1.json':sha(T/'MANIFEST_v1.json')}.items():
 src=T/rel;assert sha(src)==h
 dst=D/'frozen_sources'/src.relative_to(R);dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():assert sha(dst)==h
 else:shutil.copyfile(src,dst)
 frozen.append({'original_path':str(src.relative_to(R)),'frozen_path':str(dst.relative_to(B)),'sha256':h,'bytes':dst.stat().st_size})
lines=(T/'FORMAL_SOURCE_DELTA_v1.md').read_text().splitlines(keepends=True)
for c in records:
 s=c['canonical_source'];a,z=s['line_start'],s['line_end'];assert ''.join(lines[a-1:z])==c['original_statement'];assert hashlib.sha256(c['original_statement'].encode()).hexdigest()==c['statement_sha256']
 assert c['status']=='unformalized_source_statement' and c['lean']['declaration'] is None
 c['registry_delta']='round4/source_deltas/checked_cost_20261013_v1/claims.json'
before=copy.deepcopy(reg['claims']);shutil.copyfile(regp,D/'prior_registry_at_application.json')
reg['claims']+=records
for item in proposal['versioned_reuse_updates']:
 c=next(c for c in reg['claims'] if c['id']==item['target_claim_id']);c.setdefault('versioned_reuse_annotations',[]).append(item)
write(D/'claims.json',{'schema_version':1,'delta_id':'R04-F06-CHECKED-COST-v1','prepared_utc':now,'records':records,'versioned_reuse_updates':proposal['versioned_reuse_updates'],'proof_credit':0,'later_code_acceptance_inferred':False})
write(D/'frozen_manifest.json',{'created_utc':now,'source_manifest_sha256':sha(T/'MANIFEST_v1.json'),'files':frozen,'source_review':str((P/'SOURCE_DELTA_REVIEW.json').relative_to(B)),'source_review_sha256':sha(P/'SOURCE_DELTA_REVIEW.json'),'scope':'Historical HB08 conditional operation map and bound delta only; no later live-source acceptance.'})
reg.setdefault('source_claim_deltas',[]).append({'id':'R04-F06-CHECKED-COST-v1','path':str((D/'claims.json').relative_to(B)),'sha256':sha(D/'claims.json'),'frozen_manifest':str((D/'frozen_manifest.json').relative_to(B)),'snapshot_utc':now,'source_records_added':2,'source_record_ids':[c['id'] for c in records],'paper_review_not_kernel':True,'later_code_acceptance_inferred':False})
reg['latest_registered_source_cutoff_utc']=now
for old,new in zip(before,reg['claims']):
 for key in ['id','status','original_statement','statement_sha256','canonical_source','lean']:
  assert old[key]==new[key]
write(regp,reg)
manifest={'created_utc':now,'delta_id':'R04-F06-CHECKED-COST-v1','files':[{'path':str(p.relative_to(B)),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(D.rglob('*')) if p.is_file()],'new_records':2,'proof_credit':0,'source_conditionality_preserved':True,'source_review_sha256':sha(P/'SOURCE_DELTA_REVIEW.json')}
write(D/'MANIFEST.json',manifest)
write(D/'APPLICATION_RECEIPT.json',{'applied_utc':now,'previous_records':226,'new_records':2,'total_records':228,'full_original_proofs':30,'refutations':1,'unfinished':197,'proof_credit_added':0,'all_previous_original_statements_statuses_canonical_identities_and_lean_fields_unchanged':True,'reuse_annotations_only':[x['target_claim_id'] for x in proposal['versioned_reuse_updates']],'registry_sha256':sha(regp),'manifest_sha256':sha(D/'MANIFEST.json'),'later_code_acceptance_inferred':False})
print(json.dumps({'registered':228,'full':30,'refuted':1,'unfinished':197,'frozen_source_files':len(frozen),'manifest_sha256':sha(D/'MANIFEST.json')}))
