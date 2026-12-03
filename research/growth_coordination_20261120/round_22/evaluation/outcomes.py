"""Registered northbound audit, physical-hour schedules and shared-state bounds."""
import argparse
import csv
from dataclasses import dataclass
from datetime import datetime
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
spec=importlib.util.spec_from_file_location("r22_physical_hour",CORE)
core=importlib.util.module_from_spec(spec);sys.modules[spec.name]=core;spec.loader.exec_module(core)
ARMS=("guarded","unguarded","guarded_no_fallback","unguarded_no_fallback","previous","root","immediate","warm_root","warm_tree","topology","bank","base","pooled","month","rolling")
SCENARIOS=("permanent",);CLOCKS=("delayed","prompt");DESIGNS=("north","exclusive")
DIRECTIONS=("northbound","southbound");STATES=("00","10","01","11");TARGETS=("withheld","all","nonwithheld")
MONTHS=tuple(f"{y}-{m:02d}" for y in range(2017,2021) for m in range(1,13))
KNOWN=np.array([[0,0],[1,0],[0,1],[1,1]],np.int8)
NORTH_HIT=np.array([[0,1,0,1],[0,0,0,0],[0,0,0,0]],np.int8)
HIT={"north":NORTH_HIT,"exclusive":core.HIT_EXCLUSIVE}
PREFIX="BGT-R15-allocation-v1|"


def audit_day(stamp):
    return hashlib.sha256(("R22-north-audit|"+stamp[:10]).encode()).digest()[0]<64


def hashes(stamps):
    return [tuple(hashlib.sha256((PREFIX+t+"|"+d).encode()).digest() for d in ("north","south")) for t in stamps]


def rank(q,m,stamps,keys,design):
    k=len(stamps)//10;items=[];ties=0
    for i,t in enumerate(stamps):
        if design=="north":d=0;p=m[i]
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


def north_loss(m):
    return np.column_stack((-np.log1p(-m),-np.log(m)))


def north_score(loss,y,mask):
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
    ok,full,z=core.disposition(y);ix=np.ones(len(y),dtype=bool);north=north_loss(h)-north_loss(m)
    w= y[:,0]>=0;north_state=np.where(w,y[:,0],0)
    plans={}
    for s in DESIGNS:
        v=core.paired_schedule(slots[s],other[s],ok,w if s=="north" else full,north_state if s=="north" else z,HIT[s],with_directions=False)
        v["observed_valid_selected_union"]=v.pop("complete_selected_union")
        v["has_observed_valid_selected_union"]=v.pop("has_complete_selected_union")
        v["additive_observed_hit_gain"]=v.pop("observed_complete_hit_difference")
        v["observed_hit_gain"]=v.pop("observed_hit_difference");plans[s]=v
        # Optimize each direction separately on shared physical states.
        v["by_direction"]={}
        for d,name in enumerate(DIRECTIONS):
            a=np.where(slots[s]==d,d,2);b=np.where(other[s]==d,d,2);delta=HIT[s][a]-HIT[s][b]
            lo,hi=core.extrema(delta,ok);known=w if s=="north" else full;state=north_state if s=="north" else z
            active=(a!=2)|(b!=2);valid=active&known
            val=int(delta[np.flatnonzero(valid),state[valid]].sum())
            v["by_direction"][name]=dict(shared=int(((a<2)&(b<2)).sum()),first_only=int(((a<2)&(b==2)).sum()),
                second_only=int(((a==2)&(b<2)).sum()),observed_targets=int(valid.sum()),observed_hits_gain=val if valid.any() else None,
                additive_observed_gain=val,lower=int(lo.sum()),upper=int(hi.sum()))
    return dict(north={s:north_score(north,y[:,0],i) for s,i in zip(TARGETS,(mask,ix,~mask))},
          joint=joint_score(np.log(q)-np.log(r),ok,full,z),schedules=plans,
          changed_north=int((m!=h).sum()),materially_changed_north=int((abs(m-h)>1.e-12).sum()),
          changed_joint=int(np.any(q!=r,axis=1).sum()))


