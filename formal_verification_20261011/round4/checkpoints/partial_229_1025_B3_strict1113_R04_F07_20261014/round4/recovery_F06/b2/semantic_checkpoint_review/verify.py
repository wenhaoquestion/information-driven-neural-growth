from pathlib import Path
import json,hashlib,collections,datetime
B=Path(__file__).resolve().parents[4];O=Path(__file__).resolve().parent
H=lambda x:hashlib.sha256(x).hexdigest()
def read(p):return json.loads(p.read_bytes())
mp=B/'round4/manual_semantic_reviews.json';rp=B/'audit/claim_registry.json'
mb=mp.read_bytes();rb=rp.read_bytes();m=json.loads(mb);r=json.loads(rb)
baseline=B/'round4/checkpoints/integrated_224_993_R04_F05_20261013T073131Z'
old=read(baseline/'audit/claim_registry.json');oldm=read(B/'round4/recovery_F06/semantic_intake/before_manual_semantic_reviews.json')
receipts=[read(B/'round4/recovery_F06'/p/'RECEIPT.json') for p in ['semantic_intake','phase4_intake']]
new_paths=[s['path'] for q in receipts for s in q['sources']]
assert len(new_paths)==len(set(new_paths))==12
source_results=[];problems=[]
for path in new_paths:
 s=next(t for t in m['sources'] if t['path']==path);p=B/'audit/frozen_sources'/path;raw=p.read_bytes();lines=raw.decode().splitlines(keepends=True)
 spans=[n for seg in s['segments'] for n in range(seg['lines'][0],seg['lines'][1]+1)]
 ok=spans==list(range(1,len(lines)+1));checks=[]
 for seg in s['segments']:
  a,z=seg['lines'];passage=''.join(lines[a-1:z]);rec={'id':seg.get('id'),'lines':[a,z]}
  if 'original_passage' in seg:rec['passage_equal']=seg['original_passage']==passage
  if 'passage_sha256' in seg:rec['passage_hash_equal']=seg['passage_sha256']==H(passage.encode())
  if 'source_passage_duplicate_of' in seg:
   d=seg['source_passage_duplicate_of'];target=B/'audit/frozen_sources'/d['path'];dl=target.read_text().splitlines(keepends=True);u,v=d['lines']
   rec['duplicate_source_hash_equal']=H(target.read_bytes())==d['sha256'];rec['exact_duplicate_bytes']=''.join(dl[u-1:v])==passage
  if 'source_review_provenance' in seg:
   d=seg['source_review_provenance'];rec['delegated_report_hash_equal']=H((B/d['report']).read_bytes())==d['report_sha256']
  for k,val in rec.items():
   if isinstance(val,bool) and not val:problems.append([path,seg['id'],k])
  checks.append(rec)
 h=H(raw)==s['sha256']
 if not ok or not h:problems.append([path,'coverage_or_source_hash'])
 source_results.append({'path':path,'sha256':H(raw),'line_count':len(lines),'span_count':len(s['segments']),'exact_once_complete_line_coverage':ok,'source_hash_match':h,'passage_checks':checks})
cur={c['id']:c for c in r['claims']};prior={c['id']:c for c in old['claims']}
protected=['status','statement_sha256','original_statement','canonical_source']
protected_changes=[(i,k) for i,c in prior.items() for k in protected if cur.get(i,{}).get(k)!=c.get(k)]
# Entire per-record differences, without erasing any contextual annotations.
def diff(a,b,p=''):
 if isinstance(a,dict) and isinstance(b,dict):return sum((diff(a.get(k,'<MISSING>'),b.get(k,'<MISSING>'),p+'/'+k) for k in set(a)|set(b)),[])
 if isinstance(a,list) and isinstance(b,list):
  if len(a)!=len(b):return [p+'/length']
  return sum((diff(x,y,p+'/'+str(i)) for i,(x,y) in enumerate(zip(a,b))),[])
 return [] if a==b else [p]
