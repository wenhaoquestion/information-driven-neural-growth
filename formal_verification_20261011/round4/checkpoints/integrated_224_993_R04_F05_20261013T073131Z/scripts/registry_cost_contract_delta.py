#!/usr/bin/env python3
"""Freeze/read source-only cost-contract obligations; apply only with --apply.
No source code is imported or executed. All four entries remain kernel pending.
"""
import argparse,hashlib,json,shutil
from datetime import datetime,timezone
from pathlib import Path
B=Path(__file__).resolve().parents[1];R=B.parent;T=R/'theory_line_20261011/round4/cost_contract_review';D=B/'round4/source_deltas/cost_contract_20261013_v1'
J=lambda p:json.loads(p.read_text());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();S=lambda s:hashlib.sha256(s.encode()).hexdigest()
def W(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
a=argparse.ArgumentParser();a.add_argument('--apply',action='store_true');args=a.parse_args()
ctl=R/'research/continuous_20261012';assert J(ctl/'CONTROL.json')['mode']=='active' and not any((ctl/n).exists() for n in ['STOP','STOP.json'])
interface=T/'FORMAL_SOURCE_DELTA_v1.md';manifest=T/'MANIFEST_v1.json'
assert H(interface)=='d4c8dfdf791b786eeb34b7d6fcb2ca43f040641d22259f5c2184c59c4c6f625b'
assert H(manifest)=='7dad654565ffc43052990b6a41fda0c1346577aa6f6aa7fcac5160dc06719a86'
now=datetime.now(timezone.utc).isoformat();m=J(manifest);assert len(m['files'])==25
files=[]
for rel,h in {**m['files'],'MANIFEST_v1.json':H(manifest)}.items():
 p=T/rel;assert p.resolve().is_relative_to(T.resolve());assert H(p)==h,(rel,h,H(p))
 dest=D/'frozen_sources'/p.relative_to(R);dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists():assert H(dest)==h
 else:shutil.copyfile(p,dest)
 files.append({'original_path':str(p.relative_to(R)),'frozen_path':str(dest.relative_to(B)),'sha256':h,'bytes':dest.stat().st_size})
if not (D/'claims.json').exists():
 lines=interface.read_text().splitlines(keepends=True)
 meta={
 'C1':('R04-E02-THEORY-C1',[
  'Exact integer shapes d36,c6,n3102,g662,v671,batch128,120epochs and25 batches/epoch; valid widths4..48 and legal integer growth size k.',
  'Use the frozen declared operation-map and scan/copy/reduction conventions, constant-rate stream overhead, six fixed opportunities and25 checkpoints.',
  'Complete finite trace accounts for two mandatory continuation epochs at pre-contest width and two additional challenger epochs; acceptance changes later widths only.'
 ],[
  'Expand every primitive polynomial in COST_REVIEW section2 from actual frozen scalar definitions, including Pg generic k, K, A,E,U,L,Q,O,I,T and7975 selection.',
  'Derive S(h)=106920911h+48708577 and the generic growth polynomial282650h+1521196+24k²+72k.',
  'Prove the disjoint finite path sum, accepted/rejected challenger accounting, once-only shared streams, separate final gates and checkpoints, and selected output charge.',
  'Preserve failed reviewer expansion as historical arithmetic error, not a contract defect or kernel refutation.'
 ],['F10-round4-cost-A1','F10-round4-cost-A4']),
 'C2':('R04-E02-THEORY-C2',[
  'All scalar operation charges nonnegative and cover every charged operation; width-dependent charges monotone on valid widths4..48, with correctly accounted current ledger.',
  'Event endpoint q is a legal fixed opportunity in20,40,60,80,100,120; tails at five-epoch boundaries, future detector count covers every remaining opportunity.',
  'w=max(h,hprime); H=max(w,all prior selectable checkpoint widths); future edits execute only after successful fresh full reservations.',
  'Initialization reservation supplies base case; mandatory terms remain charged; current detector belongs in spent/extra exactly once.'
 ],[
  'Inductively prove either present branch, immediate checkpoint, complete continuation-only tail, future detector checks and final O(H) are bounded termwise.',
  'Show mandatory payment and skipping preserve invariant; later edits may replace the tail only after a new full admissible reservation.',
  'Prove separate extra ledger accounts for current detector exactly once, present X and all future detector charges.',
  'Keep positive O(H) reserve at q120, including earlier larger checkpoint selection; no reduction to O(current width).',
  'Do not infer durable adapter correctness, crash safety, wall-time termination, numerical exception equality, future edit admissibility or W/S(selected width)<=1.15.'
 ],['F10-round4-contract-C1','F10-round4-cost-A4','F10-round4-cost-A5']),
 'C3':('R04-E02-THEORY-C3',[
  'Integer completed work T before selected output; integer h in permitted selected widths4..48.',
  'O(h)=62805h+61412;S(h)=106920911h+48708577>0; denominator115*106920911-100*62805 strictly positive.',
  'One fixed scalar trace; h remains actual earliest-minimum-CE selected width, with no license to choose a larger checkpoint for cost.'
 ],[
  'Exact iff between (T+O(h))/S(h)<=115/100 and the stated integer ceiling lower bound.',
  'Prove denominator positivity and handle zero/negative numerator and exact integer boundary.',
  'Keep per-trace condition distinct from protocol ratio of cohort means and from hypothetical scenario attainability.'
 ],['F10-round4-contract-C1','F10-round4-cost-A1']),
 'R1':('R1',[
  'Frozen contract.py d178f0c6130414cc4de4f6b9688db17d0b9130e26f13b4780d0d072e62079144 and inherited controller d84189630bfe0f88a9a330262f14d4ecb9bc04f3a54c91d06fb53dad14fe29fe.',
  'Two-scalar synthetic finite floating arithmetic fixture; strict growth threshold and paired ddof1 SE; independently computed CE means determine scores.',
  'Probe is an existing executed artifact read as evidence, not rerun here, not a real-arithmetic counterexample, not a662-row dataset reconstruction.'
 ],[
  'Preserve exact reduction-order mismatch and witnessed differing strict growth action for the stated finite arithmetic fixture.',
  'Corrected interface must separately accept paired mean gain/paired SE for eligibility and individual CE means for score ordering, preserving margins and tie rules.',
  'Future finite-numeric semantics/source-to-implementation adapter remains pending; exact-real mean identities alone do not establish it.',
  'No whole-algorithm rejection, statistical refutation, occurrence-frequency claim or Lean checked-counterexample credit.'
 ],[])}
 records=[]
 for key,(stable,hyp,bridges,deps) in meta.items():
  prefix='## '+stable
  start=next(i for i,l in enumerate(lines,1) if l.startswith(prefix))
  end=next((i for i in range(start+1,len(lines)+1) if lines[i-1].startswith('## ')),len(lines)+1)-1
  statement=''.join(lines[start-1:end]);src={'path':str(interface.relative_to(R)),'line_start':start,'line_end':end,'sha256':H(interface),'anchor':stable}
  c={'id':'F10-round4-contract-'+key,'source_stable_id':stable,'family':'F10','title':lines[start-1].strip()[3:],'kind':'source_interface_correction' if key=='R1' else 'unnumbered_mathematical_claim','original_statement':statement,'statement_sha256':S(statement),'canonical_source':src,'source_occurrences':[{**src,'mapping':'complete_reviewed_interface_statement'}],
  'definitions':{'status':'interface_cost_review_contract_and_scalar_source_read','source_paths':[str((T/n).relative_to(R)) for n in ['COST_REVIEW.md','sources/CONTRACT_v1.md','sources/contract.py','PAIRED_SELECTION_REVIEW_ADDENDUM.md','PAIRED_SELECTION_PROBE.json']]},
  'hypotheses':{'status':'complete_source_domain_read','items':hyp,'additional_preceding_hypotheses_possible':False},'conclusion':{'status':'exact_frozen_source_statement','text':statement},
  'quantifier_order':{'status':'source_reviewed_formal_signature_pending','text':'Finite-arithmetic implementation witness only; exact-real identity retained.' if key=='R1' else 'For all legal scalar inputs/traces satisfying every frozen accounting and reservation hypothesis; no empirical quality quantifier.'},
  'dependencies':{'status':'human_reviewed_dependency_routes_kernel_pending','source_labels':[stable],'claim_ids':deps,'unresolved_labels':[],'required_model_bridges':bridges},
  'source_proof':{'path':str((T/'PAIRED_SELECTION_REVIEW_ADDENDUM.md' if key=='R1' else T/'COST_REVIEW.md').relative_to(R)),'sha256':H(T/('PAIRED_SELECTION_REVIEW_ADDENDUM.md' if key=='R1' else 'COST_REVIEW.md')),'mathematical_status':'executed_scalar_evidence_read' if key=='R1' else 'paper_scalar_review_read','kernel_status':'pending'},
  'provenance_status':'round4_versioned_cost_contract_review_delta','status':'unformalized_source_statement','lean':{'module':None,'declaration':None,'compilation_status':'not_attempted','axiom_status':'not_audited','transitive_axioms':None},
  'fidelity':{'status':'source_scope_read_formal_fidelity_pending','reviewer':'corpus_registry','findings':bridges},'paper':{'section':None,'label':None,'status':'unmapped'},'blocker':'All explicit algebraic, finite-trace and implementation-interface obligations remain pending; source review grants zero kernel credit.','supersedes':[],'superseded_by':[],
  'notes':['Declared proxy only; no hardware/time, future empirical quality, statistical coverage or training authorization inferred.','Historical original package and failed checker attempt retained.','R1 is a narrow floating implementation correction; no real-arithmetic or whole-algorithm refutation.'] if key=='R1' else ['All conjunctions must close before this grouped original record can close.','Prior generic accounting identities do not establish the new operation map or full reservation invariant.'],
  'registry_delta':str((D/'claims.json').relative_to(B)),'dedup_review':{'status':'independently_read_compared_prior220_scope','finding':'New frozen cost polynomials, finite path/reservation invariant, integer selected-width condition or floating-interface correction. Generic prior A1/A4/A5 are reusable dependencies, not duplicate whole statements.'}}
  records.append(c)
 W(D/'claims.json',{'schema_version':1,'delta_id':'R04-E02-THEORY-SOURCE-v1','prepared_utc':now,'records':records,'source_records_added':4,'kernel_completion_credit':0,'semantic_denominator_complete':False})
 W(D/'frozen_manifest.json',{'schema_version':1,'prepared_utc':now,'original_manifest':str(manifest.relative_to(R)),'original_manifest_sha256':H(manifest),'original_bound_files':25,'files':files,'file_count':len(files),'total_bytes':sum(f['bytes'] for f in files),'mismatches':[]})
 allfiles=[{'path':str(p.relative_to(B)),'sha256':H(p),'bytes':p.stat().st_size} for p in sorted(D.rglob('*')) if p.is_file()]
 W(D/'MANIFEST.json',{'schema_version':1,'delta_id':'R04-E02-THEORY-SOURCE-v1','created_utc':now,'files':allfiles,'script':str(Path(__file__).relative_to(B)),'script_sha256':H(Path(__file__)),'source_records_added':4,'proof_credit':0,'canonical_mutation':False})
else:
 for f in J(D/'MANIFEST.json')['files']:assert H(B/f['path'])==f['sha256']
records=J(D/'claims.json')['records'];regpath=B/'audit/claim_registry.json';reg=J(regpath);by={c['id']:c for c in reg['claims']};present=[c['id'] in by for c in records]
assert all(present) or not any(present)
if args.apply and not all(present):
 old=reg['claims'].copy();shutil.copyfile(regpath,D/'prior_registry_at_application.json')
 reg['claims']+=records;reg.setdefault('source_claim_deltas',[]).append({'id':'R04-E02-THEORY-SOURCE-v1','path':str((D/'claims.json').relative_to(B)),'sha256':H(D/'claims.json'),'frozen_manifest':str((D/'frozen_manifest.json').relative_to(B)),'snapshot_utc':J(D/'claims.json')['prepared_utc'],'source_records_added':4,'source_record_ids':[c['id'] for c in records],'paper_review_not_kernel':True});reg['latest_registered_source_cutoff_utc']=J(D/'claims.json')['prepared_utc'];W(regpath,reg);assert reg['claims'][:-4]==old
 W(D/'APPLICATION_RECEIPT.json',{'applied_utc':now,'previous_records':len(old),'all_previous_records_exactly_unchanged':True,'new_records':4,'total_records':len(reg['claims']),'full_proofs':sum(c['status']=='kernel_checked_faithful' for c in reg['claims']),'checked_refutations':sum(c['status']=='refuted_original_with_checked_counterexample' for c in reg['claims']),'proof_credit_added':0,'registry_sha256':H(regpath),'manifest_sha256':H(D/'MANIFEST.json')})
print(json.dumps({'prepared':True,'applied':args.apply or all(present),'records':len(records),'canonical_records':len(reg['claims']),'expected_after_application':len(reg['claims'])+(0 if args.apply or all(present) else 4),'frozen_files':len(files),'frozen_bytes':sum(f['bytes'] for f in files),'manifest':str((D/'MANIFEST.json').relative_to(B)),'manifest_sha256':H(D/'MANIFEST.json'),'mismatches':0}))
