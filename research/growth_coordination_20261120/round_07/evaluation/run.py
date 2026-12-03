"""Rebuild the four reused deployments and measure actual local search work."""
import argparse
from collections import Counter
import csv
import fcntl
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path
import platform
import statistics
import struct
import sys
import tempfile
from time import perf_counter_ns

for variable in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ[variable]="1"
import numpy as np
from account import POLICIES, StudyAccount
from baselines import NAMES, make_baseline

HERE=Path(__file__).resolve().parent
ROUND=HERE.parent
COORD=ROUND.parent
ROOT=COORD.parents[1]
SIX=COORD/"round_06"
sys.path[:0]=[str(ROUND/"prototype"),str(SIX/"evaluation"),str(COORD.parent/"continuation_20261120/application/shared_offset")]
from search_bank import SearchBank, window_id
from branch import CalibratedGrowth
from data_adapter import OnlineLogistic, iter_stream
from fresh_source import load_stream

LOCK_SHA="9fd5d8b959fb73560d216293e3b84636fac958ba736f9d6ac0096b5ca5303dae"
STREAMS=("i94","beijing","jc","air")
MATCH={"fixed3":"three_bayes","fixed4":"four_bayes","full":"full_bayes",
       "fixed3_share":"three_share","fixed4_share":"four_share","full_share":"full_share"}
MATCHED=tuple("metered_"+k for k in MATCH)
CONTROLS=(*NAMES,*MATCHED,"legacy")
HEADS=(*POLICIES,*CONTROLS)
ARMS=("ftrl",*HEADS)
PACK=struct.Struct(">"+"d"*len(ARMS))


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def locked_inputs():
    lock=HERE/"protocol_lock.json"
    if digest(lock)!=LOCK_SHA:
        raise ValueError("registration receipt checksum mismatch")
    freeze=HERE/"implementation_lock.json"
    for p in (lock,freeze):
        for rel,wanted in json.loads(p.read_bytes())["sha256"].items():
            if digest(ROOT/rel)!=wanted:
                raise ValueError(f"registered file changed: {rel}")
    return digest(freeze)


def route_index(tree,bits):
    route=0
    while isinstance(tree.nodes[route],tuple):
        j,left=tree.nodes[route]
        route=left+bits[j]
    return int(route)


def history(name):
    rows=load_stream()[0] if name=="air" else (
        (r.timestamp,r.bits,r.tags,r.y,r.deployed) for r in iter_stream(name))
    ftrl=OnlineLogistic()
    tree=CalibratedGrowth(45,cap=32,alpha=.05)
    warm,cases=[],[]
    warm_search=0
    visits=Counter()
    times=Counter()
    previous=None
    for stamp,bits,tags,y,deployed in rows:
        if previous is not None and stamp<=previous:
            raise ValueError("source timestamps must increase")
        previous=stamp
        phase="deployment" if deployed else "warm"
        t=perf_counter_ns()
        base=ftrl.forecast(tags)
        times[phase+"_ftrl_forecast"]+=perf_counter_ns()-t
        if deployed:
            route=route_index(tree,bits)
            visits[route]+=1
            cases.append((stamp,base,bits,y,route,visits[route]))
        else:
            if cases:
                raise ValueError("warm labels after deployment cut")
            warm.append((base,bits,y))
            t=perf_counter_ns()
            _,node=tree.forecast(base,bits)
            warm_search+=int(1+len(tree.events)<tree.cap)
            tree.update(base,bits,y,node)
            times["warm_tree_forecast_and_update"]+=perf_counter_ns()-t
        t=perf_counter_ns()
        ftrl.update(tags,base,y)
        times[phase+"_ftrl_update"]+=perf_counter_ns()-t
    shared={"warm_cases":len(warm),"deployment_cases":len(cases),"warm_router_leaves":1+len(tree.events),
            "warm_tree_events":tree.events,"warm_candidate_side_updates":45*warm_search,
            "warm_candidate_offset_updates":45*5*warm_search,"warm_null_grid_updates":33*warm_search,
            "warm_ftrl_tag_reads":8*len(warm),"warm_ftrl_tag_updates":8*len(warm),
            "deployment_ftrl_tag_reads":8*len(cases),"deployment_ftrl_tag_updates":8*len(cases),
            "dictionary_bits_materialized":45*(len(warm)+len(cases))}
    return warm,cases,tree,dict(times),shared


