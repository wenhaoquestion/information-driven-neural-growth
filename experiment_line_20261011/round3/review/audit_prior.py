"""Verify historical manifest contents without modifying prior evidence."""
import hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
LINE=ROOT.parent
out={}
for label,base in [('round1',LINE),('round2',LINE/'round2')]:
 manifest=base/'SHA256SUMS.json';entries=json.loads(manifest.read_text());bad=[]
 for name,expected in entries.items():
  p=base/name
  actual=hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
  if actual!=expected:bad.append({'path':name,'expected':expected,'actual':actual})
 out[label]={'manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'entries':len(entries),'mismatches':bad}
 assert not bad,bad
(ROOT/'review/prior_integrity.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
