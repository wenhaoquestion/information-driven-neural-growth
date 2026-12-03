"""Assess the two domain-certificate deployments after the original issue receipts."""
import argparse
import csv
from datetime import datetime
import gzip
import hashlib
import importlib.util
from itertools import groupby
import json
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
R24=HERE.parents[1]/"round_24/evaluation"
spec=importlib.util.spec_from_file_location("r25_prior_issuance_checks",R24/"outcomes.py")
prior=importlib.util.module_from_spec(spec);sys.modules[spec.name]=prior;spec.loader.exec_module(prior)
frozen=prior.frozen;core=frozen.core
HISTORICAL=prior.ARMS
ARMS=("domain_direct","direct","domain_staged","staged","domain_fixed_pair","fixed_pair","band","fixed_stump",
      "global","bank","guarded","unguarded","root","immediate","base","pooled","month","rolling")
CORRECTIONS=ARMS[:9]
SITES={"broadway":frozen.Site("broadway","j4vh-b42a",("nb","sb"),2017),"fremont":frozen.SITES["fremont"]}
FREMONT_RESULT="912373b8130f984e4d262427904dcf336311b51ad8e6fce18609146397b3579f"
frozen.ARMS=ARMS
prior.HISTORICAL=HISTORICAL


def audit_day(stamp):
    site=frozen.SITE.get();prefix="R25-A" if site.name=="broadway" else "R23-A"
    return hashlib.sha256(f"{prefix}|{site.resource}|{stamp[:10]}".encode()).digest()[0]<64


# Only the audit salt changed. The registered literal site field IDs remain the tie keys.
frozen.audit_day=audit_day


def panels(path):
    site=frozen.SITE.get();paths={("permanent",c):{} for c in frozen.CLOCKS};seen=set();warm_keys={}
    with gzip.open(path,"rt",newline="") as f:
        reader=csv.DictReader(f)
        if set(reader.fieldnames)!=prior.fields(ARMS):raise ValueError("Unexpected or non-label-free panel header")
        for key,stream in groupby(reader,lambda x:tuple(x[k] for k in prior.KEYS[:6])):
            s,c,phase,block,month,issued=key;block=int(block);rows=list(stream)
            if s!="permanent" or c not in frozen.CLOCKS or (c,block) in seen or not 0<=block<48:
                raise ValueError("Unregistered issue")
            want=f"{site.start-2+block//12:04d}-{1+block%12:02d}"
            if month!=want or phase!=("warm" if block<24 else "scored"):raise ValueError("Issue is outside the calendar")
            st=tuple(r["timestamp"] for r in rows);ts=list(map(datetime.fromisoformat,st));origin=datetime.fromisoformat(issued)
            if (origin.tzinfo is None or any(t.tzinfo is None or t<origin for t in ts) or any(t[:7]!=month for t in st)
                    or any(t>=u for t,u in zip(ts,ts[1:]))):raise ValueError("Invalid original physical chronology")
            seen.add((c,block));q,m=prior.columns(rows,ARMS)
            if phase=="warm":
                if not all(np.array_equal(m[a],m["bank"]) and np.array_equal(q[a],q["bank"]) for a in CORRECTIONS):
                    raise ValueError("Warm residual is not an exact zero correction")
                warm_keys[c,block]=st
            else:
                for a in CORRECTIONS:
                    same=m[a]==m["bank"]
                    if not np.array_equal(q[a][same],q["bank"][same]):raise ValueError("Unchanged bank tilt altered joint")
                paths[s,c][month]=frozen.Panel(month,issued,st,q,m)
    if seen!={(c,b) for c in frozen.CLOCKS for b in range(48)}:raise ValueError("Incomplete issue set")
    if any(warm_keys["delayed",i]!=warm_keys["prompt",i] for i in range(24)):raise ValueError("Different warm grids")
    ref=paths["permanent","delayed"]
    for series in paths.values():
        if tuple(series)!=site.months or any((p.stamps,p.issue)!=(ref[k].stamps,ref[k].issue) for k,p in series.items()):
            raise ValueError("Different scored physical grids")
    return paths