def head(name,tree,warm):
    if name in NAMES:
        return make_baseline(name,tree,warm)
    if name.startswith("metered_"):
        return SearchBank(tree,MATCH[name.removeprefix("metered_")])
    model_name=name+"_once" if name.endswith("_append") else name
    return SearchBank(tree,model_name)


def metrics(models,visits):
    return {a:(m.accounting(visits) if a in NAMES else m.accounting()) for a,m in models.items()}


def jsonable(obj):
    if isinstance(obj,np.generic):
        return obj.item()
    raise TypeError(type(obj).__name__)


def same_model_costs(a,b):
    keys=("forecast_calls","update_calls","served_candidate_forecasts","served_candidate_updates",
          "proposal_forecasts","proposal_updates","proposal_reviews","promotions","candidate_forecasts",
          "candidate_updates","incumbent_forecasts","incumbent_updates","offset_weight_updates")
    return all(a[k]==b[k] for k in keys)


def increment_work(before,after):
    # Extract monotone operation counts, omitting sizes and configuration.
    counts={}
    for k,v in after.items():
        if (type(v) is int and type(before.get(k)) is int and v!=before[k]
                and not any(x in k for x in ("bytes","budget","resident","width"))):
            counts[k]=v-before[k]
    return counts


def score(p,y):
    if not 0<p<1:
        raise ValueError("non-interior probability")
    return -math.log(p) if y else -math.log1p(-p)


def replay(cases,tree,warm,pass_id,writer=None):
    detailed=writer is not None
    pivot=(pass_id*7)%len(HEADS)
    order=HEADS[pivot:]+HEADS[:pivot]
    models,clocks={},{}
    for a in order:
        t=perf_counter_ns()
        models[a]=head(a,tree,warm)
        clocks[a]={"commission_ns":perf_counter_ns()-t,"forecast_ns":0,"update_ns":0}
    visits=Counter()
    initial=metrics(models,visits)
    monthly={}
    month_begin=initial
    study=StudyAccount() if detailed else None
    checks=dict.fromkeys(MATCH,0.)
    numerical=hashlib.sha256()
    if detailed:
        extras=["p_ftrl",*("p_"+a for a in CONTROLS)]
        writer.writerow(["sample",*study.columns,*extras])
    for i,(stamp,base,bits,y,route,local) in enumerate(cases,1):
        p={"ftrl":base}
        tickets={}
        for a in order:
            m=models[a]
            t=perf_counter_ns()
            prob,ticket=m.forecast(base,bits)
            clocks[a]["forecast_ns"]+=perf_counter_ns()-t
            p[a],tickets[a]=prob,ticket
        frames={}
        if detailed:
            for a in POLICIES:
                m=models[a]
                state=m.routes[route]
                if tickets[a].route!=route or state.visits+1!=local:
                    raise ValueError("numerical route or local visit disagrees")
                active=state.probe
                if (active is not None)!=(tickets[a].probe_p is not None):
                    raise ValueError("disagreement between resident state and executed shadow")
                slot=window_id(45,64,local-1,a.split("_")[0])
                frames[a]={"p":p[a],"served":tuple(map(int,state.ids)),
                           "scheduled":None if a.endswith("append") and len(state.ids)==4 else slot,
                           "probe":active,"review_before":m._work["proposal_reviews"]}
        for a in order:
            m=models[a]
            if a in NAMES and a!="additive":
                t=perf_counter_ns()
                m.native_update(base,y,tickets[a])
            else:
                t=perf_counter_ns()
                m.update(base,bits,y,tickets[a])
            clocks[a]["update_ns"]+=perf_counter_ns()-t
        for a in MATCH:
            checks[a]=max(checks[a],abs(p[a]-p["metered_"+a]))
        numerical.update(PACK.pack(*(p[a] for a in ARMS)))
        visits[route]+=1
        if not detailed:
            continue
        for a,f in frames.items():
            m=models[a]
            f["review"]=m._work["proposal_reviews"]!=f.pop("review_before")
            event=m.last_event
            recent=event if event is not None and event["step"]==i else {}
            f["admission"],f["eviction"]=recent.get("incoming"),recent.get("outgoing")
        row=study.observe(stamp,y,route,local,frames)
        writer.writerow([len(warm)+i,*(row[k] for k in study.columns),p["ftrl"],*(p[a] for a in CONTROLS)])
        month=stamp.strftime("%Y-%m")
        if month not in monthly:
            monthly[month]={"losses":{a:[] for a in ARMS},"n":0}
        block=monthly[month]
        block["n"]+=1
        for a in ARMS:
            block["losses"][a].append(score(p[a],y))
        if i==len(cases) or cases[i][0].month!=stamp.month or cases[i][0].year!=stamp.year:
            after=metrics(models,visits)
            block["model_operations"]={a:increment_work(month_begin[a],after[a]) for a in HEADS}
            block["loss_nats"]={a:math.fsum(v) for a,v in block.pop("losses").items()}
            month_begin=after
    final=metrics(models,visits)
    for a,v in checks.items():
        if v>1e-10 or not same_model_costs(final[a],final["metered_"+a]):
            raise ValueError(f"native/metered comparator mismatch: {a} with {v}")
    aggregate=None
    if detailed:
        report=study.finish({a:final[a] for a in POLICIES})
        totals={a:math.fsum(b["loss_nats"][a] for b in monthly.values()) for a in ARMS}
        for a in POLICIES:
            for month,b in report["monthly"].items():
                assert abs(b["loss_nats"][a]-monthly[month]["loss_nats"][a])<1e-9
        aggregate={"warm_n":len(warm),"n":len(cases),"start":cases[0][0].isoformat(),"end":cases[-1][0].isoformat(),
                   "initial":initial,"final":final,"native_metered_max_abs_probability_difference":checks,
                   "loss_nats":totals,"months":monthly,"schedule":report}
    return numerical.hexdigest(),final,{"order":order,"heads":clocks},aggregate


