import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
b=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();read=lambda p:json.loads(p.read_text());write=lambda p,x:p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');now=datetime.now(timezone.utc).isoformat()
x=read(b/'round4/independent_fidelity_reviews.json');claims={c['id']:c for c in read(b/'audit/claim_registry.json')['claims']};c=claims['F01-main-lem-enumeration'];ad='round4/audits/rare_source_model_20261013T045655489868Z';ds=read(b/ad/'verified_declarations.json');main='Project.RareSourcePartitions.complete_partition_enumeration'
assert len(ds)==64
base_findings=[
'Read all544 lines of RareSourceFamily and193 lines of RareSourcePartitions, original family definition and six-cost formulas, original enumeration statement and proof, and the64 actual compiler types. Both strict builds and actual type/axiom audit pass; source hashes match and only standard axioms occur.',
'The exact source order A,C,D,B is Fin4 order0,1,2,3 with weights c,w,w,c and binary posteriors epsilon,delta,1-delta,1-epsilon. Fin2 index0 names the source positive-label event; outcome relabeling does not change entropy or KL. Actual family definitions are w=exp(-L), epsilon=w², delta=sqrt(log2/L), c=(1-2w)/2.',
'For every L>=16, family_valid_for_large_parameter proves actual positive source masses, normalized binary posterior distributions, strictly positive joint entries and balanced label marginal; sourceWeights_sum proves total source normalization. rare_mass_is_actual_minimum proves w is the attained minimum mass. Thus the source sufficiently-large-L domain is nonvacuous and explicitly realized.',
'cell_entropy_identity and bernoulli_centroid derive binary entropy cell costs from actual cellDistortion. On valid source distributions the already-reviewed cellDistortion_eq_kl/centroid support bridge supplies the genuine optimized finite KL interpretation. Pair and triple identities derive each of a,b,r,q,t,u by exact cancellation; no numeric cost oracle is assumed.',
'The seven two-cell partitions are actual Finpartition values constructed by cuts. The cell containing state0 removes complement symmetry. Completeness holds for every actual two-cell partition, and injectivity proves all seven values distinct. Three-cell completeness uses the actual pair-partition classification, and injectivity similarly gives exactly six distinct values.',
'The two-cell table t,2a,2b,q+r,t,u,u is precisely a permutation of the original multiset2a,2b,q+r,t,t,u,u; the three-cell table a,a,b,b,r,q has the original order. Unique partition indices preserve multiplicity even when some numerical costs coincide.',
'The final theorem asserts both actual-level cardinalities, every table cost, and unique table representation for every partition. It assumes only c,w>0; entropy identities for arbitrary real epsilon,delta are algebraically stronger than needed, and the probability/KL interpretation is restricted to the separately proved source domain. No posterior ordering, clustering restriction, optimizer assumption or experimentally generated table is used.'
]
remaining=[
'The r/w->2log2, q->log2 and B0/w->0 limits are proved scoped clauses only. Near/far/triple leading limits, eventual unique flat optima, deterministic hierarchy price, stochastic-channel converse and sharp worst-case order remain separate original obligations.',
'flat_three_eq_rare is explicitly conditional on three cost-order inequalities. It does not establish eventual optimizer ordering or discharge the main growth theorem.',
'Full original enumeration closure awaits the next unified evidence integration. The prior21-module replay excludes these new modules.'
]
needed=[]
for d in ds:
 n=d['declaration'].split('.')[-1]
 if n not in ['flat_three_eq_rare','binary_entropy_remainder','mass_entropy_remainder'] and not n.endswith('_tendsto'):needed.append(d['declaration'])
for mod,status in [('RareSourceFamily','scoped_statement_faithful_and_audited'),('RareSourcePartitions','complete_source_statement_faithful_and_audited')]:
 src=f'lean/Project/{mod}.lean';owned=[d for d in ds if d['source']==src];assert owned and all(d['source_sha256']==sha(b/src) for d in owned)
 r={'original_claim_id':c['id'],'status':status,'source':c['canonical_source'],'statement_sha256':c['statement_sha256'],'lean_source':src,'lean_sha256':sha(b/src),'declarations':[main] if mod=='RareSourcePartitions' else [d['declaration'] for d in owned], 'findings':base_findings,'remaining_scope':remaining,'completion_recommendation':'Full original enumeration is eligible only through the complete final group; the family module alone provides scoped components.','evidence':{'verified_declarations':ad+'/verified_declarations.json','commands':ad+'/commands.json','verified_declarations_sha256':sha(b/ad/'verified_declarations.json'),'commands_sha256':sha(b/ad/'commands.json'),'actual_final_types':{d['declaration']:d['elaborated_type_output'] for d in owned}},'reviewed_utc':now,'current_canonical_status':'pending_next_unified_integration'}
 if mod=='RareSourcePartitions':
  r['completion_bridge_declarations']=[n for n in needed if n!=main]+['Project.FiniteKLDistortion.cellDistortion_eq_kl','Project.FourStatePartitions.three_cells_are_pair']
  r['source_metadata']={'hypotheses':['Actual four-state source order A,C,D,B, masses c,w,w,c with c,w>0 and source binary posteriors epsilon,delta,1-delta,1-epsilon.','The original normalized full-support family is realized for every L>=16 with the exact source parameter formulas.'],'quantifiers':'All actual two-cell and three-cell partitions, up to cell labels; each has exactly one enumerated table index, preserving multiplicities.','definitions':['Costs are actual partition distortions, equivalently source optimized finite KL/entropy losses on the valid probability domain.','Two-cell multiset2a,2b,q+r,t,t,u,u; three-cell multiset a,a,b,b,r,q.']}
 x['reviews']=[v for v in x['reviews'] if v['lean_source']!=src]+[r]
x['reviewed_utc']=now;write(b/'round4/independent_fidelity_reviews.json',x)
scoped=[]
for d in ds:
 n=d['declaration'].split('.')[-1]
 if n.endswith('_tendsto') or n in ['binary_entropy_remainder','mass_entropy_remainder']:
  parent='F01-main-lem-asymptotics';scope='Exact audited limit or remainder clause only; the complete six-cost asymptotics lemma remains open.'
 elif n=='flat_three_eq_rare':
  parent='F01-main-thm-main';scope='Conditional exact flat-three optimum under explicit cost ordering premises; no eventual ordering or full source price closure.'
 else:parent=c['id'];scope='Exact actual family, entropy cost, partition enumeration or table bridge in the audited declaration.'
 assert parent in claims
 scoped.append({'declaration':d['declaration'],'original_parent_id':parent,'scoped_claim':scope})
write(b/'proof_notes/round4_rare_source_scoped_mapping.json',{'schema_version':1,'declarations':scoped})
p=b/'round4/INDEPENDENT_FIDELITY_REVIEW.md';p.write_text(p.read_text()+f'''\n## Actual rare-source partition enumeration — {now}\n\n`F01-main-lem-enumeration` passes full original statement review. The two modules prove actual source validity, binary KL/entropy cell identities, exact pair/triple costs, and bijective enumeration of all7 two-cell and6 three-cell partitions. Table order is a permutation of the source multiset with multiplicities preserved. Both strict builds and all64 exported type/axiom checks pass; full closure awaits unified evidence integration.\n\nThe separate three leading limit clauses and conditional flat-three optimizer result remain scoped components. No complete asymptotics, deterministic/stochastic price, or sharp-order result follows from enumeration alone.\n''')
p=b/'scripts/registry_round4_integration.py';p.write_text(p.read_text().replace("'coupled_loss','atomic_frontier'", "'coupled_loss','atomic_frontier','rare_source_scoped'"))