def check_fremont_prices(paths,old_path,old_arms):
    with gzip.open(old_path,"rt",newline="") as f:
        rd=csv.DictReader(f);tot=0
        for key,items in groupby((r for r in rd if r["phase"]=="scored"),lambda r:(r["scenario"],r["clock"],r["month"])):
            s,c,mo=key;p=paths[s,c][mo];rows=list(items);tot+=len(rows)
            if tuple(r["timestamp"] for r in rows)!=p.stamps or any(r["issue_time"]!=p.issue for r in rows):
                raise ValueError("Historical issue keys differ")
            q,m=prior.columns(rows,old_arms)
            for a in old_arms:
                if not (np.array_equal(m[a],p.m[a]) and np.array_equal(q[a],p.q[a])):raise ValueError("Historical forecast changed: "+a)
    if tot!=sum(len(p.stamps) for cl in paths.values() for p in cl.values()):raise ValueError("Incomplete historic forecast check")
    return tot


def group_class_bounds(g,y,mask,m):
    labels=y[:,0];todo=np.flatnonzero(labels<0)
    eligible={"withheld":mask[todo],"all":np.ones(len(todo),bool),"nonwithheld":~mask[todo]}
    # Calculate each unknown forecast/class pair once, then combine the shared labels.
    scores={a:frozen.a_loss(v[todo]) for a,v in m.items()}
    for name,comparison in g["comparisons"].items():
        a,b=name.split("_vs_");delta=scores[b]-scores[a]
        for cohort,stat in comparison["a"].items():
            unknown=delta[eligible[cohort]]
            for index,label in enumerate(("quiet","busy")):
                cls=stat["by_class"][label];at=cls["additive_nats"];v=unknown[:,index]
                cls["class_gain_lower_nats"]=at+core.total(np.minimum(v,0))
                cls["class_gain_upper_nats"]=at+core.total(np.maximum(v,0))


def compare_fremont_group(g,old):
    # R25 adds separately attainable class bounds. All original observed scores,
    # complete bounds, plans and calibration must survive the new catalogue.
    prior.same_historical(g,old)
    for a in HISTORICAL:
        for cohort in frozen.TARGETS:
            expected=old["arms"][a]["a"][cohort]["rank"]
            scores={b:g["arms"][b]["a"][cohort]["observed_nats"] for b in HISTORICAL}
            rank=None if scores[a] is None else 1+sum(n<scores[a] for n in scores.values())
            if expected!=rank:raise ValueError("Historical cohort rank differs")


def witness(s,c,stamps,months,y,mask,q,m,slots):
    aliases={"guarded":"domain_direct","unguarded":"direct"}
    return frozen.primary_witness(s,c,stamps,months,y,mask,{a:q[b] for a,b in aliases.items()},
            {a:m[b] for a,b in aliases.items()},{(design,a):slots[design,b] for design in frozen.DESIGNS for a,b in aliases.items()})


def run(directory,site,source=None):
    receipt=directory/"execution_receipt.json"
    if not receipt.is_file():raise ValueError("An original, sealed issuance is required")
    rec=json.loads(receipt.read_bytes());path=directory/"panels.csv.gz"
    if rec["site"]!=site or core.sha(path)!=rec["sha256"]["panels.csv.gz"]:raise ValueError("Unverified site-probability ledger")
    token=frozen.SITE.set(SITES[site])
    try:return score(directory,source or HERE/"source"/site,site=="fremont")
    finally:frozen.SITE.reset(token)


