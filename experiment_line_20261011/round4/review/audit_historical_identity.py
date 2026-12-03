"""Independent identity count using arrays only, with no forward/model training."""
import json,pathlib,hashlib,numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1];CONTROL=ROOT.parents[1]/'research/continuous_20261012'
assert not (CONTROL/'STOP.json').exists() and json.loads((CONTROL/'CONTROL.json').read_text())['mode']=='active'
src=ROOT/'historical_diagnostics/identity_audit/identity_audit_v2.json';obj=json.loads(src.read_text());records=obj['source_records'];full={};parameters=set();pairs=set();units=0
for r in records:
 p=pathlib.Path(r['source_file']);assert hashlib.sha256(p.read_bytes()).hexdigest()==r['source_file_sha256']
 with np.load(p) as data:
  h=hashlib.sha256();hp=hashlib.sha256()
  for name in sorted(data.files):
   a=np.ascontiguousarray(data[name]);header=json.dumps([name,str(a.dtype),list(a.shape)],separators=(',',':')).encode();h.update(len(header).to_bytes(8,'big'));h.update(header);h.update(a.tobytes())
   if name.startswith('p_'):hp.update(a.tobytes())
  digest=h.hexdigest();full.setdefault(digest,[]).append(r['id']);parameters.add(hp.hexdigest());assert hp.hexdigest()==r['parameter_sha256']
  assert data['ids'].tolist()==r['unit_ids'];units+=len(data['ids'])
  pairs.update((digest,j,int(v)) for j,v in enumerate(data['ids']))
counts={'checkpoint_paths':len(records),'method_labelled_records':sum(len(r['labels']) for r in records),'distinct_parameter_states':len(parameters),'distinct_full_states':len(full),'performed_single_unit_deletion_evaluations':units,'distinct_full_state_unit_pairs':len(pairs),'duplicate_path_evaluations':units-len(pairs)}
assert counts==obj['counts']
result={'counts':counts,'status':'passed','training_or_forward_calls':0,'test_access':False,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'duplicate_groups':[ids for ids in full.values() if len(ids)>1],'note':'Independent key/dtype/shape/bytes encoding; numeric-state identity is computed, not inferred from path names or method labels.'}
(ROOT/'review/historical_identity_audit.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