record_differences={i:diff(c,cur[i]) for i,c in prior.items() if diff(c,cur[i])}
old_sources={s['path']:s for s in oldm['sources']};cur_sources={s['path']:s for s in m['sources']}
prior_manual_changes={p:diff(s,cur_sources[p]) for p,s in old_sources.items() if diff(s,cur_sources[p])}
ids=[s.get('id') for source in m['sources'] for s in source['segments'] if s.get('id')]
allowed=set(ids)|set(cur)|set(m['external_dependency_nodes']);missing=[]
for source in m['sources']:
 for seg in source['segments']:
  refs=seg.get('dependencies',[])+seg.get('parent_claim_ids',[])
  if isinstance(seg.get('duplicate_of'),str):refs+=[seg['duplicate_of']]
  for ref in refs:
   if ref not in allowed:missing.append([source['path'],seg.get('id'),ref])
# Source-passages in matching phase9 comparisons are checked directly.
comparison_checks=[]
for family in ['phase3','phase9']:
 report=read(B/f'round4/delegated_semantic_reviews/{family}_20261013.json')
 for comp in report.get('comparisons',[]):
  ap=B/'audit/frozen_sources'/comp['reviewed_source'];bp=B/'audit/frozen_sources'/comp['comparison_source'];aa=ap.read_text().splitlines(keepends=True);bb=bp.read_text().splitlines(keepends=True)
  checks=[]
  for block in comp['exact_matching_blocks_at_least_five_lines']:
   a,z=block['reviewed_lines'];u,v=block['comparison_lines'];checks.append(aa[a-1:z]==bb[u-1:v])
  comparison_checks.append({'reviewed':comp['reviewed_source'],'comparison':comp['comparison_source'],'comparison_hash_match':H(bp.read_bytes())==comp['comparison_sha256'],'blocks':len(checks),'all_exact':all(checks)})
# Re-hash only the paper-related entries from the accepted checkpoint.
pm=read(baseline/'MANIFEST.json');paper=[]
for ent in pm.get('files',[]):
 path=ent['path']
 if path.startswith(('manuscript/','output/unified_research_paper','paper_support/')):
  p=B/path
  if p.is_file():paper.append({'path':path,'sha256':H(p.read_bytes()),'matches_accepted':H(p.read_bytes())==ent['sha256']})
result={'reviewed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'manual_sha256':H(mb),'registry_sha256':H(rb),'manual_source_count':len(m['sources']),'manual_unique_hash_count':len({s['sha256'] for s in m['sources']}),'manual_total_covered_lines':sum(sum(z-a+1 for a,z in (s['lines'] for s in src['segments'])) for src in m['sources']),'new_source_count':len(new_paths),'new_source_lines':sum(x['line_count'] for x in source_results),'new_span_count':sum(x['span_count'] for x in source_results),'new_source_results':source_results,'protected_original_224_changes':protected_changes,'entire_original_record_differences':record_differences,'new_canonical_ids':sorted(set(cur)-set(prior)),'canonical_count':len(cur),'canonical_status_counts':dict(collections.Counter(c['status'] for c in cur.values())),'prior_72_manual_source_changes':prior_manual_changes,'duplicate_manual_ids':[i for i,n in collections.Counter(ids).items() if n>1],'unresolved_dependency_ids':missing,'comparison_checks':comparison_checks,'paper_results':paper,'problems':problems,'files_unchanged_during_review':H(mp.read_bytes())==H(mb) and H(rp.read_bytes())==H(rb)}
(O/'CHECKS.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ['new_source_results','paper_results','comparison_checks']},indent=2,ensure_ascii=False))
print('paper_entries',len(paper),'all_unchanged',all(x['matches_accepted'] for x in paper));print('comparison_pairs',len(comparison_checks),'all_exact',all(x['comparison_hash_match'] and x['all_exact'] for x in comparison_checks))
