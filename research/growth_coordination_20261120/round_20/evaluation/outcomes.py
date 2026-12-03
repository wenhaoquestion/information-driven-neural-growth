"""Score immutable, label-free original issues under both supplied telemetry paths."""
import argparse
import csv
from dataclasses import dataclass
from datetime import date
import gzip
import hashlib
import importlib.util
from itertools import combinations, groupby
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
CORE = HERE.parents[1]/"round_19/evaluation/outcomes.py"
spec = importlib.util.spec_from_file_location("r20_registered_physical_hour_core", CORE)
core = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = core
spec.loader.exec_module(core)
ARMS = ("obs","complete","fit_obs","gate_obs","root_obs","root_complete","base","warm_root","warm_tree",
        "bank_obs","bank_complete","immediate","month","pooled","product")
core.ARMS = ARMS
SCENARIOS = ("masked","natural")
CLOCKS, DESIGNS, LOSSES, STATES, DIRECTIONS = core.CLOCKS, core.DESIGNS, core.LOSSES, core.STATES, core.DIRECTIONS
MASKS = ("neither","north_only","south_only","both")
MONTHS = tuple(f"2026-{m:02d}" for m in range(1,9))
SOURCE = HERE/"source"


def forecasts(path):
    paths={s:{c:{} for c in CLOCKS} for s in SCENARIOS}
    with gzip.open(path,"rt",newline="") as f:
        reader=csv.DictReader(f)
        required={"scenario","clock","phase","block","month","issue_time","timestamp","cell",*(f"p_{a}_{z}" for a in ARMS for z in STATES)}
        if set(reader.fieldnames)!=required:
            raise ValueError("issue file must contain only original forecast and calendar fields")
        for (s,c,m),source in groupby((r for r in reader if r["phase"]=="scored"),lambda r:(r["scenario"],r["clock"],r["month"])):
            rows=list(source)
            if (m in paths[s][c] or any(int(r["block"])!=96+MONTHS.index(m) for r in rows)):
                raise ValueError("duplicate or inconsistent issue key")
            # The inherited parser validates the calendar and joint distributions. Blank placeholders have no source access.
            for r in rows:r.update(y_north="",y_south="")
            paths[s][c][m]=core.parse(rows)
    reference=paths["masked"]["delayed"]
    for clocks in paths.values():
        for panels in clocks.values():
            if tuple(panels)!=MONTHS:raise ValueError("unexpected target window")
            for m,p in panels.items():
                if p.stamps!=reference[m].stamps or p.issue!=reference[m].issue:raise ValueError("different physical issues")
    return paths


def exposed(timestamp):
    day=timestamp[:10]
    date.fromisoformat(day)
    byte=hashlib.sha256(("R20-public-outage|"+day).encode()).digest()[0]
    return (byte<160, byte<64 or byte>=160)


def bits(row):
    return tuple(core.try_label(row,k) for k in ("north","south"))


def read_records(path, expected, assessment):
    labels=[]; zeros=[]
    with gzip.open(path,"rt",newline="") as f:
        reader=csv.DictReader(f);fields=["timestamp","north","south"]
        if assessment:fields+=["north_reason","south_reason","north_count","south_count"]
        if reader.fieldnames!=fields:raise ValueError("unexpected source headers")
        rows=(r for r in reader if r["timestamp"][:7] in MONTHS)
        for t,row in zip(expected,rows,strict=True):
            if t!=row["timestamp"]:raise ValueError("source/issue timestamp mismatch")
            labels.append(bits(row))
            if assessment:
                pair=[]
                for side,bit in zip(("north","south"),labels[-1]):
                    val=row[side+"_count"]
                    if val=="":
                        if bit!=-1:raise ValueError("known bit with unknown count")
                        pair.append(False)
                    else:
                        n=int(val)
                        if bit!=int(n>=25) or n<0:raise ValueError("count/bit contradiction")
                        pair.append(n==0)
                zeros.append(pair)
    return np.array(labels,dtype=np.int8), np.array(zeros,dtype=bool)


@dataclass(frozen=True)
class Source:
    states:np.ndarray
    supplied:dict
    retained:np.ndarray
    zero:np.ndarray


