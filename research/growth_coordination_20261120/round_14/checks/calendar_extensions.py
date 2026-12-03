"""Held-forward feasibility of adding a third predicate to an earlier warm calendar pair."""
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
SRC=HERE.parents[1]/"round_13/evaluation"
PROTOCOL="dc1211189e2d5119ebd4768a2b0905494b17f5ec2cc6296e04f8ad96c5bd2d5a"
TRIPLES=list(itertools.product(range(23),range(23,34),range(34,37)))
OFFSETS=np.array([-1.,-.5,.5,1.])


def signs(month):
    cells=[]
    for h,d in itertools.product(range(24),range(3)):
        flags=[h>=v for v in range(1,24)]+[month>=v for v in range(2,13)]+[d==v for v in range(3)]
        cells.append([1 if b else -1 for b in flags])
    return np.array(cells,dtype=np.int8)


def block(rows,anchor,pairs):
    month=int(rows[0]["month"][-2:])
    z=signs(month)
    hist=np.zeros((72,2),dtype=int)
    q=np.full(72,np.nan)
    for r in rows:
        c=int(r["cell"])
        qc=float(r["p_base"])
        if np.isnan(q[c]):
            q[c]=qc
        assert q[c]==qc
        if r["y"]!="":
            hist[c,int(r["y"])]+=1
    assert np.all(np.isfinite(q))
    eta=np.log(q)-np.log1p(-q)
    i,j,a=anchor
    eta+=a*z[:,i]*z[:,j]
    zero,one=hist.T
    def cost(s):
        return zero*np.logaddexp(0.,s)+one*np.logaddexp(0.,-s)
    anchor_loss=math.fsum(cost(eta))
    def losses_and_signatures(products):
        out=np.empty((len(products.T),4))
        for pos,d in enumerate(OFFSETS):
            positive,negative=cost(eta+d),cost(eta-d)
            out[:,pos]=np.sum((positive+negative)/2)+((positive-negative)/2) @ products
        return np.r_[anchor_loss,out.ravel()]
    i,j,k=np.array(TRIPLES).T
    triples=z[:,i]*z[:,j]*z[:,k]
    assert np.array_equal(triples,z[:,i]*z[:,k]*z[0,j])  # issue-known month sign
    left,right=np.array(pairs).T
    return rows[0]["month"],int(hist.sum()),anchor_loss,losses_and_signatures(triples),losses_and_signatures(z[:,left]*z[:,right])


def signature(month,entry,terms):
    if entry==0:
        return (0,)*72
    term,offset=divmod(entry-1,4)
    z=signs(int(month[-2:]))
    return tuple(np.prod(z[:,terms[term]],axis=1)*int(2*OFFSETS[offset]))


def choice(history,index,ids):
    scores=sum(b[index] for b in history)
    return int(ids[np.argmin(np.round(scores[ids],10))])


def main():
    assert hashlib.sha256((HERE/"calendar_extensions_protocol.md").read_bytes()).hexdigest()==PROTOCOL
    receipt=json.loads((SRC/"execution_receipt.json").read_text())
    for name in ("panels.csv.gz","commission.json","domain.json"):
        with (SRC/name).open("rb") as f:
            assert hashlib.file_digest(f,"sha256").hexdigest()==receipt["sha256"][name]
    domain=json.loads((SRC/"domain.json").read_text())["entries"]
    commission=json.loads((SRC/"commission.json").read_text())
    pairs=[tuple(v[:2]) for v in domain[1::4]]
    result={}
    with gzip.open(SRC/"panels.csv.gz","rt") as f:
        for clock,clock_rows in itertools.groupby(csv.DictReader(f),key=lambda r:r["clock"]):
            anchor=domain[commission[clock]["protected"]["anchor_id"]]
            assert anchor is not None
            anchor_pair=tuple(anchor[:2])
            child_ids=np.array([0,*[1+4*i+o for i,t in enumerate(TRIPLES) if set(anchor_pair)<=set(t) for o in range(4)]])
            pair_ids=np.array([0,*[1+4*i+o for i,t in enumerate(pairs) if t!=anchor_pair for o in range(4)]])
            full_ids=np.arange(4*len(TRIPLES)+1)
            families=dict(child=(3,child_ids,TRIPLES),triples=(3,full_ids,TRIPLES),pairs=(4,pair_ids,pairs))
            months=[block(list(rows),anchor,pairs) for _,rows in itertools.groupby(clock_rows,key=lambda r:r["month"])]
            assert len(months)==96
            records=[]
            fixed={}
            delay=2 if clock=="delayed" else 1
            for i in range(72,96):
                month,n,aloss,*_=months[i]
                due=i-delay
                recent=months[due-3:due+1]
                losses={"anchor":aloss}
                choices={}
                same={}
                for label,(idx,eligible,terms) in families.items():
                    selected=choice(recent,idx,eligible)
                    if i==72:
                        fixed[label]=selected
                    for policy,entry in (("active",selected),("fixed",fixed[label])):
                        tag=label+"_"+policy
                        choices[tag]=entry
                        losses[tag]=float(months[i][idx][entry])
                        if label=="triples":
                            same[policy]=signature(month,choices["child_"+policy],TRIPLES)==signature(month,entry,TRIPLES)
                collapsed={}
                for tag,entry in choices.items():
                    if tag.startswith("pairs") or not entry:
                        continue
                    term=TRIPLES[(entry-1)//4]
                    collapsed[tag]=(term[0],term[2])==anchor_pair
                records.append(dict(month=month,valid=n,choices=choices,losses=losses,
                                    same_actual_triple_forecast=same,hour_day_pair_equals_anchor=collapsed))
            totals={period:{p:math.fsum(r["losses"][p] for r in records if r["month"].startswith(prefix))
                            for p in records[0]["losses"]} for period,prefix in (("all",""),("2023","2023"),("2024","2024"))}
            ref=json.loads((SRC/"results.json").read_text())["clocks"][clock]["all"]["arms"]["anchor"]["loss_nats"]
            assert abs(totals["all"]["anchor"]-ref)<1e-8
            result[clock]=dict(anchor=anchor,valid=sum(r["valid"] for r in records),
                               dictionary_sizes={k:len(v[1]) for k,v in families.items()},
                               months=records,losses=totals)
            print(clock, result[clock]["dictionary_sizes"],{k:round(v,3) for k,v in totals["all"].items()},
                  {k:sum(r["same_actual_triple_forecast"][k] for r in records) for k in ("active","fixed")})
    (HERE/"calendar_extensions.json").write_text(json.dumps(dict(protocol_sha256=PROTOCOL,
                   panels_sha256=receipt["sha256"]["panels.csv.gz"],clocks=result),indent=2)+"\n")


if __name__=="__main__":
    main()