def score(directory,source,historical):
    site=frozen.SITE.get();path=directory/"panels.csv.gz"
    if not (source.parent/"CENSUS.md").is_file() or not (source.parent/"census.json").is_file():raise ValueError("Missing pre-score census")
    paths=panels(path);original=None;verified={}
    if historical:
        prev=R24/"fremont";resultfile=prev/"results.json"
        if core.sha(resultfile)!=FREMONT_RESULT:raise ValueError("Changed R24 site receipt")
        original=json.loads(resultfile.read_bytes())
        for old_path,keys,digest in ((prev/"panels.csv.gz",prior.NEW,original["original_panel_sha256"]),
                (prior.R23/"fremont"/"panels.csv.gz",("guarded","unguarded","bank","root","immediate","base","pooled","month","rolling"),original["historical_panel_sha256"])):
            if core.sha(old_path)!=digest:raise ValueError("Changed prior native panel")
            verified[old_path.parents[2].name]=check_fremont_prices(paths,old_path,keys)
        if any(core.sha(source/n)!=v for n,v in original["source_sha256"].items()):raise ValueError("Changed Fremont original tape")
        if core.sha(prev/"schedule.csv.gz")!=original["schedule.csv.gz"]["sha256"]:raise ValueError("Changed Fremont original plans")
    plans,price,ties=frozen.allocate(paths)
    stamps=tuple(t for p in paths["permanent","delayed"].values() for t in p.stamps)
    months=np.asarray([t[:7] for t in stamps]);y,z,reason,visible,mask=frozen.read_source(source,stamps)
    result=dict(site=site.name,resource_id=site.resource,field_ids=site.fields,arms=ARMS,designs=frozen.DESIGNS,targets=frozen.TARGETS,states=frozen.STATES,
        primary="permanent/delayed/domain_direct_vs_direct/withheld",loss_gain="comparator loss minus candidate loss",hit_gain="candidate hits minus comparator hits",
        a_forecast_source="m_<arm>",original_panel_sha256=core.sha(path),protocol_sha256=core.sha(HERE/"OUTCOMES_PROTOCOL.md"),
        census_sha256=core.sha(source.parent/"census.json"),source_sha256={n:core.sha(source/n) for n in ("assessment.csv.gz","feedback.csv.gz")},
        prior_forecasts_verified=verified,scenarios={"permanent":{"clocks":{}}})
    scheduled=[];ws=[]
    for (s,c),series in paths.items():
        slots,rows=frozen.schedule_rows(series,plans[s,c],y,s,c);scheduled.extend(rows)
        q={a:np.concatenate([p.q[a] for p in series.values()]) for a in ARMS};m={a:np.concatenate([p.m[a] for p in series.values()]) for a in ARMS}
        ws.extend(witness(s,c,stamps,months,y,mask,q,m,slots))
        cl=result["scenarios"][s]["clocks"][c]={}
        for level,key,take in frozen.views(months):
            subset={a:v[take] for a,v in m.items()}
            g=frozen.evaluate_group(y[take],mask[take],{a:v[take] for a,v in q.items()},subset,{k:v[take] for k,v in slots.items()})
            g["availability"]=frozen.availability(y[take],visible[s][take],mask[take],z[take],reason[take],s)
            g["budget"]=sum(len(p.stamps)//10 for mo,p in series.items() if key is None or mo.startswith(key))
            if original is not None:
                old=original["scenarios"][s]["clocks"][c];compare_fremont_group(g,old[level] if key is None else old[level][key])
            group_class_bounds(g,y[take],mask[take],subset)
            frozen.store(cl,level,key,g)
    if original is not None:result["verified_historical_assignments"]=prior.historical_schedules(prev/"schedule.csv.gz",scheduled)
    for n,rows,cols in (("schedule.csv.gz",scheduled,tuple(scheduled[0])),("schedule_ties.csv.gz",ties,tuple(ties[0])),("bounds_witness.csv.gz",ws,prior.WITNESS_FIELDS)):
        out=core.packed(rows,cols);core.write_once(directory/n,out);result[n]=dict(rows=len(rows),sha256=hashlib.sha256(out).hexdigest())
    core.write_once(directory/"results.json",(json.dumps(result,separators=(",",":"),allow_nan=False)+"\n").encode())
    cost=directory/"schedule_costs.json"
    if not cost.exists():core.write_once(cost,(json.dumps(dict(original_panel_sha256=result["original_panel_sha256"],scenarios=price),indent=1)+"\n").encode())
    elif json.loads(cost.read_bytes())["original_panel_sha256"]!=result["original_panel_sha256"]:raise ValueError("Schedule fees refer to different input")
    return result


if __name__=="__main__":
    pars=argparse.ArgumentParser(description=__doc__);pars.add_argument("--site",required=True,choices=tuple(SITES))
    pars.add_argument("--directory",type=Path);args=pars.parse_args();run(args.directory or HERE/args.site,args.site)