def sources(directory,stamps):
    assessment,zero=read_records(directory/"assessment.csv.gz",stamps,True)
    paths={s:read_records(directory/("feedback_"+s+".csv.gz"),stamps,False)[0] for s in SCENARIOS}
    retained=np.asarray([exposed(t) for t in stamps])
    if not np.array_equal(paths["natural"],assessment) or not np.array_equal(paths["masked"],np.where(retained,assessment,-1)):
        raise ValueError("supplied bits differ from original assessment and date mask")
    return Source(assessment,paths,retained,zero)


def pattern(y):
    return (y[:,0]>=0).astype(np.int8)+2*(y[:,1]>=0)


def availability(y,fb,retained,zero):
    ca,cf=pattern(y),pattern(fb)
    return dict(hours=len(y),assessment={k:core.integer(ca==i) for i,k in enumerate(MASKS)},
          feedback={k:core.integer(cf==i) for i,k in enumerate(MASKS)},cross={a:{b:core.integer((ca==i)&(cf==j)) for j,b in enumerate(MASKS)} for i,a in enumerate(MASKS)},
          by_direction={name:dict(assessment_known=core.integer(y[:,d]>=0),naturally_unknown=core.integer(y[:,d]<0),
              assessment_busy=core.integer(y[:,d]==1),recorded_zero=core.integer(zero[:,d]),supplied_known=core.integer(fb[:,d]>=0),
              supplied_busy=core.integer(fb[:,d]==1),supplied_recorded_zero=core.integer(zero[:,d]&(fb[:,d]>=0)),
              withheld_known=core.integer((y[:,d]>=0)&~retained[:,d]),suppressed_already_unknown=core.integer((y[:,d]<0)&~retained[:,d]),
              retained_but_unknown=core.integer((y[:,d]<0)&retained[:,d])) for d,name in enumerate(DIRECTIONS)})


def coarse(p,y):
    valid=core.feasible(y)
    loss=-np.log(np.sum(np.where(valid,p,0.),axis=1))
    loss[pattern(y)==0]=0.
    return loss


def coarse_stats(x,feedback,assessed):
    incoming=pattern(feedback);source=pattern(assessed);known=incoming>0
    def sample(m):
        n=core.integer(m);val=core.total(x[m]);return dict(hours=n,loss_nats=val,nats_per_hour=core.rate(val,n))
    return dict(hours=len(x),any_feedback_hours=core.integer(known),loss_nats=core.total(x),
        nats_per_intended=core.rate(core.total(x),len(x)),nats_per_hour_with_feedback=core.rate(core.total(x[known]),core.integer(known)),
        by_feedback={key:sample(incoming==j) for j,key in enumerate(MASKS)},
        by_assessment_and_feedback={a:{b:sample((source==i)&(incoming==j)) for j,b in enumerate(MASKS)} for i,a in enumerate(MASKS)})


def flatten(panels,plans,scenario,clock,assessment):
    q={a:[] for a in ARMS};choices={(s,a):[] for s in DESIGNS for a in ARMS};period=[];rows=[]
    pos=0
    for m,p in panels.items():
        n=len(p.stamps);period.extend([m]*n);y=assessment[pos:pos+n];pos+=n
        ok,complete,state=core.disposition(y);hashes=core.tie_keys(p.stamps)
        for a in ARMS:q[a].append(p.p[a])
        for (design,a),plan in plans[m].items():
            hit=core.HIT_MARGINAL if design=="marginal" else core.HIT_EXCLUSIVE
            sel=np.full(n,2,dtype=np.int8)
            for rank,(i,d,prob) in enumerate(plan,1):
                if sel[i]!=2:raise ValueError("double shift on a physical hour")
                sel[i]=d; h=hit[d,ok[i]];lo,hi=int(h.min()),int(h.max())
                rows.append(dict(scenario=scenario,clock=clock,month=m,issue_time=p.issue,design=design,arm=a,rank=rank,timestamp=p.stamps[i],
                    direction=DIRECTIONS[d],objective_p=prob,tie_sha256=hashes[i][d].hex(),y_north=int(y[i,0]) if y[i,0]>=0 else "",
                    y_south=int(y[i,1]) if y[i,1]>=0 else "",feasible_states="|".join(s for s,v in zip(STATES,ok[i]) if v),
                    complete=bool(complete[i]),hit_if_identified=lo if lo==hi else "",complete_hit=lo if complete[i] else "",hit_lower=lo,hit_upper=hi))
            choices[design,a].append(sel)
        assert all(np.array_equal(choices["fixed_base_hours",a][-1]<2,choices["exclusive","base"][-1]<2) for a in ARMS)
    if pos!=len(assessment):raise ValueError("assessment length")
    return np.asarray(period),{a:np.concatenate(v) for a,v in q.items()},{k:np.concatenate(v) for k,v in choices.items()},rows


