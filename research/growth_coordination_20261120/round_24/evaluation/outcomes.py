"""Score previously issued residual forecasts alongside immutable historical controls."""
import argparse
from collections import Counter, defaultdict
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

HERE = Path(__file__).resolve().parent
R23 = HERE.parents[1] / "round_23/evaluation"
spec = importlib.util.spec_from_file_location("r24_frozen_score", R23 / "outcomes.py")
frozen = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = frozen
spec.loader.exec_module(frozen)
HISTORICAL = frozen.ARMS
NEW = ("direct", "global", "staged", "fixed_stump", "fixed_pair", "bank")
ARMS = (*NEW, *(a for a in HISTORICAL if a != "bank"))
# This is a private module instance. Original scorers retain their own policy set.
frozen.ARMS = ARMS
core = frozen.core
PINS = {"fremont": "8030a050246e44e76adf99b5d4fc97810228937e4642dcd429ba4ffbee7881d6",
        "thomas": "93250c0c8cb3fa01b726cedb7bd2653e8b5f2c82e1516e1d04405ceb33a60258"}
KEYS = ("scenario","clock","phase","block","month","issue_time","timestamp","cell")
WITNESS_FIELDS = ("scenario","clock","month","timestamp","quantity","feasible_states",
                  "min_state","min_gain","max_state","max_gain")


def fields(arms):
    return {*KEYS, *("m_"+a for a in arms), *(f"p_{a}_{state}" for a in arms for state in frozen.STATES)}


def columns(rows, arms):
    m = {a: np.array([float(row["m_"+a]) for row in rows]) for a in arms}
    q = {a: np.array([[float(row[f"p_{a}_{s}"]) for s in frozen.STATES] for row in rows]) for a in arms}
    for a in arms:
        if not (np.all((m[a]>0)&(m[a]<1)) and np.all((q[a]>0)&(q[a]<1))
                and np.all(abs(q[a].sum(axis=1)-1)<2e-13) and np.all(abs(m[a]-q[a][:,1]-q[a][:,3])<2e-13)):
            raise ValueError(f"Invalid {a} forecast")
    return q,m


def rowpairs(new, historical):
    if set(new.fieldnames)!=fields(NEW) or set(historical.fieldnames)!=fields(HISTORICAL):
        raise ValueError("Unexpected or non-label-free forecast columns")
    for a,b in zip(new,historical,strict=True):
        if any(a[k]!=b[k] for k in KEYS):
            raise ValueError("The two original forecast rows have different issue identities")
        yield a,b


def panels(path, old_path):
    site=frozen.SITE.get(); counts=Counter()
    paths={("permanent",c):{} for c in frozen.CLOCKS}; seen=set()
    with gzip.open(path,"rt",newline="") as new, gzip.open(old_path,"rt",newline="") as old:
        joined=rowpairs(csv.DictReader(new),csv.DictReader(old))
        for key,pairs in groupby(joined,lambda ab:tuple(ab[0][k] for k in KEYS[:6])):
            s,c,phase,block,month,issued=key
            pairlist=list(pairs); now,prior=zip(*pairlist)
            if s!="permanent" or c not in frozen.CLOCKS or phase not in ("warm","scored"):
                raise ValueError("Unregistered panel index")
            unit=(c,int(block))
            if unit in seen:raise ValueError("Repeated original panel")
            seen.add(unit)
            q,m=columns(now,NEW);pq,pm=columns(prior,HISTORICAL if phase=="scored" else ("bank",))
            counts[c+"/"+phase]+=len(now)
            if phase=="warm":
                if not 0<=int(block)<24 or not all(np.array_equal(v,q["bank"]) for v in q.values()) or not all(np.array_equal(v,m["bank"]) for v in m.values()):
                    raise ValueError("A warm residual differs from its common zero correction")
                counts[c+"/warm_bank_different_from_archive"]+=int(np.count_nonzero((m["bank"]!=pm["bank"])|np.any(q["bank"]!=pq["bank"],axis=1)))
                continue
            if int(block)!=24+site.months.index(month) or month in paths[s,c]:raise ValueError("Invalid scored month")
            if not np.array_equal(m["bank"],pm["bank"]) or not np.array_equal(q["bank"],pq["bank"]):
                raise ValueError("Scored common bank differs from its sealed round-23 issue")
            stamps=tuple(row["timestamp"] for row in now); times=list(map(datetime.fromisoformat,stamps));issue=datetime.fromisoformat(issued)
            if (issue.tzinfo is None or any(t.tzinfo is None or t<issue for t in times)
                    or any(t[:7]!=month for t in stamps) or any(t>=u for t,u in zip(times,times[1:]))):
                raise ValueError("Invalid original issue chronology")
            paths[s,c][month]=frozen.Panel(month,issued,stamps,{**pq,**q},{**pm,**m})
    if seen!={(c,b) for c in frozen.CLOCKS for b in range(48)}:raise ValueError("A warm or scored issue is absent")
    ref=paths["permanent","delayed"]
    for series in paths.values():
        if tuple(series)!=site.months or any((p.stamps,p.issue)!=(ref[k].stamps,ref[k].issue) for k,p in series.items()):
            raise ValueError("Physical-hour axes differ between clocks")
    return paths,dict(counts)


