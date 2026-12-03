"""Score original Elliott Bay hourly joint forecasts and three one-direction shift designs."""
import argparse
import csv
from dataclasses import dataclass
from datetime import datetime
import gzip
import hashlib
import io
from itertools import combinations,groupby
import json
import math
from pathlib import Path
from statistics import median
from time import perf_counter_ns
import tracemalloc

import numpy as np


HERE=Path(__file__).resolve().parent
ARMS=("grow","root","marg_grow","marg_root","base","warm_root","warm_tree","topology","immediate","bank","month","pooled","product")
CLOCKS=("delayed","prompt")
STATES=("00","10","01","11")
DIRECTIONS=("northbound","southbound")
CARDINAL=("north","south")
DESIGNS=("exclusive","fixed_base_hours","marginal")
LOSSES=("joint","marginal","conditional")
LABELS=np.asarray([[0,0],[1,0],[0,1],[1,1]])
# Direction codes 0/1 use north/south; code 2 is an unselected hour.
HIT_EXCLUSIVE=np.asarray([[0,1,0,0],[0,0,1,0],[0,0,0,0]],dtype=np.int8)
HIT_MARGINAL=np.asarray([[0,1,0,1],[0,0,1,1],[0,0,0,0]],dtype=np.int8)
PREFIX="BGT-R15-allocation-v1|"


def integer(x):
    return int(np.count_nonzero(x))


def total(values):
    return math.fsum(map(float,values))


def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()


def write_once(path,data):
    if path.exists():
        if path.read_bytes()!=data:raise ValueError("existing numerical output differs: "+path.name)
    else:path.write_bytes(data)


def packed(rows,fields):
    out=io.BytesIO()
    with gzip.GzipFile(fileobj=out,mode="wb",filename="",mtime=0) as gz:
        with io.TextIOWrapper(gz,encoding="utf-8",newline="") as f:
            w=csv.DictWriter(f,fieldnames=fields,lineterminator="\n");w.writeheader();w.writerows(rows)
    return out.getvalue()


@dataclass(frozen=True)
class Panel:
    month:str
    issue:str
    stamps:tuple
    labels:np.ndarray
    p:dict


def try_label(r,field):
    if r[field] not in ("0","1",""):raise ValueError(f"invalid binary/missing {field}")
    return -1 if r[field]=="" else int(r[field])


def parse(rows):
    if not rows:raise ValueError("empty grid")
    first=rows[0];m=first["month"];issue=first["issue_time"]
    stamps=tuple(r["timestamp"] for r in rows)
    dt=[datetime.fromisoformat(t) for t in stamps];original=datetime.fromisoformat(issue)
    if (original.tzinfo is None or any(d.tzinfo is None or d<original for d in dt)
        or any(t[:7]!=m for t in stamps) or any(a>=b for a,b in zip(dt,dt[1:]))
        or any(r["month"]!=m or r["issue_time"]!=issue for r in rows)):raise ValueError("hour chronology or issue mismatch")
    labels=np.asarray([(try_label(r,"y_north"),try_label(r,"y_south")) for r in rows],dtype=np.int8)
    p={a:np.asarray([[float(r[f"p_{a}_{s}"]) for s in STATES] for r in rows]) for a in ARMS}
    if not all(np.all((v>0)&(v<1)) and np.all(abs(v.sum(axis=1)-1.)<=2e-14) for v in p.values()):
        raise ValueError("invalid joint probability")
    return Panel(m,issue,stamps,labels,p)


def load(path):
    panels={c:{} for c in CLOCKS}
    with gzip.open(path,"rt",newline="") as f:
        scored=(r for r in csv.DictReader(f) if r["phase"]=="scored")
        for (c,m),rows in groupby(scored,key=lambda z:(z["clock"],z["month"])):
            if m in panels[c]:raise ValueError("duplicate or nonconsecutive month")
            panels[c][m]=parse(list(rows))
    if not panels["delayed"] or tuple(panels["delayed"])!=tuple(panels["prompt"]):raise ValueError("clock panels differ")
    if list(panels["delayed"])!=sorted(panels["delayed"]):raise ValueError("unordered months")
    for m,x in panels["delayed"].items():
        y=panels["prompt"][m]
        if x.issue!=y.issue or x.stamps!=y.stamps or not np.array_equal(x.labels,y.labels):raise ValueError("mismatched physical targets")
    return panels


