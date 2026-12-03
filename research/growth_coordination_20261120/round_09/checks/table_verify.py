"""Independent block-marginal likelihood check of causal calendar table forecasts."""
import hashlib
import json
import math
from collections import defaultdict

import numpy as np
from table_model import context
from table_study import HERE, STREAMS, source


class Tree:
    def __init__(self):
        self.counts=defaultdict(lambda:[0,0])
        self.children=defaultdict(set)

    def observe(self,path,y):
        prefix=()
        self.counts[prefix][y]+=1
        for v in path:
            nxt=prefix+(v,)
            self.children[prefix].add(nxt)
            self.counts[nxt][y]+=1
            prefix=nxt

    def marginal(self,prefix=()):
        n0,n1=self.counts[prefix]
        n=n0+n1
        # Integrated Bernoulli likelihood under independent Jeffreys priors.
        stop=math.lgamma(n0+.5)+math.lgamma(n1+.5)-math.lgamma(n+1)-math.log(math.pi)
        if len(prefix)==4:
            return stop
        split=math.fsum(self.marginal(c) for c in self.children[prefix])
        return float(np.logaddexp(stop,split)-math.log(2.))


def verify(name,ref,pred):
    assert hashlib.sha256(pred.astype(">f8").tobytes()).hexdigest()==ref["table_forecast_sha256"]
    roots=[Tree(),Tree()]
    def marginal():
        return float(np.logaddexp(roots[0].marginal(),roots[1].marginal())-math.log(2.))
    n=0
    monthly_prev=None
    previous=None
    expected=0.
    month_errors=[]
    p_errors=[]
    warm_n=0
    total_error=0.
    deploy_n=ref["work"]["deployment"]["rows"]
    checks={0,1,2,7,63,511,deploy_n//2,deploy_n-1}
    for stamp,bits,y,deployed in source(name):
        h=stamp.hour; w=int(stamp.weekday()<5); l=8 if bits[-1] else sum(bits[37:44]); q=(stamp.month-1)//3
        assert (h,w,l,q)==context(bits)[:4]
        month=stamp.strftime("%Y-%m")
        if deployed and previous!=month:
            ev=marginal()
            if previous is not None:
                month_errors.append(abs(monthly_prev-ev-ref["months"][previous]["loss"]))
            monthly_prev=ev
            if previous is None:
                expected=ev
            previous=month
        compare=deployed and n in checks
        if compare:
            before=marginal()
        roots[0].observe((l,h,w,q),y)
        roots[1].observe((h,w,l,q),y)
        if compare:
            lik=math.exp(marginal()-before)
            p_errors.append(abs((lik if y else 1-lik)-pred[n]))
        if deployed: n+=1
        else: warm_n+=1
    last=marginal()
    month_errors.append(abs(monthly_prev-last-ref["months"][previous]["loss"]))
    total_error=abs(expected-last-ref["loss_nats"])
    assert n==deploy_n==len(pred) and warm_n==ref["work"]["warm"]["rows"]
    assert total_error<1e-6 and max(month_errors)<1e-6 and max(p_errors)<1e-8
    return {"warm_rows":warm_n,"deployment_rows":n,"total_marginal_discrepancy_nats":total_error,
            "max_monthly_marginal_discrepancy_nats":max(month_errors),"months":len(month_errors),
            "held_prefix_probabilities":len(p_errors),"max_held_prefix_probability_error":max(p_errors)}


if __name__=="__main__":
    r=json.loads((HERE/"table_results.json").read_bytes())
    with np.load(HERE/"table_forecasts.npz") as f:
        out={k:verify(k,r["streams"][k],f[k]) for k in STREAMS}
    (HERE/"table_verification.json").write_text(json.dumps(out,indent=2)+"\n")
    print(out)
