from pathlib import Path
import json,hashlib
B=Path.cwd()/'formal_verification_20261011';W=B/'round4/integrate_F09';p=B/'manuscript/unified_research_paper.tex';old=p.read_text()
start=old.index('The event clock $8$ and update counter $0$ specify an admissible supplied');end=old.index('Finally, if $\\bar v=',start)
replacement='''The supplied event-$8$, step-$0$ state is not a reachable epoch-$40$
checkpoint: the specified initializer has zero hidden biases and random
incoming and outgoing weights. No particular run is asserted to reach either
state. Only immediate effects are strictly ordered here; no recovered sign,
order, magnitude, or conclusion at a $0.002$ threshold follows. The two
differently selected deletions are not a fixed-ID pair. Raw norms also affect
growth scales and ranking tolerances, so the result gives no complete-controller
symmetry or performance comparison. Exact-real equality implies neither
floating-point equality nor any numerical comparison tolerance.

'''
fix='The source-domain interpretation additionally assumes valid initial signed\n64-bit integer metadata. '
pos=old.index('The initial age bound $A\\le s$ then prevents age overflow too.')
changes=[(start,end,replacement),(pos,pos,fix)]
new=old
for a,z,t in sorted(changes,reverse=True):new=new[:a]+t+new[z:]
p.write_text(new);h=hashlib.sha256(new.encode()).hexdigest()
deltas=[(old[:a].count('\n')+1,t.count('\n')-old[a:z].count('\n')) for a,z,t in changes]
def remap(n):return n+sum(d for line,d in deltas if n>=line)
for rel in ['paper_support/mappings.json','paper_support/additional_locations.json']:
 q=B/rel;x=json.loads(q.read_text());x['paper_sha256']=h
 for item in x['items']:
  for k in ['paper_line_start','paper_line_end']:
   if k in item:item[k]=remap(item[k])
 q.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
q=B/'audit/claim_registry.json';r=json.loads(q.read_text())
for c in r['claims']:
 c['paper']['paper_sha256']=h
 for item in c['paper'].get('mappings',[]):
  for k in ['paper_line_start','paper_line_end']:
   if k in item:item[k]=remap(item[k])
q.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
q=W/'PAPER_DELTA.json';x=json.loads(q.read_text());x['after_source_sha256']=h;x['layout_refinement']={'scope':'New DG appendix only; compress repeated limitations and make literal initial integer-domain premise explicit.','line_deltas':deltas,'original_paper_text_untouched':True};q.write_text(json.dumps(x,indent=2)+'\n')
print(h)
