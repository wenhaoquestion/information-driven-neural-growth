#!/usr/bin/env python3
"""Prepare/validate/apply the explicitly accepted 27-record semantic delta.

Default is read-only validation. --prepare freezes source bytes and records;
--apply appends only unformalized records, preserving every previous record.
"""
import argparse,copy,hashlib,json,shutil
from datetime import datetime,timezone
from pathlib import Path
B=Path(__file__).resolve().parents[1]; R=B.parent
D=B/'round4/source_deltas/semantic_20261013_v1'
P=B/'round4/source_delta_proposals/semantic_20261013T053951Z/proposal.json'
CHECK='round4/checkpoints/integrated_188_734_20261013T0552Z/MANIFEST.json'
CHECK_SHA='3c0cbe368e5d5e5b6b2b36b237854e6cadc138cfb6a3d03e2a912114ec7ab0bb'
DELTA_ID='R04-SEMANTIC-27-v1'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def metrics(r):
 cs=r['claims'];f=sum(c['status']=='kernel_checked_faithful' for c in cs);q=sum(c['status']=='refuted_original_with_checked_counterexample' for c in cs)
 return {'source_records':len(cs),'fully_verified_originals':f,'refuted':q,'unfinished':len(cs)-f-q,'auxiliary_declarations':len(r.get('auxiliary_declarations',[]))}
def control():
 c=read(R/'research/continuous_20261012/CONTROL.json')
 assert c['mode']=='active' and not any((R/'research/continuous_20261012'/n).exists() for n in ['STOP','STOP.json']),'STOP'
def frozen_lookup():
 d=read(B/'audit/frozen_source_manifest.json');return {f['original_path']:f for f in d['files']}
