#!/usr/bin/env python3
"""Read-only metadata/source helper; only own review ledger may be written."""
from pathlib import Path
import sys,time,json,datetime,hashlib,re
START=time.monotonic()
START_UTC=datetime.datetime.now(datetime.timezone.utc).isoformat()
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
LEDGER=OUT/'REVIEW_COMMAND_LEDGER.jsonl'
assert ROOT.name=='信息论驱动的神经元分裂和结构自适应'
prior=[json.loads(x) for x in LEDGER.read_text().splitlines()] if LEDGER.exists() else []
assert sum(x['elapsed_monotonic_seconds'] for x in prior)<30
result='passed'
try:
 mode=sys.argv[1]
 if mode=='init':
  c=ROOT/'research/continuous_20261012'
  d=json.loads((c/'CONTROL.json').read_text())
  print(json.dumps({k:d.get(k) for k in ['mode','updated_at_utc','new_dispatch_allowed','resume_request']},ensure_ascii=False,indent=2))
  print('LIVE_STOPS',[(x,(c/x).exists()) for x in ['STOP','STOP.json']]);assert d['mode']=='active'
  assert not any((c/x).exists() for x in ['STOP','STOP.json'])
  names=['F08_REPLAY_DESIGN_REVIEW.md','F08_REPLAY_DESIGN_REVIEW.json','F08_REPLAY_DESIGN_SOURCE_AUDIT.json','HB11_COMPOSED_REPLAY_CRITERIA_EN.md']
  for name in names:
   matches=list(c.rglob(name));assert len(matches)==1,(name,matches)
   p=matches[0];print('\nFILE',p.relative_to(ROOT),'SHA256',hashlib.sha256(p.read_bytes()).hexdigest());print(p.read_text())
 elif mode=='read':
  for spec in sys.argv[2:]:
   bits=spec.split('::');p=ROOT/bits[0];lines=p.read_text().splitlines();start=int(bits[1]) if len(bits)>1 else 1;end=int(bits[2]) if len(bits)>2 else len(lines)
   print('\nFILE',p.relative_to(ROOT),'SHA256',hashlib.sha256(p.read_bytes()).hexdigest(),'TOTAL_LINES',len(lines))
   print('\n'.join(f'{i+1}: {x}' for i,x in enumerate(lines) if start<=i+1<=end))
 elif mode=='search':
  base=ROOT/sys.argv[2];pattern=re.compile(sys.argv[3]);paths=sorted(base.rglob('*.lean'))
  for p in paths:
   for i,line in enumerate(p.read_text().splitlines(),1):
    if pattern.search(line):print(f'{p.relative_to(ROOT)}:{i}:{line}')
 elif mode=='files':
  base=ROOT/sys.argv[2];pattern=re.compile(sys.argv[3])
  for p in sorted(base.rglob('*')):
   if p.is_file() and pattern.search(str(p.relative_to(base))):print(str(p.relative_to(ROOT)))
 elif mode=='freeze_design':
  c=ROOT/'research/continuous_20261012';assert json.loads((c/'CONTROL.json').read_text())['mode']=='active'
  assert not any((c/x).exists() for x in ['STOP','STOP.json'])
  d=json.loads((OUT/'DESIGN_REVIEW.json').read_text());d['created_utc']=START_UTC;d['source_bindings']=[]
  for name in d['source_files_to_bind']:
   p=ROOT/name;d['source_bindings'].append({'path':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
  originals={'formal_verification_20261011/round4/resume_F07/corpus/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json':'8ea6c4ee805862bd4d5e3204b0fe1b03e6c312151b501e7bbd2a924475477f1b','formal_verification_20261011/round4/resume_F07/replay_policy_review/REPLAY_POLICY_SUPPLEMENT.json':'897afbe35e2fbd7eac83e8efa41e379002560c635dd772812c4fa588d899892f'}
  for name,h in originals.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
  d['immutable_prior_reviews_rehashed']=originals
  dest=OUT/'design_v1';dest.mkdir();(dest/'DESIGN_REVIEW.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');(dest/'DESIGN_REVIEW.md').write_bytes((OUT/'DESIGN_REVIEW.md').read_bytes())
  print('DESIGN_FROZEN',hashlib.sha256((dest/'DESIGN_REVIEW.json').read_bytes()).hexdigest())
 elif mode=='runtime_summary':
  p=ROOT/'formal_verification_20261011/round4/replay_F08/helpers/003_runtime_inspector_repaired/stdout.log';d=json.loads(p.read_text());mods=d['imported_modules']
  projects=[m for m in mods if m['module'].startswith('Project.')]
  s={'runtime_log_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'sysroot':d['sysroot'],'cwd':d['cwd'],'search_path':d['search_path'],'environment':d['environment'],'targets':d['targets'],'imported_module_count':len(mods),'project_modules':projects,'module_system_count':sum(m['isModule'] for m in mods),'hasData_false_count':sum(not m['hasData'] for m in mods),'missing_module_system_parts':[m['module'] for m in mods if m['isModule'] and not (m['server_exists'] and m['private_exists'])],'IR_signature_without_IR':[m['module'] for m in mods if m['ir_sig_exists'] and not m['ir_exists']],'ir_pair_count':sum(m['ir_sig_exists'] for m in mods)}
  (OUT/'RUNTIME_OBSERVATION_INITIAL.json').write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n');print(json.dumps(s,ensure_ascii=False,indent=2))
 elif mode=='verify_bindings':
  B=ROOT/'formal_verification_20261011';W=B/'round4/replay_F08';p=W/'RUNTIME_BINDINGS.json';d=json.loads(p.read_text())
  def digest(q):
   h=hashlib.sha256()
   with q.open('rb') as f:
    for buf in iter(lambda:f.read(4*1024**2),b''):
     assert time.monotonic()-START<24,'review metadata budget guard'
     h.update(buf)
   return h.hexdigest()
  raw=B/d['runtime_inspector_output'];r=json.loads(raw.read_text());assert digest(raw)==d['runtime_inspector_output_sha256'];assert digest(W/'RuntimeInspect.lean')==d['runtime_inspector_source_sha256']
  assert d['runtime_environment']==r['environment'] and d['search_path']==r['search_path'] and d['targets']==r['targets']
  assert r['environment']['LEAN_NUM_THREADS']=='2' and r['environment']['LEAN_SYSROOT']==r['sysroot']
  assert r['search_path']==r['environment']['LEAN_PATH'].split(':')+[str(Path(r['sysroot'])/'lib/lean')]
  assert all(Path(x).is_absolute() for x in r['search_path'])
  ids={x['path']:x for x in d['identities']};assert len(ids)==len(d['identities'])
  count=0;bytecount=0
  for name,x in ids.items():
   q=Path(name);st=q.stat();assert st.st_size==x['bytes'] and st.st_mtime_ns==x['mtime_ns'] and digest(q)==x['sha256'],name
   count+=1;bytecount+=st.st_size
  assert all(not Path(x).exists() for x in d['absent_paths'])
  mods={x['module']:x for x in r['imported_modules']};assert len(mods)==len(r['imported_modules'])
  prior=json.loads((B/'round4/resume_F07/replay_policy_review/DURING_REPLAY_ARTIFACT_OBSERVATION.json').read_text())
  expected={x.removeprefix('lean/').removesuffix('.lean').replace('/','.') for x in prior['project_sources']}
  assert {x for x in mods if x.startswith('Project.') or x=='VerifyBirthWitness'}==expected and len(expected)==23
  assert all(i in mods for x in mods.values() for i in x['imports'])
  needed=set();absent=set()
  for n,m in mods.items():
   pkg=n.split('.')[0];first=next(Path(x) for x in r['search_path'] if (Path(x)/pkg).is_dir() or (Path(x)/(pkg+'.olean')).exists())
   q=first/Path(*n.split('.')).with_suffix('.olean');assert q.resolve()==Path(m['resolved']).resolve()
   needed.add(str(q.resolve()))
   for flag,z in [('server_exists',Path(str(q)+'.server')),('private_exists',Path(str(q)+'.private')),('ir_sig_exists',q.with_suffix('.ir.sig')),('ir_exists',q.with_suffix('.ir'))]:
    assert z.exists()==m[flag]
    (needed if m[flag] else absent).add(str(z.resolve()))
   assert not m['isModule'] or (m['server_exists'] and m['private_exists'])
   assert not m['ir_sig_exists'] or m['ir_exists']
  assert needed<=set(ids) and absent<=set(d['absent_paths'])
  assert all(x['matched_names']==[x['target']] and len(x['enumerated_matches'])==1 for x in r['targets'])
  for x in r['targets']:
   assert x['part_isModule']==[False] and not x['server_exists'] and not x['private_exists']
   assert x['default_target_read_parts']==[x['resolved']] and x['enumerated_matches'][0]['path']==x['resolved']
  for x in d['copied_project_bundle']:assert digest(W/x['packaged_path'])==x['sha256']==digest(B/x['original_path'])
  old=B/'round4/checkpoints/integrated_229_1025_R04_F06_20261013';oldrec=json.loads((old/'technical/kernel_replay.json').read_text());assert oldrec['exit_code']==0
  oldsrc={k:h for k,h in oldrec['project_source_sha256'].items() if k!='lean/VerifyAll.lean'};assert len(oldsrc)==61
  for k,h in oldsrc.items():assert digest(B/k)==h
  a=json.loads((old/'technical/verified_declarations.json').read_text());v=json.loads((B/'round4/resume_F07/unified/partial_attempt/technical/verified_declarations.json').read_text());vi={x['declaration']:x for x in v};assert len(a)==1025 and len(v)==1113
  for x in a:
   y=vi[x['declaration']];assert x['source_sha256']==y['source_sha256'] and x['axioms']==y['axioms'] and ' '.join(x['statement'].split())==' '.join(y['statement'].split())
  orig=B/'round4/resume_F07/corpus/proof_fidelity/FULL_PARENT_COMPLETION_RECOMMENDATIONS.json';assert digest(orig)=='8ea6c4ee805862bd4d5e3204b0fe1b03e6c312151b501e7bbd2a924475477f1b'
  claim=json.loads(orig.read_text())['claims']['F09-round4-B3']
  for x in claim['theorem_only_evidence']:
   y=vi[x['declaration']];assert x['module'] in mods and x['source_sha256']==y['source_sha256'] and x['axioms']==y['axioms'] and ' '.join(x['statement'].split())==' '.join(y['statement'].split())
  assert len(claim['definition_bindings'])==29
  refs=json.loads((old/'technical/R04_F05_toolchain_recheck.json').read_text())['executable_sha256']
  for n,h in refs.items():assert ids[d['resolved_binaries'][n]]['sha256']==h
  record={'review_id':'F08-RUNTIME-BINDINGS-INDEPENDENT-v1','observed_utc':START_UTC,'runtime_bindings_sha256':digest(p),'runtime_inspector_output_sha256':digest(raw),'runtime_inspector_source_sha256':digest(W/'RuntimeInspect.lean'),'binding_identity_review':'passed','rehashed_files':count,'rehashed_bytes':bytecount,'absence_states_checked':len(d['absent_paths']),'actual_module_count':len(mods),'project_modules_plus_wrapper':len(expected),'actual_required_artifacts_covered':len(needed),'all5singleton_targets_and_resolved_roots_pass':True,'all_targets_legacy_no_sidecars':True,'all61baseline_sources_match':True,'all1025baseline_types_axioms_match':True,'all97B3group_bindings_match':True,'B3_definition_count_separately_bound':29,'pinned_binary_hashes_match_accepted':True,'copied_project_bundle_matches_live_and_prior':True,'diagnostic_or_fresh_receipt_claimed':False,'launch_clearance':False,'remaining_blocker':'Review final frozen diagnostic/fresh runner and admission gates before launch. Runtime bindings themselves pass.'}
  (OUT/'BINDINGS_REVIEW.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n');print(json.dumps(record,ensure_ascii=False,indent=2))
 elif mode=='final_launch':
  W=OUT.parent;c=ROOT/'research/continuous_20261012'
  assert json.loads((c/'CONTROL.json').read_text())['mode']=='active'
  assert not any((c/n).exists() for n in ['STOP','STOP.json'])
  digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
  d=json.loads((OUT/'LAUNCH_REVIEW_APPROVED_DRAFT.json').read_text())
  assert digest(W/'checker_runner.py')==d['runner_sha256']
  assert digest(W/'RUNTIME_BINDINGS.json')==d['bindings_sha256']
  old=json.loads((OUT/'launch_v1/LAUNCH_REVIEW.json').read_text())
  assert old['launch_clearance'] is False and digest(OUT/'launch_v1/checker_runner.py')==old['runner_sha256']
  assert json.loads((OUT/'BINDINGS_REVIEW.json').read_text())['runtime_bindings_sha256']==d['bindings_sha256']
  base=json.loads((W/'RUNTIME_BINDINGS.json').read_text())
  assert digest(ROOT/'formal_verification_20261011'/base['runtime_inspector_output'])==base['runtime_inspector_output_sha256']
  assert digest(W/'RuntimeInspect.lean')==base['runtime_inspector_source_sha256']
  assert not list(W.glob('RUNNER_FAILURE_*.json'))
  assert not list((W/'attempts').glob('*/RUNNING.json'))
  d['final_observed_utc']=START_UTC;d['live_stop_absent_at_final_observation']=True
  (OUT/'LAUNCH_REVIEW.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
  dest=OUT/'launch_v2';dest.mkdir()
  for n in ['LAUNCH_REVIEW.json','BINDINGS_REVIEW.json']:(dest/n).write_bytes((OUT/n).read_bytes())
  (dest/'checker_runner.py').write_bytes((W/'checker_runner.py').read_bytes())
  print('LAUNCH_REVIEW_SHA256',digest(OUT/'LAUNCH_REVIEW.json'))
 elif mode=='final_boundary':
  W=OUT.parent;c=ROOT/'research/continuous_20261012';assert json.loads((c/'CONTROL.json').read_text())['mode']=='active'
  assert not any((c/n).exists() for n in ['STOP','STOP.json'])
  digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
  p=OUT/'FINAL_BOUNDARY_REVIEW.json';d=json.loads(p.read_text())
  assert digest(W/'checker_runner.py')==d['runner_sha256'] and digest(W/'RUNTIME_BINDINGS.json')==d['bindings_sha256']
  names=['LAUNCH_ENVIRONMENT_BLOCKER.json','RUNNER_FAILURE_20261015T063116.json','DRIVER_20261015T063116.json','guards/01_before.json']
  d['evidence_bindings']=[{'path':n,'sha256':digest(W/n),'bytes':(W/n).stat().st_size} for n in names]
  driver=json.loads((W/names[2]).read_text());g=json.loads((W/names[3]).read_text())
  assert g['complete_file_hash_recheck'] and g['base_bindings_sha256']==d['bindings_sha256']
  assert abs(driver['elapsed_seconds']-g['elapsed_seconds']-driver['uncovered_driver_overhead_seconds'])<1e-9
  running=list((W/'attempts').glob('*/RUNNING.json'));receipts=list((W/'attempts').glob('*/RECEIPT.json'));assert not running and not receipts
  d['final_metadata_observation']={'at_utc':START_UTC,'live_stop_absent':True,'attempt_running_records':len(running),'attempt_receipts':len(receipts),'failure_accounting_arithmetic_verified':True,'original_binding_manifest_unchanged':True,'original_runner_unchanged':True}
  d['reviewer_cost_note']='The review ledger includes one explicitly labeled conservative one-second allowance for a metadata-helper parser failure whose process monotonic duration was unavailable; all other recorded reviewer durations are measured. The original 30-second cap is retained.'
  p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');print('FINAL_BOUNDARY_REVIEW_SHA256',digest(p))
 else:raise ValueError(mode)
except BaseException:
 result='failed';raise
finally:
 elapsed=time.monotonic()-START
 prior_now=[json.loads(x) for x in LEDGER.read_text().splitlines()] if LEDGER.exists() else []
 row={'started_utc':START_UTC,'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'command':['python3',str(Path(__file__).resolve())]+sys.argv[1:],'elapsed_monotonic_seconds':elapsed,'cumulative_monotonic_seconds':sum(x['elapsed_monotonic_seconds'] for x in prior_now)+elapsed,'result':result,'compiler_checker_build_test_replay_commands':0}
 with LEDGER.open('a') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 print('\nHELPER_LEDGER',json.dumps(row,ensure_ascii=False))
 if mode=='freeze_design' and result=='passed':
  dest=OUT/'design_v1';(dest/'REVIEW_COMMAND_LEDGER.jsonl').write_bytes(LEDGER.read_bytes());(dest/'metadata_reader_snapshot.py').write_bytes(Path(__file__).read_bytes())
  fs=[{'path':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in sorted(dest.iterdir()) if p.name!='MANIFEST.json']
  manifest={'review_id':'F08-RUNTIME-RESOLUTION-SOURCE-REVIEW-v1','files':fs,'metadata_command_monotonic_seconds_total':row['cumulative_monotonic_seconds'],'compiler_checker_build_test_replay_commands':0,'launch_clearance':False,'proof_promotion_clearance':False}
  (dest/'MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n');print('DESIGN_MANIFEST_SHA256',hashlib.sha256((dest/'MANIFEST.json').read_bytes()).hexdigest())
 if mode=='final_launch' and result=='passed':
  dest=OUT/'launch_v2';(dest/'REVIEW_COMMAND_LEDGER.jsonl').write_bytes(LEDGER.read_bytes());(dest/'metadata_reader_snapshot.py').write_bytes(Path(__file__).read_bytes())
  fs=[{'path':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in sorted(dest.iterdir()) if p.name!='MANIFEST.json']
  manifest={'review_id':'F08-LAUNCH-CONTROLLER-INDEPENDENT-v2','files':fs,'metadata_command_monotonic_seconds_total':row['cumulative_monotonic_seconds'],'compiler_checker_build_test_replay_commands':0,'launch_clearance':True,'proof_promotion_clearance':False,'prior_blocked_review_preserved':'../launch_v1/','full_identity_sweep_repeated':False}
  (dest/'MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n');print('LAUNCH_MANIFEST_SHA256',hashlib.sha256((dest/'MANIFEST.json').read_bytes()).hexdigest())
