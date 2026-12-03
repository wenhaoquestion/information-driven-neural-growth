"""Integrate raw and linearly projected coordinates on the recorded admission schedule."""
from collections import defaultdict
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
R8 = HERE.parent
sys.path[:0] = [str(R8.parents[0]/"round_06/checks"), str(R8/"evaluation")]
from lead_blocks import get_rows, CalibratedGrowth, OnlineLogistic
from novelty import feasible_inputs, route_of


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def sigmoid(eta):
    v = math.exp(-abs(eta))
    return 1/(1+v) if eta>=0 else v/(1+v)


def loss(eta, y):
    v=(1-2*y)*eta
    return max(v,0.)+math.log1p(math.exp(-abs(v)))


def fit_history(name):
    tree = CalibratedGrowth(45)
    ftrl = OnlineLogistic()
    warm, deployed = [], []
    for stamp,bits,tags,y,issued in get_rows(name):
        q=ftrl.forecast(tags)
        if not issued:
            _,node=tree.forecast(q,bits)
            tree.update(q,bits,y,node)
            warm.append((q,bits,y))
        else:
            deployed.append((stamp.isoformat(),q,bits,y,route_of(tree,bits)))
        ftrl.update(tags,q,y)
    states={}
    for q,bits,y in warm:
        route=route_of(tree,bits)
        x=np.r_[1.,2*np.asarray(bits,dtype=float)-1.]
        if route not in states:
            states[route]=[np.zeros(len(x)),1.]
        w,G=states[route]
        p=sigmoid(math.log(q)-math.log1p(-q)+w@x)
        r=y-p
        G+=r*r
        w+=.2*r/math.sqrt(G)*x
        states[route][1]=G
    return tree,states,deployed


class Head:
    def __init__(self,w,acc):
        self.main=w.copy()
        self.acc=acc
        self.extra=np.empty(0)

    def step(self,base_logit,x,u,y):
        eta=base_logit+float(self.main@x)+float(self.extra@u)
        r=y-sigmoid(eta)
        self.acc+=r*r
        delta=.2*r/math.sqrt(self.acc)
        self.main+=delta*x
        self.extra+=delta*u
        return eta


def replay(name):
    path=R8/"evaluation/ledgers"/f"{name}.csv.gz"
    tree,warm,deployed=fit_history(name)
    grid=feasible_inputs(tree)
    pair_ids=list(itertools.combinations(range(45),2))
    groups=defaultdict(list)
    with gzip.open(path,"rt",newline="") as f:
        for row, (stamp,q,bits,y,route) in zip(csv.DictReader(f),deployed,strict=True):
            assert stamp==row["timestamp"] and y==int(row["y"]) and route==int(row["route"])
            groups[route].append((q,bits,y,row))
    reports={}
    for route,rows in groups.items():
        w,G=warm.get(route,(np.zeros(46),1.))
        theta=w.copy()
        heads={k:Head(w,G) for k in ("raw","projected","main")}
        design=np.column_stack((np.ones(len(grid[route])),grid[route]))
        ids,coeffs,events=[],np.empty((0,46)),[]
        sums=defaultdict(list)
        maxerr=max_redundant=max_recorded=0.
        for t,(base,bits,y,row) in enumerate(rows,1):
            x=np.r_[1.,2*np.asarray(bits,dtype=float)-1.]
            qlogit=math.log(base)-math.log1p(-base)
            actual=np.asarray([x[i+1]*x[j+1] for i,j in ids])
            projected=coeffs@x
            etas={k:model.step(qlogit,x,u,y) for (k,model),u in
                  zip(heads.items(),(actual,projected,np.empty(0)),strict=True)}
            est=qlogit+float(theta@x)
            r=y-sigmoid(est)
            G+=r*r
            theta+=.2*r/math.sqrt(G)*(x+coeffs.T@projected)
            maxerr=max(maxerr,abs(etas["projected"]-est))
            max_recorded=max(max_recorded,abs(etas["raw"]-float(row["eta_grow"])),
                             abs(etas["main"]-float(row["eta_main"])))
            if all(e["residual"]<1e-8 for e in events):
                max_redundant=max(max_redundant,abs(etas["projected"]-etas["raw"]))
            for k,eta in etas.items():
                sums[k].append(loss(eta,y))
            if row["admit"]:
                pair=pair_ids[int(row["admit"])]
                col=grid[route][:,pair[0]]*grid[route][:,pair[1]]
                a=np.linalg.lstsq(design,col,rcond=1e-12)[0]
                residual=float(np.abs(col-design@a).max())
                events.append(dict(pair=pair,visit=t,residual=residual))
                ids.append(pair)
                coeffs=np.vstack((coeffs,a))
                for k in ("raw","projected"):
                    heads[k].extra=np.append(heads[k].extra,0.)
        assert maxerr<1e-8 and max_redundant<1e-8 and max_recorded<1e-8,(name,route,maxerr,max_redundant,max_recorded)
        reports[route]=dict(visits=len(rows),admissions=events,loss={k:math.fsum(v) for k,v in sums.items()},
            max_fixed_dimension_eta_error=maxerr,max_redundant_prefix_eta_error=max_redundant,
            max_registered_eta_error=max_recorded)
    total={k:math.fsum(v["loss"][k] for v in reports.values()) for k in heads}
    return dict(ledger_sha256=sha(path),routes=reports,total=total,
                raw_minus_projected=total["raw"]-total["projected"],
                projected_minus_main=total["projected"]-total["main"])


if __name__=="__main__":
    for name in sys.argv[1:] or ("i94","beijing","jc","air"):
        result=replay(name)
        (HERE/f"projection_{name}.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        print(name,result["total"],flush=True)