def tie_keys(stamps):
    return tuple(tuple(hashlib.sha256((PREFIX+t+"|"+d).encode()).digest() for d in CARDINAL) for t in stamps)


def ordering(p,stamps,hashes,design,budget,base_hours=None):
    if budget<0 or budget>len(stamps):raise ValueError("infeasible budget")
    if design not in DESIGNS:raise ValueError("invalid shift design")
    fixed=design=="fixed_base_hours"
    if fixed and (base_hours is None or len(base_hours)!=budget or len(set(base_hours))!=budget):raise ValueError("wrong fixed-hour budget")
    times=base_hours if fixed else range(len(stamps))
    candidates=[];ties=0
    for i in times:
        # For marginal schedules the addition stays in binary64 before comparison and ranking.
        north,south=p[i,1],p[i,2]
        if design=="marginal":north+=p[i,3];south+=p[i,3]
        if north==south:
            ties+=1
            d=0 if (hashes[i][0],DIRECTIONS[0])<(hashes[i][1],DIRECTIONS[1]) else 1
        else:d=int(south>north)
        value=float(north if d==0 else south)
        candidates.append((-value,hashes[i][d],stamps[i],DIRECTIONS[d],i,d))
    candidates.sort()
    chosen=tuple((i,direction,-score) for score,_,_,_,i,direction in candidates[:budget])
    boundary=None if not budget else candidates[budget-1][0]
    boundary_in=sum(v[0]==boundary for v in candidates[:budget])
    boundary_out=sum(v[0]==boundary for v in candidates[budget:])
    return chosen,dict(scanned_hours=len(times),direction_ties=ties,sorted_hours=len(candidates),budget=budget,
                      score_tie_selected_at_boundary=boundary_in,score_tie_unselected_at_boundary=boundary_out,
                      crosses_boundary_tie=bool(boundary_in and boundary_out))


def timed(f,args,trace):
    if trace:
        before=tracemalloc.get_traced_memory()[0];tracemalloc.reset_peak()
    start=perf_counter_ns();v=f(*args);elapsed=perf_counter_ns()-start
    above=temporary=0
    if trace:
        after,peak=tracemalloc.get_traced_memory();above=max(0,peak-before);temporary=max(0,peak-max(before,after))
    return v,elapsed,above,temporary


def allocate(panels):
    plans={c:{} for c in CLOCKS};cost={c:{} for c in CLOCKS};ties=[]
    for clock in CLOCKS:
        names=["tie_keys",*(a+"/"+mode for a in ARMS for mode in DESIGNS)]
        times={k:[] for k in names};peaks={k:[0,0] for k in names}
        for rep in range(4):
            trace=rep==3
            if trace:tracemalloc.start()
            sums=dict.fromkeys(names,0)
            def call(key,f,*args):
                v,ns,above,temp=timed(f,args,trace);sums[key]+=ns
                peaks[key]=[max(x,y) for x,y in zip(peaks[key],(above,temp))]
                return v
            try:
                for m,panel in panels[clock].items():
                    hashes=call("tie_keys",tie_keys,panel.stamps);k=len(hashes)//10
                    plan={}
                    order=ARMS[rep:]+ARMS[:rep]
                    for design in DESIGNS:
                        base_hours=tuple(i for i,_,_ in plan["exclusive","base"]) if design=="fixed_base_hours" else None
                        for a in order:
                            rows,diag=call(a+"/"+design,ordering,panel.p[a],panel.stamps,hashes,design,k,base_hours)
                            plan[design,a]=rows
                            if not rep:ties.append(dict(clock=clock,month=m,arm=a,design=design,intended_hours=len(hashes),**diag))
                    if not rep:plans[clock][m]=plan
                    elif plans[clock][m]!=plan:raise ValueError("different schedules between repeated passes")
                if not trace:
                    for name in names:times[name].append(sums[name])
            finally:
                if trace:tracemalloc.stop()
        for name,sample in times.items():
            cost[clock][name]=dict(pass_ns=sample,median_ns=median(sample),calls=len(panels[clock]),
                  traced_peak_above_entry=peaks[name][0],traced_temporary=peaks[name][1])
    return plans,cost,ties


