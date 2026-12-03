#!/usr/bin/env python3
"""Preserve two source-only R1 accounting refinements; no learner/code execution.
Default prepares and validates an isolated delta. --apply is a separate mutation.
"""
import argparse,copy,hashlib,json,shutil
from pathlib import Path
from datetime import datetime,timezone
B=Path(__file__).resolve().parents[1];R=B.parent;T=R/'theory_line_20261011/round4/cost_contract_r1_review';D=B/'round4/source_deltas/cost_contract_r1_20261013_v1'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
p=argparse.ArgumentParser();p.add_argument('--apply',action='store_true');args=p.parse_args();ctl=R/'research/continuous_20261012';assert read(ctl/'CONTROL.json')['mode']=='active' and not any((ctl/n).exists() for n in ['STOP','STOP.json'])
now=datetime.now(timezone.utc).isoformat();source=T/'FORMAL_SOURCE_DELTA_R1.md';manifest=T/'MANIFEST_R1.json'
assert sha(source)=='0faa3f6716ac0ac39d1cdae2d914a17ddc8fa36da6df8aa2b7d0e63d8b218acc'
assert sha(manifest)=='88889f6fdeebbf72c403d983282a9b85711199a5142d28271b37a981eea1daf9'
m=read(manifest);assert len(m['files'])==21;files=[]
for rel,h in {**m['files'],'MANIFEST_R1.json':sha(manifest)}.items():
 p=T/rel;assert p.resolve().is_relative_to(T.resolve()) and sha(p)==h
 dst=D/'frozen_sources'/p.relative_to(R);dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():assert sha(dst)==h
 else:shutil.copyfile(p,dst)
 files.append(dict(original_path=str(p.relative_to(R)),frozen_path=str(dst.relative_to(B)),sha256=h,bytes=dst.stat().st_size))
