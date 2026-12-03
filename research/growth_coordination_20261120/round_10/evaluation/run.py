"""Registered Seattle continuation under immediate post-hour label and lag access."""
import argparse
from collections import Counter, defaultdict
import csv
import fcntl
import gc
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import statistics
import struct
import sys
from time import perf_counter_ns
import tracemalloc

for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ[key]="1"
import numpy as np

HERE=Path(__file__).resolve().parent
R10=HERE.parent
COORD=R10.parent
NINE=COORD/"round_09/evaluation"
sys.path.insert(0,str(NINE))
spec=importlib.util.spec_from_file_location("r9_empirical",NINE/"run.py")
r9=importlib.util.module_from_spec(spec)
spec.loader.exec_module(r9)
r8=r9.r8
sys.path[:0]=[str(HERE),str(R10/"prototype")]
from outcomes import summarize
from source.continuation import iter_stream
from nomination_head import commission

GROW=("lex64","early","permutation","compressed","exact")
NEW=("permutation","compressed","exact")
ARMS=(*GROW,"main","fixed4","full","fm")
FLOATS=struct.Struct(">18d")
LOCK="33847cf1e94b6b49e9b304c209d28d38e02eb6216c174fee3928dc5cd5b14e47"
SOURCE_LOCK="242ed4f56343656df70a554374ea2c9d44ee18ee34f798858647892e292090bf"


def prepare():
    baseline=r8.OnlineLogistic()
    tree=r8.CalibratedGrowth(45,cap=32,alpha=.05)
    dates,warm,cases,tags_all=[],[],[],[]
    visits=Counter()
    work=Counter()
    previous=None
    for stamp,bits,tags,y,deployed in iter_stream():
        if previous is not None and stamp<=previous:
            raise ValueError("Seattle chronology changed")
        previous=stamp
        base=baseline.forecast(tags)
        tags_all.append(tags)
        if deployed:
            r=r8.route_of(tree,bits)
            visits[r]+=1
            cases.append((stamp,base,bits,y,r,visits[r]))
        else:
            assert not cases
            warm.append((base,bits,y))
            dates.append(stamp)
            _,leaf=tree.forecast(base,bits)
            work["warm_candidate_updates"]+=45*int(len(tree.events)+1<tree.cap)
            tree.update(base,bits,y,leaf)
        baseline.update(tags,base,y)
        work["ftrl_tag_reads"]+=len(tags)
        work["ftrl_tag_updates"]+=len(tags)
    warm=[(r8.route_of(tree,bits),base,bits,y) for base,bits,y in warm]
    shared={**work,"bank_route_visits":dict(visits),"final_ftrl_keys":len(baseline.state),
            "predicate_bits_materialized":45*(len(warm)+len(cases)),
            "router_splits":{str(i):list(e) for i,e in enumerate(tree.nodes) if isinstance(e,tuple)}}
    return dates,warm,cases,tags_all,tree,shared


def new_model(a,routes,warm,allowed):
    mode={"main":"linear","fm":"factor"}.get(a,a)
    return commission(45,routes,warm,mode,allowed_pairs=allowed if a in GROW else None)


def before_update(model,ticket,r,base):
    state=model.states[r]
    ids=[r9.IDS[tuple(pair)] for pair in state.ids]
    eta=math.log(base)-math.log1p(-base)+state.main[0]+float(state.main[1:]@ticket.signs)
    return ids,state.pair_weights.tolist(),eta


class Nominations:
    def __init__(self,arm,model,allowed):
        self.arm=arm
        self.allowed={r:{r9.IDS[tuple(x)] for x in table} for r,table in allowed.items()}
        self.records=[]
        self.hist=Counter()
        self.last={}
        self.last_closed={}
        for route in self.allowed:
            self.append(model,route,0,0,None,"warm cut")

    def append(self,model,r,case,local,stamp,cause):
        state=model.states[r]
        pair=state.candidate
        if pair is None:
            return
        pid=r9.IDS[tuple(pair)]
        resident={r9.IDS[tuple(x)] for x in state.ids}
        candidates=self.allowed[r]-resident
        last=self.last_closed.get(r)
        if self.arm in NEW and len(candidates)>1:
            candidates.discard(last)
        assert pid in candidates
        rec=dict(route=r,after_case=case,after_local_visit=local,timestamp=stamp,cause=cause,
                 pair_id=pid,pair=list(pair),eligible=len(candidates),first_confirming_local_visit=None)
        # The head may export extra numerical ranking/scan diagnostics for the actual choice.
        exposed=getattr(model,"last_nomination",None)
        if isinstance(exposed,dict) and exposed.get("route")==r and exposed.get("step")==case:
            assert exposed["eligible_count"]==len(candidates) and tuple(exposed["pair"])==tuple(pair)
            rec["kernel"]=dict(exposed)
        self.last[r]=rec
        self.hist[len(candidates)]+=1
        self.records.append(rec)

    def observe(self,model,ticket,diag,r,step,local,stamp):
        pid=diag["candidate"]
        if pid!="" and diag["age"]==1:
            rec=self.last[r]
            assert (rec["pair_id"],rec["after_local_visit"]+1)==(pid,local)
            rec["first_confirming_local_visit"]=local
        if diag["exit"]:
            self.last_closed[r]=pid
        next_pair=model.states[r].candidate
        if next_pair is not None and (diag["exit"] or ticket.candidate_pair is None):
            self.append(model,r,step,local,stamp,diag["exit"] or "end of resident skip")


