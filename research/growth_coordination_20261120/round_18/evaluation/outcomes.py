"""Score original direction-hour forecasts and their constrained monthly observation plans."""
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

ARMS=("protect05","reference","proposal","half","empty8","base","anchor","bank","quarter","cell144","protect01","protect20","no_reinvest","bayes")
PRIMARY,REFERENCE=ARMS[:2]
CLOCKS=("delayed","prompt")
DIRECTIONS=("northbound","southbound")
HASH_CARDINAL={"northbound":"north","southbound":"south"}
THRESHOLDS=(.2,.5,.8)
PREFIX="BGT-R15-allocation-v1|"
HERE=Path(__file__).resolve().parent


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def write_once(path,data):
    if path.exists():
        if path.read_bytes()!=data:
            raise ValueError(f"existing output differs at {path.name}")
    else:
        path.write_bytes(data)


def encoded(data):
    return (json.dumps(data,allow_nan=False,indent=1)+"\n").encode()


def packed(records,fields):
    text=io.StringIO(newline="")
    writer=csv.DictWriter(text,fieldnames=fields,lineterminator="\n")
    writer.writeheader();writer.writerows(records)
    out=io.BytesIO()
    with gzip.GzipFile(fileobj=out,mode="wb",filename="",mtime=0) as w:
        w.write(text.getvalue().encode())
    return out.getvalue()


@dataclass(frozen=True)
class Panel:
    month: str
    issue: str
    stamps: tuple
    directions: tuple
    p: dict
    y: np.ndarray