if not (D/'claims.json').exists():
 lines=source.read_text().splitlines(keepends=True);reg=read(B/'audit/claim_registry.json');template=next(c for c in reg['claims'] if c['id']=='F10-round4-contract-C1');records=[]
 descriptions={
 'C1a':dict(parent='F10-round4-contract-C1',hyp=[
 'One continuation and one challenger, integer G>=2 aligned ordered gate rows; declared sum/branch/comparison macro proxy, not hardware work.',
 'Independent inherited paired mean and ddof1 std reductions: do not reuse std mean, reassociate floating reductions or replace inherited runtime/dtype semantics.',
 'Reuse only the two separately paid final-gate CE means; any repeated CE mean, extra scan, full legacy selector call or changed dispatch requires its own cost mapping.',
 'Exactly COST_RECHECK section2 caller/check operation map, including optionally performed derived-gain finite scan and all listed scalar validation, eligibility, scoring and lexicographic comparison allowances.'
 ],clauses=[
 'Paired arithmetic G+G+G+G+G+(G-1)+5=6G+4; all five scalar operations include ddof denominator, division, variance sqrt, sqrtG and SE division.',
 'Full mapped envelope (6G+4)+(2G+1)+9+2+5+4+5+5=8G+35.',
 'Retained charge 12G+31 exceeds mapped envelope by4G-4>=0 for every G>=2; atG662 paired3976, mapped5331, charge7975, slack2644.',
 'Full retained charge remains payable with no automatic refund/reservation reduction. Conditional algebra does not verify an adapter operation map, full legacy-selector count, floating binary equivalence, numerical failure behavior or hardware FLOPs.'
 ]),
 'C2a':dict(parent='F10-round4-contract-C2',hyp=[
 'Positive integers h,C, eligible count1<=e<=h, nonnegative separately retained state-check allowance A(h).',
 'After legal metadata and budget admission, compute all h current pre-refit outgoing squared norms by stated row semantics and validate every computed row before eligibility filtering.',
 'One all-h square/sum calculation, all-h finite/nonnegative/conjunction/reduction/failure validation, stable-ID linear minimum with at most3(e-1) comparisons.',
 'Metadata costs assigned separately; no sort, sqrt, unpriced repeated scan, norm computation on skipped events or assumption that finite weights guarantee finite squared norms.'
 ],clauses=[
 'Mapped work hC+h(C-1)+4h+3(e-1)=2hC+3h+3e-3.',
 'Using e<=h, work<=2hC+6h-3<=2hC+6h+8+A(h).',
 'All h validations remain priced even for computed ineligible rows; metadata allowance T(h)=512+6h stays separate.',
 'The operation-map premise is essential. No future full-state fidelity, runtime failure/crash correctness, literal byte/hardware bound or binary norm equivalence is proved by this algebra.'
 ])}
 for key,d in descriptions.items():
  stable='R04-E02-R1-THEORY-'+key;start=next(i for i,l in enumerate(lines,1) if l.startswith('## '+stable));end=next((i for i in range(start+1,len(lines)+1) if lines[i-1].startswith('## ')),len(lines)+1)-1;statement=''.join(lines[start-1:end]);src=dict(path=str(source.relative_to(R)),line_start=start,line_end=end,sha256=sha(source),anchor=stable)
  c=copy.deepcopy(template);c.update(id='F10-round4-contract-R1-'+key,source_stable_id=stable,title=lines[start-1].strip()[3:],kind='conditional_accounting_refinement',original_statement=statement,statement_sha256=hashlib.sha256(statement.encode()).hexdigest(),canonical_source=src,source_occurrences=[dict(src,mapping='exact_full_interface_refinement')],definitions=dict(status='full_source_context_read',source_paths=[str((T/n).relative_to(R)) for n in ['FORMAL_SOURCE_DELTA_R1.md','COST_RECHECK.md','sources/COST_DETERMINATION_R1.md','sources/CALLER_CONTRACT_R1.md','sources/SOURCE_DIFF.patch','SOURCE_RECHECK.md','FINAL_DISPOSITION_RECHECK.md']],shared_preamble=''.join(lines[:4])),hypotheses=dict(status='complete_explicit_domain_conjunction_read',items=d['hyp']),conclusion=dict(status='exact_frozen_source_statement',text=statement,all_conjuncts=d['clauses']),quantifier_order=dict(status='source_reviewed_formal_signature_pending',text='For all stated integer inputs satisfying every declared operation-map and inherited caller-domain hypothesis; no empirical or runtime-equivalence quantifier.'),dependencies=dict(status='human_reviewed_scope_pending_kernel',claim_ids=[d['parent']],source_labels=[stable],unresolved_labels=[],required_model_bridges=d['hyp']+d['clauses']),source_proof=dict(path=str((T/'COST_RECHECK.md').relative_to(R)),sha256=sha(T/'COST_RECHECK.md'),mathematical_status='independent_paper_source_review_read',kernel_status='pending'),provenance_status='round4_versioned_r1_accounting_refinement',status='unformalized_source_statement',fidelity=dict(status='source_scope_read_formal_fidelity_pending',reviewer='corpus_registry',findings=d['clauses']),blocker='Conditional algebra and every operation-map conjunction remain kernel pending; no source-to-runtime certification or parent completion is inherited.',supersedes=[],superseded_by=[],refines=[d['parent']],notes=['Original C1–C3 obligations remain unchanged. This is an operation-map refinement, not a new optimization or empirical theorem.','Floating witness and scalar regression are supporting evidence, not exact-real identities or kernel proofs.','The full retained charge remains payable; no real-data fitting or numerical adapter authorization is inferred.'],registry_delta=str((D/'claims.json').relative_to(B)),dedup_review=dict(status='individually_reviewed_refinement',finding='Earlier C1/C2 bind the coarse declared operation map; this delta adds explicit paired-caller reduction/check and all-computed-row validation envelopes. It does not replace or prove the earlier full path/reservation obligations.'))
  records.append(c)
 write(D/'claims.json',dict(schema_version=1,delta_id='R04-E02-R1-THEORY-SOURCE-v1',prepared_utc=now,records=records,source_records_added=2,kernel_completion_credit=0,semantic_denominator_complete=False))
 write(D/'frozen_manifest.json',dict(schema_version=1,prepared_utc=now,original_manifest=str(manifest.relative_to(R)),original_manifest_sha256=sha(manifest),files=files,file_count=len(files),total_bytes=sum(f['bytes'] for f in files),mismatches=[]))
 write(D/'MANIFEST.json',dict(schema_version=1,delta_id='R04-E02-R1-THEORY-SOURCE-v1',created_utc=now,files=[dict(path=str(p.relative_to(B)),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(D.rglob('*')) if p.is_file()],script=str(Path(__file__).relative_to(B)),script_sha256=sha(Path(__file__)),source_records_added=2,proof_credit=0,canonical_mutation=False))
else:
 for f in read(D/'MANIFEST.json')['files']:assert sha(B/f['path'])==f['sha256']
records=read(D/'claims.json')['records'];rp=B/'audit/claim_registry.json';reg=read(rp);present=[c['id'] in {q['id'] for q in reg['claims']} for c in records];assert all(present) or not any(present)
if args.apply and not all(present):
 old=copy.deepcopy(reg['claims']);shutil.copyfile(rp,D/'prior_registry_at_application.json');reg['claims']+=records;reg.setdefault('source_claim_deltas',[]).append(dict(id='R04-E02-R1-THEORY-SOURCE-v1',path=str((D/'claims.json').relative_to(B)),sha256=sha(D/'claims.json'),frozen_manifest=str((D/'frozen_manifest.json').relative_to(B)),snapshot_utc=read(D/'claims.json')['prepared_utc'],source_records_added=2,source_record_ids=[c['id'] for c in records],paper_review_not_kernel=True));reg['latest_registered_source_cutoff_utc']=read(D/'claims.json')['prepared_utc'];write(rp,reg);assert reg['claims'][:-2]==old
 write(D/'APPLICATION_RECEIPT.json',dict(applied_utc=now,previous_records=len(old),all_previous_records_exactly_unchanged=True,new_records=2,total_records=len(reg['claims']),proof_credit_added=0,registry_sha256=sha(rp),manifest_sha256=sha(D/'MANIFEST.json')))
print(json.dumps(dict(prepared=True,applied=args.apply or all(present),records=2,canonical_records=len(reg['claims']),expected_after_application=len(reg['claims'])+(0 if args.apply or all(present) else 2),frozen_files=len(files),frozen_bytes=sum(f['bytes'] for f in files),manifest=str((D/'MANIFEST.json').relative_to(B)),manifest_sha256=sha(D/'MANIFEST.json'),mismatches=0)))