def single(q,m,y,mask,slots):
    ok,full,z=core.disposition(y);all_=np.ones(len(y),dtype=bool);loss=north_loss(m);plans={}
    for s in DESIGNS:
        sel=slots[s];hit=HIT[s][sel];lo,hi=core.extrema(hit,ok)
        known=(y[:,0]>=0) if s=="north" else full;state=np.where(y[:,0]>=0,y[:,0],0) if s=="north" else z
        def summarize(pick):
            valid=pick&known;ix=np.flatnonzero(valid);n=len(ix);v=int(hit[ix,state[valid]].sum())
            dest=np.flatnonzero(pick);exp=m[dest] if s=="north" else q[dest,1+sel[dest]]
            return dict(shifts=int(pick.sum()),valid_shifts=n,partial_or_unknown=int(pick.sum())-n,observed_hits=v if n else None,
                        additive_observed_hits=v,hit_rate=mean(v,n),identified_hits=int(lo[pick].sum()),possible_hits=int(hi[pick].sum()),
                        identified_zero=int((pick&(hi==0)).sum()),unresolved=int((pick&(lo!=hi)).sum()),expected_hits=core.total(exp))
        plans[s]=dict(all=summarize(sel<2),by_direction={name:summarize(sel==d) for d,name in enumerate(DIRECTIONS)})
    return dict(north={s:north_score(loss,y[:,0],i) for s,i in zip(TARGETS,(mask,all_,~mask))},joint=joint_score(-np.log(q),ok,full,z),schedules=plans)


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
            if m in p[s,c] or any(int(v["block"])!=36+MONTHS.index(m) for v in rows):raise ValueError("duplicate or invalid original issue")
            st=tuple(v["timestamp"] for v in rows);issue=rows[0]["issue_time"]
            if any(v["issue_time"]!=issue or v["timestamp"][:7]!=m for v in rows) or len(set(st))!=len(st):raise ValueError("invalid issue chronology")
            ts=[datetime.fromisoformat(t) for t in st];iss=datetime.fromisoformat(issue)
            if iss.tzinfo is None or any(t.tzinfo is None or t<iss for t in ts) or any(x>=y for x,y in zip(ts,ts[1:])):raise ValueError("nonincreasing physical timestamps")
            q={a:np.asarray([[float(v[f"p_{a}_{z}"]) for z in STATES] for v in rows]) for a in ARMS}
            north={a:np.asarray([float(v["m_"+a]) for v in rows]) for a in ARMS}
            for a in ARMS:
                if not (np.all((q[a]>0)&(q[a]<1)) and np.all(abs(q[a].sum(axis=1)-1)<2e-13) and np.all((north[a]>0)&(north[a]<1))
                        and np.all(abs(north[a]-q[a][:,1]-q[a][:,3])<2e-13)):raise ValueError("invalid joint or inconsistent north scalar")
            p[s,c][m]=Panel(m,issue,st,q,north)
    ref=p["permanent","delayed"]
    for panels in p.values():
        if tuple(panels)!=MONTHS or any(v.stamps!=ref[m].stamps or v.issue!=ref[m].issue for m,v in panels.items()):raise ValueError("issue axes differ")
    return p,"m_<arm>"


def factorial(y,mask,q,m,slots):
    """Compute guard advantage with fallback minus guard advantage without, on the same admissible state."""
    guarded,unguarded,g_off,u_off=ARMS[:4]
    good,full,state=core.disposition(y);all_=np.ones(len(y),dtype=bool)
    north=(north_loss(m[unguarded])-north_loss(m[guarded]))-(north_loss(m[u_off])-north_loss(m[g_off]))
    joint=(np.log(q[guarded])-np.log(q[unguarded]))-(np.log(q[g_off])-np.log(q[u_off]))
    out=dict(north={s:north_score(north,y[:,0],v) for s,v in zip(TARGETS,(mask,all_,~mask))},
             joint=joint_score(joint,good,full,state),schedules={})
    for name in DESIGNS:
        h=HIT[name];gx,ux,gn,un=(slots[name,a] for a in (guarded,unguarded,g_off,u_off))
        delta=h[gx]-h[ux]-h[gn]+h[un];lo,hi=core.extrema(delta,good)
        used=(gx<2)|(ux<2)|(gn<2)|(un<2)
        known=used&((y[:,0]>=0) if name=="north" else full)
        st=np.maximum(y[:,0],0) if name=="north" else state
        total=int(delta[np.flatnonzero(known),st[known]].sum())
        out["schedules"][name]=dict(hours_in_union=int(used.sum()),valid_in_union=int(known.sum()),observed_hit_gain=total if np.any(known) else None,
           additive_observed_hit_gain=total,lower=int(lo.sum()),upper=int(hi.sum()))
    return out


