"""Independent vector AdaGrad on released inputs and an analytic true-logit check."""
import fcntl
import json
import math
from pathlib import Path

import numpy as np

from all_bits_study import HERE, N, PROTO, REAL, ROUND, WARM, lock, sha


def recompute_synthetic(regime, expected):
    reg=json.loads((PROTO/"results.json").read_bytes())["conditions"][regime]["seeds"]
    qs, zs, ys, totals = [], [], [], []
    oracle_errors=[]
    with np.load(PROTO/(regime+"_ledger.npz")) as f:
        for idx, row in enumerate(reg):
            prefix="seed_"+str(row["seed"])+"_"
            q,packed,y=[f[prefix+k] for k in ("bases","feature_masks","labels")]
            z=2*(((packed[:,None]>>np.arange(16,dtype=np.uint16))&1).astype(np.int8))-1
            qs.append(q)
            zs.append(np.column_stack([np.ones(len(q),dtype=np.int8),z]))
            ys.append(y)
            ref=expected["seeds"][idx]
            assert ref["seed"]==row["seed"]
            totals.append(ref["total_nats"])
            # Reconstruct signal intervals directly from the published generator.
            eta=np.log(q[WARM:]/(1-q[WARM:]))+.65*z[WARM:,row["anchor"]]
            ids=row["A_B_C_D"]
            if regime=="lasting":
                eta[2700:]+=1.8*z[WARM+2700:,ids[0]]
            if regime=="recurring":
                starts=(2700,5437,8174,10911,13648,N)
                for k,j in enumerate(ids+[ids[0]]):
                    lo,hi=starts[k:k+2]
                    eta[lo:hi]+=1.8*z[WARM+lo:WARM+hi,j]
            oracle=np.logaddexp(0,(1.-2*y[WARM:])*eta)
            oracle_errors.append(abs(math.fsum(oracle)-ref["realized_oracle_loss"]))
    x=np.array(zs)
    y=np.array(ys)
    base=np.array(qs)
    offset=np.log(base/(1-base))
    w=np.zeros((len(reg),17))
    acc=np.ones(len(reg))
    losses=np.zeros((len(reg),N))
    for i in range(x.shape[1]):
        logits=offset[:,i]+(w*x[:,i]).sum(axis=1)
        forecasts=1./(1.+np.exp(-logits))
        if i>=WARM:
            losses[:,i-WARM]=np.logaddexp(0,(1.-2*y[:,i])*logits)
        residual=y[:,i]-forecasts
        acc+=residual**2
        w+=(.2*residual/np.sqrt(acc))[:,None]*x[:,i]
    error=max(abs(math.fsum(r)-e) for r,e in zip(losses,totals,strict=True))
    assert error<1e-8 and max(oracle_errors)<1e-8
    return {"seeds":len(reg),"max_abs_all_bits_total_difference":error,
            "max_abs_realized_oracle_total_difference":max(oracle_errors)}


def recompute_real(name,expected):
    import sys
    sys.path.insert(0,str(REAL))
    from run import history, route_index
    warm,cases,tree,_,_=history(name)
    w={i:np.zeros(46) for i,leaf in enumerate(tree.nodes) if not isinstance(leaf,tuple)}
    accum={i:1. for i in w}
    loss=[]
    def step(q,bits,y,route):
        x=np.r_[1,2*np.array(bits,dtype=np.int8)-1]
        eta=math.log(q/(1-q))+np.dot(w[route],x)
        p=1./(1.+np.exp(-eta))
        residual=y-p
        accum[route]+=residual**2
        w[route]+=.2*residual*x/math.sqrt(accum[route])
        return np.logaddexp(0,(1-2*y)*eta)
    for q,bits,y in warm:
        step(q,bits,y,route_index(tree,bits))
    for _,q,bits,y,route,_ in cases:
        loss.append(step(q,bits,y,route))
    error=abs(math.fsum(loss)-expected["total_nats"])
    assert error<1e-8
    return {"rows":len(cases),"abs_total_difference":error}


if __name__=="__main__":
    stamp=lock()
    simulated=json.loads((HERE/"all_bits_synthetic.json").read_bytes())
    real=json.loads((HERE/"all_bits_real.json").read_bytes())
    assert stamp==simulated["all_bits_freeze_sha256"]==real["all_bits_freeze_sha256"]
    with (ROUND.parents[1]/"pivot_20261024/TRAINING.lock").open("rb") as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        report={"synthetic":{k:recompute_synthetic(k,r) for k,r in simulated["regimes"].items()},
                "historical":{k:recompute_real(k,r) for k,r in real["streams"].items()},
                "model_freeze_sha256":stamp,"analysis_sha256":sha(HERE/"all_bits_study.py")}
    (HERE/"all_bits_verification.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report)
