"""Bounded continuous-coefficient nominations on the original 2025 R16 flat opportunities."""

import csv
import gzip
import hashlib
import json
import math
import platform
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from datetime import datetime
from itertools import groupby, product
from pathlib import Path
from time import perf_counter

import numpy as np


HERE=Path(__file__).resolve().parent
DATA=HERE.parent/"evaluation"
CLOCKS={"delayed":2,"prompt":1}
TRIPLES=list(product(range(1,24),range(3)))
DAY=("weekday","saturday","sunday")
BETA=(-1.,-.5,.5,1.)
CELLS=[(h,j,r) for h in range(24) for j in range(3) for r in range(2)]
# Signed one-versus-rest day and northbound direction; no fitted parameters enter the design.
SIGNS=np.array([[(1 if h>=t else -1)*(1 if j==d else -1)*(1 if r==0 else -1)
                 for t,d in TRIPLES] for h,j,r in CELLS],dtype=np.int8)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


@dataclass
class Block:
    month: str
    q: np.ndarray
    h: np.ndarray
    counts: np.ndarray


def inputs():
    receipt=json.loads((DATA/"execution_receipt.json").read_bytes())
    keys=("panels.csv.gz","issues.jsonl.gz","neighbor_losses.csv.gz","domain.json")
    hashes={k:sha(DATA/k) for k in keys}
    assert all(hashes[k]==receipt["sha256"][k] for k in keys) and receipt["identical_passes"]==3
    domain=json.loads((DATA/"domain.json").read_bytes())
    assert domain["triples"]==[[t-1,23+j,26] for t,j in TRIPLES]
    entries=domain["entries"]
    ids=[entries.index([t-1,23+j,26,b]) for t,j in TRIPLES for b in BETA]
    records={}
    with gzip.open(DATA/"issues.jsonl.gz","rt") as f:
        for row in map(json.loads,f):
            if row["kind"]=="issue" and row["phase"]=="scored":
                k=(row["clock"],row["block"])
                a=row["arms"]["flat"]
                assert a["anchor_id"]==a["incumbent_id"]==0 and a["ranking"] is not None
                assert a["nominee_id"] is None and a["pending_review_block"] is None
                records[k]=row
    archived={}
    with gzip.open(DATA/"neighbor_losses.csv.gz","rt") as f:
        for row in csv.DictReader(f):
            if row["policy"]=="flat":
                archived.setdefault((row["clock"],int(row["block"])),{})[int(row["residual_id"])]=float(row["loss_nats"])
    panels={}
    with gzip.open(DATA/"panels.csv.gz","rt") as f:
        for key,rows in groupby(csv.DictReader(f),lambda r:(r["clock"],int(r["block"]))):
            if key[1]<91:
                continue
            q=np.full(144,np.nan)
            counts=np.zeros((144,3),dtype=np.int64)
            for r in rows:
                t=datetime.fromisoformat(r["timestamp"])
                cell=2*(3*t.hour+max(0,t.weekday()-4))+(r["direction"]=="south")
                assert cell==int(r["cell"])
                base=float(r["p_base"])
                if not np.isnan(q[cell]):
                    assert base==q[cell]
                q[cell]=base
                counts[cell,int(r["y"]) if r["y"]!="" else 2]+=1
                if key in records:
                    assert float(r["p_flat"])==base
            assert np.isfinite(q).all() and ((q>0)&(q<1)).all()
            panels[key]=Block(r["month"],q,np.log(q)-np.log1p(-q),counts)
    assert len(records)==24 and all(len(archived[k])==277 for k in records)
    return records,archived,panels,ids,hashes


def history(blocks):
    counts=np.concatenate([b.counts for b in blocks])
    n=counts[:,:2].sum(axis=1)
    rows=n>0
    return (np.concatenate([b.h for b in blocks])[rows,None],np.tile(SIGNS,(len(blocks),1))[rows],
            n[rows,None],counts[rows,1,None])


def objective(h,x,n,s,beta):
    eta=h+x*beta
    return np.sum((n-s)*np.logaddexp(0.,eta)+s*np.logaddexp(0.,-eta),axis=0)


def continuous(h,x,n,s):
    n_features=x.shape[1]
    if not len(h):
        return np.zeros(n_features),np.zeros(n_features),dict(derivative_passes=0,derivative_group_terms=0,
            max_kkt_violation=0.,interior=0,left_boundary=0,right_boundary=0,root_bracket_width=0.)
    calls=0
    def slope(beta):
        nonlocal calls
        calls+=1
        return np.sum(x*(n/(1+np.exp(-(h+x*beta)))-s),axis=0)
    a=np.full(n_features,-1.); b=np.full(n_features,1.)
    left=slope(a)>=0
    right=slope(b)<=0
    interior=~(left|right)
    a[right]=1.; b[left]=-1.
    for _ in range(44):
        mid=(a+b)/2
        increase=slope(mid)<0
        a=np.where(increase,mid,a)
        b=np.where(increase,b,mid)
    beta=(a+b)/2
    g=slope(beta)
    vk=np.where(left,np.maximum(-g,0),np.where(right,np.maximum(g,0),abs(g)))
    assert np.max(vk)<1e-8
    losses=objective(h,x,n,s,beta)
    return beta,losses,dict(derivative_passes=calls,derivative_group_terms=calls*x.size,
        max_kkt_violation=float(max(vk)),interior=int(interior.sum()),left_boundary=int(left.sum()),
        right_boundary=int(right.sum()),root_bracket_width=float(max(b-a)))


