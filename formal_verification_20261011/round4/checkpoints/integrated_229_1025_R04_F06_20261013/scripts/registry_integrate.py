#!/usr/bin/env python3
"""Join source claims, scoped proof maps, independent reviews and kernel evidence.

Auxiliary proof declarations remain separate from source records: adding a
sublemma never changes the source denominator or closes its parent implicitly.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
BASE=Path(__file__).resolve().parents[1]; ROOT=BASE.parent; A=BASE/'audit'
def read(p,default):return json.loads(p.read_text()) if p.exists() else default
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def entries(v):return v if isinstance(v,list) else v.get('declarations',[])
r=read(A/'claim_registry.json',{}); claims={c['id']:c for c in r['claims']}
verification={d['declaration']:d for d in entries(read(BASE/'technical/verified_declarations.json',[]))}
reviews=read(A/'declaration_fidelity_reviews.json',{}); reviewed=reviews.get('modules',{})
full=reviews.get('complete_source_mappings',{})
combined={}; map_files=[]
for p in [BASE/'proof_notes/root_mapping.json',BASE/'proof_notes/structural_mapping.json',BASE/'proof_notes/round4_mapping.json']:
 if not p.exists():continue
 map_files.append({'path':str(p.relative_to(BASE)),'sha256':sha(p)})
 for d in entries(read(p,[])):
  if d['declaration'] in combined:raise ValueError('duplicate proof mapping '+d['declaration'])
  combined[d['declaration']]=d
out=[]
for c in claims.values():
 if c['status'] in ['kernel_checked_faithful','refuted_original_with_checked_counterexample']:
  c['status']='partially_formalized_source_claim'
  c['blocker']='Current evidence must be revalidated by this integration run.'
for name,d in combined.items():
 v=verification.get(name); module=d['module']; rev=reviewed.get(module)
 lp=ROOT/d['lean_source'] if d.get('lean_source') else (BASE/v['source'] if v else BASE/'lean'/Path(*module.split('.')).with_suffix('.lean'))
 current_hash=sha(lp) if lp.exists() else None
 built=bool(v and v.get('compilation_status')=='passed' and v.get('axiom_audit')=='passed' and v.get('source_sha256')==current_hash)
 independent=bool(rev and rev.get('source_sha256')==current_hash and name in rev.get('declarations',[]))
 parent=d.get('original_parent_id') or d.get('parent_id') or d.get('source_claim_id')
 parent={'F07-external-square-bound':'F07-erratum-external-norm-line'}.get(parent,parent)
 if parent and parent not in claims:raise ValueError('unknown source parent '+parent+' for '+name)
 status='kernel_checked_faithful_scoped_declaration' if built and independent else ('kernel_checked_pending_independent_fidelity' if built else 'pending_current_kernel_evidence')
 record={'id':'LEAN-'+name,'declaration':name,'module':module,'record_class':'auxiliary_proof_declaration','source_parent_id':parent,'proved_scope':d.get('scoped_claim') or d.get('scope'),'scope_is_not_parent_completion':True,'status':status,'lean_source':str(lp.relative_to(ROOT)) if lp.is_relative_to(ROOT) else str(lp),'lean_sha256':current_hash,'statement':v.get('statement') if v else d.get('statement'),'compiled_declaration_type':v.get('elaborated_type_output') if v else None,'axioms':v.get('axioms') if v else None,'kernel_evidence':v,'fidelity':rev if independent else {'status':'pending_current_source_review'},'mapping_source':d}
 out.append(record)
 if parent:
  c=claims[parent];c.setdefault('lean_subclaims',[])
  if record['id'] not in c['lean_subclaims']:c['lean_subclaims'].append(record['id'])
  if built and independent and full.get(name)==parent:
   c['status']='kernel_checked_faithful'
   c['lean']={'module':module,'declaration':name,'compilation_status':'passed','axiom_status':'passed','transitive_axioms':v['axioms'],'source_sha256':current_hash,'evidence':'technical/verified_declarations.json'}
   c['fidelity']={'status':'independently_reviewed_complete_source_statement','reviewer':'corpus_registry','findings':rev.get('findings',[])}
   c['blocker']=None
  elif c['status']=='unformalized_source_statement':
   c['status']='partially_formalized_source_claim'
   c['blocker']='Scoped declaration(s) exist, but the complete original statement and all model/dependency bridges are not yet discharged. See lean_subclaims.'
# Some complete source statements require several independently reviewed declarations.
by_declaration={d['declaration']:d for d in out}
for parent,names in reviews.get('complete_source_groups',{}).items():
 if all(name in by_declaration and by_declaration[name]['status']=='kernel_checked_faithful_scoped_declaration' for name in names):
  c=claims[parent];c['status']='kernel_checked_faithful';c['blocker']=None
  c['lean']={'module':sorted(set(by_declaration[n]['module'] for n in names)),'declaration':names,'compilation_status':'passed','axiom_status':'passed','transitive_axioms':sorted(set(a for n in names for a in by_declaration[n]['axioms'])),'evidence':'technical/verified_declarations.json'}
  c['fidelity']={'status':'independently_reviewed_complete_source_statement','reviewer':'corpus_registry','findings':reviews.get('source_group_findings',{}).get(parent,[])}
for name,parent in reviews.get('refuted_source_mappings',{}).items():
 if name in by_declaration and by_declaration[name]['status']=='kernel_checked_faithful_scoped_declaration':
  c=claims[parent];c['status']='refuted_original_with_checked_counterexample';c['blocker']=None
  c['lean']={'module':by_declaration[name]['module'],'declaration':name,'compilation_status':'passed','axiom_status':'passed','transitive_axioms':by_declaration[name]['axioms'],'evidence':'technical/verified_declarations.json'}
  c['fidelity']={'status':'independently_reviewed_exact_counterexample','reviewer':'corpus_registry','findings':['a=b=1 refutes exactly the external intermediate universal square inequality; final clustering theorem remains unrefuted.']}
deps=read(BASE/'technical/lean_direct_dependencies.json',[])
depmap={x['declaration']:x.get('dependencies',[]) for x in deps}
for d in out:d['lean_direct_dependencies']=depmap.get(d['declaration'])
dump(A/'lean_proof_dependency_graph.json',{'status':'compiler_extracted_direct_constants' if deps else 'pending_compiler_dependency_audit','nodes':[d['declaration'] for d in out],'edges':[{'from':dep,'to':name} for name,ds in depmap.items() for dep in ds if dep in by_declaration],'external_dependencies':{name:[dep for dep in ds if dep not in by_declaration] for name,ds in depmap.items()},'warning':'This is the compiled Lean constant dependency graph, distinct from the unfinished source mathematical dependency graph.'})
for parent,meta in reviews.get('complete_source_metadata',{}).items():
 c=claims[parent]
 if c['status']=='kernel_checked_faithful':
  c['hypotheses']={'status':'independently_reviewed_complete_domain','items':meta['hypotheses'],'additional_preceding_hypotheses_possible':False}
  c['quantifier_order']={'status':'reviewed_against_compiled_type','text':meta['quantifiers']}
  c['definitions']={'status':'source_and_formal_definitions_reviewed','items':meta['definitions'],'implementation_correspondence_claimed':False}
for c in r['claims']:
 if c['status']=='kernel_checked_faithful':
  c.pop('proved_component_scope',None)
  c['completion_scope']={'source_sha256':c['canonical_source']['sha256'],'source_path':c['canonical_source']['path'],'statement_sha256':c['statement_sha256'],'scope':'Exact registered statement in the frozen canonical source, with its reviewed inherited hypotheses; not every statement or historical variant of that whole source file.'}
 else:
  c.pop('completion_scope',None)
  partial=reviews.get('partial_source_groups',{}).get(c['id'])
  if partial:
   c['blocker']=partial['reason']
   c['fidelity']={'status':'independently_reviewed_verified_components_incomplete_original','reviewer':'corpus_registry','findings':reviews.get('source_group_findings',{}).get(c['id'],[])}
   c['proved_component_scope']={'declarations':partial['declarations'],'scope':partial['reason'],'complete_original_statement':False}
r['auxiliary_declarations']=out
r['proof_integration']={'updated_utc':datetime.now(timezone.utc).isoformat(),'mapping_files':map_files,'verification_source_present':bool(verification),'source_claim_count':len(r['claims']),'auxiliary_declaration_count':len(out),'strict_source_verified':sum(c['status']=='kernel_checked_faithful' for c in r['claims']),'strict_scoped_declarations':sum(d['status']=='kernel_checked_faithful_scoped_declaration' for d in out),'not_a_semantic_completeness_claim':True}
deltas=sorted(A.glob('source_snapshot_delta_*.json'))
if deltas:
 last=read(deltas[-1],{});r['source_snapshot_deltas']=[p.name for p in deltas];r['coverage_cutoff_utc']=last['snapshot_finished_utc'];r['source_cutoff_scope']='File identities frozen at this cutoff; semantic claim inventory remains incomplete.'
paper_map=read(BASE/'paper_support/mappings.json',{})
paper_path=ROOT/paper_map.get('paper','missing-paper')
paper_current=paper_path.is_file() and sha(paper_path)==paper_map.get('paper_sha256')
for c in r['claims']:
 matches=[]
 for item in paper_map.get('items',[]):
  for loc in item.get('source_locations',[]):
   if any(loc['path']==o['path'] and loc.get('sha256')==o.get('sha256') and o['line_start']<=loc['line']<=o['line_end'] for o in c['source_occurrences']):
    matches.append({'label':item['paper_label'],'appendix':item['appendix'],'source_location':loc})
 if c['id'].startswith('F09-round3-C'):
  labels={'C0':'app:coupled','C1':'prop:coupled-adam','C2':'prop:coupled-ce','C3':'prop:coupled-secant','C4':'prop:coupled-eligibility','C5':'prop:coupled-regret'}
  key=c['id'].split('-')[-1]
  if key in labels:matches.append({'label':labels[key],'appendix':'coupled','mapping':'independent_source_statement_review'})
 if matches:c['paper']={'section':sorted(set(m['appendix'] for m in matches)),'label':sorted(set(m['label'] for m in matches)),'status':'mapped_current_paper' if paper_current else 'mapped_paper_hash_changed_recheck_pending','mappings':matches,'paper_sha256':paper_map.get('paper_sha256'),'warning':'Location mapping is distinct from complete source proof and full editorial fidelity.'}
 else:c['paper']={'section':[],'label':[],'status':'unmapped','mappings':[],'paper_sha256':paper_map.get('paper_sha256'),'warning':'No current source-hash-and-line mapping. Older location evidence is not retained as current.'}
r['paper_mapping_summary']={'source_records_mapped':sum(c['paper']['status']!='unmapped' for c in r['claims']),'current_paper_hash_matches_mapping':paper_current,'mapping_file':'paper_support/mappings.json'}
dump(A/'claim_registry.json',r)
print(json.dumps(r['proof_integration']))
