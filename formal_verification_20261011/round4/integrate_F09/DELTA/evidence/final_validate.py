from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,gzip,re,collections
R=Path.cwd();B=R/'formal_verification_20261011';W=B/'round4/integrate_F09'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
r=read(B/'audit/claim_registry.json');old=json.loads(gzip.decompress((W/'before/audit__claim_registry.json.gz').read_bytes()));by={c['id']:c for c in r['claims']}
assert len(by)==len(r['claims'])==233
assert sum(c['status']=='kernel_checked_faithful' for c in r['claims'])==33
assert sum(c['status']=='refuted_original_with_checked_counterexample' for c in r['claims'])==1
assert len((B/'audit/UNFINISHED_IDS.txt').read_text().splitlines())==199
changed=[]
for c in old['claims']:
 n=by[c['id']]
 assert n['original_statement']==c['original_statement'] and n['statement_sha256']==c['statement_sha256'] and n['canonical_source']==c['canonical_source']
 if n['status']!=c['status']:changed.append(c['id'])
assert changed==['F09-round4-B3']
proposal=read(B/'round4/replay_F08/env_recovery03/PROPOSED_INTEGRATION.json')
assert by['F09-round4-B3']['lean']['declaration']==proposal['complete_declaration_group']
for c in [by['F09-round4-DG'+str(i)] for i in range(1,5)]:
 assert c['status']=='unformalized_source_statement'
 p=R/c['canonical_source']['path'];assert sha(p)==c['canonical_source']['sha256']
 assert hashlib.sha256(c['original_statement'].encode()).hexdigest()==c['statement_sha256']
 assert c['original_statement'].strip()=='\n'.join(p.read_text().splitlines()[c['canonical_source']['line_start']-1:c['canonical_source']['line_end']]).strip()
vs=read(B/'technical/verified_declarations.json');ds=read(B/'technical/lean_direct_dependencies.json');aux=r['auxiliary_declarations'];names={d['declaration'] for d in vs}
assert len(vs)==len(names)==len(aux)==1113
assert len({d['module'] for d in vs})==65
assert names=={d['declaration'] for d in ds}=={d['declaration'] for d in aux}
assert all(d['status']=='kernel_checked_faithful_scoped_declaration' for d in aux)
for p,h in read(W/'UNCHANGED_LEAN.json').items():assert sha(R/p)==h,p
scope=read(B/'technical/build_scope.json');assert len(scope['included_modules'])==65
assert not(set(scope.get('explicitly_excluded_in_progress',[]))&{d['module'] for d in vs})
comp=read(B/'technical/kernel_replay.json');assert comp['mode'].startswith('accepted_composition') and comp['full_union_fresh_VerifyAll_success'] is False
for v in comp.values():
 if isinstance(v,dict) and 'path' in v and 'sha256' in v:assert sha(R/v['path'])==v['sha256']
paper=B/'manuscript/unified_research_paper.tex';pm=read(B/'paper_support/mappings.json');assert pm['paper_sha256']==sha(paper)
p=paper.read_text();bad=re.findall(r'\bLean\b|leanchecker|kernel.checked|formalization|formal.verification|proof.assistant|R04.F\d|ENV03|F08',p,re.I);assert not bad,bad
assert all(c['paper'].get('paper_sha256')==sha(paper) for c in r['claims'])
fc=read(B/'paper_support/final_checks.json');assert fc['source_sha256']==sha(paper) and fc['pdf_sha256']==sha(B/'output/unified_research_paper.pdf')
assert not r['semantic_denominator_complete']
counts={'registered_source_records':233,'complete_originals':33,'checked_refutations':1,'unfinished_registered':199,'old229_unfinished':195,'new_DG_pending':4,'accepted_modules':65,'scoped_theorem_declarations':1113}
report={'validated_utc':datetime.now(timezone.utc).isoformat(),'counts':counts,'old_original_status_changes':changed,'old_original_statements_sources_unchanged':True,'all_Lean_and_wrapper_hashes_unchanged':True,'all_composition_reference_hashes_match':True,'paper_source_pdf_mapping_hashes_match':True,'paper_workflow_terms_absent':True,'semantic_denominator_complete':False,'global_research_gate':'not_met','global_full_formal_gate':'not_met','new_proof_builds_or_replays':0}
dump(W/'FINAL_VALIDATION.json',report);print(json.dumps(report))