def adjudicate(blocks,x,n,s,base,loss,betas):
    """Resolve overlapping binary64 scores at the registered ten-decimal precision."""
    rank=[(round(base,10),-1),*[(round(float(value),10),j) for j,value in enumerate(loss)]]
    least=min(v for v,_ in rank)
    close=[j for v,j in rank if v<=least+1e-7]
    q=np.concatenate([b.q for b in blocks])
    observed=np.concatenate([b.counts[:,:2].sum(axis=1)>0 for b in blocks])
    with localcontext() as ctx:
        ctx.prec=48
        prob=[Decimal.from_float(float(z)) for z in q[observed]]
        neg=[int(k) for k in (n-s).ravel()]
        pos=[int(k) for k in s.ravel()]
        weights=[a+b for a,b in zip(neg,pos)]
        empty=sum((-a*(1-p).ln()-b*p.ln() for a,b,p in zip(neg,pos,prob)),Decimal(0))
        resolution=Decimal("0.0000000001")
        for j in close:
            total=empty
            if j>=0:
                beta=Decimal.from_float(float(betas[j]))
                factors={v:(v*beta).exp()-1 for v in (-1,1)}
                for p,sgn,weight,success in zip(prob,x[:,j],weights,pos):
                    sign=int(sgn)
                    total+=weight*(1+p*factors[sign]).ln()-success*sign*beta
            rank[j+1]=(float(total.quantize(resolution,rounding=ROUND_HALF_EVEN)),j)
    return sorted(rank),len(close)


def score(block,j,beta):
    shift=np.zeros(144) if j is None else beta*SIGNS[:,j].astype(float)
    t=block.h+shift
    d0=np.logaddexp(0.,t)-np.logaddexp(0.,block.h)
    d1=np.logaddexp(0.,-t)-np.logaddexp(0.,-block.h)
    n0,n1,missing=block.counts.T
    observed=math.fsum(n0*d0+n1*d1)
    lower=observed+math.fsum(missing*np.minimum(d0,d1))
    upper=observed+math.fsum(missing*np.maximum(d0,d1))
    # The two potential label losses for a shifted Bernoulli logit differ by the shift.
    assert abs((upper-lower)-math.fsum(missing*np.abs(shift)))<1e-9
    empty=math.fsum(n0*np.logaddexp(0.,block.h)+n1*np.logaddexp(0.,-block.h))
    return dict(issued=int(block.counts.sum()),valid=int((n0+n1).sum()),empty_loss=empty,nominated_loss=empty+observed,
                nominated_minus_empty=observed,lower_nats=lower,upper_nats=upper,
                positive_validation_gain=(observed<0 and j is not None),crosses_ln10=(-observed>=math.log(10) and j is not None))


def check():
    z=np.ones((1,1))
    for n,s,want in [(10,10,1.),(10,0,-1.),(10,5,0.),(10,6,math.log(1.5))]:
        b,l,_=continuous(np.zeros((1,1)),z,np.array([[n]]),np.array([[s]]))
        assert abs(b[0]-want)<1e-12 and abs(l[0]-float(np.logaddexp(0,want)*n-s*want))<1e-11
    b,l,_=continuous(np.empty((0,1)),np.empty((0,2)),np.empty((0,1)),np.empty((0,1)))
    assert not b.any() and not l.any()
    empty=Block("fixture",np.full(144,.5),np.zeros(144),np.zeros((144,3),dtype=int))
    h,x,n,s=history([empty]*4)
    betas,objective_values,_=continuous(h,x,n,s)
    ranks,_=adjudicate([empty]*4,x,n,s,0.,objective_values,betas)
    assert ranks[0]==(0.,-1) and all(v==0. for v,_ in ranks)