def group(y,fb,ret,zero,q,sel,months):
    result=core.evaluate(y,q,sel,months)
    result["availability"]=availability(y,fb,ret,zero)
    values={a:coarse(q[a],fb) for a in ARMS}
    for a,v in values.items():result["arms"][a]["supplied_loss"]=coarse_stats(v,fb,y)
    for a,b in combinations(ARMS,2):
        result["comparisons"][a+"_minus_"+b]["supplied_loss"]=coarse_stats(values[a]-values[b],fb,y)
    return result


def cross(y,feedback,probs,slots):
    ok,complete,state=core.disposition(y);rows=np.flatnonzero(complete);out={}
    for a in ARMS:
        x,r=probs["masked"][a],probs["natural"][a]
        lx,lr=core.loss_vectors(x),core.loss_vectors(r)
        ls={}
        for name in LOSSES:
            delta=lx[name]-lr[name];lo,hi=core.extrema(delta,ok);v=core.total(delta[rows,state[complete]])
            ls[name]=dict(observed_nats=v if len(rows) else None,sum_complete_delta_nats=v,lower_nats=core.total(lo),upper_nats=core.total(hi))
        decision={s:core.paired_schedule(slots["masked"][s,a],slots["natural"][s,a],ok,complete,state,
                    core.HIT_MARGINAL if s=="marginal" else core.HIT_EXCLUSIVE) for s in DESIGNS}
        common={s:coarse_stats(coarse(x,f)-coarse(r,f),f,y) for s,f in feedback.items()}
        differing=core.total(coarse(x,feedback["masked"])-coarse(r,feedback["natural"]))
        out[a]=dict(loss=ls,schedules=decision,common_coarsened_loss=common,own_different_masks_delta_nats=differing,
                    joint_forecasts_differ=core.integer(np.any(x!=r,axis=1)),joint_material_differences=core.integer(np.max(np.abs(x-r),axis=1)>1e-12))
    return dict(intended_hours=len(y),complete_pairs=len(rows),arms=out)


def witnesses(scenario,clock,months,stamps,y,prob,sel):
    ok,complete,state=core.disposition(y);g,r=(core.loss_vectors(prob[a]) for a in ("obs","complete"))
    rows=[]
    for kind,names in (("schedule",DESIGNS),("loss",LOSSES)):
        for name in names:
            if kind=="schedule":
                hit=core.HIT_MARGINAL if name=="marginal" else core.HIT_EXCLUSIVE
                x,b=sel[name,"obs"],sel[name,"complete"];d=hit[x]-hit[b]
            else:d=g[name]-r[name]
            for i in np.flatnonzero(~complete):
                legal=np.flatnonzero(ok[i]);lo=legal[np.argmin(d[i,legal])];hi=legal[np.argmax(d[i,legal])]
                rows.append(dict(scenario=scenario,clock=clock,month=months[i],timestamp=stamps[i],quantity=kind+"_"+name,
                    y_north=int(y[i,0]) if y[i,0]>=0 else "",y_south=int(y[i,1]) if y[i,1]>=0 else "",
                    feasible_states="|".join(STATES[j] for j in legal),
                    first_choice=DIRECTIONS[x[i]] if kind=="schedule" and x[i]<2 else "",
                    second_choice=DIRECTIONS[b[i]] if kind=="schedule" and b[i]<2 else "",
                    min_state=STATES[lo],min_delta=float(d[i,lo]),max_state=STATES[hi],max_delta=float(d[i,hi])))
    return rows


