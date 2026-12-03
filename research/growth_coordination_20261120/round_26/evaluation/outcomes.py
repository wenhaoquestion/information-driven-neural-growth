"""Assess original field forecasts and binary loss allowances on common hours."""
import argparse
import csv
import gzip
import hashlib
import importlib.util
from datetime import datetime
from itertools import groupby
import json
import math
from pathlib import Path
import sys
from time import perf_counter_ns

import numpy as np

from cohorts import ARMS as WRAPPERS, BASELINES, SITES, paths
from risk import EPSILON, issue_budget

HERE=Path(__file__).resolve().parent;R25=HERE.parents[1]/"round_25/evaluation"
spec=importlib.util.spec_from_file_location("r26_frozen_score",R25/"outcomes.py")
r25=importlib.util.module_from_spec(spec);sys.modules[spec.name]=r25;spec.loader.exec_module(r25)
frozen=r25.frozen;core=frozen.core;KEYS=r25.prior.KEYS;ALL=(*WRAPPERS,*BASELINES);frozen.ARMS=ALL


def audit_day(stamp):
    name=frozen.SITE.get().name
    prefix={"broadway_2019":"R26-A","broadway_2017":"R25-A","fremont_2015":"R23-A"}[name]
    return hashlib.sha256(f"{prefix}|{frozen.SITE.get().resource}|{stamp[:10]}".encode()).digest()[0]<64


frozen.audit_day=audit_day


def context(site):
    cfg=paths(site);old=site.startswith("fremont")
    return frozen.Site(site,"65db-xm6k" if old else "j4vh-b42a",(cfg["a"],cfg["b"]),int(site[-4:]))


def align(x,y):
    if set(x.fieldnames)!=r25.prior.fields(BASELINES):raise ValueError("Baseline header differs")
    if set(y.fieldnames)!=(r25.prior.fields(WRAPPERS)|{pre+a for a in WRAPPERS for pre in ("u_","c_")}):raise ValueError("Transform header differs")
    for old,new in zip(x,y,strict=True):
        if any(old[k]!=new[k] for k in KEYS):raise ValueError("Physical-hour identity differs")
        yield old,new


def read_cases(native,transformed):
    site=frozen.SITE.get();series={("permanent",c):{} for c in frozen.CLOCKS};extra={};seen=set()
    with gzip.open(native,"rt",newline="") as f,gzip.open(transformed,"rt",newline="") as g:
        aligned=align(csv.DictReader(f),csv.DictReader(g))
        for (s,c,phase,idx,mo,issue),rr in groupby(aligned,lambda pair:tuple(pair[0][k] for k in KEYS[:6])):
            idx=int(idx);ab=list(rr);old,new=zip(*ab)
            if (c,idx) in seen or c not in frozen.CLOCKS or s!="permanent":raise ValueError("Invalid or duplicate issue")
            seen.add((c,idx));true_month=f"{site.start-2+idx//12:04d}-{idx%12+1:02d}"
            if true_month!=mo or phase!=("warm" if idx<24 else "scored"):raise ValueError("Invalid original phase/calendar")
            st=tuple(r["timestamp"] for r in old);physical=tuple(map(datetime.fromisoformat,st));issued=datetime.fromisoformat(issue)
            if issued.tzinfo is None or any(t.tzinfo is None or t<issued for t in physical) or not all(t[:7]==mo for t in st) or any(x>=y for x,y in zip(physical,physical[1:])):
                raise ValueError("Invalid source timestamps or issue order")
            if idx<24:continue
            q,m=r25.prior.columns(old,BASELINES);v,b=r25.prior.columns(new,WRAPPERS)
            for a in WRAPPERS:
                same=b[a]==m["bank"]
                if not np.array_equal(v[a][same],q["bank"][same]):raise ValueError("Zero-correction joint differs from bank")
            series[s,c][mo]=frozen.Panel(mo,issue,st,{**q,**v},{**m,**b})
            extra[c,mo]=tuple({a:np.array([float(r[pre+a]) for r in new]) for a in WRAPPERS} for pre in ("u_","c_"))
    if seen!={(c,i) for c in frozen.CLOCKS for i in range(48)}:raise ValueError("Incomplete issue axis")
    ref=series["permanent","delayed"]
    for v in series.values():
        if tuple(v)!=site.months or any((p.stamps,p.issue)!=(ref[mo].stamps,ref[mo].issue) for mo,p in v.items()):raise ValueError("Different physical axes")
    return series,extra


def witness(s,c,stamps,months,y,mask,q,m,slots):
    keys={"guarded":"casewise","unguarded":"uniform"}
    return frozen.primary_witness(s,c,stamps,months,y,mask,{x:q[a] for x,a in keys.items()},
        {x:m[a] for x,a in keys.items()},{(d,x):slots[d,a] for d in frozen.DESIGNS for x,a in keys.items()})