def parse_panel(rows):
    month=rows[0]["month"];issue=rows[0]["issue_time"]
    stamps=tuple(r["timestamp"] for r in rows);directions=tuple(r["direction"] for r in rows)
    if (len(rows)%2 or stamps[::2]!=stamps[1::2] or len(set(stamps))!=len(rows)//2 or
        directions!=DIRECTIONS*(len(rows)//2) or any(r["issue_time"]!=issue or r["timestamp"][:7]!=month for r in rows)):
        raise ValueError("wrong issue, month or paired source direction order")
    dt=[datetime.fromisoformat(t) for t in stamps[::2]]
    issued=datetime.fromisoformat(issue)
    if any(d.tzinfo is None or d<issued for d in dt) or any(x>=y for x,y in zip(dt,dt[1:])):
        raise ValueError("original timestamp order or issue availability failed")
    p={a:np.fromiter((float(r["p_"+a]) for r in rows),dtype=float) for a in ARMS}
    if not all(np.all((v>0)&(v<1)) for v in p.values()):
        raise ValueError("invalid forecast")
    if any(r["y"] not in ("","0","1") for r in rows):
        raise ValueError("invalid outcome")
    y=np.array([-1 if r["y"]=="" else int(r["y"]) for r in rows],dtype=np.int8)
    return Panel(month,issue,stamps,directions,p,y)


def load(path):
    panels={c:{} for c in CLOCKS}
    with gzip.open(path,"rt",newline="") as f:
        rows=(r for r in csv.DictReader(f) if r["phase"]=="scored")
        for (clock,m),group in groupby(rows,key=lambda r:(r["clock"],r["month"])):
            if m in panels[clock]:raise ValueError("split or duplicate month")
            panels[clock][m]=parse_panel(list(group))
    if not panels["delayed"] or list(panels["delayed"])!=sorted(panels["prompt"]) or list(panels["prompt"])!=sorted(panels["delayed"]):
        raise ValueError("missing or unordered clock/month")
    for m,d in panels["delayed"].items():
        q=panels["prompt"][m]
        if d.stamps!=q.stamps or d.directions!=q.directions or d.issue!=q.issue or not np.array_equal(d.y,q.y):
            raise ValueError("target/issue mismatch between clocks")
    return panels


def tie_keys(stamps,directions):
    return tuple(hashlib.sha256((PREFIX+t+"|"+HASH_CARDINAL[d]).encode()).digest() for t,d in zip(stamps,directions,strict=True))


def select(p,stamps,directions,keys,budget):
    """Use only pre-issue coordinates, probabilities and deterministic tie ordering."""
    h=len(stamps)//2
    if len(stamps)!=2*h or len(p)!=len(keys) or len(p)!=len(stamps) or not 0<=budget<=h:
        raise ValueError("unpaired inputs or infeasible budget")
    candidates=[]
    for first_i in range(0,len(p),2):
        second_i=first_i+1
        first=(-p[first_i],keys[first_i],stamps[first_i],directions[first_i],first_i)
        second=(-p[second_i],keys[second_i],stamps[second_i],directions[second_i],second_i)
        candidates.append(min(first,second))
    return tuple(v[-1] for v in sorted(candidates)[:budget])


def time_call(fn,args,trace):
    if trace:
        before=tracemalloc.get_traced_memory()[0]
        tracemalloc.reset_peak()
    start=perf_counter_ns();value=fn(*args);elapsed=perf_counter_ns()-start
    peak=scratch=0
    if trace:
        after,high=tracemalloc.get_traced_memory()
        peak=max(0,high-before);scratch=max(0,high-max(before,after))
    return value,elapsed,peak,scratch


def allocations(panels):
    plans={c:{} for c in CLOCKS};records={c:{} for c in CLOCKS}
    for c in CLOCKS:
        per_arm={a:[] for a in (*ARMS,"shared_keys")};maxima={a:[0,0] for a in per_arm}
        for rep in range(4):
            traced=rep==3
            if traced:tracemalloc.start()
            try:
                ns=dict.fromkeys(per_arm,0)
                for m,panel in panels[c].items():
                    h=len(panel.stamps)//2
                    keys,t,peak,scratch=time_call(tie_keys,(panel.stamps,panel.directions),traced)
                    ns["shared_keys"]+=t
                    maxima["shared_keys"]=[max(x,y) for x,y in zip(maxima["shared_keys"],(peak,scratch))]
                    if rep==0:plans[c][m]={}
                    for a in ARMS[rep:]+ARMS[:rep]:
                        selected,t,peak,scratch=time_call(select,(panel.p[a],panel.stamps,panel.directions,keys,h//10),traced)
                        ns[a]+=t;maxima[a]=[max(x,y) for x,y in zip(maxima[a],(peak,scratch))]
                        if rep==0:plans[c][m][a]=selected
                        elif selected!=plans[c][m][a]:raise ValueError("schedule changed between passes")
                if not traced:
                    for a in per_arm:per_arm[a].append(ns[a])
            finally:
                if traced:tracemalloc.stop()
        months=len(panels[c]);hours=sum(len(z.stamps)//2 for z in panels[c].values())
        budget=sum((len(z.stamps)//2)//10 for z in panels[c].values())
        records[c]={a:dict(pass_ns=meas,median_ns=median(meas),calls=months,digests=2*hours if a=="shared_keys" else 0,
            direction_probability_rows=0 if a=="shared_keys" else 2*hours,within_hour_comparisons=0 if a=="shared_keys" else hours,
            hour_candidates_sorted=0 if a=="shared_keys" else hours,shifts=0 if a=="shared_keys" else budget,
            peak_traced_bytes_above_entry=maxima[a][0],peak_temporary_bytes_above_endpoints=maxima[a][1])
            for a,meas in per_arm.items()}
    return plans,records


def n(x):
    return int(np.count_nonzero(x))


def total(v):
    return math.fsum(map(float,v))


def schedule_contrast(first,second,y):
    left=first & ~second;right=second & ~first
    sole_a=n(left & (y<0));sole_b=n(right & (y<0))
    diff=n(left & (y==1))-n(right & (y==1))
    return dict(shared=n(first&second),shared_unknown=n(first&second&(y<0)),only_first=n(left),only_second=n(right),
        first_only_unknown=sole_a,second_only_unknown=sole_b,known_difference=diff,
        lower=diff-sole_b,upper=diff+sole_a,known_selected_union=n((first|second)&(y>=0)))


QUANTILES=(0.,.01,.05,.25,.5,.75,.95,.99,1.)


def spectrum(values):
    values=np.asarray(values,dtype=float)
    if not np.all(np.isfinite(values)):
        raise ValueError("nonfinite spectrum value")
    values_sorted=np.sort(values)
    levels={}
    for q in QUANTILES:
        z=(len(values)-1)*q
        if len(values):
            lo=math.floor(z);hi=math.ceil(z)
            value=float(values_sorted[lo]+(z-lo)*(values_sorted[hi]-values_sorted[lo]))
        else:
            value=None
        levels[f"q{round(100*q):02d}"]=value
    return dict(n=len(values),negative=n(values<0),zero=n(values==0),positive=n(values>0),
        negative_sum=total(values[values<0]),positive_sum=total(values[values>0]),**levels)


def evaluate(y,p,schedules,uniform):
    valid=y>=0;pos=y==1;neg=y==0;N=len(y);v=n(valid)
    masks={};loss={};arms={};pairs={}
    for a in ARMS:
        prob=p[a];chosen=schedules[a]
        loss[a]=np.where(pos[valid],-np.log(prob[valid]),-np.log1p(-prob[valid]))
        amount=total(loss[a]);hits=n(chosen&pos);unknown=n(chosen&~valid)
        actions={}
        for t in THRESHOLDS:
            k=f"{t:.2f}";up=prob>=t;masks[a,k]=up
            fp=n(up&neg);fn=n(~up&pos)
            actions[k]=dict(issued_alerts=n(up),settled_alerts=n(up&valid),missing_alerts=n(up&~valid),
                false_alarms=fp,misses=fn,true_positives=n(up&pos),true_negatives=n(~up&neg),
                weighted_cost=t*fp+(1-t)*fn if v else None)
        arms[a]=dict(loss_nats=amount if v else None,sum_available_loss_nats=amount,nats_per_1000=1000*amount/v if v else None,
            actions=actions,issued_probability_spectrum=spectrum(prob),settled_loss_spectrum=spectrum(loss[a]),schedule=dict(shifts=n(chosen),known_shifts=n(chosen&valid),unknown=unknown,known_hits=hits,
                lower_hits=hits,upper_hits=hits+unknown,forecast_expected_hits=total(prob[chosen])))
    for a,b in combinations(ARMS,2):
        z=total(loss[a]-loss[b]);acts={}
        for t in THRESHOLDS:
            k=f"{t:.2f}";on=masks[a,k]&~masks[b,k];off=~masks[a,k]&masks[b,k]
            d_fp=n(on&neg)-n(off&neg);d_fn=n(off&pos)-n(on&pos)
            acts[k]=dict(on_y0=n(on&neg),on_y1=n(on&pos),off_y0=n(off&neg),off_y1=n(off&pos),
                on_missing=n(on&~valid),off_missing=n(off&~valid),action_flips=n((on|off)&valid),
                issued_action_flips=n(on|off),delta_false_alarms=d_fp,delta_misses=d_fn,
                weighted_cost_difference=t*d_fp+(1-t)*d_fn if v else None)
        diff=p[a]-p[b];missing=~valid
        d0=np.log1p(-p[b][missing])-np.log1p(-p[a][missing])
        d1=np.log(p[b][missing])-np.log(p[a][missing])
        lo=total([z,total(np.minimum(d0,d1))]);hi=total([z,total(np.maximum(d0,d1))])
        pairs[a+"_minus_"+b]=dict(paired_nats=z if v else None,sum_available_delta_nats=z,nats_per_1000=z*1000/v if v else None,
            changed_probabilities=n((diff!=0)&valid),changed_issued_probabilities=n(diff),materially_changed_valid=n((np.abs(diff)>1e-12)&valid),
            issued_probability_delta_spectrum=spectrum(diff),settled_loss_delta_spectrum=spectrum(loss[a]-loss[b]),
            material_probability_disagreements=n(np.abs(diff)>1e-12),nonmaterial_probability_cases=n(np.abs(diff)<=1e-12),
            material_valid_loss_delta=total((loss[a]-loss[b])[np.abs(diff[valid])>1e-12]),
            nonmaterial_valid_loss_delta=total((loss[a]-loss[b])[np.abs(diff[valid])<=1e-12]),
            full_panel_lower_nats=lo,full_panel_upper_nats=hi,schedule=schedule_contrast(schedules[a],schedules[b],y),actions=acts)
    primary=pairs["protect05_minus_reference"]
    lower=total(uniform[pos]);upper=lower+total(uniform[~valid])
    return dict(intended=N,settled=v,missing=N-v,positives=n(pos),negatives=n(neg),
        forecasts_available=N>0,realized_score_available=v>0,arms=arms,comparisons=pairs,
        primary_bounds=dict(accepted_only_nats=primary["paired_nats"],sum_available_delta_nats=primary["sum_available_delta_nats"],
            lower_nats=primary["full_panel_lower_nats"],upper_nats=primary["full_panel_upper_nats"]),
        random_schedule=dict(expected_shifts=total(uniform),expected_known_hits=lower,expected_unknown_shifts=total(uniform[~valid]),
            lower_expected_hits=lower,upper_expected_hits=upper))


def summarize_clock(panels,plans,clock):
    monthly=[];direction=[];labels=[];uniform=[];out=[];witness=[]
    probs={a:[] for a in ARMS};selections={a:[] for a in ARMS}
    for m,panel in panels.items():
        y=panel.y;h=len(y)//2;k=h//10
        keys=tie_keys(panel.stamps,panel.directions)
        monthly.extend([m]*len(y));direction.extend(panel.directions);labels.append(y)
        uniform.extend([k/(2*h)]*len(y))
        for a in ARMS:
            prob=panel.p[a];ids=plans[m][a];mask=np.zeros(len(y),dtype=bool)
            if len(ids)!=k or len({panel.stamps[i] for i in ids})!=k:
                raise ValueError("schedule violates budget or direction constraint")
            mask[list(ids)]=True
            for rank,i in enumerate(ids,1):
                out.append(dict(clock=clock,month=m,issue_time=panel.issue,arm=a,rank=rank,timestamp=panel.stamps[i],
                    direction=panel.directions[i],p=float(prob[i]),tie_sha256=keys[i].hex(),
                    y="" if y[i]<0 else int(y[i])))
            probs[a].append(prob);selections[a].append(mask)
        for i in np.flatnonzero(y<0):
            pa=float(panel.p[PRIMARY][i]);pb=float(panel.p[REFERENCE][i])
            d0=math.log1p(-pb)-math.log1p(-pa);d1=math.log(pb)-math.log(pa)
            witness.append(dict(clock=clock,month=m,timestamp=panel.stamps[i],direction=panel.directions[i],p_protect05=pa,p_reference=pb,
                delta_if_y0=d0,delta_if_y1=d1,min_label=int(d1<d0),max_label=int(d1>d0),min_delta=min(d0,d1),max_delta=max(d0,d1)))
    y=np.concatenate(labels);p={a:np.concatenate(v) for a,v in probs.items()}
    selected={a:np.concatenate(v) for a,v in selections.items()};q=np.asarray(uniform)
    d=np.asarray(direction);m=np.asarray(monthly)
    def group(mask):
        return evaluate(y[mask],{a:v[mask] for a,v in p.items()},{a:v[mask] for a,v in selected.items()},q[mask])
    all_=group(np.ones(len(y),dtype=bool));months={s:group(m==s) for s in panels}
    year_ids=sorted({s[:4] for s in panels});year_mask={s:np.char.startswith(m,s) for s in year_ids}
    years={s:group(mask) for s,mask in year_mask.items()};directions={s:group(d==s) for s in DIRECTIONS}
    months_by_direction={t:{s:group((m==t)&(d==s)) for s in DIRECTIONS} for t in panels}
    years_by_direction={t:{s:group(year_mask[t]&(d==s)) for s in DIRECTIONS} for t in year_ids}
    for groups in (months.values(),directions.values(),years.values()):
        for key in ("lower_nats","upper_nats","sum_available_delta_nats"):
            assert math.isclose(all_["primary_bounds"][key],total(g["primary_bounds"][key] for g in groups),abs_tol=1.e-8)
        for pair,rec in all_["comparisons"].items():
            for key in ("lower","upper","known_difference","shared"):
                assert rec["schedule"][key]==sum(g["comparisons"][pair]["schedule"][key] for g in groups)
    return dict(all=all_,years=years,months=months,directions=directions,years_by_direction=years_by_direction,
                months_by_direction=months_by_direction),out,witness


def run(directory):
    path=directory/"panels.csv.gz"
    panels=load(path)
    plans,timing=allocations(panels)
    report=dict(arms=list(ARMS),primary="protect05_minus_reference",schedule_tie_prefix=PREFIX,
        source_panel_sha256=digest(path),protocol_sha256=digest(HERE/"OUTCOMES_PROTOCOL.md"),clocks={})
    choices=[];missing=[]
    for c in CLOCKS:
        g,chosen,witness=summarize_clock(panels[c],plans[c],c)
        report["clocks"][c]=g;choices+=chosen;missing+=witness
    for name,rows,fields in (("schedule.csv.gz",choices,("clock","month","issue_time","arm","rank","timestamp","direction","p","tie_sha256","y")),
            ("bounds_witness.csv.gz",missing,("clock","month","timestamp","direction","p_protect05","p_reference","delta_if_y0","delta_if_y1","min_label","max_label","min_delta","max_delta"))):
        contents=packed(rows,fields)
        report[name]=dict(rows=len(rows),sha256=hashlib.sha256(contents).hexdigest())
        write_once(directory/name,contents)
    write_once(directory/"results.json",encoded(report))
    timing_report=dict(scope="Three timing passes per plan plus a separate traced pass. Per-arm allocation excludes shared construction of SHA keys, loading probabilities, accessing outcomes and serialization. Shared keys are measured separately.",
                       arrays_are_original_binary64=True,clocks=timing,panel_sha256=report["source_panel_sha256"])
    # Wall time varies across identical runs. Preserve the first timing receipt at this location.
    dest=directory/"schedule_costs.json"
    if not dest.exists():write_once(dest,encoded(timing_report))
    elif json.loads(dest.read_bytes())["panel_sha256"]!=report["source_panel_sha256"]:
        raise ValueError("schedule timing receipt references different panels")
    return report


if __name__=="__main__":
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("--directory",type=Path,default=HERE)
    run(args.parse_args().directory)