def feasible(labels):
    mask=np.all((labels[:,None,:]<0)|(labels[:,None,:]==LABELS[None,:,:]),axis=2)
    if not np.all(mask.any(axis=1)):raise ValueError("hour with no feasible state")
    return mask


def extrema(x,ok):
    return np.min(np.where(ok,x,np.inf),axis=1),np.max(np.where(ok,x,-np.inf),axis=1)


def loss_vectors(p):
    # Four-state order 00,10,01,11. Complete concordant states carry zero conditional loss.
    joint=-np.log(p)
    n=p[:,1]+p[:,3];s=p[:,2]+p[:,3]
    l_n=np.where(LABELS[:,0][None,:],-np.log(n[:,None]),-np.log1p(-n[:,None]))
    l_s=np.where(LABELS[:,1][None,:],-np.log(s[:,None]),-np.log1p(-s[:,None]))
    conditional=np.zeros_like(p)
    den=p[:,1]+p[:,2]
    conditional[:,1]=-np.log(p[:,1]/den);conditional[:,2]=-np.log(p[:,2]/den)
    return {"joint":joint,"marginal":.5*(l_n+l_s),"conditional":conditional}


def rate(amount,n):
    return amount/n if n else None


def component(mask,complete,state,delta,lo,hi):
    known=mask&complete
    return dict(hours=integer(mask),complete=integer(known),observed_sum=total(delta[np.flatnonzero(known),state[known]]),
                lower=total(lo[mask]),upper=total(hi[mask]))


def paired_schedule(first,second,ok,complete,state,hit,with_directions=True):
    delta=hit[first]-hit[second];lo,hi=extrema(delta,ok)
    both=(first<2)&(second<2);same=both&(first==second);opposite=both&(first!=second)
    only_a=(first<2)&(second==2);only_b=(second<2)&(first==2)
    parts={k:component(mask,complete,state,delta,lo,hi) for k,mask in (("same_slot",same),("opposite_shared_hour",opposite),
           ("first_only_hour",only_a),("second_only_hour",only_b))}
    known=int(sum(v["observed_sum"] for v in parts.values()))
    rec=dict(shared_slot=integer(same),shared_hour=integer(both),opposite_on_shared=integer(opposite),
             first_only_hours=integer(only_a),second_only_hours=integer(only_b),complete_selected_union=integer((both|only_a|only_b)&complete),
             observed_complete_hit_difference=known,lower=int(lo.sum()),upper=int(hi.sum()),parts=parts)
    rec["has_complete_selected_union"]=bool(rec["complete_selected_union"])
    rec["observed_hit_difference"]=known if rec["has_complete_selected_union"] else None
    if with_directions:
        dirs={}
        for d,side in enumerate(DIRECTIONS):
            da=np.where(first==d,first,2);db=np.where(second==d,second,2);x=hit[da]-hit[db]
            low,high=extrema(x,ok)
            dirs[side]=dict(complete_hit_difference=int(x[np.flatnonzero(complete),state[complete]].sum()),lower=int(low.sum()),upper=int(high.sum()),
                            shared_slot=integer((da<2)&(db<2)),first_only_slot=integer((da<2)&(db==2)),second_only_slot=integer((db<2)&(da==2)))
        rec["by_direction"]=dirs
    assert rec["lower"]==sum(v["lower"] for v in parts.values()) and rec["upper"]==sum(v["upper"] for v in parts.values())
    return rec


