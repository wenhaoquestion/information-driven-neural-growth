"""Immediate-feedback Seattle factor-birth study, 2017–2022 warm and 2023–2024 issued."""
import argparse
from collections import Counter
import csv
import fcntl
import gc
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import statistics
import struct
import sys
from time import perf_counter_ns
import tracemalloc
import math

for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ[key]="1"
import numpy as np

HERE=Path(__file__).resolve().parent
ROUND=HERE.parent
COORD=ROUND.parent
PROJECT=COORD.parents[1]
NINE=COORD/"round_09/evaluation"
sys.path.insert(0,str(NINE))
spec=importlib.util.spec_from_file_location("r9_registered_heads",NINE/"run.py")
r9=importlib.util.module_from_spec(spec)
spec.loader.exec_module(r9)
r8=r9.r8
sys.path[:0]=[str(HERE),str(ROUND/"prototype")]
from birth_head import commission
from events import GATED, SEARCH, Trace, loss
from outcomes import summarize
from controls import controls
from source.continuation import iter_stream

ARMS=(*GATED,"rank1","rank2","cut","exact","linear","full_scaled")
WITH_DICTIONARY=(*GATED,"cut","exact")
PACK=struct.Struct(">18d")
LOCK="8b244dd939b2c02106c4435fe35332136e2118253c48f483f16ca292adb534ab"


def prepare():
    ftrl=r8.OnlineLogistic()
    tree=r8.CalibratedGrowth(45,cap=32,alpha=.05)
    dates,warm,cases,tags_all=[],[],[],[]
    visits=Counter()
    times=Counter()
    warm_candidates=0
    previous=None
    for stamp,bits,tags,y,deployed in iter_stream():
        if previous is not None and stamp<=previous:
            raise ValueError("time order")
        previous=stamp
        phase="deployment" if deployed else "warm"
        tags_all.append(tags)
        start=perf_counter_ns()
        q=ftrl.forecast(tags)
        times[phase+"_ftrl_forecast_ns"]+=perf_counter_ns()-start
        if deployed:
            start=perf_counter_ns()
            r=r8.route_of(tree,bits)
            times["deployment_route_ns"]+=perf_counter_ns()-start
            visits[r]+=1
            cases.append((stamp,q,bits,y,r,visits[r]))
        else:
            assert not cases
            dates.append(stamp)
            warm.append((q,bits,y))
            start=perf_counter_ns()
            _,leaf=tree.forecast(q,bits)
            warm_candidates+=int(len(tree.events)+1<tree.cap)
            tree.update(q,bits,y,leaf)
            times["warm_router_forecast_update_ns"]+=perf_counter_ns()-start
        start=perf_counter_ns()
        ftrl.update(tags,q,y)
        times[phase+"_ftrl_update_ns"]+=perf_counter_ns()-start
    start=perf_counter_ns()
    warm=[(r8.route_of(tree,x),q,x,y) for q,x,y in warm]
    times["assignment_to_final_warm_routes_ns"]=perf_counter_ns()-start
    work={"warm_n":len(warm),"warm_router_candidates_updated":45*warm_candidates,
          "ftrl_reads_and_updates_each":sum(map(len,tags_all)),"final_ftrl_keys":len(ftrl.state),
          "route_visits":dict(visits),"router_splits":{str(i):list(e) for i,e in enumerate(tree.nodes) if isinstance(e,tuple)}}
    return dates,warm,cases,tags_all,tree,work,times


def new_model(arm,routes,warm,allowed):
    return commission(45,routes,warm,arm,allowed_pairs=allowed if arm in WITH_DICTIONARY else None)


def replay(rows,routes,warm,allowed,prior,iteration,writer=None):
    order=ARMS[3*iteration:]+ARMS[:3*iteration]
    models={}
    clocks={a:Counter() for a in ARMS}
    for a in order:
        start=perf_counter_ns()
        models[a]=new_model(a,routes,warm,allowed)
        clocks[a]["commission_ns"]=perf_counter_ns()-start
    initial={a:models[a].accounting() for a in ARMS}
    for r in routes:
        for a in (*GATED,"cut"):
            for attr in ("main","accumulator","factors","factor_accumulator"):
                assert np.array_equal(getattr(models[a].states[r],attr),getattr(models["rank1"].states[r],attr))
    detailed=writer is not None
    digest=hashlib.sha256()
    issued=(*ARMS,*prior[0])
    if detailed:
        trace=Trace(models,routes,allowed)
        probabilities=np.empty((len(rows),len(issued)))
        losses=np.empty_like(probabilities)
    opened=set()
    for i,(stamp,q,bits,y,r,local) in enumerate(rows):
        p,tk={},{}
        phase="postbirth" if r in opened else "prebirth_or_trigger"
        for a in order:
            start=perf_counter_ns()
            p[a],tk[a]=models[a].forecast(r,q,bits)
            duration=perf_counter_ns()-start
            clocks[a]["forecast_ns"]+=duration
            if a in GATED:
                clocks[a][phase+"_forecast_ns"]+=duration
        if detailed:
            diag=trace.observe_issue(models,tk,p,r,q,stamp,local,i+1,y)
        for a in order:
            start=perf_counter_ns()
            models[a].update(r,q,bits,y,tk[a])
            duration=perf_counter_ns()-start
            clocks[a]["update_ns"]+=duration
            if a in GATED:
                clocks[a][phase+"_update_ns"]+=duration
                clocks[a][phase+"_visits"]+=1
        b=models["selected"].last_birth
        if b and b["step"]==i+1:
            opened.add(r)
        digest.update(PACK.pack(*(p[a] for a in ARMS),*(tk[a].eta for a in ARMS)))
        if not detailed:
            continue
        diag.update(trace.observe_update(models,tk,r,stamp,local,i+1,y))
        row=dict(timestamp=stamp.isoformat(),sample=len(warm)+i+1,y=y,route=r,local_visit=local,base=q)
        p.update(prior[i])
        for j,a in enumerate(issued):
            row["p_"+a]=p[a]
            probabilities[i,j]=p[a]
            if a in tk:
                row["eta_"+a]=tk[a].eta
                losses[i,j]=loss(tk[a].eta,y)
            else:
                losses[i,j]=-math.log(p[a]) if y else -math.log1p(-p[a])
        row.update(diag)
        if i==0:
            writer.writerow(row.keys())
        writer.writerow(row.values())
    final={a:models[a].accounting() for a in ARMS}
    out=None
    if detailed:
        out=summarize(rows,issued,probabilities,losses)
        births,search=trace.finish(models,final)
        out.update(warm_n=len(warm),initial=initial,final=final,births=births,search=search,
                   opened_routes=len(opened),censored_routes=len(routes)-len(opened))
    return digest.hexdigest(),final,dict(order=list(order),operation_ns=clocks),out


