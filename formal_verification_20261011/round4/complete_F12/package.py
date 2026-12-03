"""Freeze the successful F12 delta without copying prior packages."""
import datetime,gzip,hashlib,json,shutil,time
from pathlib import Path
started=time.monotonic();W=Path(__file__).resolve().parent;B=W.parents[1];R=B.parent;D=W/'DELTA'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def ref(p):return {'path':str(p.relative_to(R)),'sha256':sha(p),'bytes':p.stat().st_size}
assert read(R/'research/continuous_20261012/CONTROL.json')['mode']=='active'
assert not any((R/'research/continuous_20261012'/s).exists() for s in ('STOP','STOP.json'))
assert read(W/'runs/fresh01/RECEIPT.json')['success']
assert read(W/'runs/fresh01/RECEIPT.json')['identity_after_passed']
assert read(W/'review/FINAL_CANONICAL_REVIEW.json')['passed']
assert read(W/'review/FINAL_PACKAGING_REVIEW.json')['passed']
assert not D.exists() or not any(D.iterdir()),'Nonempty immutable package already exists; do not overwrite'
for p in (W/'runs').glob('*/RECEIPT.json'):
 x=read(p);assert x['process_reaped'] and x['group_absent']
prior_status=R/'research/continuous_20261012/status/formal.json'
assert (W/'PRIOR_FORMAL_STATUS.json.gz').exists()  # Preserve the admission snapshot.
delta=read(W/'CANONICAL_DELTA.json');canonical=[]
for x in delta['files']:
 p=R/x['path'];assert sha(p)==x['after_sha256']
 q=D/'canonical'/(str(p.relative_to(B))+'.gz');q.parent.mkdir(parents=True,exist_ok=True)
 q.write_bytes(gzip.compress(p.read_bytes(),mtime=0))
 canonical.append({**ref(p),'snapshot':str(q.relative_to(D)),'before_sha256':x['before_sha256']})
strict=read(W/'STRICT_AUDIT.json');newfiles=[]
fidelity=read(W/'review/FINAL_FIDELITY.json');assert fidelity['full_original_pass']
complete_group=fidelity['claims']['F09-round4-DG2']['complete_declaration_group']
assert len(set(complete_group))==len(complete_group)
new_theorems={x['declaration'] for x in read(W/'VERIFIED_THEOREMS.json')}
assert len(new_theorems)==70 and new_theorems<=set(complete_group)
assert not {x['declaration'] for x in read(W/'AUDITED_DEFINITIONS.json')}.intersection(complete_group)
runtime_ids={x['path']:x for x in read(W/'RUNTIME_BINDINGS.json')['identities']}
for x in strict['sources']:
 p=B/x['path'];assert sha(p)==x['sha256'];newfiles.append(p)
 module=p.relative_to(B/'lean').with_suffix('')
 obj=(B/'lean/.lake/build/lib/lean'/module).with_suffix('.olean');assert obj.exists();newfiles.append(obj)
newbindings=[]
for p in newfiles:
 accepted=runtime_ids[str(p)];st=p.stat()
 assert (st.st_size,st.st_mtime_ns,sha(p))==(accepted['bytes'],accepted['mtime_ns'],accepted['sha256']),str(p)
 q=D/'new'/(str(p.relative_to(B)));q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
 newbindings.append({**ref(p),'snapshot':str(q.relative_to(D))})
taskrefs=[]
for p in sorted(W.rglob('*')):
 if not p.is_file() or p.is_relative_to(D):continue
 q=D/'task'/(str(p.relative_to(W))+'.gz');q.parent.mkdir(parents=True,exist_ok=True)
 q.write_bytes(gzip.compress(p.read_bytes(),mtime=0))
 taskrefs.append({**ref(p),'snapshot':str(q.relative_to(D))})
prior_paths=[B/'round4/complete_F11/DELTA/MANIFEST.json',B/'round4/complete_F11/COMPOSITION.json',B/'round4/complete_F11/FINAL_CLOSURE.json',B/'round4/replay_F08/env_recovery03/DELTA/MANIFEST.json',B/'round4/replay_F08/env_recovery03/runner.py']
assert sha(prior_paths[0])=='1d22f5bfdb898dda32ba0b71dbbfadd594cad2a516a0c90c9b4f2c3f4a2ce734'
assert sha(prior_paths[3])=='7c53ecf4d215bed14d02dc11ed62df523ee3c392baea42f5245a4c410e635750'
paper=[]
for x in read(W/'BEFORE.json')['canonical']:
 if x['path'].endswith(('.tex','.pdf')):
  assert sha(R/x['path'])==x['sha256'];paper.append(x)
for x in read(W/'BEFORE.json')['lean_before']:assert sha(R/x['path'])==x['sha256']
files=[{'path':str(p.relative_to(D)),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(D.rglob('*')) if p.is_file()]
manifest={'schema_version':1,'task':'R04-F12-DG2-AND-CORPUS01','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'immutable':True,'files':files,'canonical_bindings':canonical,'new_lean_bindings':newbindings,'external_task_artifacts':taskrefs,'external_immutable_references':[ref(p) for p in prior_paths],'paper_unchanged_bindings':paper,'paper_pages':167,'counts':{'source_records':233,'complete_originals':36,'checked_refutations':1,'unfinished':196,'modules':75,'theorem_declarations':1305,'new_complete_originals':1,'new_theorems':70,'new_definitions_excluded_from_theorem_credit':23,'generated_structure_support_excluded':0,'new_public_declarations':93,'new_semantic_groups':3,'new_semantic_paths':3,'new_semantic_manuscript_lines':388,'semantic_total_groups':101,'semantic_total_paths':147,'semantic_total_lines':24296,'conservative_new_semantic_lines':844},'original_changed_only':'F09-round4-DG2','complete_declaration_group_count':len(complete_group),'scope':'Accepted F11 composition plus strict changed modules and one scoped fresh VerifyDeletionGauge; same Lean kernel','full_union_fresh_VerifyAll_success':False,'new_semantic_source_record_credit':0,'new_semantic_proof_credit':0,'semantic_denominator_complete':False,'orientation_queue_registration_credit':0,'orientation_queue_proof_credit':0,'DG3_DG4_pending':True,'global_research_gate':'not_met','global_full_formal_gate':'not_met'}
write(D/'MANIFEST.json',manifest)
write(W/'PACKAGE_RECEIPT.json',{'success':True,'elapsed_seconds':time.monotonic()-started,'charged_to_finalization_reserve':True,'manifest_sha256':sha(D/'MANIFEST.json'),'files':len(files),'payload_bytes':sum(x['bytes'] for x in files)})
print(json.dumps(read(W/'PACKAGE_RECEIPT.json')))