def timing(passes,n,preparation):
    summary={}
    for a in HEADS:
        summary[a]={}
        measurements=[p["heads"][a] for p in passes]
        for k in ("forecast_ns","update_ns","commission_ns"):
            scale=1000 if k=="commission_ns" else 1000*n
            values=[m[k]/scale for m in measurements]
            key="commission_us" if k=="commission_ns" else k[:-3]+"_us_per_case"
            summary[a][key]={"median":statistics.median(values),"range":[min(values),max(values)]}
        totals=[(m["forecast_ns"]+m["update_ns"])/(1000*n) for m in measurements]
        summary[a]["total_us_per_case"]={"median":statistics.median(totals),"range":[min(totals),max(totals)]}
    return {"calls":summary,"raw_passes":passes,"shared_ftrl_and_warm_ns":preparation}


def write_json(path,doc):
    path.write_text(json.dumps(doc,indent=2,allow_nan=False,default=jsonable)+"\n")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir",type=Path,default=HERE)
    out=parser.parse_args().output_dir
    ledgers=out/"ledgers"
    ledgers.mkdir(exist_ok=True,parents=True)
    frozen=locked_inputs()
    result={"registration_sha256":LOCK_SHA,"implementation_sha256":frozen,"streams":{}}
    clocks={"python":platform.python_version(),"numpy":np.__version__,"platform":platform.platform(),"streams":{}}
    for stream in STREAMS:
        with (COORD.parent/"pivot_20261024/TRAINING.lock").open("rb") as training:
            fcntl.flock(training,fcntl.LOCK_EX)
            warm,cases,tree,prep,shared=history(stream)
            timings=[]
            with tempfile.TemporaryDirectory(dir=ledgers) as staging:
                path=Path(staging)/(stream+".csv.gz")
                with path.open("wb") as f, gzip.GzipFile(fileobj=f,mode="wb",mtime=0,filename="") as gz, \
                     io.TextIOWrapper(gz,encoding="utf-8",newline="") as txt:
                    first,last,t,report=replay(cases,tree,warm,0,csv.writer(txt,lineterminator="\n"))
                timings.append(t)
                for repeat in (1,2):
                    h,account,t,_=replay(cases,tree,warm,repeat)
                    if h!=first or last!=account:
                        raise ValueError(f"{stream}: replay changed a probability or counter")
                    timings.append(t)
                report["ledger_sha256"]=digest(path)
                path.replace(ledgers/path.name)
            report["all_forecasts_sha256"]=first
            report["shared_work"]=shared
            report["passes_with_identical_numerics"]=len(timings)
            result["streams"][stream]=report
            clocks["streams"][stream]=timing(timings,len(cases),prep)
        print(f"{stream}: {len(cases)} hours, three exact replays, ledger {report['ledger_sha256']}",flush=True)
    assert frozen==locked_inputs()
    write_json(out/"results.json",result)
    write_json(out/"timing.json",clocks)


if __name__=="__main__":
    main()