def allocation(a,routes,warm,cases,allowed):
    gc.collect()
    tracemalloc.start()
    try:
        baseline=tracemalloc.get_traced_memory()[0]
        model=new_model(a,routes,warm,allowed)
        fitted,peak_warm=tracemalloc.get_traced_memory()
        tracemalloc.reset_peak()
        for _,q,x,y,r,_ in cases:
            _,ticket=model.forecast(r,q,x)
            model.update(r,q,x,y,ticket)
        held,peak_scored=tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return dict(warm_peak_above_start_bytes=peak_warm-baseline,postwarm_current_above_start_bytes=fitted-baseline,
                deployment_peak_above_postwarm_bytes=max(0,peak_scored-fitted),deployment_end_above_start_bytes=held-baseline)


def study(out,code):
    t=perf_counter_ns()
    dates,warm,cases,tags,tree,shared,input_time=prepare()
    prep=perf_counter_ns()-t
    routes=[r for r,n in enumerate(tree.nodes) if not isinstance(n,tuple)]
    prior,context,native_times=controls(tree,warm,cases,tags=tags)
    allowed,geometry,filter_cost=r9.build_filters(tree)
    ld=out/"ledgers"
    ld.mkdir(parents=True,exist_ok=True)
    warmfile=ld/"seattle_warm.csv.gz"
    stack,file=r8.gzip_text(warmfile)
    with stack:
        writer=csv.writer(file,lineterminator="\n")
        writer.writerow(("timestamp","route","base","bits","y"))
        for stamp,(r,q,x,y) in zip(dates,warm,strict=True):
            writer.writerow((stamp.isoformat(),r,q,"".join(str(int(v)) for v in x),y))
    path=ld/"seattle.csv.gz"
    tmp=path.with_suffix(".staging")
    stack,file=r8.gzip_text(tmp)
    with stack:
        first,reference,timing,result=replay(cases,routes,warm,allowed,prior,0,csv.writer(file,lineterminator="\n"))
    passes=[timing]
    for i in (1,2):
        digest,last,timing,_=replay(cases,routes,warm,allowed,prior,i)
        assert digest==first and last==reference,"numerical replay differs across timing passes"
        passes.append(timing)
    tmp.replace(path)
    for a,s in context["loss_nats"].items():
        assert abs(s-result["loss_nats"][a])<1e-8
    result.update(protocol_sha256=LOCK,implementation_sha256=code,identical_passes=3,
        primary_selected_minus_rank2_nats=result["paired_nats"]["selected"]["rank2"],
        shared_work=shared,control_receipt=context,dictionary=geometry,
        allowed_pairs={str(r):pairs.tolist() for r,pairs in allowed.items()},
        ledger_sha256=r8.sha(path),warm_ledger_sha256=r8.sha(warmfile),forecast_logit_sha256=first)
    summary={}
    for a in ARMS:
        t=[p["operation_ns"][a] for p in passes]
        med=statistics.median
        summary[a]=dict(commission_s=med(v["commission_ns"] for v in t)/1e9,
            forecast_us=med(v["forecast_ns"] for v in t)/len(cases)/1000,
            update_us=med(v["update_ns"] for v in t)/len(cases)/1000,
            total_us=med(v["forecast_ns"]+v["update_ns"] for v in t)/len(cases)/1000)
    r8.write_doc(out/"results.json",result)
    r8.write_doc(out/"timing.json",dict(python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),
        summary=summary,passes=passes,filter_construction=filter_cost,shared_input_preparation_ns=prep,
        shared_operation_ns=input_time,historical_control_timing=native_times))
    print(f"{len(warm)} warm, {len(cases)} scored; all 3 passes identical. Tracing allocations.",flush=True)
    r8.write_doc(out/"allocations.json",{"scope":"Independent complete warm and deployment passes, standalone heads under tracemalloc, with prepared inputs and prior filter construction excluded. Scored peak includes changes to model state and numerical temporaries.",
        "arms":{a:allocation(a,routes,warm,cases,allowed) for a in ARMS}})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir",type=Path,default=HERE)
    out=parser.parse_args().output_dir
    out.mkdir(parents=True,exist_ok=True)
    assert __debug__ and r9.require_lock(HERE/"protocol_lock.json")==LOCK
    code=r9.require_lock(HERE/"implementation_lock.json")
    with (COORD.parent/"pivot_20261024/TRAINING.lock").open("rb") as guard:
        fcntl.flock(guard,fcntl.LOCK_EX)
        study(out,code)
    assert r9.require_lock(HERE/"implementation_lock.json")==code


if __name__=="__main__":
    main()