def slices(months):
    yield "all",None,np.ones(len(months),dtype=bool)
    for m in dict.fromkeys(months):yield "months",m,months==m


def add(result,key,m,v):
    if m is None:result[key]=v
    else:result.setdefault(key,{})[m]=v


def run(directory,source_dir=SOURCE):
    path=directory/"panels.csv.gz"
    if not (directory/"execution_receipt.json").is_file():raise ValueError("original issuance receipt required")
    issues=forecasts(path)
    # Finish all allocations for both scenarios without any assessment or supplied-bit file open.
    plans={};timings={};ties=[]
    for s,paths in issues.items():
        plans[s],timings[s],items=core.allocate(paths)
        ties.extend(dict(scenario=s,**r) for r in items)
    stamps=tuple(t for v in issues["masked"]["delayed"].values() for t in v.stamps)
    source=sources(source_dir,stamps)
    r=dict(arms=ARMS,designs=DESIGNS,losses=LOSSES,state_order=STATES,primary=dict(scenario="masked",clock="delayed",pair="obs_minus_complete",design="exclusive"),
           original_panel_sha256=core.sha(path),implementation_sha256={p.name:core.sha(p) for p in (HERE/"outcomes.py",HERE/"OUTCOMES_PROTOCOL.md")},
           physical_hour_core_sha256=core.sha(CORE),source_sha256={n:core.sha(source_dir/n) for n in ("assessment.csv.gz","feedback_natural.csv.gz","feedback_masked.csv.gz")},
           scenarios={},telemetry={"sign":"masked_minus_natural","clocks":{}})
    selections=[];wit=[];stored={}
    for s,paths in issues.items():
        groups={};r["scenarios"][s]={"clocks":groups};stored[s]={}
        for c,panels in paths.items():
            months,q,sl,entries=flatten(panels,plans[s][c],s,c,source.states)
            stored[s][c]=(q,sl);selections.extend(entries);out={};groups[c]=out
            wit.extend(witnesses(s,c,months,stamps,source.states,q,sl))
            for key,m,ix in slices(months):
                v=group(source.states[ix],source.supplied[s][ix],source.retained[ix] if s=="masked" else np.ones_like(source.retained[ix]),
                        source.zero[ix],{a:p[ix] for a,p in q.items()},{k:j[ix] for k,j in sl.items()},months[ix])
                add(out,key,m,v)
    for c in CLOCKS:
        out={};r["telemetry"]["clocks"][c]=out
        for key,m,ix in slices(months):
            probs={s:{a:p[ix] for a,p in stored[s][c][0].items()} for s in SCENARIOS}
            slots={s:{k:p[ix] for k,p in stored[s][c][1].items()} for s in SCENARIOS}
            add(out,key,m,cross(source.states[ix],{s:p[ix] for s,p in source.supplied.items()},probs,slots))
    for name,items,fields in (("schedule.csv.gz",selections,("scenario",*core.SLOT_FIELDS)),
            ("schedule_ties.csv.gz",ties,tuple(ties[0])),("bounds_witness.csv.gz",wit,("scenario",*core.WIT_FIELDS))):
        data=core.packed(items,fields);core.write_once(directory/name,data)
        r[name]=dict(rows=len(items),sha256=hashlib.sha256(data).hexdigest())
    core.write_once(directory/"results.json",(json.dumps(r,separators=(",",":"),allow_nan=False)+"\n").encode())
    t=directory/"schedule_costs.json"
    if not t.exists():
        core.write_once(t,(json.dumps(dict(original_panel_sha256=r["original_panel_sha256"],scenarios=timings,scope="Three timing passes per original issue-only schedule and a separate traced pass. Common cardinal hashes and base-hour selection charged separately."),indent=1)+"\n").encode())
    elif json.loads(t.read_bytes())["original_panel_sha256"]!=r["original_panel_sha256"]:raise ValueError("schedule pricing refers to another issue file")
    return r


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path,default=HERE)
    p.add_argument("--source-directory",type=Path,default=SOURCE)
    args=p.parse_args();run(args.directory,args.source_directory)
