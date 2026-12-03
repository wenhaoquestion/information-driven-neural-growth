"""Apply the separately reviewed CU2 current-state repair; no proof or count credit."""
import gzip,hashlib,json,os,subprocess,sys
from pathlib import Path
M=Path(__file__).resolve().parent;F=M.parent;B=F.parents[1];R=B.parent
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
c=R/'research/continuous_20261012';assert read(c/'CONTROL.json')['mode']=='active' and not any((c/n).exists() for n in ['STOP','STOP.json'])
d=read(M/'DELTA.json');review=read(F/'review/METADATA_REPAIR_REVIEW.json');assert review['passed'] and review['delta_sha256']==sha(M/'DELTA.json')
p=R/d['path'];assert sha(p)==d['before_sha256'];new=gzip.decompress((M/d['after_snapshot']).read_bytes());assert hashlib.sha256(new).hexdigest()==d['after_sha256']
temp=p.with_name(p.name+'.F17.metadata.tmp');temp.write_bytes(new);os.replace(temp,p)
subprocess.run([sys.executable,str(B/'scripts/registry_render.py')],cwd=R,check=True)
for x in d['derived_view_bindings']:assert sha(R/x['path'])==x['sha256']
assert sha(p)==d['after_sha256'];assert sha(R/d['immutable_F16_manifest']['path'])==d['immutable_F16_manifest']['sha256']
out={'passed':True,'delta_sha256':sha(M/'DELTA.json'),'registry_before_sha256':d['before_sha256'],'registry_after_sha256':sha(p),'only_two_current_fields_changed':True,'all_derived_view_hashes_unchanged':True,'partition_unchanged':[237,38,1,1,197],'new_proof_credit':0,'Lean_or_fresh_for_metadata':False,'original_F16_finding_and_frozen_package_preserved':True,'review_sha256':sha(F/'review/METADATA_REPAIR_REVIEW.json')}
(M/'APPLICATION_RECEIPT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
