"""Registered westbound audit, physical-hour schedules and shared-state bounds."""
import argparse
import csv
from dataclasses import dataclass
import gzip
import hashlib
import importlib.util
from itertools import combinations,groupby
import json
import math
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns
import tracemalloc

import numpy as np

HERE=Path(__file__).resolve().parent
CORE=HERE.parents[1]/"round_19/evaluation/outcomes.py"
spec=importlib.util.spec_from_file_location("r21_physical_hour",CORE)
core=importlib.util.module_from_spec(spec);sys.modules[spec.name]=core;spec.loader.exec_module(core)
ARMS=("a_support","legacy","root","bank","immediate","warm_root","warm_tree","topology","base","pooled","month","rolling")
SCENARIOS=("permanent","natural");CLOCKS=("delayed","prompt");DESIGNS=("west","exclusive")
DIRECTIONS=("westbound","eastbound");STATES=("00","10","01","11");TARGETS=("withheld","all","nonwithheld")
MONTHS=tuple(f"{y}-{m:02d}" for y in range(2018,2022) for m in range(1,13))
KNOWN=np.array([[0,0],[1,0],[0,1],[1,1]],np.int8)
WEST_HIT=np.array([[0,1,0,1],[0,0,0,0],[0,0,0,0]],np.int8)
HIT={"west":WEST_HIT,"exclusive":core.HIT_EXCLUSIVE}
PREFIX="BGT-R15-allocation-v1|"


def audit_day(stamp):
    return hashlib.sha256(("R21-west-audit|"+stamp[:10]).encode()).digest()[0]<64


def hashes(stamps):
    return [tuple(hashlib.sha256((PREFIX+t+"|"+d).encode()).digest() for d in ("west","east")) for t in stamps]


def rank(q,m,stamps,keys,design):
    k=len(stamps)//10;items=[];ties=0
    for i,t in enumerate(stamps):
        if design=="west":d=0;p=m[i]
        else:
            w,e=q[i,1],q[i,2]
            if w==e:ties+=1;d=int((keys[i][1],DIRECTIONS[1])<(keys[i][0],DIRECTIONS[0]))
            else:d=int(e>w)
            p=q[i,1+d]
        items.append((-float(p),keys[i][d],t,DIRECTIONS[d],i,d))
    items.sort()
    selected=tuple((i,d,-v) for v,_,_,_,i,d in items[:k])
    edge=items[k-1][0] if k else None
    return selected,dict(ranked_hours=len(stamps),budget=k,within_hour_direction_ties=ties,
        boundary_tied_selected=sum(x[0]==edge for x in items[:k]),boundary_tied_unselected=sum(x[0]==edge for x in items[k:]))


def mean(x,n):
    return x/n if n else None


def west_loss(m):
    return np.column_stack((-np.log1p(-m),-np.log(m)))


def west_score(loss,y,mask):
    known=(y>=0)&mask;n=int(known.sum());v=core.total(loss[np.flatnonzero(known),y[known]])
    allowed=np.stack((y!=1,y!=0),axis=1)
    lo,hi=core.extrema(loss,allowed)
    byclass={}
    for value,name in ((0,"quiet"),(1,"busy")):
        ix=mask&(y==value);amount=core.total(loss[ix,value]);count=int(ix.sum())
        byclass[name]=dict(n=count,nats=amount if count else None,additive_nats=amount,nats_per_valid=mean(amount,count))
    return dict(intended=int(mask.sum()),valid=n,missing=int(mask.sum())-n,observed_nats=v if n else None,
                additive_nats=v,nats_per_valid=mean(v,n),lower_nats=core.total(lo[mask]),upper_nats=core.total(hi[mask]),by_class=byclass)


def joint_score(values,ok,full,z):
    lo,hi=core.extrema(values,ok);ix=np.flatnonzero(full);v=core.total(values[ix,z[full]])
    return dict(complete=len(ix),observed_nats=v if len(ix) else None,additive_nats=v,nats_per_complete=mean(v,len(ix)),
                lower_nats=core.total(lo),upper_nats=core.total(hi))


def compare(first,second,y,mask,slots,other):
    q,m=first;r,h=second
    ok,full,z=core.disposition(y);ix=np.ones(len(y),dtype=bool);west=west_loss(h)-west_loss(m)
    w= y[:,0]>=0;west_state=np.where(w,y[:,0],0)
    plans={}
    for s in DESIGNS:
        v=core.paired_schedule(slots[s],other[s],ok,w if s=="west" else full,west_state if s=="west" else z,HIT[s],with_directions=False)
        v["observed_valid_selected_union"]=v.pop("complete_selected_union")
        v["has_observed_valid_selected_union"]=v.pop("has_complete_selected_union")
        v["additive_observed_hit_gain"]=v.pop("observed_complete_hit_difference")
        v["observed_hit_gain"]=v.pop("observed_hit_difference");plans[s]=v
        # Optimize each direction separately on shared physical states.
        v["by_direction"]={}
        for d,name in enumerate(DIRECTIONS):
            a=np.where(slots[s]==d,d,2);b=np.where(other[s]==d,d,2);delta=HIT[s][a]-HIT[s][b]
            lo,hi=core.extrema(delta,ok);known=w if s=="west" else full;state=west_state if s=="west" else z
            active=(a!=2)|(b!=2);valid=active&known
            val=int(delta[np.flatnonzero(valid),state[valid]].sum())
            v["by_direction"][name]=dict(shared=int(((a<2)&(b<2)).sum()),first_only=int(((a<2)&(b==2)).sum()),
                second_only=int(((a==2)&(b<2)).sum()),observed_targets=int(valid.sum()),observed_hits_gain=val if valid.any() else None,
                additive_observed_gain=val,lower=int(lo.sum()),upper=int(hi.sum()))
    return dict(west={s:west_score(west,y[:,0],i) for s,i in zip(TARGETS,(mask,ix,~mask))},
          joint=joint_score(np.log(q)-np.log(r),ok,full,z),schedules=plans,
          changed_west=int((m!=h).sum()),materially_changed_west=int((abs(m-h)>1.e-12).sum()),
          changed_joint=int(np.any(q!=r,axis=1).sum()))