def witness(s,c,stamps,months,y,mask,q,m,slots):
    # The pinned witness algorithm takes its two inputs under the old role names.
    aliases={"guarded":"direct","unguarded":"global"}
    return frozen.primary_witness(s,c,stamps,months,y,mask,{a:q[b] for a,b in aliases.items()},
            {a:m[b] for a,b in aliases.items()},{(design,a):slots[design,b] for design in frozen.DESIGNS for a,b in aliases.items()})


def same_historical(group,old):
    for a in HISTORICAL:
        now=group["arms"][a];prior=old["arms"][a]
        for metric in ("joint","schedules","calibration"):
            if now[metric]!=prior[metric]:raise ValueError(f"Inherited {a} {metric} changed")
        for cohort,r in prior["a"].items():
            if any(now["a"][cohort][k]!=v for k,v in r.items() if k!="rank"):
                raise ValueError(f"Inherited {a} loss or class coverage changed")
    for a,v in group["comparisons"].items():
        x,y=a.split("_vs_")
        if x in HISTORICAL and y in HISTORICAL:
            reverse=a not in old["comparisons"]
            previous=old["comparisons"][y+"_vs_"+x if reverse else a];sign=-1 if reverse else 1
            for block,other in [(v["joint"],previous["joint"])]+[(v["a"][t],previous["a"][t]) for t in frozen.TARGETS]:
                if (block["additive_nats"]!=sign*other["additive_nats"] or block["lower_nats"]!=sign*other["upper_nats" if reverse else "lower_nats"]
                        or block["upper_nats"]!=sign*other["lower_nats" if reverse else "upper_nats"]):
                    raise ValueError(f"Historical paired score changed for {a}")


def historical_schedules(old_file,current_rows):
    def digests(rows):
        state=defaultdict(hashlib.sha256);counts=Counter()
        for row in rows:
            if row["arm"] in HISTORICAL:
                k=(row["clock"],row["arm"],row["design"])
                data=tuple(str(row[field]) for field in row)
                state[k].update((json.dumps(data,separators=(",",":"))+"\n").encode());counts[k]+=1
        return {k:(counts[k],v.hexdigest()) for k,v in state.items()}
    with gzip.open(old_file,"rt",newline="") as f:old=digests(csv.DictReader(f))
    if digests(current_rows)!=old:raise ValueError("Original physical-hour assignments changed")
    return sum(v[0] for v in old.values())


def run(directory,site):
    receipt_path=directory/"execution_receipt.json"
    if not receipt_path.is_file():raise ValueError("Scoring requires the original execution receipt")
    issued=json.loads(receipt_path.read_bytes());path=directory/"panels.csv.gz"
    if issued["site"]!=site or issued["sha256"]["panels.csv.gz"]!=core.sha(path):raise ValueError("Unverified new forecasts")
    token=frozen.SITE.set(frozen.SITES[site])
    try:return score(directory,R23/site,R23/"source"/site,PINS[site])
    finally:frozen.SITE.reset(token)


