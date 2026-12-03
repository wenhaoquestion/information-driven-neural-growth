from pathlib import Path
from datetime import datetime,timezone
import json,re,hashlib,gzip
R=Path.cwd();B=R/'formal_verification_20261011';W=B/'round4/integrate_F09'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
p=B/'manuscript/unified_research_paper.tex';old=p.read_text();assert old==gzip.decompress((W/'before/manuscript__unified_research_paper.tex.gz').read_bytes()).decode()
draft=(W/'review/dg_paper.tex').read_text()
parts={k:draft.split('% DG_'+k+'_BEGIN\n',1)[1].split('% DG_'+k+'_END',1)[0] for k in ['MAIN','APPENDIX','BIB']}
parts['APPENDIX']=parts['APPENDIX'].replace(r'\mathcal G_aS:quad',r'\mathcal G_aS:\quad')
parts['APPENDIX']=parts['APPENDIX'].replace('No equality is asserted between the effects of different IDs, or between', 'For the specified two-epoch development continuation, $3102$ fit rows\nand batch size $128$ give $25$ minibatches per epoch and $K=50$.\nThis is one instance of the finite common-batch operator above.\n\nNo equality is asserted between the effects of different IDs, or between')
parts['APPENDIX']=parts['APPENDIX'].replace("The displayed strict inequalities concern immediate deletion only.","The event clock $8$ and update counter $0$ specify an admissible supplied\nstate, not a reachable epoch-$40$ training checkpoint. The fixed initializer\nsets hidden biases to zero and draws incoming and outgoing weights; it is\nnot asserted to generate the displayed states.\n\nThe displayed strict inequalities concern immediate deletion only.")
parts['APPENDIX']=parts['APPENDIX'].replace('no eligibility conclusion for a loss threshold,', 'no conclusion at a loss threshold such as $0.002$,')
parts['APPENDIX']=parts['APPENDIX'].replace('depend on quantities outside the symmetry. Exact-real equality likewise', 'depend on quantities outside the symmetry. Raw outgoing norms also enter\ngrowth scales and some ranking tolerances, which are outside this coupling.\nExact-real equality likewise')
parts['APPENDIX']=parts['APPENDIX'].replace('orthogonality gives\n\\[','orthogonality gives\n\\begin{equation}\\label{eq:dg-centered}')
parts['APPENDIX']=parts['APPENDIX'].replace('+6(\\bar v+a)^2.\n\\]','+6(\\bar v+a)^2.\n\\end{equation}')
main=r'\subsection{Initial function preservation and optimizer trajectory preservation}'
bib=r'\begin{thebibliography}'
pos_bib=old.index(bib);app=old.rfind('\\clearpage',0,pos_bib)
assert app>old.index(r'\label{app:optimizer-controls}')
insertions=[(old.index(main),parts['MAIN']+'\n'),(app,parts['APPENDIX']+'\n'),(old.index(r'\end{thebibliography}'),parts['BIB']+'\n')]
new=old
for pos,text in sorted(insertions,reverse=True):new=new[:pos]+text+new[pos:]
# Undoing exactly the inserted blocks recovers every old byte, including experiment evidence.
check=new
for _,text in insertions:assert check.count(text)==1;check=check.replace(text,'',1)
assert check==old
p.write_text(new);h=sha(p)
line_deltas=[(old[:pos].count('\n')+1,text.count('\n')) for pos,text in insertions]
def remap(line):return line+sum(delta for start,delta in line_deltas if start<=line)
pm=read(B/'paper_support/mappings.json');assert pm['paper_sha256']==hashlib.sha256(old.encode()).hexdigest()
for item in pm['items']:
 for key in ['paper_line_start','paper_line_end']:
  if key in item:item[key]=remap(item[key])
 assert '\\label{'+item['paper_label']+'}' in new,item['paper_label']
labels={'F09-round4-DG1':'prop:dg-adam','F09-round4-DG2':'cor:dg-effects','F09-round4-DG3':'prop:dg-selector','F09-round4-DG4':'eq:dg-centered'}
r=read(B/'audit/claim_registry.json')
for c in r['claims']:
 c['paper']['paper_sha256']=h
 if c['id'] in labels:
  label=labels[c['id']];line=new[:new.index('\\label{'+label+'}')].count('\n')+1
  locs=[{'path':c[k]['path'],'line':c[k]['line_start'],'sha256':c[k]['sha256']} for k in ['canonical_source','canonical_proof_source']]
  for loc in locs:pm['sources'][loc['path']]=loc['sha256']
  item={'source_claim_id':c['id'],'paper_label':label,'appendix':'deletion-translation','paper_line_start':line,'source_locations':locs,'relation':'reviewed_exact_domain_restatement_with_full_appendix_argument','scope':'Paper argument and source mapping only; no formal completion credit.'}
  pm['items'].append(item);c['paper']={'section':['deletion-translation'],'label':[label],'status':'mapped_current_paper','mappings':[item],'paper_sha256':h,'warning':'Document mapping and manual mathematical argument; source remains unformalized.'}
 else:
  for item in c['paper'].get('mappings',[]):
   for key in ['paper_line_start','paper_line_end']:
    if key in item:item[key]=remap(item[key])
pm['paper_sha256']=h
r['paper_mapping_summary']={'source_records_mapped':sum(c['paper']['status']!='unmapped' for c in r['claims']),'current_paper_hash_matches_mapping':True,'mapping_file':'paper_support/mappings.json'}
dump(B/'paper_support/mappings.json',pm);dump(B/'audit/claim_registry.json',r)
# Exact-match auxiliary location export has its own line/hash fields.
ap=B/'paper_support/additional_locations.json';a=read(ap)
for item in a['items']:
 for k in ['paper_line_start','paper_line_end']:
  if k in item:item[k]=remap(item[k])
a['paper_sha256']=h;dump(ap,a)
dump(W/'PAPER_DELTA.json',{'created_utc':datetime.now(timezone.utc).isoformat(),'before_source_sha256':hashlib.sha256(old.encode()).hexdigest(),'after_source_sha256':h,'only_insertions':True,'old_text_byte_for_byte_preserved_after_removing_insertions':True,'old_experiment_and_negative_branch_text_unchanged':True,'insertions':[{'old_line':line,'new_lines':delta} for line,delta in line_deltas],'new_labels':labels,'new_bibliography_keys':['dg-kunin','dg-ye','dg-renda'],'paper_maps':len(pm['items']),'mapped_source_records':r['paper_mapping_summary']['source_records_mapped'],'proof_credit_from_paper':0})
print(json.dumps({'paper_sha256':h,'added_lines':sum(d for _,d in line_deltas),'mapped_sources':r['paper_mapping_summary']['source_records_mapped']}))
