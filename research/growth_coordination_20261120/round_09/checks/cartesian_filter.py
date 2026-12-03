"""Compare an exact categorical novelty test with full-grid projection on all archived routes."""
import hashlib
import itertools
import json
from datetime import datetime, timedelta
from pathlib import Path
import sys
import time

import numpy as np

HERE=Path(__file__).resolve().parent
COORD=HERE.parents[1]
sys.path[:0]=[str(COORD/"round_06/checks"),str(COORD/"round_08/evaluation")]
from lead_blocks import commission
from novelty import feasible_inputs
from features import feature_bits,LAG_THRESHOLDS

AXES=(range(0,23),range(23,34),range(34,37),range(37,45))
PAIRS=list(itertools.combinations(range(45),2))


def axis_domains():
    base=datetime(2024,1,1)  # Monday
    cases=([(base.replace(hour=h),True,0) for h in range(24)],
           [(base.replace(month=m),True,0) for m in range(1,13)],
           [(base+timedelta(days=d),d==0,0) for d in (0,5,6)],
           [(base,True,v) for v in (None,0,*LAG_THRESHOLDS)])
    return [np.asarray([feature_bits(*x)[s.start:s.stop] for x in rows],dtype=np.uint8)
            for rows,s in zip(cases,AXES,strict=True)]


def analytic(tree):
    domains=axis_domains()
    axes={j:a for a,ids in enumerate(AXES) for j in ids}
    stack=[(0,domains)]
    output={}
    while stack:
        node,allowed=stack.pop()
        if isinstance(tree.nodes[node],tuple):
            j,left=tree.nodes[node]
            a=axes[j]
            for bit in (0,1):
                sub=list(allowed)
                sub[a]=allowed[a][allowed[a][:,j-AXES[a].start]==bit]
                assert len(sub[a])
                stack.append((left+bit,sub))
            continue
        varied=np.concatenate([np.ptp(x,axis=0)>0 for x in allowed])
        output[node]=np.asarray([varied[i] and varied[j] and axes[i]!=axes[j] for i,j in PAIRS])
    return output,sum(x.nbytes for x in domains)


def verify(key):
    tree,_=commission(key)
    t0=time.perf_counter()
    found,domain_bytes=analytic(tree)
    elapsed=time.perf_counter()-t0
    grid=feasible_inputs(tree)
    info={}
    for node,x in sorted(grid.items()):
        main=np.column_stack((np.ones(len(x)),x))
        U,s,_=np.linalg.svd(main,full_matrices=False)
        U=U[:,s>1e-10]
        residuals=[]
        for first in range(0,len(PAIRS),32):
            batch=np.asarray(PAIRS[first:first+32])
            raw=x[:,batch[:,0]]*x[:,batch[:,1]]
            residuals.extend(np.max(np.abs(raw-U@(U.T@raw)),axis=0))
        residuals=np.asarray(residuals)
        mask=found[node]
        assert np.array_equal(residuals>1e-8,mask)
        info[node]=dict(grid_rows=len(x),retained=int(mask.sum()),removed=len(PAIRS)-int(mask.sum()),
              first_raw_id=int(np.flatnonzero(mask)[0]) if mask.any() else None,
              largest_removed_residual=float(max(residuals[~mask],default=0)),
              smallest_kept_residual=float(min(residuals[mask])) if mask.any() else None,
              mask_sha256=hashlib.sha256(mask.tobytes()).hexdigest())
    return dict(raw_pairs=len(PAIRS),axis_domain_uint8_bytes=domain_bytes,
                analytic_seconds_single_call=elapsed,routes=info)


if __name__=="__main__":
    results={k:verify(k) for k in ("i94","beijing","jc","air")}
    (HERE/"cartesian_filter.json").write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
    for k,d in results.items():
        print(k,[v["retained"] for v in d["routes"].values()])