def single(q,m,y,mask,slots):
    ok,full,z=core.disposition(y);all_=np.ones(len(y),dtype=bool);loss=west_loss(m);plans={}
    for s in DESIGNS:
        sel=slots[s];hit=HIT[s][sel];lo,hi=core.extrema(hit,ok)
        known=(y[:,0]>=0) if s=="west" else full;state=np.where(y[:,0]>=0,y[:,0],0) if s=="west" else z
        def summarize(pick):
            valid=pick&known;ix=np.flatnonzero(valid);n=len(ix);v=int(hit[ix,state[valid]].sum())
            dest=np.flatnonzero(pick);exp=m[dest] if s=="west" else q[dest,1+sel[dest]]
            return dict(shifts=int(pick.sum()),valid_shifts=n,partial_or_unknown=int(pick.sum())-n,observed_hits=v if n else None,
                        additive_observed_hits=v,hit_rate=mean(v,n),identified_hits=int(lo[pick].sum()),possible_hits=int(hi[pick].sum()),
                        unresolved=int((pick&(lo!=hi)).sum()),expected_hits=core.total(exp))
        plans[s]=dict(all=summarize(sel<2),by_direction={name:summarize(sel==d) for d,name in enumerate(DIRECTIONS)})
    return dict(west={s:west_score(loss,y[:,0],i) for s,i in zip(TARGETS,(mask,all_,~mask))},joint=joint_score(-np.log(q),ok,full,z),schedules=plans)


@dataclass
class Panel:
    month:str
    issue:str
    stamps:tuple
    q:dict
    m:dict


def read_panels(path):
    p={(s,c):{} for s in SCENARIOS for c in CLOCKS}
    with gzip.open(path,"rt",newline="") as f:
        reader=csv.DictReader(f)
        header=set(reader.fieldnames)
        keys={"scenario","clock","phase","block","month","issue_time","timestamp","cell",*(f"p_{a}_{z}" for a in ARMS for z in STATES)}
        exact={f"m_{a}" for a in ARMS}
        if header!=keys|exact:raise ValueError("unexpected label-free issue columns")
        for (s,c,m),rr in groupby((v for v in reader if v["phase"]=="scored"),lambda v:(v["scenario"],v["clock"],v["month"])):
            rows=list(rr)
            if m in p[s,c] or any(int(v["block"])!=48+MONTHS.index(m) for v in rows):raise ValueError("duplicate or invalid original issue")
            st=tuple(v["timestamp"] for v in rows);issue=rows[0]["issue_time"]
            if any(v["issue_time"]!=issue or v["timestamp"][:7]!=m for v in rows) or len(set(st))!=len(st):raise ValueError("invalid issue chronology")
            q={a:np.asarray([[float(v[f"p_{a}_{z}"]) for z in STATES] for v in rows]) for a in ARMS}
            west={a:np.asarray([float(v["m_"+a]) for v in rows]) for a in ARMS}
            for a in ARMS:
                if not (np.all((q[a]>0)&(q[a]<1)) and np.all(abs(q[a].sum(axis=1)-1)<2e-13) and np.all((west[a]>0)&(west[a]<1))
                        and np.all(abs(west[a]-q[a][:,1]-q[a][:,3])<2e-13)):raise ValueError("invalid joint or inconsistent west scalar")
            p[s,c][m]=Panel(m,issue,st,q,west)
    ref=p["permanent","delayed"]
    for panels in p.values():
        if tuple(panels)!=MONTHS or any(v.stamps!=ref[m].stamps or v.issue!=ref[m].issue for m,v in panels.items()):raise ValueError("issue axes differ")
    return p,"m_<arm>"


def evaluate_group(y,mask,q,m,slots):
    g=dict(intended=len(y),complete=int(np.all(y>=0,axis=1).sum()),by_state={s:int(np.all(y==z,axis=1).sum()) for s,z in zip(STATES,KNOWN)},
           arms={},comparisons={})
    for a in ARMS:
        side={k:slots[k,a] for k in DESIGNS};g["arms"][a]=single(q[a],m[a],y,mask,side)
    for a,b in combinations(ARMS,2):
        g["comparisons"][a+"_vs_"+b]=compare((q[a],m[a]),(q[b],m[b]),y,mask,{k:slots[k,a] for k in DESIGNS},{k:slots[k,b] for k in DESIGNS})
    return g