def evaluate_group(y,mask,q,m,slots):
    g=dict(intended=len(y),complete=int(np.all(y>=0,axis=1).sum()),by_state={s:int(np.all(y==z,axis=1).sum()) for s,z in zip(STATES,KNOWN)},
           arms={},comparisons={})
    for a in ARMS:
        side={k:slots[k,a] for k in DESIGNS};g["arms"][a]=single(q[a],m[a],y,mask,side)
    joint={a:np.log(q[a]) for a in ARMS};loss={a:north_loss(m[a])[:,KNOWN[:,0]] for a in ARMS}
    for a,b in combinations(ARMS,2):
        joint_diff=joint[a]-joint[b];north_diff=loss[b]-loss[a]
        worst=float(np.max(abs(joint_diff-north_diff)))
        if worst>1e-8:raise ValueError("same-scenario issued joint and native north gains differ")
        v=g["comparisons"][a+"_vs_"+b]=compare((q[a],m[a]),(q[b],m[b]),y,mask,{k:slots[k,a] for k in DESIGNS},{k:slots[k,b] for k in DESIGNS})
        v["max_abs_joint_vs_north_state_gain_difference_nats"]=worst
    g["parent_guard_by_fallback"]=factorial(y,mask,q,m,slots)
    return g


def read_source(source,stamps):
    def read(name,assessment):
        labels=[];zero=[];reasons=[]
        with gzip.open(source/name,"rt",newline="") as f:
            rd=csv.DictReader(f);fields=["timestamp","north","south"]+(["north_reason","south_reason","north_count","south_count"] if assessment else [])
            if rd.fieldnames!=fields:raise ValueError("wrong source schema")
            for t,r in zip(stamps,(r for r in rd if r["timestamp"][:7] in MONTHS),strict=True):
                if r["timestamp"]!=t:raise ValueError("inconsistent physical hour")
                row=[core.try_label(r,s) for s in ("north","south")];labels.append(row)
                if assessment:
                    z=[]
                    for d,s in enumerate(("north","south")):
                        raw=r[s+"_count"]
                        if raw=="":
                            if row[d]!=-1:raise ValueError("absent count but known label")
                            z.append(False)
                        else:
                            n=int(raw)
                            if n<0 or row[d]!=int(n>=25):raise ValueError("count inconsistent with label")
                            z.append(n==0)
                    zero.append(z);reasons.append(tuple(r[s+"_reason"] for s in ("north","south")))
        return np.asarray(labels,dtype=np.int8),np.asarray(zero),np.asarray(reasons)
    y,zero,reasons=read("assessment.csv.gz",True);visible={}
    mask=np.array([audit_day(t) for t in stamps])
    for s in SCENARIOS:
        fb=read("feedback_"+s+".csv.gz",False)[0]
        expected=y.copy();expected[mask,0]=-1
        if s=="permanent":expected[:,1]=-1
        if not np.array_equal(fb,expected):raise ValueError("source feedback violates registered mask")
        visible[s]=fb
    return y,zero,reasons,visible,mask


