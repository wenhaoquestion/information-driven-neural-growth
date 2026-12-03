"""Freeze exact F17 component/semantic delta with explicit prior-package references."""
import datetime,gzip,hashlib,json,shutil,time
from pathlib import Path
started=time.monotonic();F=Path(__file__).resolve().parent;B=F.parents[1];R=B.parent;D=F/'DELTA'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def ref(p):return {'path':str(p.relative_to(R)),'sha256':sha(p),'bytes':p.stat().st_size}
c=R/'research/continuous_20261012';assert read(c/'CONTROL.json')['mode']=='active' and not any((c/n).exists() for n in ('STOP','STOP.json'))
assert read(F/'FRESH_RESULT.json')['passed'] and read(F/'runs/fresh01/RECEIPT.json')['success']
r=read(F/'review/FINAL_CANONICAL_REVIEW.json');assert r['passed'] and r['canonical_delta_sha256']==sha(F/'CANONICAL_DELTA.json')
r=read(F/'review/FINAL_PACKAGING_REVIEW_ORIGINS.json');assert r['passed'] and r['package_source_sha256']==sha(Path(__file__))
assert read(F/'review/ACTUAL_RUNTIME_REVIEW.json')['passed']
assert not D.exists(),'Immutable package already exists; never overwrite'
origins=read(F/'EVIDENCE_ORIGIN_RESOLUTION.json');assert origins['passed'] and origins['verifier_sha256']==sha(F/'verify_origins.py')
assert origins['F16_immutable_payload_and_referenced_evidence_checked'] and origins['F16_to_metadata_repair_to_F17_baseline_chain_checked']
for x in origins['references']:
 p=R/x['resolved_path']
 if 'sha256' in x:assert sha(p)==x['sha256']
 else:assert hashlib.sha256(gzip.decompress(p.read_bytes())).hexdigest()==x['decompressed_sha256']
receipts=list((F/'runs').glob('*/RECEIPT.json'))+list((F/'source/author_runs').glob('*/RECEIPT.json'))
assert list((F/'source/author_runs').glob('*/RECEIPT.json')),'Author receipts must be included'
for p in receipts:
 r=read(p);assert r['cleanup_known'] and r['within_cap'] and r['process_reaped'] and r['group_absent']
D.mkdir()
canonical=[]
for x in read(F/'CANONICAL_DELTA.json')['files']:
 p=R/x['path'];assert sha(p)==x['after_sha256'];q=D/'canonical'/(str(p.relative_to(B))+'.gz');q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(gzip.compress(p.read_bytes(),mtime=0));canonical.append({**ref(p),'snapshot':str(q.relative_to(D)),'before_sha256':x['before_sha256']})
new=[];runtime=read(F/'RUNTIME_BINDINGS.json');ids={x['path']:x for x in runtime['identities']}
for x in read(F/'STRICT_AUDIT.json')['sources']:
 p=B/x['path'];assert sha(p)==x['sha256'];module=p.relative_to(B/'lean').with_suffix('');obj=(B/'lean/.lake/build/lib/lean'/module).with_suffix('.olean')
 # Include every runtime-bound emitted part of each new module, not just main olean.
 paths=[p,obj]+[Path(str(obj)+s) for s in ('.server','.private') if Path(str(obj)+s).exists()]+[obj.with_suffix('.'+s) for s in ('ir','ir.sig') if obj.with_suffix('.'+s).exists()]
 for p in paths:
  x=ids[str(p)];st=p.stat();assert (st.st_size,st.st_mtime_ns,sha(p))==(x['bytes'],x['mtime_ns'],x['sha256']);q=D/'new'/p.relative_to(B);q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q);new.append({**ref(p),'snapshot':str(q.relative_to(D))})
task=[]
for p in sorted(F.rglob('*')):
 if not p.is_file() or p.is_relative_to(D) or '__pycache__' in p.parts:continue
 q=D/'task'/(str(p.relative_to(F))+'.gz');q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(gzip.compress(p.read_bytes(),mtime=0));task.append({**ref(p),'snapshot':str(q.relative_to(D))})