def single_plan(selection,p,ok,complete,state,design):
    picked=selection<2;hit=HIT_MARGINAL if design=="marginal" else HIT_EXCLUSIVE
    indicators=hit[selection];lo,hi=extrema(indicators,ok)
    def summarize(mask):
        ix=np.flatnonzero(mask);sel=selection[ix]
        known=ix[complete[ix]];sk=selection[known];z=state[known]
        expected=p[ix,1+sel]+(p[ix,3] if design=="marginal" else 0.)
        return dict(shifts=len(ix),complete_shifts=len(known),incomplete_shifts=len(ix)-len(known),complete_hits=int(hit[sk,z].sum()),
                    identified_hits=int(lo[mask].sum()),identified_zero=integer(mask&(hi==0)),unresolved=integer(mask&(lo!=hi)),
                    possible_hits_upper=int(hi[mask].sum()),predicted_hits=total(expected),both_quiet=integer(z==0),both_busy=integer(z==3),
                    selected_direction_only=integer(z==1+sk),missed_opposite_only=integer(z==2-sk))
    return {"all":summarize(picked),"by_direction":{name:summarize(selection==d) for d,name in enumerate(DIRECTIONS)}}


def disposition(labels):
    ok=feasible(labels);complete=np.all(labels>=0,axis=1)
    state=np.where(complete,labels[:,0]+2*labels[:,1],0)
    return ok,complete,state


def evaluate(labels,p,slots,months):
    ok,complete,state=disposition(labels);nc=integer(complete);rows=np.flatnonzero(complete)
    discord=complete&((state==1)|(state==2));nd=integer(discord);hours=len(labels)
    coverage=dict(intended_hours=hours,has_complete_pairs=bool(nc),has_complete_discordance=bool(nd),complete_pairs=nc,missing_either=hours-nc,complete_discordant=nd,
        north_only_observed=integer((labels[:,0]>=0)&(labels[:,1]<0)),south_only_observed=integer((labels[:,0]<0)&(labels[:,1]>=0)),
        neither_observed=integer(np.all(labels<0,axis=1)),complete_state_counts={k:integer(complete&(state==i)) for i,k in enumerate(STATES)})
    ceilings=[]
    for m in sorted(set(months)):
        mask=months==m;k=integer(mask)//10
        if any(integer(sel[mask]<2)!=k for sel in slots.values()):raise ValueError("incorrect within-month budget")
        must=~(ok[:,0]|ok[:,3]);can=ok[:,1]|ok[:,2]
        ceilings.append((k,min(k,integer(mask&discord)),min(k,integer(mask&must)),min(k,integer(mask&can))))
    coverage.update(budget=sum(x[0] for x in ceilings),hindsight_complete_exclusive_hits=sum(x[1] for x in ceilings),
        hindsight_full_exclusive_lower=sum(x[2] for x in ceilings),hindsight_full_exclusive_upper=sum(x[3] for x in ceilings))
    by_arm={};comparisons={};loss={a:loss_vectors(p[a]) for a in ARMS}
    for a in ARMS:
        forecast=p[a];ls={}
        for name,mat in loss[a].items():
            v=total(mat[rows,state[complete]]);lo,hi=extrema(mat,ok)
            ls[name]=dict(complete_total_nats=v if nc else None,sum_complete_nats=v,full_lower_nats=total(lo),full_upper_nats=total(hi),
                          nats_per_complete_pair=rate(v,nc),complete_nats_per_intended_hour=rate(v,hours),
                          nats_per_discordant_pair=rate(v,nd) if name=="conditional" else None)
        direction={}
        for d,side in enumerate(DIRECTIONS):
            busy=forecast[:,1+d]+forecast[:,3];y=labels[:,d];valid=y>=0;partial=valid&~complete
            vals=np.where(y==1,-np.log(busy),-np.log1p(-busy))
            direction[side]=dict(available_labels=integer(valid),partial_only_labels=integer(partial),complete_labels=nc,
                positives_available=integer(y==1),positives_partial=integer(partial&(y==1)),positives_complete=integer(complete&(y==1)),
                available_loss_nats=total(vals[valid]) if np.any(valid) else None,partial_loss_nats=total(vals[partial]) if np.any(partial) else None,
                complete_direction_loss_nats=total(vals[complete]) if nc else None,nats_per_available=rate(total(vals[valid]),integer(valid)))
        by_arm[a]=dict(loss=ls,direct_marginals=direction,schedules={s:single_plan(slots[s,a],forecast,ok,complete,state,s) for s in DESIGNS})
    for a,b in combinations(ARMS,2):
        ls={}
        for name in LOSSES:
            x=loss[a][name]-loss[b][name];v=total(x[rows,state[complete]])
            lo,hi=extrema(x,ok)
            ls[name]=dict(observed_nats=v if nc else None,sum_complete_delta_nats=v,lower_nats=total(lo),upper_nats=total(hi),
                     nats_per_complete_pair=rate(v,nc),complete_nats_per_intended_hour=rate(v,hours),
                     nats_per_discordant_pair=rate(v,nd) if name=="conditional" else None)
        decision={s:paired_schedule(slots[s,a],slots[s,b],ok,complete,state,HIT_MARGINAL if s=="marginal" else HIT_EXCLUSIVE) for s in DESIGNS}
        comparisons[a+"_minus_"+b]=dict(loss=ls,schedules=decision,joint_forecasts_differ=integer(np.any(p[a]!=p[b],axis=1)),
            joint_material_differences=integer(np.max(np.abs(p[a]-p[b]),axis=1)>1.e-12))
    return dict(**coverage,arms=by_arm,comparisons=comparisons)


