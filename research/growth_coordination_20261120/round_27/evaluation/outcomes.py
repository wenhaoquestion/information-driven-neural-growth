"""Original R27 retrospective field assessment. No solver or learner is imported."""
import argparse
from contextlib import ExitStack
import csv
from datetime import datetime
import gzip
import hashlib
import importlib.util
from itertools import groupby
import json
import math
from pathlib import Path
import sys
from time import perf_counter_ns
import numpy as np

from cohorts import ARMS as NEW,PROTECTED,BASELINES,KEYS,STATES,SITES,HERE,ROUND26,paths
from envelopes import EPS,cardinality_rows,classifications,excess,expected,precise_gain,risk_rows,valuation
from field_io import sig

OLD=(*PROTECTED,*BASELINES);ALL=(*NEW,*OLD)
PREVIOUS_SCORES={"broadway_2019":"cb2a3e2e0e88dba0bfca6d706b05640580d3c92fd75b28f4f1af1f99b1b7c857","broadway_2017":"617fa79de0cf36acf938bf2cce8625860b2175a8a9bc4b164ed2dfbbf0a75fe7","fremont_2015":"391b49e09cc13017ef1f13afd3cc46a79482dac943d0bb95bf5a95702739acc2"}
# R26 uses bare local imports for cohorts and risk. Bind those within its own module load.
def prior_module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROUND26/file)
    mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod;spec.loader.exec_module(mod);return mod

current={k:sys.modules.get(k) for k in ("cohorts","risk")}
try:
    prior_module("cohorts","cohorts.py");risk=prior_module("risk","risk.py");r26=prior_module("field_r26_outcomes","outcomes.py")
finally:
    for key,v in current.items():
        if v is None:sys.modules.pop(key,None)
        else:sys.modules[key]=v
frozen=r26.frozen;core=r26.core;fields=r26.r25.prior.fields;columns=r26.r25.prior.columns;frozen.ARMS=ALL


def issues(file):
    with gzip.open(file,"rt") as f:z=[json.loads(line) for line in f]
    rec={(r["clock"],int(r["block"]),r["arm"]):r for r in z}
    if len(z)!=192 or set(rec)!={(c,i,a) for c in frozen.CLOCKS for i in range(48) for a in NEW}:raise ValueError("Incomplete issue certificates")
    return rec


def historical_match(g,prior):
    if g["availability"]!=prior["availability"] or g["budget"]!=prior["budget"]:raise ValueError("Changed coverage or staffing quota")
    for name in OLD:
        a,b=g["arms"][name],prior["arms"][name]
        if any(a[k]!=b[k] for k in ("joint","schedules","calibration")):raise ValueError("Changed historical absolute joint, calibration or schedule")
        for target,stats in b["a"].items():
            if any(a["a"][target][k]!=v for k,v in stats.items() if k!="rank"):raise ValueError("Changed original measured prices or bounds")
            val=stats["observed_nats"];rank=None if val is None else 1+sum(g["arms"][k]["a"][target]["observed_nats"]<val for k in OLD)
            if rank!=stats["rank"]:raise ValueError("Changed original cohort ranking")
    if any(g["comparisons"].get(k)!=v for k,v in prior["comparisons"].items()):raise ValueError("Changed historical paired price/bounds")
    if len(prior["comparisons"])!=231:raise ValueError("Historical pair catalogue incomplete")