def score(directory,history,source,historical_digest):
    old_results=history/"results.json"
    if core.sha(old_results)!=historical_digest:raise ValueError("Prior result receipt differs")
    old=json.loads(old_results.read_bytes());site=frozen.SITE.get();path=directory/"panels.csv.gz"
    if site.name!=old["site"]:raise ValueError("Wrong historical site")
    old_path=history/"panels.csv.gz"
    if (core.sha(old_path)!=old["original_panel_sha256"] or core.sha(source.parent/"census.json")!=old["census_sha256"]
            or core.sha(history/"schedule.csv.gz")!=old["schedule.csv.gz"]["sha256"]):
        raise ValueError("Historical files differ from the original site receipt")
    cases,counts=panels(path,old_path)
    plans,price,ties=frozen.allocate(cases)
    for filename,digest in old["source_sha256"].items():
        if core.sha(source/filename)!=digest:raise ValueError("Changed feedback or original assessment")
    stamps=tuple(t for p in cases["permanent","delayed"].values() for t in p.stamps)
    months=np.asarray([t[:7] for t in stamps]);y,zero,reasons,visible,mask=frozen.read_source(source,stamps)
    result=dict(site=site.name,resource_id=site.resource,field_ids=site.fields,arms=ARMS,designs=frozen.DESIGNS,
                targets=frozen.TARGETS,states=frozen.STATES,primary="permanent/delayed/direct_vs_global/withheld",
                loss_gain="comparator loss minus candidate loss",hit_gain="candidate hits minus comparator hits",
                a_forecast_source="m_<arm>",original_panel_sha256=core.sha(path),protocol_sha256=core.sha(HERE/"OUTCOMES_PROTOCOL.md"),
                inherited_scorer_sha256=core.sha(R23/"outcomes.py"),physical_hour_core_sha256=core.sha(frozen.CORE),
                historical_receipt_sha256=historical_digest,historical_panel_sha256=old["original_panel_sha256"],source_sha256=old["source_sha256"],
                census_sha256=old["census_sha256"],bank_comparison=counts,scenarios={"permanent":{"clocks":{}}})
    scheduled=[];witnesses=[]
    for (s,c),series in cases.items():
        slots,rows=frozen.schedule_rows(series,plans[s,c],y,s,c);scheduled.extend(rows)
        q={a:np.concatenate([p.q[a] for p in series.values()]) for a in ARMS};m={a:np.concatenate([p.m[a] for p in series.values()]) for a in ARMS}
        witnesses.extend(witness(s,c,stamps,months,y,mask,q,m,slots))
        clock=result["scenarios"][s]["clocks"][c]={};prev=old["scenarios"][s]["clocks"][c]
        for level,key,take in frozen.views(months):
            group=frozen.evaluate_group(y[take],mask[take],{a:v[take] for a,v in q.items()},{a:v[take] for a,v in m.items()},{k:v[take] for k,v in slots.items()})
            group["availability"]=frozen.availability(y[take],visible[s][take],mask[take],zero[take],reasons[take],s)
            group["budget"]=sum(len(p.stamps)//10 for month,p in series.items() if key is None or month.startswith(key))
            same_historical(group,prev[level] if key is None else prev[level][key])
            frozen.store(clock,level,key,group)
    result["verified_historical_assignments"]=historical_schedules(history/"schedule.csv.gz",scheduled)
    for name,rows,cols in (("schedule.csv.gz",scheduled,tuple(scheduled[0])),("schedule_ties.csv.gz",ties,tuple(ties[0])),
                           ("bounds_witness.csv.gz",witnesses,WITNESS_FIELDS)):
        data=core.packed(rows,cols);core.write_once(directory/name,data)
        result[name]=dict(rows=len(rows),sha256=hashlib.sha256(data).hexdigest())
    core.write_once(directory/"results.json",(json.dumps(result,separators=(",",":"),allow_nan=False)+"\n").encode())
    fee=directory/"schedule_costs.json"
    if not fee.exists():
        core.write_once(fee,(json.dumps(dict(original_panel_sha256=result["original_panel_sha256"],scenarios=price),indent=1)+"\n").encode())
    elif json.loads(fee.read_bytes())["original_panel_sha256"]!=result["original_panel_sha256"]:
        raise ValueError("Existing schedule prices reference a different input")
    return result


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument("--site",required=True,choices=tuple(frozen.SITES))
    cli.add_argument("--directory",type=Path);opts=cli.parse_args()
    run(opts.directory or HERE/opts.site,opts.site)
