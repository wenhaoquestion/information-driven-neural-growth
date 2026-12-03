"""Check the native fixed alternatives and exact gate at multiple feature widths."""
import hashlib
import json
import math
from pathlib import Path
import random
import sys

import numpy as np

from birth_head import commission

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"round_10/prototype"))
import nomination_head as old
from factor_head import commission_factor


def check(width):
    routes=(-2,11)
    pairs=[(i,j) for i in range(width) for j in range(i+1,width)]
    ids=np.asarray(pairs,dtype=np.intp)
    lookup={p:k for k,p in enumerate(pairs)}
    allowed={-2:pairs[::3],11:pairs[1::3]}
    rng=random.Random(848919+width)
    rows=[]
    for t in range(693):
        base=(.35,.59)[rng.getrandbits(1)]
        x=np.asarray([rng.getrandbits(1) for _ in range(width)],dtype=np.int8)
        r=routes[t%2]; y=rng.getrandbits(1)
        if t>=41 and r==-2 and t<=169:
            i,j=allowed[r][0]; y=int(x[i]==x[j])
        rows.append((r,base,x,y))
    warm=rows[:41]
    outputs={}
    for mode,ref in (("rank1",commission_factor(width,routes,warm)),
                     ("linear",old.commission(width,routes,warm,"linear")),
                     ("exact",old.commission(width,routes,warm,"exact",allowed_pairs=allowed))):
        h=commission(width,routes,warm,mode,allowed_pairs=allowed if mode=="exact" else None)
        compared=0
        for r,base,x,y in rows[41:]:
            p,t=h.forecast(r,base,x); q,rt=ref.forecast(r,base,x)
            assert p==q and t.eta==rt.eta,(mode,width,p,q)
            if mode=="exact":
                assert t.candidate_pair==rt.candidate_pair and t.shadow_probability==rt.shadow_probability
            h.update(r,base,x,y,t); ref.update(r,base,x,y,rt)
            compared+=1
        outputs[mode]={"compared_probabilities":compared,"bit_identical":True}
    # Independent implementation of the original normalized signed-design equation.
    d=1+width+len(pairs)
    rate=.2*math.sqrt((width+1)/d)
    w={r:np.zeros(d) for r in routes}
    acc=dict.fromkeys(routes,1.)
    h=commission(width,routes,warm,"full_scaled")
    errors=[]
    for n,(r,base,x,y) in enumerate(rows):
        z=2*x-1
        v=np.concatenate(([1],z,z[ids[:,0]]*z[ids[:,1]]))
        eta=math.log(base)-math.log1p(-base)+w[r][0]+float(w[r][1:width+1]@z)
        eta+=np.add.accumulate(w[r][width+1:]*v[width+1:])[-1]
        e=math.exp(-abs(eta)); p=1/(1+e) if eta>=0 else e/(1+e)
        if n>=41:
            actual,ticket=h.forecast(r,base,x)
            a,b=pairs[n%len(pairs)]
            errors.append(max(abs(p-actual),abs(ticket.eta-eta),
                              abs(h.effective_pair(r,a,b)-w[r][width+1+lookup[(a,b)]])))
            h.update(r,base,x,y,ticket)
        residual=y-p
        acc[r]+=residual*residual
        w[r]+=rate*residual/math.sqrt(acc[r])*v
    assert max(errors)<2e-12
    outputs["full_scaled"]={"rate":rate,"parameters_per_route":d,"max_probability_logit_or_coefficient_error":max(errors)}
    return outputs


if __name__=="__main__":
    results={j:check(j) for j in (2,12,45)}
    result=dict(status="PASS",source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                widths=results,seed_family=848919,warm_rows=41,scored_rows=652)
    if "--receipt" in sys.argv:
        (HERE/"dimension_verification.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