SLOT_FIELDS=("clock","month","issue_time","design","arm","rank","timestamp","direction","objective_p","tie_sha256",
             "y_north","y_south","feasible_states","complete","hit_if_identified","complete_hit","hit_lower","hit_upper")
WIT_FIELDS=("clock","month","timestamp","quantity","y_north","y_south","feasible_states","first_choice","second_choice",
            "min_state","min_delta","max_state","max_delta")


def clock_results(panels,plans,c):
    periods=[];labels=[];probs={a:[] for a in ARMS};slots={(s,a):[] for s in DESIGNS for a in ARMS};selected=[];witness=[]
    for m,panel in panels.items():
        y=panel.labels;n=len(y);periods.extend([m]*n);labels.append(y)
        ok,complete,state=disposition(y);hashes=tie_keys(panel.stamps)
        feasible_names=["|".join(s for s,yes in zip(STATES,mask) if yes) for mask in ok]
        for a in ARMS:probs[a].append(panel.p[a])
        for (s,a),chosen in plans[m].items():
            sel=np.full(n,2,dtype=np.int8);hit=HIT_MARGINAL if s=="marginal" else HIT_EXCLUSIVE
            for rank,(i,d,prob) in enumerate(chosen,1):
                if sel[i]!=2:raise ValueError("same physical hour scheduled twice")
                sel[i]=d;values=hit[d][ok[i]];lo,hi=int(values.min()),int(values.max())
                selected.append(dict(clock=c,month=m,issue_time=panel.issue,design=s,arm=a,rank=rank,timestamp=panel.stamps[i],
                    direction=DIRECTIONS[d],objective_p=prob,tie_sha256=hashes[i][d].hex(),y_north=int(y[i,0]) if y[i,0]>=0 else "",
                    y_south=int(y[i,1]) if y[i,1]>=0 else "",feasible_states=feasible_names[i],complete=bool(complete[i]),
                    hit_if_identified=lo if lo==hi else "",complete_hit=lo if complete[i] else "",hit_lower=lo,hit_upper=hi))
            slots[s,a].append(sel)
        # Verify every fixed-hour design holds the base hours constant.
        base_mask=slots["exclusive","base"][-1]<2
        assert all(np.array_equal(slots["fixed_base_hours",a][-1]<2,base_mask) for a in ARMS)
        p=panel.p;loss_g=loss_vectors(p["grow"]);loss_r=loss_vectors(p["root"])
        for kind,name in [*(("schedule",s) for s in DESIGNS),*(("loss",s) for s in LOSSES)]:
            if kind=="schedule":
                hit=HIT_MARGINAL if name=="marginal" else HIT_EXCLUSIVE
                g,r=slots[name,"grow"][-1],slots[name,"root"][-1]
                x=hit[g]-hit[r]
            else:x=loss_g[name]-loss_r[name]
            for i in np.flatnonzero(~complete):
                legal=np.flatnonzero(ok[i]);lo=int(legal[np.argmin(x[i,legal])]);hi=int(legal[np.argmax(x[i,legal])])
                witness.append(dict(clock=c,month=m,timestamp=panel.stamps[i],quantity=kind+"_"+name,y_north=int(y[i,0]) if y[i,0]>=0 else "",
                    y_south=int(y[i,1]) if y[i,1]>=0 else "",feasible_states=feasible_names[i],
                    first_choice=DIRECTIONS[g[i]] if kind=="schedule" and g[i]<2 else "",second_choice=DIRECTIONS[r[i]] if kind=="schedule" and r[i]<2 else "",
                    min_state=STATES[lo],min_delta=float(x[i,lo]),max_state=STATES[hi],max_delta=float(x[i,hi])))
    periods=np.asarray(periods);y=np.concatenate(labels);p={a:np.concatenate(v) for a,v in probs.items()};choices={k:np.concatenate(v) for k,v in slots.items()}
    def group(mask):
        return evaluate(y[mask],{a:v[mask] for a,v in p.items()},{k:v[mask] for k,v in choices.items()},periods[mask])
    all_=group(np.ones(len(y),dtype=bool))
    monthly={m:group(periods==m) for m in panels}
    years={s:group(np.char.startswith(periods,s)) for s in sorted({m[:4] for m in panels})}
    for breakdown in (monthly,years):
        assert all_[ "budget"]==sum(z["budget"] for z in breakdown.values())
        for k,v in all_["comparisons"].items():
            for s in DESIGNS:
                for f in ("observed_complete_hit_difference","lower","upper"):
                    assert v["schedules"][s][f]==sum(z["comparisons"][k]["schedules"][s][f] for z in breakdown.values())
            for s in LOSSES:
                for f in ("sum_complete_delta_nats","lower_nats","upper_nats"):
                    assert math.isclose(v["loss"][s][f],total(z["comparisons"][k]["loss"][s][f] for z in breakdown.values()),abs_tol=1e-8)
    return dict(all=all_,years=years,months=monthly),selected,witness