def replay(rows,routes,warm,allowed,prior,pass_id,writer=None):
    detailed=writer is not None
    order=ARMS[3*pass_id:]+ARMS[:3*pass_id]
    models={}
    clocks={a:Counter() for a in ARMS}
    for a in order:
        start=perf_counter_ns()
        models[a]=new_model(a,routes,warm,allowed)
        clocks[a]["commission_ns"]=perf_counter_ns()-start
    initial={a:models[a].accounting() for a in ARMS}
    for r in routes:
        for a in GROW:
            for attr in ("main","accumulator"):
                assert np.array_equal(getattr(models["main"].states[r],attr),getattr(models[a].states[r],attr))
    digest=hashlib.sha256()
    accounts={a:r9.Exposure(routes) for a in GROW} if detailed else {}
    schedules={a:Nominations(a,models[a],allowed) for a in GROW} if detailed else {}
    names=(*ARMS,*prior[0])
    if detailed:
        probs=np.empty((len(rows),len(names)),dtype=float)
        losses=np.empty_like(probs)
    for i,(stamp,base,bits,y,r,local) in enumerate(rows):
        p,tickets={},{}
        for a in order:
            start=perf_counter_ns()
            p[a],tickets[a]=models[a].forecast(r,base,bits)
            clocks[a]["forecast_ns"]+=perf_counter_ns()-start
        if detailed:
            before={a:before_update(models[a],tickets[a],r,base) for a in GROW}
        for a in order:
            start=perf_counter_ns()
            models[a].update(r,base,bits,y,tickets[a])
            clocks[a]["update_ns"]+=perf_counter_ns()-start
        digest.update(FLOATS.pack(*(p[a] for a in ARMS),*(tickets[a].eta for a in ARMS)))
        if not detailed:
            continue
        ts=stamp.isoformat()
        row=dict(timestamp=ts,sample=len(warm)+i+1,y=y,route=r,local_visit=local,base=base)
        for a in ARMS:
            row["p_"+a]=p[a]
            row["eta_"+a]=tickets[a].eta
        for a in GROW:
            diag=accounts[a].track(models[a],tickets[a],before[a],ts,r,local,i+1,y,base,a=="early")
            schedules[a].observe(models[a],tickets[a],diag,r,i+1,local,ts)
            row.update({a+"_"+key:val for key,val in diag.items()})
        p.update(prior[i])
        for j,a in enumerate(names):
            probs[i,j]=p[a]
            if a in tickets:
                losses[i,j]=r9.loss(tickets[a].eta,y)
            else:
                row["p_"+a]=p[a]
                losses[i,j]=-math.log(p[a]) if y else -math.log1p(-p[a])
        if i==0:
            writer.writerow(row.keys())
        writer.writerow(row.values())
    final={a:models[a].accounting() for a in ARMS}
    out=None
    if detailed:
        out=summarize(rows,names,probs,losses)
        policies={a:accounts[a].finish(models[a],final[a]) for a in GROW}
        for a,policy in policies.items():
            policy["nominations"]=schedules[a].records
            policy["eligibility_histogram_at_nomination"]=dict(schedules[a].hist)
            if a in NEW:
                assert len(schedules[a].records)==final[a]["nominations"]
        out.update(warm_n=len(warm),initial=initial,final=final,policies=policies)
    return digest.hexdigest(),final,dict(order=list(order),operation_ns=clocks),out


