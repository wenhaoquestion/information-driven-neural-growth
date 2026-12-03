"""Round4 prior-evidence preservation and STOP check, no model execution."""
import hashlib,json,pathlib,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1];LINE=ROOT.parent;CONTROL=LINE.parent/'research/continuous_20261012'
assert not (CONTROL/'STOP.json').exists(),'Human STOP override exists'
assert json.loads((CONTROL/'CONTROL.json').read_text())['mode']=='active'
out={'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stop_present':False,'control_mode':'active','manifests':{}}
for label,base in [('round1',LINE),('round2',LINE/'round2'),('round3',LINE/'round3')]:
 manifest=base/'SHA256SUMS.json';entries=json.loads(manifest.read_text());bad=[]
 for name,expected in entries.items():
  p=base/name;actual=hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
  if actual!=expected:bad.append({'path':name,'expected':expected,'actual':actual})
 out['manifests'][label]={'manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'entries':len(entries),'mismatches':bad}
 assert not bad,bad
(ROOT/'review/prior_integrity_pretest_v3.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