def run():
    start=perf_counter()
    records,archived,panels,ids,hashes=inputs()
    input_s=perf_counter()-start
    clocks={}
    for clock,delay in CLOCKS.items():
        rows=[]
        times=Counter()
        for idx in range(96,108):
            rec=records[clock,idx]
            source=rec["arms"]["flat"]["ranking"]
            hist=source["history_block_ids"]
            assert hist==list(range(idx-delay-3,idx-delay+1)) and rec["due"]==hist[-1]
            blocks=[panels[clock,t] for t in hist]
            now=perf_counter()
            h,x,n,s=history(blocks)
            assert int(n.sum())==source["history_valid_rows"]
            base=float(objective(h,np.zeros((len(h),1),dtype=int),n,s,0.)[0])
            times["history_grouping_and_empty_seconds"]+=perf_counter()-now
            now=perf_counter()
            betas,loss,cost=continuous(h,x,n,s)
            times["continuous_fit_seconds"]+=perf_counter()-now
            now=perf_counter()
            ranked,refined=adjudicate(blocks,x,n,s,base,loss,betas)
            rwin,top=ranked[0]
            j=top if top>=0 else None
            coef=float(betas[top]) if j is not None else 0.
            times["continuous_rank_and_decimal_check_seconds"]+=perf_counter()-now
            now=perf_counter()
            coarse=np.stack([objective(h,x,n,s,b) for b in BETA],axis=-1).ravel()
            old=archived[clock,idx]
            maxerr=max([abs(base-old[0]),*[abs(float(v)-old[k]) for v,k in zip(coarse,ids,strict=True)]])
            assert maxerr<1e-8 and source["winner_id"]==0 and source["strict"] is False
            coarse_best=min(range(len(ids)),key=lambda k:(round(float(coarse[k]),10),ids[k]))
            assert round(base,10)<round(float(coarse[coarse_best]),10)
            times["coarse_grid_and_check_seconds"]+=perf_counter()-now
            now=perf_counter()
            held=score(panels[clock,idx],j,coef)
            times["held_panel_score_and_bounds_seconds"]+=perf_counter()-now
            rows.append(dict(block=idx,month=rec["month"],last_release=hist[-1],history_block_ids=hist,
                history_months=[b.month for b in blocks],history_issued=sum(int(b.counts.sum()) for b in blocks),
                history_valid=int(n.sum()),counted_month_cells=len(h),
                half_range=1.,nominated_triple=(None if j is None else [TRIPLES[j][0],DAY[TRIPLES[j][1]],"north"]),
                coefficient=coef,history_empty=base,history_continuous=(float(loss[j]) if j is not None else base),
                history_continuous_gain=base-(float(loss[j]) if j is not None else base),
                history_runner_up_rounded_margin=ranked[1][0]-rwin,
                rounded_winner_ties=sum(v==rwin for v,_ in ranked),decimal_contenders=refined,
                coarse_winner="empty",coarse_best_nonempty_id=ids[coarse_best],
                coarse_best_nonempty_history_loss=float(coarse[coarse_best]),
                coarse_best_nonempty_coefficient=BETA[coarse_best%4],coarse_best_nonempty_minus_empty=float(coarse[coarse_best])-base,
                max_coarse_archive_difference=maxerr,scored=held,terminal=idx+delay>=108,solver=cost))
        keys=("issued","valid","empty_loss","nominated_loss","nominated_minus_empty","lower_nats","upper_nats")
        sums={k:sum(r["scored"][k] for r in rows) for k in keys}
        stats=dict(months=len(rows),nominations=sum(bool(r["nominated_triple"]) for r in rows),
            positive_gain_months=[r["month"] for r in rows if r["scored"]["positive_validation_gain"]],
            crosses_ln10=[r["month"] for r in rows if r["scored"]["crosses_ln10"]],
            finalists_with_subhalf_coefficient=sum(0<abs(r["coefficient"])<.5 for r in rows),
            sum_history_gain_over_overlapping_windows=sum(r["history_continuous_gain"] for r in rows),
            bounded_fits=len(rows)*69,coarse_objectives_checked=len(rows)*277,
            reread_months=len(rows)*4,history_raw_directions=sum(r["history_issued"] for r in rows),
            history_valid_directions=sum(r["history_valid"] for r in rows),
            counted_month_cells=sum(r["counted_month_cells"] for r in rows),max_kkt_violation=max(r["solver"]["max_kkt_violation"] for r in rows),
            derivative_group_terms=sum(r["solver"]["derivative_group_terms"] for r in rows),
            peak_dense_groups_by_candidate_float64_array_bytes=8*69*max(r["counted_month_cells"] for r in rows))
        clocks[clock]=dict(summary={**sums,**stats},timing_seconds=dict(times),months=rows)
        print(clock,clocks[clock]["summary"],flush=True)
    result=dict(scope="Retrospective R16 single-issue coefficient nominations with original incumbent held empty on every issue",
                environment={"python":platform.python_version(),"numpy":np.__version__,"platform":platform.platform()},
                sha256=hashes,input_read_and_verification_seconds=input_s,clocks=clocks)
    (HERE/"amplitude_replay.json").write_text(json.dumps(result,indent=1,allow_nan=False)+"\n")
    return result


if __name__=="__main__":
    check()
    run()
