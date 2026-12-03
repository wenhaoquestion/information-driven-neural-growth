import hashlib,json,pathlib,os
W=pathlib.Path(__file__).resolve().parent;B=W.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=R/'research/continuous_20261012';assert read(c/'CONTROL.json')['mode']=='active' and not any((c/n).exists() for n in ['STOP','STOP.json'])
assert read(W/'FRESH_RESULT.json')['passed']
review=read(W/'review/PREAPPLICATION_CANONICAL_REVIEW.json');assert review['passed']
assert sha(W/'CANONICAL_DELTA.json')==review['canonical_delta_sha256']
d=read(W/'CANONICAL_DELTA.json')
for x in d['files']:
 p=R/x['path'];q=W/'staged_canonical'/p.relative_to(B)
 assert sha(p)==x['before_sha256'] and sha(q)==x['after_sha256']
for x in d['files']:
 p=R/x['path'];q=W/'staged_canonical'/p.relative_to(B)
 temp=p.with_name(p.name+'.F17.tmp');temp.write_bytes(q.read_bytes());os.replace(temp,p)
assert all(sha(R/x['path'])==x['after_sha256'] for x in d['files'])
(W/'APPLICATION_RECEIPT.json').write_text(json.dumps({'passed':True,'files':len(d['files']),'canonical_delta_sha256':sha(W/'CANONICAL_DELTA.json'),'coordinator_acceptance':'pending'},indent=2)+'\n')