def allocate(paths):
    plans={};prices={};ties=[]
    for (s,c),panels in paths.items():
        ref={};plans[s,c]=ref;keylist=["tie_keys",*(a+"/"+design for a in ARMS for design in DESIGNS)]
        durations={k:[] for k in keylist};hi={k:0 for k in keylist};scratch={k:0 for k in keylist}
        for rep in range(4):
            trace=rep==3;times=dict.fromkeys(keylist,0)
            if trace:tracemalloc.start()
            def call(k,fn,*args):
                v,elapsed,peak,temp=core.timed(fn,args,trace);times[k]+=elapsed;hi[k]=max(hi[k],peak);scratch[k]=max(scratch[k],temp);return v
            try:
                for month,p in panels.items():
                    keys=call("tie_keys",hashes,p.stamps);plan={}
                    for a in ARMS[rep:]+ARMS[:rep]:
                        for d in DESIGNS:
                            ids,stats=call(a+"/"+d,rank,p.q[a],p.m[a],p.stamps,keys,d);plan[a,d]=ids
                            if not rep:ties.append(dict(scenario=s,clock=c,month=month,arm=a,design=d,**stats))
                    if not rep:ref[month]=plan
                    elif ref[month]!=plan:raise ValueError("different ranked schedules between passes")
                if not trace:
                    for k in keylist:durations[k].append(times[k])
            finally:
                if trace:tracemalloc.stop()
        prices.setdefault(s,{})[c]={k:dict(calls=len(panels),pass_ns=durations[k],median_ns=median(durations[k]),peak_above_entry=hi[k],temporary_bytes=scratch[k]) for k in keylist}
    return plans,prices,ties


def availability(y,fb,mask,zero,reason,scenario):
    out={"audit_dates_intended_hours":int(mask.sum()),"audit_valid_north":int((mask&(y[:,0]>=0)).sum()),"by_direction":{}}
    for i,d in enumerate(DIRECTIONS):
        hidden=mask if i==0 else np.full(len(mask),scenario=="permanent")
        out["by_direction"][d]=dict(naturally_known=int((y[:,i]>=0).sum()),naturally_missing=int((y[:,i]<0).sum()),busy=int((y[:,i]==1).sum()),
             recorded_zero=int(zero[:,i].sum()),released_known=int((fb[:,i]>=0).sum()),withheld_known=int(((y[:,i]>=0)&hidden).sum()),
             suppressed_already_unknown=int(((y[:,i]<0)&hidden).sum()),reason_counts={str(k):int((reason[:,i]==k).sum()) for k in sorted(set(reason[:,i]))})
    return out


def views(months):
    yield "all",None,np.ones(len(months),dtype=bool)
    for y in dict.fromkeys(t[:4] for t in months):yield "years",y,np.char.startswith(months,y)
    for m in dict.fromkeys(months):yield "months",m,months==m


def store(obj,level,key,result):
    if key is None:obj[level]=result
    else:obj.setdefault(level,{})[key]=result


def schedule_rows(panels,plans,y,s,c):
    slots={(d,a):[] for d in DESIGNS for a in ARMS};rows=[];i0=0
    for m,p in panels.items():
        n=len(p.stamps);labels=y[i0:i0+n];i0+=n;ok,full,z=core.disposition(labels);keys=hashes(p.stamps)
        for (a,d),selected in plans[m].items():
            sel=np.full(n,2,np.int8)
            for r,(i,direction,prob) in enumerate(selected,1):
                assert sel[i]==2;sel[i]=direction;h=HIT[d][direction,ok[i]]
                valid=bool(labels[i,0]>=0 if d=="north" else full[i]);lo,hi=int(h.min()),int(h.max())
                rows.append(dict(scenario=s,clock=c,month=m,issue_time=p.issue,arm=a,design=d,rank=r,timestamp=p.stamps[i],direction=DIRECTIONS[direction],
                    objective_p=prob,tie_sha256=keys[i][direction].hex(),north=int(labels[i,0]) if labels[i,0]>=0 else "",south=int(labels[i,1]) if labels[i,1]>=0 else "",
                    north_audit_date=int(audit_day(p.stamps[i])),feasible_states="|".join(st for st,v in zip(STATES,ok[i]) if v),
                    observed_hit=lo if valid else "",identified_hit=lo if lo==hi else "",hit_lower=lo,hit_upper=hi))
            slots[d,a].append(sel)
    return {k:np.concatenate(v) for k,v in slots.items()},rows