def prepare():
 control();assert not D.exists(),'Prepared delta already exists; use default validation.'
 assert sha(B/CHECK)==CHECK_SHA
 proposal=read(P);assert len(proposal['proposed_claims'])==27
 manifest=read(P.parent/'MANIFEST.json');assert sha(P)==manifest['files']['proposal.json']['sha256']
 reg=read(B/'audit/claim_registry.json');assert metrics(reg)=={'source_records':188,'fully_verified_originals':23,'refuted':1,'unfinished':164,'auxiliary_declarations':734}
 lookup=frozen_lookup();paths={o['path'] for c in proposal['proposed_claims'] for o in c['source_occurrences']};sources=[]
 for path in sorted(paths):
  f=lookup[path];src=B/f['frozen_path'];assert sha(src)==f['sha256'];dest=D/'frozen_sources'/path;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
  current=R/path;sources.append({'original_path':path,'sha256':f['sha256'],'bytes':src.stat().st_size,'frozen_path':str(dest.relative_to(B)),'source_of_bytes':f['frozen_path'],'current_sha256':sha(current) if current.exists() else None,'current_matches_frozen':current.exists() and sha(current)==f['sha256']})
 source_by={x['original_path']:x for x in sources}
 def passage(path,a,z):return ''.join((B/source_by[path]['frozen_path']).read_text().splitlines(keepends=True)[a-1:z])
 ids={c['id'] for c in reg['claims']}|{c['id'] for c in proposal['proposed_claims']};records=[]
 for index,p in enumerate(proposal['proposed_claims'],1):
  old=copy.deepcopy(p);src=copy.deepcopy(p['canonical_source']);occ=copy.deepcopy(p['source_occurrences']);ctx=copy.deepcopy(p.get('additional_context',{}));text=p['original_statement'];offset=None
  for o in occ:
   assert source_by[o['path']]['sha256']==o['sha256'];assert 1<=o['line_start']<=o['line_end']<=len((B/source_by[o['path']]['frozen_path']).read_text().splitlines())
  assert text==passage(src['path'],src['line_start'],src['line_end']),p['id']
  if index==6:
   src.update(line_start=438,line_end=447);raw=passage(src['path'],438,447);offset=raw.index('More generally,');text=raw[offset:]
   ctx={'context_line_start':430,'context_line_end':447,'text':passage(src['path'],430,447),'reason':'Full preceding asymptotic paragraph and complete general-delta conclusion; the claim text begins at the full More generally sentence.'}
  elif index==13:
   src.update(line_start=294,line_end=296);raw=passage(src['path'],294,296);end=raw.index('arbitrary successive fitted representations.')+len('arbitrary successive fitted representations.');text=raw[:end];offset=0
   ctx={'context_line_start':261,'context_line_end':307,'text':passage(src['path'],261,307),'reason':'The full referenced retention-budget proposition, proof, stochastic extension and complete boundary paragraph are frozen together; the claim text contains complete sentences.'}
  elif index==27:
   src.update(line_start=609,line_end=638);text=passage(src['path'],609,638)
   ctx={'context_line_start':588,'context_line_end':644,'text':passage(src['path'],588,644),'reason':'Includes the Euclidean cost definition and complete construction ending with simultaneous factors five and one; KL transfer after it is context, not proof credit.'}
  if index in [6,13,27]:
   occ[0]=dict(src,mapping='complete_sentence_and_conclusion_scope_expansion')
  extraction={'line_start':src['line_start'],'line_end':src['line_end'],'character_start_in_line_block':offset or 0,'character_length':len(text)}
  deps=p['dependencies']['source_proof_uses'];known=[x for x in deps if x in ids];staged=[x for x in deps if x not in ids]
  rec={'id':p['id'],'family':p['family'],'title':p['title'],'kind':'unnumbered_mathematical_claim','original_statement':text,'statement_sha256':hashlib.sha256(text.encode()).hexdigest(),'statement_extraction':extraction,'canonical_source':src,'source_occurrences':occ,'source_context':ctx,'definitions':{'status':'source_context_read_formal_definitions_pending','items':p['scope_notes']},'hypotheses':{'status':'human_read_source_scope_formalization_pending','items':p['hypotheses'],'additional_preceding_hypotheses_possible':False},'conclusion':{'status':'complete_source_sentence_and_context_preserved','text':text,'scope_notes':p['scope_notes']},'quantifier_order':{'status':'source_read_not_formally_normalized','text':p['hypotheses']},'dependencies':{'status':'human_reviewed_source_dependencies_partial_graph','source_labels':[],'claim_ids':known,'source_obligation_ids':staged,'unresolved_labels':[],'required_model_bridges':p['dependencies'].get('additional_required_bridges',[]),'parent_context_is_not_automatic_proof':True},'source_proof_component_of':p['source_proof_component_of'],'provenance_status':'round4_versioned_human_adjudicated_semantic_delta','status':'unformalized_source_statement','lean':{'module':None,'declaration':None,'compilation_status':'not_formalized','axiom_status':'not_applicable'},'fidelity':{'status':'source_semantics_reviewed_no_kernel_completion_credit','findings':[p['semantic_disposition']['reason'],p['global_dedup_limit']]},'paper':{'section':[],'label':[],'status':'unmapped','mappings':[]},'blocker':'Independent original assertion is registered but has no complete declaration-to-source fidelity proof. Closed parent contexts and nearby proofs provide no automatic credit.','supersedes':[],'superseded_by':[],'notes':[p['scope_notes'],'All added records are pending; prior parent closure does not transfer.','The semantic denominator and whole-corpus deduplication remain incomplete.'],'registry_delta':str((D/'claims.json').relative_to(B)),'dedup_review':p['semantic_disposition'],'semantic_proposal_origin':{'proposal':str(P.relative_to(B)),'proposal_index':index,'original_fragment_statement_sha256':old['statement_sha256'],'scope_expanded_before_first_registration':index in [6,13,27]},'claim_polarity':'positive_mathematical_statement'}
  records.append(rec)
 data={'schema_version':1,'delta_id':DELTA_ID,'created_utc':datetime.now(timezone.utc).isoformat(),'prior_checkpoint':CHECK,'prior_checkpoint_sha256':CHECK_SHA,'records':records,'source_records_added':27,'kernel_completion_credit':0,'semantic_denominator_complete':False,'context_is_not_additional_completion_claim':True,'excluded_candidates':proposal['excluded_candidates']}
 write(D/'claims.json',data);write(D/'frozen_manifest.json',{'files':sources,'file_count':len(sources),'bytes':sum(s['bytes'] for s in sources),'mismatches':[s['original_path'] for s in sources if not s['current_matches_frozen']],'historical_bytes_never_replaced':True})
 shutil.copyfile(P,D/'accepted_proposal.json');shutil.copyfile(Path(__file__),D/'registry_semantic_delta.py.source')
 write(D/'pre_application_metrics.json',metrics(reg))
 files={str(p.relative_to(D)):{'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(D.rglob('*')) if p.is_file()}
 write(D/'MANIFEST.json',{'delta_id':DELTA_ID,'files':files,'source_records_added':27,'kernel_completion_credit':0,'prior_checkpoint':CHECK,'prior_checkpoint_sha256':CHECK_SHA,'semantic_denominator_complete':False})
def validate():
 m=read(D/'MANIFEST.json')
 for rel,v in m['files'].items():
  p=D/rel;assert sha(p)==v['sha256'] and p.stat().st_size==v['bytes'],rel
 data=read(D/'claims.json');sources={s['original_path']:s for s in read(D/'frozen_manifest.json')['files']}
 assert len(data['records'])==27 and len({c['id'] for c in data['records']})==27
 for c in data['records']:
  s=c['canonical_source'];f=sources[s['path']];assert f['sha256']==s['sha256'];lines=(B/f['frozen_path']).read_text().splitlines(keepends=True);e=c['statement_extraction'];block=''.join(lines[e['line_start']-1:e['line_end']]);text=block[e['character_start_in_line_block']:e['character_start_in_line_block']+e['character_length']]
  assert text==c['original_statement'] and hashlib.sha256(text.encode()).hexdigest()==c['statement_sha256']
  ctx=c['source_context']
  if ctx:assert ctx['text']==''.join(lines[ctx['context_line_start']-1:ctx['context_line_end']])
  for o in c['source_occurrences']:
   fs=sources[o['path']];assert fs['sha256']==o['sha256'];assert 1<=o['line_start']<=o['line_end']<=len((B/fs['frozen_path']).read_text().splitlines())
  assert c['status']=='unformalized_source_statement' and c['lean']['declaration'] is None
 return data

def apply(data):
 control();r=read(B/'audit/claim_registry.json');old=copy.deepcopy(r);newids={c['id'] for c in data['records']};present={c['id'] for c in r['claims']}&newids
 if present:
  assert present==newids and any(x['id']==DELTA_ID for x in r['source_claim_deltas']);print('Delta already applied; no mutation.');return
 assert metrics(r)==read(D/'pre_application_metrics.json'),'Prior checkpoint changed; explicit rebasing is required.'
 assert sha(B/CHECK)==CHECK_SHA
 r['claims']+=copy.deepcopy(data['records']);assert r['claims'][:188]==old['claims']
 r.setdefault('source_claim_deltas',[]).append({'id':DELTA_ID,'path':str((D/'claims.json').relative_to(B)),'sha256':sha(D/'claims.json'),'frozen_manifest':str((D/'frozen_manifest.json').relative_to(B)),'snapshot_utc':data['created_utc'],'source_records_added':27,'source_record_ids':[c['id'] for c in data['records']],'semantic_inventory_not_kernel':True,'paper_review_not_kernel':True,'prior_checkpoint':CHECK})
 r['latest_registered_source_cutoff_utc']=data['created_utc'];r['semantic_denominator_complete']=False
 if r.get('proof_integration'):r['proof_integration']['source_claim_count']=len(r['claims']);r['proof_integration']['source_delta_note']='27 unformalized semantic records appended; all734 proof evidence and existing source statuses unchanged.'
 assert metrics(r)=={'source_records':215,'fully_verified_originals':23,'refuted':1,'unfinished':191,'auxiliary_declarations':734}
 before=sha(B/'audit/claim_registry.json');write(B/'audit/claim_registry.json',r)
 write(D/'APPLICATION_RECEIPT.json',{'applied_utc':datetime.now(timezone.utc).isoformat(),'delta_id':DELTA_ID,'manifest_sha256':sha(D/'MANIFEST.json'),'registry_sha256_before':before,'registry_sha256_after':sha(B/'audit/claim_registry.json'),'counts_before':metrics(old),'counts_after':metrics(r),'prior188_records_exactly_unchanged':True,'new_records_all_unformalized':True})
 print(json.dumps(metrics(r)))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--prepare',action='store_true');ap.add_argument('--apply',action='store_true');args=ap.parse_args()
 if args.prepare:prepare()
 d=validate();print(json.dumps({'validated_records':len(d['records']),'manifest':str((D/'MANIFEST.json').relative_to(B)),'manifest_sha256':sha(D/'MANIFEST.json')}))
 if args.apply:apply(d)