def store_json(path,obj,compressed=False):
    data=(json.dumps(obj,separators=(",",":"),allow_nan=False)+"\n").encode()
    raw=gzip.compress(data,compresslevel=6,mtime=0) if compressed else data
    core.write_once(path,raw)
    return dict(sha256=hashlib.sha256(raw).hexdigest(),stored_bytes=len(raw))


def store_csv(directory,name,rows,columns=None):
    data=core.packed(rows,columns or tuple(rows[0]));core.write_once(directory/name,data)
    return dict(rows=len(rows),sha256=hashlib.sha256(data).hexdigest())


def chosen_rows(s,c,panels,plans,y,mask):
    slots,full=frozen.schedule_rows(panels,plans,y,s,c)
    # Previously issued full forecast grids are referenced, never copied to this cohort.
    compact=[dict(clock=z["clock"],month=z["month"],arm=z["arm"],design=z["design"],rank=z["rank"],timestamp=z["timestamp"],
        direction=z["direction"],objective_p=z["objective_p"],tie_sha256=z["tie_sha256"],audit=z["a_audit_date"],feasible_states=z["feasible_states"],
        observed_hit=z["observed_hit"],min_hit=z["hit_lower"],max_hit=z["hit_upper"]) for z in full]
    return slots,compact


def certified_issues(path):
    with gzip.open(path,"rt") as f:lines=[json.loads(line) for line in f]
    cert={(z["clock"],int(z["block"]),z["arm"]):z for z in lines}
    if set(cert)!={(c,i,a) for c in frozen.CLOCKS for i in range(48) for a in WRAPPERS} or len(cert)!=len(lines):
        raise ValueError("Incomplete or repeated transform certificate")
    return cert