def run(directory):
    path=directory/"panels.csv.gz";panels=load(path);plans,cost,ties=allocate(panels)
    r=dict(arms=ARMS,designs=DESIGNS,losses=LOSSES,primary="grow_minus_root",primary_design="exclusive",state_order=STATES,clocks={},
           original_panel_sha256=sha(path),protocol_sha256=sha(HERE/"OUTCOMES_PROTOCOL.md"))
    rows=[];wit=[]
    for c in CLOCKS:
        g,s,w=clock_results(panels[c],plans[c],c);r["clocks"][c]=g;rows.extend(s);wit.extend(w)
    for name,vals,fields in (("schedule.csv.gz",rows,SLOT_FIELDS),("bounds_witness.csv.gz",wit,WIT_FIELDS),("schedule_ties.csv.gz",ties,tuple(ties[0]))):
        data=packed(vals,fields);r[name]=dict(rows=len(vals),sha256=hashlib.sha256(data).hexdigest());write_once(directory/name,data)
    write_once(directory/"results.json",(json.dumps(r,indent=1,allow_nan=False)+"\n").encode())
    t=directory/"schedule_costs.json"
    if not t.exists():write_once(t,(json.dumps(dict(panel_sha256=r["original_panel_sha256"],clocks=cost,
        scope="Three repeated native timing passes and one separate allocation trace per design. Shared direction/time hashes are priced separately. Fixed-hour schedules consume the shared base exclusive hour set. Label access and serialization excluded."),indent=1)+"\n").encode())
    elif json.loads(t.read_bytes())["panel_sha256"]!=r["original_panel_sha256"]:raise ValueError("schedule timings reference different input")
    return r


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--directory",type=Path,default=HERE)
    run(parser.parse_args().directory)