def primary_witness(s,c,stamps,months,y,mask,q,m,sel):
    ok,full,z=core.disposition(y);north=(north_loss(m["unguarded"])-north_loss(m["guarded"]))[:,KNOWN[:,0]]
    jl=np.log(q["guarded"])-np.log(q["unguarded"]);out=[]
    for kind,x,test in (("withheld_north_loss",north,mask&(y[:,0]<0)),("all_north_loss",north,y[:,0]<0),
                ("joint_loss",jl,~full),*((s0+"_hits",HIT[s0][sel[s0,"guarded"]]-HIT[s0][sel[s0,"unguarded"]],(y[:,0]<0 if s0=="north" else ~full)) for s0 in DESIGNS)):
        for i in np.flatnonzero(test):
            legal=np.flatnonzero(ok[i]);lo=legal[np.argmin(x[i,legal])];hi=legal[np.argmax(x[i,legal])]
            out.append(dict(scenario=s,clock=c,month=months[i],timestamp=stamps[i],quantity=kind,feasible_states="|".join(STATES[j] for j in legal),
                  min_state=STATES[lo],min_gain=float(x[i,lo]),max_state=STATES[hi],max_gain=float(x[i,hi])))
    return out


def run(directory,source):
    if not (directory/"execution_receipt.json").is_file():raise ValueError("verified original execution required")
    path=directory/"panels.csv.gz";issues,method=read_panels(path)
    plans,cost,ties=allocate(issues)
    first=issues["permanent","delayed"];stamps=tuple(t for p in first.values() for t in p.stamps)
    months=np.asarray([t[:7] for t in stamps]);y,zero,reasons,visible,mask=read_source(source,stamps)
    results=dict(arms=ARMS,designs=DESIGNS,targets=TARGETS,states=STATES,north_forecast_source=method,
        primary="permanent/delayed/guarded_vs_unguarded/withheld",loss_gain="comparator loss minus candidate loss",
        hit_gain="candidate hits minus comparator hits",original_panel_sha256=core.sha(path),physical_hour_core_sha256=core.sha(CORE),protocol_sha256=core.sha(HERE/"OUTCOMES_PROTOCOL.md"),
        source_sha256={p:core.sha(source/p) for p in ("assessment.csv.gz","feedback_permanent.csv.gz")},scenarios={})
    selected=[];witness=[]
    for (s,c),panels in issues.items():
        slots,rows=schedule_rows(panels,plans[s,c],y,s,c);selected.extend(rows)
        q={a:np.concatenate([p.q[a] for p in panels.values()]) for a in ARMS};m={a:np.concatenate([p.m[a] for p in panels.values()]) for a in ARMS}
        witness.extend(primary_witness(s,c,stamps,months,y,mask,q,m,slots))
        obj=results["scenarios"].setdefault(s,{"clocks":{}})["clocks"][c]={}
        for level,key,ix in views(months):
            g=evaluate_group(y[ix],mask[ix],{a:v[ix] for a,v in q.items()},{a:v[ix] for a,v in m.items()},{k:v[ix] for k,v in slots.items()})
            g["availability"]=availability(y[ix],visible[s][ix],mask[ix],zero[ix],reasons[ix],s)
            g["budget"]=sum(len(p.stamps)//10 for t,p in panels.items() if key is None or t.startswith(key));store(obj,level,key,g)
    for name,rows,fields in (("schedule.csv.gz",selected,tuple(selected[0])),("schedule_ties.csv.gz",ties,tuple(ties[0])),
              ("bounds_witness.csv.gz",witness,("scenario","clock","month","timestamp","quantity","feasible_states","min_state","min_gain","max_state","max_gain"))):
        data=core.packed(rows,fields);core.write_once(directory/name,data);results[name]=dict(rows=len(rows),sha256=hashlib.sha256(data).hexdigest())
    core.write_once(directory/"results.json",(json.dumps(results,separators=(",",":"),allow_nan=False)+"\n").encode())
    t=directory/"schedule_costs.json"
    if not t.exists():core.write_once(t,(json.dumps(dict(original_panel_sha256=results["original_panel_sha256"],scenarios=cost),indent=1)+"\n").encode())
    elif json.loads(t.read_bytes())["original_panel_sha256"]!=results["original_panel_sha256"]:raise ValueError("pricing references different input")
    return results


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__);arg.add_argument("--directory",type=Path,default=HERE)
    arg.add_argument("--source-directory",type=Path,default=HERE/"source");args=arg.parse_args();run(args.directory,args.source_directory)
