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
