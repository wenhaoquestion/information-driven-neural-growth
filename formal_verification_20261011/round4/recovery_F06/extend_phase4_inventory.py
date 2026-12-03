"""Preserve fully read Phase 4 versions without granting formal proof credit."""
import copy,difflib,hashlib,json
from pathlib import Path
from datetime import datetime,timezone
B=Path(__file__).resolve().parents[2]; R=B.parent; F=B/'audit/frozen_sources'; O=Path(__file__).resolve().parent/'phase4_intake'; O.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active' and not (R/'research/continuous_20261012/STOP.json').exists()
p=B/'round4/manual_semantic_reviews.json';m=read(p);before=sha(p)
assert not (O/'RECEIPT.json').exists()
backup=O/'before_manual_semantic_reviews.json'
if backup.exists():assert sha(backup)==before
else:backup.write_bytes(p.read_bytes())
receipts=[]
def variant(path,reference,tag,changed):
 a=(F/path).read_text().splitlines(keepends=True);b=(F/reference).read_text().splitlines(keepends=True)
 prior=next(s for s in m['sources'] if s['path']==reference);out=[]
 for op,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
  if op=='equal':
   for s in prior['segments']:
    u=max(k,s['lines'][0]-1);v=min(l,s['lines'][1])
    if u>=v:continue
    ns,ne=i+u-k+1,i+v-k
    assert a[ns-1:ne]==b[u:v]
    dep=[s['id']] if s.get('id') else s.get('dependencies',[])
    out.append({'lines':[ns,ne],'id':f'SRC-F04-F06-{tag}-{ns}','classification':'human_reviewed_exact_passage_duplicate','title':s.get('title','Exact historical passage'),'parent_claim_ids':s.get('parent_claim_ids',[]),'dependencies':dep,'hypotheses':s.get('hypotheses',''),'scope_notes':s.get('scope_notes','')+' Full inherited domain compared separately; exact bytes alone do not transfer proofs.','source_passage_duplicate_of':{'path':reference,'sha256':sha(F/reference),'lines':[u+1,v]}})
  elif i<j:
   classification,title,deps,note=changed[(i+1,j)]
   out.append({'lines':[i+1,j],'id':f'SRC-F04-F06-{tag}-change-{i+1}','classification':classification,'title':title,'parent_claim_ids':[],'dependencies':deps,'hypotheses':'Read original surrounding model; no inferred proof credit.','scope_notes':note})
 assert [x for s in out for x in range(s['lines'][0],s['lines'][1]+1)]==list(range(1,len(a)+1))
 m['sources'].append({'path':path,'sha256':sha(F/path),'read_scope':'All changed passages read directly; all remaining bytes matched in contiguous source-scope segments to the previously fully reviewed original. Entire inherited domains compared. Historical proof routes remain pending independently of stronger later conclusions.','segments':out})
 receipts.append({'path':path,'reference':reference,'sha256':sha(F/path),'lines':len(a),'spans':len(out)})

variant('phase4/publication/finite/research/editorial_snapshot/main.tex','manuscript/main.tex','editorial',{
 (13,13):('document_metadata','Author PDF metadata',[],'No mathematical scope change.'),
 (29,29):('include_contract','Author include',[],'Authorship include does not inherit mathematical coverage.'),
 (126,126):('attribution_and_scope','Additional hierarchy citation',[],'Historical citation addition; no external literature verification in this pass.'),
 (145,156):('scope_and_nonimplication','Coding rates versus hard alphabet budgets',['F01-main-thm-main'],'Successive refinability under asymptotic coding rates does not imply this separate noisy-target finite-alphabet hierarchy result. Attribution recorded, external publication not rechecked. No new mathematical theorem.'),
 (815,816):('scope_and_model_boundary','Information and available structural operations',['F01-main-prop-recourse'],'Finite model interpretation, no neuron-training guarantee.'),
})
variant('phase4/code/evidence_final_templates/theory.tex','phase3/manuscript/theory.tex','evidence-template',{
 (13,14):('attribution_and_scope','Classical mechanism attribution',[],'Explicit module construction illustrates retained/discarded observations; no novelty assertion added.'),
 (127,128):('source_statement_variant_pending_scope_resolution','Both-law almost-sure finite stopping',['F03-theory-stopped-kl-as-finite'],'The revised statement explicitly adds a.s. finite stopping under both laws. Preserve this separately registered scope; do not replace the broader historical stopped-KL source silently.'),
 (362,363):('derived_source_obligation','Zero-count decision rule',['F03-theory-thm-shared-evidence','SRC-F03-common-batch-counts'],'Empty coordinate cell is explicitly rejected. Count-failure union bound covers this event; never evaluate an undefined empirical mean or infer a changed power guarantee.'),
})

