"""Independently recompute first-milestone allocated/nonzero counts. No model changes."""
import os
for k in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ[k]='1'
import hashlib, json, pathlib
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[2]
OUT=pathlib.Path(__file__).resolve().parent
records=[]
for p in sorted((ROOT/'results/pilot').glob('*.npz')):
    if p.name.endswith('_checkpoints.npz'):continue
    record=json.loads(p.with_suffix('.json').read_text())
    with np.load(p) as f:
        allocated=sum(f['p_'+k].size for k in ['w','b','v','c'])
        nonzero=sum(int(np.count_nonzero(f['p_'+k])) for k in ['w','b','v','c'])
        zero_by_parameter={k:int(f['p_'+k].size-np.count_nonzero(f['p_'+k])) for k in ['w','b','v','c']}
        assert allocated==record['params'] and nonzero==record['nonzero_params']
    records.append(dict(name=p.stem,method=record['method'],allocated=allocated,nonzero=nonzero,zero_by_parameter=zero_by_parameter,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
full=[r for r in records if r['method']=='adaptive_full']
summary=dict(models=len(records),different=sum(r['allocated']!=r['nonzero'] for r in records),adaptive_full_allocated_mean=float(np.mean([r['allocated'] for r in full])),adaptive_full_nonzero_mean=float(np.mean([r['nonzero'] for r in full])),first_full=full[0],all_model_records_agree=True,records=records)
assert summary['models']==54 and summary['different']==30
assert summary['adaptive_full_allocated_mean']==1647.5
assert abs(summary['adaptive_full_nonzero_mean']-1616.8333333333333)<1e-10
assert full[0]['allocated']==1735 and full[0]['nonzero']==1703
(OUT/'erratum_audit.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k!='records'},indent=2))
