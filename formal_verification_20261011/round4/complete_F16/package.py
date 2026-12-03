"""Freeze exact F16 component/semantic delta with explicit prior-package references."""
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
D.mkdir()
for p in (F/'runs').glob('*/RECEIPT.json'):
 r=read(p);assert r['cleanup_known'] and r['within_cap'] and r['process_reaped'] and r['group_absent']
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
prior=[B/'round4/complete_F15/DELTA/MANIFEST.json',B/'round4/complete_F15/COMPOSITION.json',B/'round4/complete_F15/FINAL_CLOSURE.json',B/'round4/complete_F15/EVIDENCE_ORIGIN_RESOLUTION.json',B/'round4/complete_F15/source/supervisor.py',B/'round4/complete_F13/STOP05_PARTIAL/MANIFEST.json',B/'round4/complete_F13/runs/fresh01/RECEIPT.json',B/'lean/Project/SixClassWitnessCE.lean',B/'lean/Project/RawNormWitness.lean',B/'lean/Project/DeletionEndpoints.lean']
assert sha(prior[0])==read(F/'BEFORE.json')['F15_manifest_sha256']
for x in read(F/'BEFORE.json')['source_bindings']:prior.append(R/x['path']);assert sha(R/x['path'])==x['sha256']
paper=[]
for x in read(F/'BEFORE.json')['canonical']:
 if x['path'].endswith(('.tex','.pdf')):assert sha(R/x['path'])==x['sha256'];paper.append(x)
for x in read(F/'BEFORE.json')['lean_before']:assert sha(R/x['path'])==x['sha256']
files=[{'path':str(p.relative_to(D)),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(D.rglob('*')) if p.is_file()]
counts={'source_records':237,'complete_originals':38,'checked_refutations':1,'original_accounting_remainder':198,'closed_nonindependent_components':1,'other_unresolved_records':197,'modules':81,'theorem_declarations':1411,'new_source_records':4,'new_complete_originals':1,'new_component_closures':0,'new_theorems':33,'new_definitions':5,'semantic_total_groups':106,'semantic_total_paths':152,'semantic_total_lines':24420,'new_semantic_groups':1,'new_semantic_paths':1,'new_semantic_lines':49,'new_semantic_segments':10,'conservative_tranche_lines':620}
m={'schema_version':1,'task':'R04-F16-CU-SOURCE-BRIDGE01','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'immutable':True,'files':files,'canonical_bindings':canonical,'new_lean_bindings':new,'external_task_artifacts':task,'external_immutable_references':[ref(p) for p in prior],'paper_unchanged_bindings':paper,'paper_pages':167,'counts':counts,'original_changed_only':None,'new_completed_original':'F09-round4-CU2','all_prior233_records_unchanged':True,'original_component_relationship_preserved':True,'complete_declaration_group_count':len(read(F/'review/FINAL_FIDELITY.json')['claims']['F09-round4-CU2']['complete_declaration_group']),'scope':'F15 accepted composition plus full CU2 supplied-state source bridge,33 new theorems,5 definitions and one scoped fresh; one independent-original credit. CU1/CU3/CU4 remain pending.','source_resolution':{'rules_and_checked_references':ref(F/'EVIDENCE_ORIGIN_RESOLUTION.json'),'manifest_file_and_snapshot_paths':'relative to DELTA','manifest_path_references':'repository-root-relative','semantic_manifest_files':'relative to complete_F16/semantic','strict_sources_and_export_type_logs':'relative to formal_verification_20261011','strict_evidence_and_runtime_inspector_output':'relative to complete_F16','prior_packages':'retain their original recorded package resolution; never rebound into F16','standalone_archive':False},'full_union_fresh_VerifyAll_success':False,'same_pinned_Lean_kernel':True,'semantic_denominator_complete':False,'coordinator_acceptance':'pending','old_F13_exit_status':'unknown_preserved','old_F13_charge_seconds':1769.512128876002,'global_research_gate':'not_met','global_full_formal_gate':'not_met'}
write(D/'MANIFEST.json',m);write(F/'PACKAGE_RECEIPT.json',{'success':True,'elapsed_seconds':time.monotonic()-started,'charged_to_finalization_reserve':True,'manifest_sha256':sha(D/'MANIFEST.json'),'files':len(files),'payload_bytes':sum(x['bytes'] for x in files)})
print(json.dumps(read(F/'PACKAGE_RECEIPT.json')))