def read_cases(cfg,d,cert):
    out={("permanent",c):{} for c in frozen.CLOCKS};extra={};values=[];cert_checks=[];seen=set();site=frozen.SITE.get()
    wanted=(fields(BASELINES),fields(PROTECTED)|{k+a for a in PROTECTED for k in ("u_","c_")},fields(NEW)|{"c_"+a for a in NEW})
    with ExitStack() as stack:
        inputs=(cfg["native"]/"panels.csv.gz",cfg["prior"]/"transformed.csv.gz",d/"allocated.csv.gz")
        readers=[csv.DictReader(stack.enter_context(gzip.open(path,"rt",newline=""))) for path in inputs]
        if any(set(r.fieldnames)!=h for r,h in zip(readers,wanted)):raise ValueError("Unexpected original panel schema")
        for key,lr in groupby(zip(*readers,strict=True),lambda row:tuple(row[0][k] for k in KEYS[:6])):
            s,c,phase,idx,mo,issue=key;idx=int(idx);left,mid,right=zip(*lr)
            if (c,idx) in seen or c not in frozen.CLOCKS or s!="permanent" or idx not in range(48):raise ValueError("Duplicate or invalid issue")
            seen.add((c,idx))
            if mo!=f"{site.start-2+idx//12}-{idx%12+1:02d}" or phase!=("warm" if idx<24 else "scored"):raise ValueError("Invalid issue period")
            if any(x[k]!=z[k] or x[k]!=w[k] for x,z,w in zip(left,mid,right) for k in KEYS):raise ValueError("Different original panels")
            stamps=tuple(r["timestamp"] for r in left);physical=tuple(map(datetime.fromisoformat,stamps));at=datetime.fromisoformat(issue)
            if at.tzinfo is None or not all(t[:7]==mo for t in stamps) or any(t.tzinfo is None or t<at for t in physical) or any(t>=u for t,u in zip(physical,physical[1:])):raise ValueError("Invalid physical issue")
            q,m={},{}
            for armset,rs in ((BASELINES,left),(PROTECTED,mid),(NEW,right)):
                joint,scalar=columns(rs,armset);q.update(joint);m.update(scalar)
            source={a:np.array([float(r["c_"+a]) for r in right]) for a in NEW}
            head=dict(clock=c,phase=phase,block=idx,month=mo)
            vals=valuation(head,m["bank"],m["domain_direct"],m);values.extend(vals)
            by_arm={r["arm"]:r for r in vals}
            chosen=classifications(cert[c,idx,"menu"]["menu_choice"])
            precisely=precise_gain(m["domain_direct"],m["allocator"],m["menu"])
            margin=precise_gain(m["domain_direct"],m[chosen],m["subset_common" if chosen=="casewise" else "casewise"])
            for a in NEW:
                z=cert[c,idx,a];p=m[a];n=len(p);k=max(1,n//10)
                if (z["N"],z["K"],z["phase"],z["month"])!=(n,k,phase,mo) or sig(q[a],p)!=z["sha256"]:raise ValueError("Unreconciled issuer signature")
                if not np.array_equal(q[a][p==m["bank"]],q["bank"][p==m["bank"]]):raise ValueError("Unchanged scalar altered the bank joint")
                dd=excess(m["bank"],p);cost=dd.max(1);top=math.fsum(np.sort(cost)[-k:])
                if (not np.allclose(source[a],cost,atol=1.2e-13,rtol=2e-11) or top>k*EPS+2e-12 or
                    not math.isclose(top,z["top_k_sum_c"],abs_tol=3e-11)):raise ValueError("Invalid original risk certificate")
                if not math.isclose(z["objective"],by_arm[a]["candidate_valued_nats"],rel_tol=3e-12,abs_tol=3e-11):raise ValueError("Original and reconstructed valuation differ")
                cert_checks.append(dict(**head,arm=a,menu_choice=chosen,path=z["path"],N=n,K=k,top_K_nats=top,max_singleton_nats=float(cost.max()),
                    nominal_budget=k*EPS,actual_budget_residual=top-k*EPS,objective=by_arm[a]["candidate_valued_nats"],reported_gap_bound=z["gap_bound"],
                    primary_valued_gain_nats=by_arm["menu"]["candidate_valued_gain_of_allocator_nats"],primary_valued_gain_decimal_nats=str(precisely),
                    menu_winning_margin_decimal_nats=str(margin),subtraction_of_large_objectives_nats=z.get("menu_minus_allocator_objective_nats"),
                    max_case_reconstruction_error=float(np.max(abs(cost-source[a]))),joint_identical=bool(np.array_equal(q["menu"],q["allocator"])),
                    identical=int((m["allocator"]==m["menu"]).sum()),materially_changed=int((abs(m["allocator"]-m["menu"])>1e-12).sum()),
                    certificate=json.dumps(z["certificate"],separators=(",",":"),sort_keys=True),work=json.dumps(z["work"],separators=(",",":"),sort_keys=True)))
            alt="casewise" if chosen=="subset_common" else "subset_common"
            v=expected(excess(m[chosen],m[alt]),m["domain_direct"])
            if v< -3e-12 or not np.array_equal(m["menu"],m[chosen]) or not np.array_equal(q["menu"],q[chosen]):raise ValueError("Menu failed original constituent/valuation check")
            if np.array_equal(m["casewise"],m["subset_common"]) and chosen!="casewise":raise ValueError("Menu tie rule")
            if idx>=24:
                out[s,c][mo]=frozen.Panel(mo,issue,stamps,q,m);extra[c,mo]=source
    if len(seen)!=96:raise ValueError("Missing original issue")
    for key,panels in out.items():
        if tuple(panels)!=site.months or any((p.stamps,p.issue)!=(out["permanent","delayed"][m].stamps,out["permanent","delayed"][m].issue) for m,p in panels.items()):
            raise ValueError("Misaligned clocks")
    return out,extra,values,cert_checks


def joint_gains(a,b):
    delta=a-b
    out=np.log(a)-np.log(b);small=abs(delta)<.5*b
    out[small]=np.log1p(delta[small]/b[small]);return out


def stable_comparisons(g,y,audit,q,m):
    labels=y[:,0];masks=dict(zip(frozen.TARGETS,(audit,np.ones(len(y),bool),~audit)))
    feasible,known,truth=core.disposition(y)
    for name,z in g["comparisons"].items():
        a,b=name.split("_vs_")
        if a not in NEW:continue
        dd=excess(m[a],m[b]);j=joint_gains(q[a],q[b]);z["joint"]=frozen.joint_score(j,feasible,known,truth)
        for target,mask in masks.items():
            stat=frozen.a_score(dd,labels,mask);unknown=dd[mask&(labels<0)]
            for idx,cls in enumerate(("quiet","busy")):
                v=stat["by_class"][cls];constant=v["additive_nats"]
                v["class_gain_lower_nats"]=constant+core.total(np.minimum(unknown[:,idx],0))
                v["class_gain_upper_nats"]=constant+core.total(np.maximum(unknown[:,idx],0))
            z["a"][target]=stat
        z["max_abs_joint_vs_a_state_gain_difference_nats"]=float(np.max(abs(j-dd[:,frozen.KNOWN[:,0]])))


def core_witness(c,stamps,months,y,mask,q,m,sel):
    ok,full,_=core.disposition(y)
    direct=excess(m["allocator"],m["menu"])[:,frozen.KNOWN[:,0]]
    jl=joint_gains(q["allocator"],q["menu"]);result=[]
    terms=[("withheld_a_loss",direct,mask&(y[:,0]<0)),("all_a_loss",direct,y[:,0]<0),("joint_loss",jl,~full)]
    for d in frozen.DESIGNS:
        h=frozen.HIT[d];terms.append((d+"_hits",h[sel[d,"allocator"]]-h[sel[d,"menu"]],y[:,0]<0 if d=="a" else ~full))
    for kind,delta,sub in terms:
        for i in np.flatnonzero(sub):
            feasible=np.flatnonzero(ok[i]);lo=feasible[np.argmin(delta[i,feasible])];hi=feasible[np.argmax(delta[i,feasible])]
            result.append(dict(scenario="permanent",clock=c,month=months[i],timestamp=stamps[i],quantity=kind,
                feasible_states="|".join(STATES[j] for j in feasible),min_state=STATES[lo],min_gain=float(delta[i,lo]),max_state=STATES[hi],max_gain=float(delta[i,hi])))
    return result


def score(site,d,cfg,cert,history):
    series,extras,val,c_check=read_cases(cfg,d,cert)
    plans,fees,ties=frozen.allocate(series)
    stamps=tuple(t for p in series["permanent","delayed"].values() for t in p.stamps);months=np.array([t[:7] for t in stamps])
    y,zero,reason,visible,audit=frozen.read_source(cfg["source"],stamps)
    slots=[];missing=[];budgets=[];envelopes=[];service=[];cards=[];elapsed={}
    groups=dict(site=site,arms=ALL,scenarios={"permanent":{"clocks":{}}})
    newhash=core.sha(d/"allocated.csv.gz")
    meta=dict(site=site,field_ids=frozen.SITE.get().fields,arms=ALL,comparisons=276,clocks={},loss_gain="comparator loss minus candidate loss",
        hit_gain="candidate hits minus comparator hits",risk_excess="own loss minus bank loss on identical timestamps",primary="allocator_vs_menu",
        cohort="retrospective",prior_scores_sha256=PREVIOUS_SCORES.get(site),allocated_sha256=newhash,originals_rechecked=len(OLD),
        source_assessment_sha256=core.sha(cfg["source"]/"assessment.csv.gz"),source_feedback_sha256=core.sha(cfg["source"]/"feedback.csv.gz"),
        native_panel_sha256=core.sha(cfg["native"]/"panels.csv.gz"),r26_protected_panel_sha256=core.sha(cfg["prior"]/"transformed.csv.gz"),
        field_protocol_sha256=core.sha(HERE/"OUTCOMES_PROTOCOL.md"),artifacts={})
    for (s,c),panels in series.items():
        sel,rows=r26.chosen_rows(s,c,panels,plans[s,c],y,audit);slots.extend(rows)
        q={a:np.concatenate([p.q[a] for p in panels.values()]) for a in ALL};m={a:np.concatenate([p.m[a] for p in panels.values()]) for a in ALL}
        missing.extend(core_witness(c,stamps,months,y,audit,q,m,sel))
        cards.extend(cardinality_rows(c,site,y[:,0],audit,m["bank"],m["domain_direct"],m["allocator"],m["menu"]))
        reached=audit&(y[:,0]<0)&(m["bank"]!=m["domain_direct"])
        witness_digest=hashlib.sha256("".join(t+"\n" for t,k in zip(stamps,reached) if k).encode()).hexdigest()
        if history is not None:
            custody=json.loads((HERE/"source/verification.json").read_bytes())["cohorts"][site]
            if witness_digest!=custody["missing_reached_stamps_sha256"][c] or (site=="broadway_2019" and reached.sum()!=455):
                raise ValueError("Original changed-and-missing cohort differs from its pre-issued physical timestamp commitment")
        cl=groups["scenarios"][s]["clocks"][c]={}
        for level,key,ix in frozen.views(months):
            m0={a:v[ix] for a,v in m.items()}
            g=frozen.evaluate_group(y[ix],audit[ix],{a:v[ix] for a,v in q.items()},m0,{k:v[ix] for k,v in sel.items()})
            g["availability"]=frozen.availability(y[ix],visible[s][ix],audit[ix],zero[ix],reason[ix],s)
            g["budget"]=sum(len(p.stamps)//10 for month,p in panels.items() if key is None or month.startswith(key))
            r26.r25.group_class_bounds(g,y[ix],audit[ix],m0)
            stable_comparisons(g,y[ix],audit[ix],{a:v[ix] for a,v in q.items()},m0)
            if history is not None:
                old=history["scenarios"][s]["clocks"][c];historical_match(g,old[level] if key is None else old[level][key])
            frozen.store(cl,level,key,g)
        start=perf_counter_ns();pos=0
        for idx,(mo,p) in enumerate(panels.items(),24):
            stop=pos+len(p.stamps);tag=dict(site=site,clock=c,block=idx,month=mo)
            b,e,v=risk_rows(tag,p.stamps,frozen.SITE.get().fields[0],p.m["bank"],p.m["domain_direct"],p.m,extras[c,mo],y[pos:stop,0],audit[pos:stop],plans[s,c][mo],risk.subset_metrics)
            budgets.extend(b);envelopes.extend(e);service.extend(v);pos=stop
        elapsed[c]=perf_counter_ns()-start
        trial=cl["all"]["comparisons"]["allocator_vs_menu"];g=cl["all"]
        meta["clocks"][c]=dict(intended=g["intended"],withheld=g["availability"]["audit_dates_intended_hours"],complete=g["complete"],
                    primary=trial,allocator=g["arms"]["allocator"],menu=g["arms"]["menu"],
                    originally_reached_unknown=int(reached.sum()),originally_reached_unknown_stamps_sha256=witness_digest,
                    exact_forecast_ties_total=int(np.sum(m["allocator"]==m["menu"])),exact_joint_ties_total=int(np.all(q["allocator"]==q["menu"],axis=1).sum()),
                    exact_forecast_ties_valid_held=int(np.sum(audit&(y[:,0]>=0)&(m["allocator"]==m["menu"]))))
    if history is not None:
        old=json.loads((cfg["prior"]/"results.json").read_bytes())["artifacts"]
        for path,all_rows in (("schedules.csv.gz",slots),("schedule_ties.csv.gz",ties)):
            baseline_rows=[r for r in all_rows if r["arm"] in OLD]
            if hashlib.sha256(core.packed(baseline_rows,tuple(baseline_rows[0]))).hexdigest()!=old[path]["sha256"]:
                raise ValueError("Historical action memberships or tie evidence changed")
    files=meta["artifacts"];files["score_groups.json.gz"]=r26.store_json(d/"score_groups.json.gz",groups,True)
    for name,rows,cols in (("schedules.csv.gz",slots,None),("schedule_ties.csv.gz",ties,None),("bounds_witness.csv.gz",missing,r26.r25.prior.WITNESS_FIELDS),
        ("same_set_budgets.csv.gz",budgets,None),("size_envelopes.csv.gz",envelopes,None),("exposure.csv.gz",service,None),("valuation.csv.gz",val,None),
        ("issue_risk.csv.gz",c_check,None),("missing_cardinality.csv.gz",cards,None)):
        files[name]=r26.store_csv(d,name,rows,cols)
    r26.store_json(d/"results.json",meta)
    if not (d/"schedule_costs.json").exists():r26.store_json(d/"schedule_costs.json",dict(allocated_sha256=newhash,clocks=fees["permanent"],subset_audit_ns=elapsed))
    return meta


def run(site,d):
    cfg=paths(site);prior=cfg["prior"]
    if core.sha(prior/"score_groups.json.gz")!=PREVIOUS_SCORES[site]:raise ValueError("Different R26 scores")
    old=json.loads((prior/"results.json").read_bytes());rec=json.loads((d/"allocation_receipt.json").read_bytes())
    if rec["site"]!=site or any(rec[k]!=old[k] for k in ("native_panel_sha256","transformed_sha256")):
        raise ValueError("Allocation is not bound to the archived native and protected inputs")
    for f in ("allocated.csv.gz","allocation_issues.jsonl.gz"):
        if core.sha(d/f)!=rec["sha256"][f]:raise ValueError("Unverified allocation ledger")
    for path,key in ((cfg["native"]/"panels.csv.gz","native_panel_sha256"),(prior/"transformed.csv.gz","transformed_sha256"),(cfg["source"]/"assessment.csv.gz","assessment_sha256"),(cfg["source"]/"feedback.csv.gz","feedback_sha256")):
        if core.sha(path)!=old[key]:raise ValueError("Different original site inputs")
    with gzip.open(prior/"score_groups.json.gz","rt") as f:history=json.load(f)
    token=frozen.SITE.set(r26.context(site))
    try:return score(site,d,cfg,issues(d/"allocation_issues.jsonl.gz"),history)
    finally:frozen.SITE.reset(token)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--site",choices=SITES,required=True);parser.add_argument("--directory",type=Path)
    arg=parser.parse_args();run(arg.site,arg.directory or paths(arg.site)["directory"])
