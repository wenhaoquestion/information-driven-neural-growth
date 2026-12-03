"""Replay each accepted coordinate versus a continuing parent declined at that instant."""
from collections import defaultdict
import copy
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
EVAL = HERE.parent/"evaluation"
sys.path.insert(0,str(EVAL))
import run as evaluation

PAIRS = list(itertools.combinations(range(45),2))
ARMS = ("raw64","raw_early","filtered64","filtered_early")


class Model:
    def __init__(self):
        self.w = np.zeros(46)
        self.g = 1.
        self.ids = []
        self.gamma = np.zeros(0)

    def add(self, pair):
        self.ids.append(pair)
        self.gamma = np.append(self.gamma,0.)

    def step(self,b,x,y):
        u = np.fromiter((x[i+1]*x[j+1] for i,j in self.ids),float,count=len(self.ids))
        eta = float(b + self.w@x + self.gamma@u)
        prob = math.exp(-abs(eta))
        prob = 1/(1+prob) if eta>=0 else prob/(1+prob)
        residual = y-prob
        self.g += residual*residual
        step = .2*residual/math.sqrt(self.g)
        self.w += step*x
        self.gamma += step*u
        return eta,evaluation.loss(eta,y)


def issue(base,bits):
    return math.log(base)-math.log1p(-base),np.r_[1.,2*np.asarray(bits,dtype=float)-1.]


def new_episode(stamp,visit,route,pair):
    return dict(after=stamp,local_visit=visit,route=route,pair=pair,follow_up=0,
                accept_loss=0.,decline_loss=0.,mixture_loss=0.)


def finish(ep):
    if ep is None:
        return
    a,b = ep["accept_loss"],ep["decline_loss"]
    mixture = math.log(2)-float(np.logaddexp(-a,-b))
    assert abs(mixture-ep["mixture_loss"]) < 1e-7
    ep.update(accept_minus_decline=a-b, mixture_minus_accept=mixture-a,mixture_minus_decline=mixture-b)
    assert mixture <= min(a,b)+math.log(2)+1e-8


def analyze(name):
    if name=="seattle":
        _,warm,rows,_,_=evaluation.prepare_seattle()
        folder=EVAL/"new_source"
    else:
        _,warm,rows,_,_=evaluation.r8.prepare(name)
        folder=EVAL
    path=folder/"ledgers"/(name+".csv.gz")
    with path.open("rb") as f:
        receipt=hashlib.file_digest(f,"sha256").hexdigest()
    initial=defaultdict(Model)
    for route,base,bits,y in warm:
        initial[route].step(*issue(base,bits),y)
    states={a:copy.deepcopy(initial) for a in ARMS}
    alternates={a:{} for a in ARMS}
    segments={a:{} for a in ARMS}
    completed={a:[] for a in ARMS}
    totals={a:[] for a in ARMS}
    err=0.
    with gzip.open(path,"rt",newline="") as f:
        for recorded,(stamp,base,bits,y,route,visit) in zip(csv.DictReader(f),rows,strict=True):
            assert stamp.isoformat()==recorded["timestamp"] and visit==int(recorded["local_visit"])
            assert int(recorded["y"])==y and int(recorded["route"])==route and float(recorded["base"])==base
            b,x=issue(base,bits)
            for a in ARMS:
                model=states[a][route]
                eta,loss=model.step(b,x,y)
                err=max(err,abs(eta-float(recorded["eta_"+a])))
                totals[a].append(loss)
                ep=segments[a].get(route)
                if ep:
                    other,decline=alternates[a][route].step(b,x,y)
                    if ep["follow_up"]==0:
                        assert abs(eta-other)<1e-12
                    # Predict the event under posterior model probabilities from earlier labels.
                    al,dl=ep["accept_loss"],ep["decline_loss"]
                    mix_ll=np.logaddexp(-al-loss,-dl-decline)-np.logaddexp(-al,-dl)
                    ep["mixture_loss"]-=float(mix_ll)
                    ep["accept_loss"]+=loss
                    ep["decline_loss"]+=decline
                    ep["follow_up"]+=1
                if recorded[a+"_exit"]=="admit":
                    finish(ep)
                    pair=PAIRS[int(recorded[a+"_candidate"])]
                    alternates[a][route]=copy.deepcopy(model)
                    model.add(pair)
                    ep=new_episode(stamp.isoformat(),visit,route,pair)
                    completed[a].append(ep)
                    segments[a][route]=ep
    assert err<1e-8,err
    for arm in ARMS:
        for ep in segments[arm].values():
            finish(ep)
    summary={}
    for a,events in completed.items():
        delta=[e["accept_minus_decline"] for e in events]
        summary[a]=dict(n=len(events),beneficial=sum(v< -1e-9 for v in delta),
            harmful=sum(v>1e-9 for v in delta),tied=sum(abs(v)<=1e-9 for v in delta),
            compared_visits=sum(e["follow_up"] for e in events),canonical_loss=math.fsum(totals[a]),
            accept_minus_decline=math.fsum(delta),mixture_minus_accept=math.fsum(e["mixture_minus_accept"] for e in events),
            mixture_minus_decline=math.fsum(e["mixture_minus_decline"] for e in events))
    return dict(ledger_sha256=receipt,n=len(rows),max_logit_discrepancy=err,summary=summary,events=completed)


if __name__=="__main__":
    for name in sys.argv[1:] or ("i94","beijing","jc","air","seattle"):
        result=analyze(name)
        (HERE/f"continuations_{name}.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        print(name,result["summary"]["filtered_early"],flush=True)