def score(directory,native_path,source,certs,prior_result=None):
    site=frozen.SITE.get();series,props=read_cases(native_path,directory/"transformed.csv.gz")
    plans,fees,ties=frozen.allocate(series)
    stamps=tuple(t for p in series["permanent","delayed"].values() for t in p.stamps);months=np.asarray([t[:7] for t in stamps])
    y,zero,reason,visible,mask=frozen.read_source(source,stamps)
    metadata=dict(site=site.name,field_ids=site.fields,resource_id=site.resource,arms=ALL,comparisons=231,designs=frozen.DESIGNS,
                  targets=frozen.TARGETS,states=frozen.STATES,primary="casewise_vs_uniform",secondary="subset_common_vs_hourly_common",
                  loss_gain="comparator minus candidate",hit_gain="candidate minus comparator",allowance=EPSILON,
                  excess="transformed loss minus bank loss on identical timestamps",protocol_sha256=core.sha(HERE/"OUTCOMES_PROTOCOL.md"),
                  native_panel_sha256=core.sha(native_path),transformed_sha256=core.sha(directory/"transformed.csv.gz"),
                  assessment_sha256=core.sha(source/"assessment.csv.gz"),feedback_sha256=core.sha(source/"feedback.csv.gz"),
                  census_sha256=core.sha(source.parent/"census.json"),scenario="permanent",clocks={},artifacts={})
    scores={"site":site.name,"arms":ALL,"scenarios":{"permanent":{"clocks":{}}}}
    assignments=[];witnesses=[];budgets=[];exposures=[];checked=[];budget_elapsed={}
    for (s,c),months_data in series.items():
        sel,rows=chosen_rows(s,c,months_data,plans[s,c],y,mask);assignments.extend(rows)
        q={a:np.concatenate([p.q[a] for p in months_data.values()]) for a in ALL};m={a:np.concatenate([p.m[a] for p in months_data.values()]) for a in ALL}
        witnesses.extend(witness(s,c,stamps,months,y,mask,q,m,sel));cl=scores["scenarios"][s]["clocks"][c]={}
        for level,key,ix in frozen.views(months):
            subm={a:v[ix] for a,v in m.items()}
            g=frozen.evaluate_group(y[ix],mask[ix],{a:v[ix] for a,v in q.items()},subm,{k:v[ix] for k,v in sel.items()})
            g["availability"]=frozen.availability(y[ix],visible[s][ix],mask[ix],zero[ix],reason[ix],s)
            g["budget"]=sum(len(p.stamps)//10 for mo,p in months_data.items() if key is None or mo.startswith(key))
            r25.group_class_bounds(g,y[ix],mask[ix],subm)
            if prior_result is not None:
                old=prior_result["scenarios"][s]["clocks"][c];old=old[level] if key is None else old[level][key]
                for a in BASELINES:
                    va,vb=g["arms"][a],old["arms"][a]
                    for metric in ("joint","schedules","calibration"):
                        if va[metric]!=vb[metric]:raise ValueError("Changed immutable historical forecast evaluation")
                    for cohort in frozen.TARGETS:
                        if any(va["a"][cohort][k]!=value for k,value in vb["a"][cohort].items() if k!="rank"):
                            raise ValueError("Changed prior original direct losses")
            frozen.store(cl,level,key,g)
        start=perf_counter_ns();offset=0
        for idx,(mo,p) in enumerate(months_data.items(),24):
            size=len(p.stamps);sl=slice(offset,offset+size);offset+=size
            weights,costs=props[c,mo]
            rows,exp,checks=issue_budget(site.name,c,idx,mo,p.stamps,y[sl,0],mask[sl],p.m["bank"],p.m["domain_direct"],
                         {a:p.m[a] for a in WRAPPERS},weights,costs,plans[s,c][mo],site.fields[0])
            for chk in checks:
                cr=certs[c,idx,chk["arm"]]
                if cr["N"]!=size or cr["K"]!=chk["K_protection"] or not math.isclose(chk["top_K_nats"],cr["top_k_sum_c"],abs_tol=3e-11,rel_tol=1e-12):
                    raise ValueError("Issued top-K certificate differs from reconstructed prices")
                if not math.isclose(chk["max_case_nats"],cr["max_c"],abs_tol=3e-13):raise ValueError("Issued individual bound differs")
                if cr["allowance"]!=EPSILON:raise ValueError("Different nominal allowance")
                for k in ("allowance","lower","upper","binding","common_weight","residual","projected_maximum_budget_residual","guards","order_sha256"):
                    chk[k]=cr[k]
                chk["native_work"]=json.dumps(cr["work"],sort_keys=True,separators=(",",":"))
            budgets.extend(rows);exposures.extend(exp);checked.extend(checks)
        budget_elapsed[c]=perf_counter_ns()-start
        whole=cl["all"]
        metadata["clocks"][c]=dict(intended=whole["intended"],complete=whole["complete"],K_shifts_total=whole["budget"],
            primary=whole["comparisons"]["casewise_vs_uniform"],secondary=whole["comparisons"]["subset_common_vs_hourly_common"],
            casewise=whole["arms"]["casewise"],uniform=whole["arms"]["uniform"],notes="See score_groups for every policy and 231 pairs at each time scale.")
    files=metadata["artifacts"]
    files["score_groups.json.gz"]=store_json(directory/"score_groups.json.gz",scores,True)
    for name,rows,cols in (("schedules.csv.gz",assignments,None),("schedule_ties.csv.gz",ties,None),
            ("bounds_witness.csv.gz",witnesses,r25.prior.WITNESS_FIELDS),("same_set_budgets.csv.gz",budgets,None),
            ("exposure.csv.gz",exposures,None),("issue_risk.csv.gz",checked,None)):
        files[name]=store_csv(directory,name,rows,cols)
    store_json(directory/"results.json",metadata);pricing=directory/"schedule_costs.json"
    if not pricing.exists():store_json(pricing,dict(transformed_sha256=metadata["transformed_sha256"],clocks=fees["permanent"],observed_subset_audit_ns=budget_elapsed))
    elif json.loads(pricing.read_bytes())["transformed_sha256"]!=metadata["transformed_sha256"]:raise ValueError("Mismatched shift timing input")
    return metadata


def run(site,directory):
    cfg=paths(site);source=cfg["source"];native=directory/"native" if (directory/"native"/"panels.csv.gz").is_file() and site=="broadway_2019" else cfg["native"]
    tr=json.loads((directory/"transform_receipt.json").read_bytes());nr=json.loads((native/"execution_receipt.json").read_bytes())
    if not (source.parent/"CENSUS.md").is_file() or not (source.parent/"census.json").is_file():raise ValueError("Missing source census")
    original=core.sha(native/"panels.csv.gz")
    if original!=tr["native_panel_sha256"] or original!=nr["sha256"]["panels.csv.gz"]:raise ValueError("Unverified original native panel")
    for n in ("transformed.csv.gz","transform_issues.jsonl.gz"):
        if core.sha(directory/n)!=tr["sha256"][n]:raise ValueError("Unverified transformed ledger")
    history=None
    if site!="broadway_2019":
        want={"broadway_2017":"d8f3006e45efbda62c5dc41154b6fbefab5ef60f4ab5b7e135e72cc8560df6ef",
              "fremont_2015":"85796e625efef2ff156089cc47fee6a0fc53d7d83fe1b8473696481fc1ae6056"}[site]
        if want!=core.sha(native/"results.json"):raise ValueError("Changed previous site assessment")
        history=json.loads((native/"results.json").read_bytes())
        if any(core.sha(source/n)!=v for n,v in history["source_sha256"].items()):raise ValueError("Changed historical source")
    token=frozen.SITE.set(context(site))
    try:return score(directory,native/"panels.csv.gz",source,certified_issues(directory/"transform_issues.jsonl.gz"),history)
    finally:frozen.SITE.reset(token)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--site",required=True,choices=SITES);parser.add_argument("--directory",type=Path)
    arg=parser.parse_args();run(arg.site,arg.directory or paths(arg.site)["directory"])