prior=[B/'round4/complete_F16/DELTA/MANIFEST.json',B/'round4/complete_F16/COMPOSITION.json',B/'round4/complete_F16/FINAL_CLOSURE.json',B/'round4/complete_F16/EVIDENCE_ORIGIN_RESOLUTION.json',B/'round4/complete_F16/source/supervisor.py',B/'round4/complete_F13/STOP05_PARTIAL/MANIFEST.json',B/'round4/complete_F13/runs/fresh01/RECEIPT.json',B/'lean/Project/SixClassWitnessCE.lean',B/'lean/Project/RawNormWitness.lean',B/'lean/Project/DeletionEndpoints.lean']
assert sha(prior[0])==read(F/'BEFORE.json')['F16_manifest_sha256']
for x in read(F/'BEFORE.json')['source_bindings']:prior.append(R/x['path']);assert sha(R/x['path'])==x['sha256']
paper=[]
for x in read(F/'BEFORE.json')['canonical']:
 if x['path'].endswith(('.tex','.pdf')):assert sha(R/x['path'])==x['sha256'];paper.append(x)
for x in read(F/'BEFORE.json')['lean_before']:assert sha(R/x['path'])==x['sha256']
files=[{'path':str(p.relative_to(D)),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(D.rglob('*')) if p.is_file()]
counts={'source_records': 242, 'complete_originals': 38, 'checked_refutations': 1, 'original_accounting_remainder': 203, 'closed_nonindependent_components': 2, 'other_unresolved_records': 201, 'modules': 82, 'theorem_declarations': 1438, 'new_source_records': 5, 'new_complete_originals': 0, 'new_component_closures': 1, 'new_theorems': 27, 'new_definitions': 3, 'semantic_total_groups': 107, 'semantic_total_paths': 153, 'semantic_total_lines': 24481, 'new_semantic_groups': 1, 'new_semantic_paths': 1, 'new_semantic_lines': 61, 'new_semantic_segments': 12, 'conservative_tranche_lines': 991}
m={'schema_version':1,'task':'R04-F17-CU1-AND-REGISTRY01','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'immutable':True,'files':files,'canonical_bindings':canonical,'new_lean_bindings':new,'external_task_artifacts':task,'external_immutable_references':[ref(p) for p in prior],'paper_unchanged_bindings':paper,'paper_pages':167,'counts':counts,'original_changed_only':'F09-round4-CU1','new_completed_original':None,'new_completed_component':'F09-round4-CU1','other236_postrepair_records_unchanged':True,'prior_separate_CU2_metadata_repair':ref(F/'metadata_repair/MANIFEST.json'),'complete_declaration_group_count':len(read(F/'review/FINAL_FIDELITY.json')['claims']['F09-round4-CU1']['complete_declaration_group']),'scope':'Accepted F16 plus reviewed CU2 two-field metadata repair, full generic CU1 identity and actual state deletion bridge,27 new theorems,3 definitions and one scoped fresh; zero independent-original credit. Five IC records registered only; CU3/CU4 remain pending.','source_resolution':{'rules_and_checked_references':ref(F/'EVIDENCE_ORIGIN_RESOLUTION.json'),'manifest_file_and_snapshot_paths':'relative to DELTA','manifest_path_references':'repository-root-relative','semantic_manifest_files':'relative to complete_F17/semantic','strict_sources_and_export_type_logs':'relative to formal_verification_20261011','strict_evidence_and_runtime_inspector_output':'relative to complete_F17','prior_packages':'retain their original recorded package resolution; never rebound into F17','standalone_archive':False},'full_union_fresh_VerifyAll_success':False,'same_pinned_Lean_kernel':True,'semantic_denominator_complete':False,'coordinator_acceptance':'pending','old_F13_exit_status':'unknown_preserved','old_F13_charge_seconds':1769.512128876002,'global_research_gate':'not_met','global_full_formal_gate':'not_met'}
write(D/'MANIFEST.json',m);write(F/'PACKAGE_RECEIPT.json',{'success':True,'elapsed_seconds':time.monotonic()-started,'charged_to_finalization_reserve':True,'manifest_sha256':sha(D/'MANIFEST.json'),'files':len(files),'payload_bytes':sum(x['bytes'] for x in files)})
print(json.dumps(read(F/'PACKAGE_RECEIPT.json')))