def measure_allocation(a,routes,warm,rows,allowed):
    gc.collect()
    tracemalloc.start()
    try:
        baseline=tracemalloc.get_traced_memory()[0]
        model=new_model(a,routes,warm,allowed)
        fitted,warm_peak=tracemalloc.get_traced_memory()
        tracemalloc.reset_peak()
        for _,base,bits,y,r,_ in rows:
            p,ticket=model.forecast(r,base,bits)
            model.update(r,base,bits,y,ticket)
        held,peak=tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return dict(warm_peak_above_start_bytes=warm_peak-baseline,postwarm_current_above_start_bytes=fitted-baseline,
                deployment_peak_above_postwarm_bytes=max(0,peak-fitted),deployment_end_above_start_bytes=held-baseline)


def official(out,code):
    from controls import controls
    start=perf_counter_ns()
    dates,warm,rows,tags,tree,shared=prepare()
    prep=perf_counter_ns()-start
    routes=[r for r,node in enumerate(tree.nodes) if not isinstance(node,tuple)]
    prior,control_receipt,control_times=controls(tree,warm,rows,tags=tags)
    allowed,geometry,filter_cost=r9.build_filters(tree)
    ledgers=out/"ledgers"
    ledgers.mkdir(parents=True,exist_ok=True)
    warmfile=ledgers/"seattle_warm.csv.gz"
    witness,ranking,selected,_,_=r8.warm_witness(dates,warm,routes,warmfile)
    ledger=ledgers/"seattle.csv.gz"
    tmp=ledger.with_suffix(".staging")
    stack,file=r8.gzip_text(tmp)
    with stack:
        digest,final,elapsed,results=replay(rows,routes,warm,allowed,prior,0,csv.writer(file,lineterminator="\n"))
    assert results["initial"]["fixed4"]["selected"]==selected
    passes=[elapsed]
    for i in (1,2):
        another,last,clock,_=replay(rows,routes,warm,allowed,prior,i)
        assert digest==another and final==last,"repeated model forecasts/work differ"
        passes.append(clock)
    tmp.replace(ledger)
    ranks={a:r9.incremental_ranks(tree,final[a]["selected"]) for a in (*GROW,"fixed4")}
    results.update(protocol_sha256=LOCK,source_protocol_sha256=SOURCE_LOCK,implementation_sha256=code,
        shared_work=shared,dictionary=geometry,allowed_pairs={str(r):v.tolist() for r,v in allowed.items()},
        route_grid_rank=ranks,control_receipt=control_receipt,warm_screening=witness,warm_pair_scores=ranking,
        ledger_sha256=r8.sha(ledger),warm_ledger_sha256=r8.sha(warmfile),forecast_logit_sha256=digest,
        identical_passes=3,primary_compressed_minus_lex64_nats=results["paired_nats"]["compressed"]["lex64"])
    summary={}
    for a in ARMS:
        timing=[x["operation_ns"][a] for x in passes]
        median=statistics.median
        summary[a]=dict(commission_s=median(x["commission_ns"] for x in timing)/1e9,
                      forecast_us=median(x["forecast_ns"] for x in timing)/len(rows)/1000,
                      update_us=median(x["update_ns"] for x in timing)/len(rows)/1000,
                      total_us=median(x["forecast_ns"]+x["update_ns"] for x in timing)/len(rows)/1000)
    r8.write_doc(out/"results.json",results)
    times=dict(python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),passes=passes,
        summary=summary,filter_construction=filter_cost,shared_input_preparation_ns=prep,historical_control_timing=control_times)
    r8.write_doc(out/"timing.json",times)
    print(f"Published {len(rows)} hours, {len(prior[0])+len(ARMS)} forecasts per hour; measuring allocations.",flush=True)
    peak={a:measure_allocation(a,routes,warm,rows,allowed) for a in ARMS}
    r8.write_doc(out/"allocations.json",{"scope":"Independent untimed complete warm fit and deployment, one head at a time under tracemalloc. Prepared inputs, static filter construction and untraced process allocations are outside scope. Deployment peak above post-warm includes added state and transient workspace.","arms":peak})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir",type=Path,default=HERE)
    out=parser.parse_args().output_dir
    out.mkdir(parents=True,exist_ok=True)
    assert __debug__ and r9.require_lock(HERE/"protocol_lock.json")==LOCK
    assert r9.require_lock(HERE/"source/source_lock.json")==SOURCE_LOCK
    code=r9.require_lock(HERE/"implementation_lock.json")
    with (COORD.parent/"pivot_20261024/TRAINING.lock").open("rb") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        official(out,code)
    assert r9.require_lock(HERE/"implementation_lock.json")==code


if __name__=="__main__":
    main()