path='phase4/new_research/evidence/manuscript/main.tex'
specs=[
 (1,26,'metadata','document_metadata',[],'Preamble, authorship include and layout; no mathematical assertion.'),
 (27,49,'abstract','summary_of_existing_claims',['F04-retained-theory-thm-ambiguity','F04-retained-theory-thm-upper','F04-retained-theory-thm-lower'],'Exact moment information differs from estimated history. Matching orders require symmetric pairs and small-margin domain. Neural results remain empirical.'),
 (50,65,'position','scope_and_model_boundary',['F01-sharp-source-mass-cor-sharp-mass-order'],'Research report relation to separate finite representation source; releasing data for fitting is not independent certification.'),
 (66,68,'include','include_contract',[],'retained_theory.tex has its own full pass; include does not prove its contents.'),
 (69,81,'conditional-statement','existing_registered_assertion',['F04-main-standard-conditional-validity-corollary'],'Predictable alpha total, full pre-audit sigma field including randomness, genuinely independent fresh block; exact frozen commit or hold.'),
 (82,91,'conditional-proof','derived_source_obligation',['F04-main-standard-conditional-validity-corollary','EXT-conditional-union'],'Conditional error integration, expectation of predictable allocation, union bound and continuity over finite unions for countable events; no independence of distinct comparisons required.'),
 (92,98,'commit-boundary','scope_and_nonclaim',['F04-main-standard-conditional-validity-corollary'],'A silent installed refit breaks the statement; optimizer state may persist but fitted parameters need audit before commit; no power guarantee.'),
 (99,111,'stale-betting','new_source_assertion_pending_global_dedup',['F03-betting-theory-prop-betting-gate'],'Explicit harmful reversed-pair witness: old factors5/4 or3/4, positive mean log( (5/4)^3*(3/4) )/4, iid strong law and unbounded cumulative product. Old threshold times4/3 protects against one fresh factor at least3/4. Need actual stopping/crossing model; not merely a deterministic positive log scalar.'),
 (112,121,'r1-geometry','derived_source_obligation',['SRC-F04-moment-gain','SRC-F04-residual-model'],'Uniform independent signs, h=0.2(sqrt(1-z)f1+sqrt(z)f2): total S=.04, residual .04z; specified posterior gives gain.003 and valid [.25,.75] probabilities for all four z values. This analytic fixture is distinct from empirical acceptance counts.'),
 (122,131,'r1-protocol','empirical_protocol_and_scope',['F04-retained-theory-thm-upper'],'1000 independent replicates, six nested sizes; fixed-size pointwise coverage only. Historical32768 labels and oracle moments charged separately; simultaneous repeated-look validity not claimed.'),
 (132,139,'posthoc-controls','empirical_protocol_and_scope',[],'Full-pool and analytic-radius shrinkage are disclosed post-hoc controls using unchanged counts, not new confirmation.'),
 (140,147,'r1-caption','empirical_caption_and_scope',[],'Wilson intervals pointwise over replicates; no data reproduction in this source pass.'),
 (148,157,'r1-results','empirical_or_computational_report',[],'Reported129/1000,1000/1000,168/1000 at z1/64 and8192 labels; limits oracle-to-realizable transfer. Historical uncertainty floor and shrinkage observation need source estimator context.'),
 (158,167,'r2-protocol','empirical_protocol_and_scope',['SRC-F04-adaptive-scope'],'Adaptive dictionary uses prior labels under eta=.5: symmetric predictors have zero true gain even after selection. Uniform coordinate region differs from naive fixed-pair coverage.'),
 (168,172,'r2-results','empirical_or_computational_report',[],'Reported false accept counts69,880,1000 versus fresh3,6,2 and uniform0; no general neural frequency claim or zero-probability conclusion.'),
 (173,180,'r2-caption','empirical_caption_and_scope',[],'Wilson intervals and selection-bias scope.'),
 (181,182,'neural-include','include_contract',[],'neural_experiments.tex requires its own complete pass, not inherited here.'),
 (183,189,'numerical-review','historical_validation_report',[],'100 seeded primal/dual checks and5.1e-16 discrepancy are preserved reports, not reproduced or taken as mathematical certification.'),
 (190,201,'limits','scope_and_model_boundary',['F04-retained-theory-thm-lower'],'Known finite law, prescribed moments/dictionary, symmetric small-margin scope; no entropy-controller, architecture optimality or strong fixed-learner advantage asserted.'),
 (202,210,'provenance','provenance_and_access_limitations',[],'Preservation and reproducibility claims; pending author review and bibliography include confer no external peer review.'),
]
segments=[{'lines':[a,z],'id':'SRC-F04-F06-retained-main-'+key,'title':key,'classification':cl,'parent_claim_ids':[],'dependencies':deps,'hypotheses':'Exact retained-moment or empirical protocol context; see passage and scope notes.','scope_notes':notes} for a,z,key,cl,deps,notes in specs]
m['sources'].append({'path':path,'sha256':sha(F/path),'read_scope':'All210lines read directly with exact model, statistical, empirical and historical qualifications; all includes retain independent coverage.','segments':segments});receipts.append({'path':path,'sha256':sha(F/path),'lines':210,'spans':len(segments)})
ids={s['id'] for r in m['sources'] for s in r['segments'] if s.get('id')};allowed=ids|{c['id'] for c in read(B/'audit/claim_registry.json')['claims']}|set(m['external_dependency_nodes'])
assert all(ref in allowed for r in m['sources'] for s in r['segments'] for ref in s.get('dependencies',[])+s.get('parent_claim_ids',[]))
m['next_priority_paths']=['phase4/new_research/evidence/manuscript/neural_experiments.tex','phase3/manuscript/main.tex','phase3/manuscript/findings.tex']
write(p,m);write(O/'RECEIPT.json',{'created_utc':datetime.now(timezone.utc).isoformat(),'before_manual_sha256':before,'after_manual_sha256':sha(p),'sources':receipts,'new_lines':sum(x['lines'] for x in receipts),'new_spans':sum(x['spans'] for x in receipts),'proof_credit':0,'canonical_registry_changed':False,'semantic_denominator_complete':False})
print(json.dumps({'sources':len(receipts),'lines':sum(x['lines'] for x in receipts),'spans':sum(x['spans'] for x in receipts),'proof_credit':0}))
