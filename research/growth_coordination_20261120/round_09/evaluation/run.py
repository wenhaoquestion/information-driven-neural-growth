"""Replay four registered duration/dictionary policies plus their frozen references."""
import argparse
from collections import Counter, defaultdict
import csv
import fcntl
import gzip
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

for var in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ[var]="1"
import numpy as np

HERE=Path(__file__).resolve().parent
R9=HERE.parent
COORD=R9.parent
ROOT=COORD.parents[1]
R8=COORD/"round_08/evaluation"
sys.path.insert(0,str(R8))
spec=importlib.util.spec_from_file_location("r8_registered_replay",R8/"run.py")
r8=importlib.util.module_from_spec(spec)
spec.loader.exec_module(r8)
sys.path[:0]=[str(HERE),str(R9/"prototype")]
from stop_head import commission
from exposure import Exposure, IDS, loss
from filtering import build_filters, incremental_ranks

GROW=("raw64","raw_early","filtered64","filtered_early")
ARMS=(*GROW,"main","fixed4","full")
MODES=dict(zip(ARMS,("fixed64","early","fixed64","early","linear","fixed4","full"),strict=True))
LOCK="701268338c8c0272c6f6de015ef81cedadff80ab51fb9cae5efe89b837c87f17"
FLOATS=struct.Struct(">14d")


def require_lock(path):
    for name,h in json.loads(path.read_bytes())["sha256"].items():
        if r8.sha(ROOT/name)!=h:
            raise ValueError(f"changed registered file {name}")
    return r8.sha(path)


def prepare_seattle():
    from new_source.source import iter_stream
    baseline=r8.OnlineLogistic()
    tree=r8.CalibratedGrowth(45,cap=32,alpha=.05)
    dates,warm,cases=[],[],[]
    counts=Counter()
    previous=None
    work=Counter()
    for stamp,bits,tags,y,deployed in iter_stream():
        if previous is not None and stamp<=previous:
            raise ValueError("Seattle timestamps must increase")
        previous=stamp
        base=baseline.forecast(tags)
        work["ftrl_tag_reads"]+=len(tags)
        if deployed:
            r=r8.route_of(tree,bits)
            counts[r]+=1
            cases.append((stamp,base,bits,y,r,counts[r]))
        else:
            assert not cases
            warm.append((base,bits,y))
            dates.append(stamp)
            _,leaf=tree.forecast(base,bits)
            work["warm_candidate_updates"]+=45*int(len(tree.events)+1<tree.cap)
            tree.update(base,bits,y,leaf)
        baseline.update(tags,base,y)
        work["ftrl_tag_updates"]+=len(tags)
    warm=[(r8.route_of(tree,bits),base,bits,y) for base,bits,y in warm]
    shared={**work,"bank_route_visits":dict(counts),"final_ftrl_keys":len(baseline.state),
            "main_predicate_bits_materialized":45*(len(warm)+len(cases)),
            "router_splits":{str(i):list(e) for i,e in enumerate(tree.nodes) if isinstance(e,tuple)}}
    return dates,warm,cases,tree,shared


def earlier(stream,tree,warm,cases):
    if stream=="seattle":
        from new_source.controls import historical_controls
        probabilities,source,timing=historical_controls(tree,warm,cases)
        return probabilities,None,source,timing
    past=json.loads((R8/"results.json").read_bytes())["streams"][stream]
    assert len(cases)==past["n"] and len(warm)==past["warm_n"]
    path=R8/"ledgers"/(stream+".csv.gz")
    assert r8.sha(path)==past["ledger_sha256"]
    issued=[]
    anchored=[]
    references=("grow","main","fixed4","full")
    with gzip.open(path,"rt",newline="") as file:
        for row,case in zip(csv.DictReader(file),cases,strict=True):
            stamp,base,_,y,r,visit=case
            assert (stamp.isoformat(),y,r,visit)==(row["timestamp"],int(row["y"]),int(row["route"]),int(row["local_visit"]))
            assert base==float(row["p_prior_ftrl"])
            issued.append({a:float(row["p_"+a]) for a in r8.PRIOR_ARMS})
            anchored.append(tuple((float(row["p_"+a]),float(row["eta_"+a])) for a in references))
    return issued,anchored,{"receipt_sha256":r8.sha(R8/"results.json"),
           "ledger_sha256":past["ledger_sha256"],"best_prior_arm":past["previous_controls"]["best_arm"],
           "previous_costs_file":"../../round_08/evaluation/timing.json",
           "loss_nats":{a:past["loss_nats"][a] for a in r8.PRIOR_ARMS}},None


def replay(rows,routes,warm,allowed,prior,anchored,pass_id,writer=None):
    order=ARMS[pass_id*2:]+ARMS[:pass_id*2]
    clocks={a:Counter() for a in ARMS}
    models={}
    for a in order:
        start=perf_counter_ns()
        models[a]=commission(45,routes,warm,MODES[a],allowed_pairs=allowed if a.startswith("filtered") else None)
        clocks[a]["commission_ns"]=perf_counter_ns()-start
    initial={a:m.accounting() for a,m in models.items()}
    for r in routes:
        for a in GROW:
            for attr in ("main","accumulator"):
                assert np.array_equal(getattr(models["main"].states[r],attr),getattr(models[a].states[r],attr))
    detailed=writer is not None
    digest=hashlib.sha256()
    account={a:Exposure(routes) for a in GROW} if detailed else {}
    names=(*ARMS,*prior[0])
    losses={a:[] for a in names}
    monthly=defaultdict(lambda:defaultdict(list))
    regional=defaultdict(lambda:defaultdict(list))
    actions={a:Counter() for a in names}
    for step,(stamp,base,bits,y,r,local) in enumerate(rows,1):
        p,tickets={},{}
        for a in order:
            t=perf_counter_ns()
            p[a],tickets[a]=models[a].forecast(r,base,bits)
            clocks[a]["forecast_ns"]+=perf_counter_ns()-t
        before={}
        if detailed:
            for a in GROW:
                st=models[a].states[r]
                assert st.visits+1==local
                before[a]=([IDS[tuple(pair)] for pair in st.ids],st.pair_weights.tolist(),
                    math.log(base)-math.log1p(-base)+st.main[0]+float(st.main[1:]@tickets[a].signs))
        for a in order:
            t=perf_counter_ns()
            models[a].update(r,base,bits,y,tickets[a])
            clocks[a]["update_ns"]+=perf_counter_ns()-t
        digest.update(FLOATS.pack(*(p[a] for a in ARMS),*(tickets[a].eta for a in ARMS)))
        if not detailed:
            continue
        if anchored is not None:
            for a,expected in zip(("raw64","main","fixed4","full"),anchored[step-1],strict=True):
                assert (p[a],tickets[a].eta)==expected,(a,step,expected)
        ts=stamp.isoformat()
        row=dict(timestamp=ts,sample=len(warm)+step,y=y,route=r,local_visit=local,base=base)
        for a in ARMS:
            row["p_"+a]=p[a]
            row["eta_"+a]=tickets[a].eta
        for a in GROW:
            diag=account[a].track(models[a],tickets[a],before[a],ts,r,local,step,y,base,a.endswith("early"))
            row.update({a+"_"+k:v for k,v in diag.items()})
        p.update(prior[step-1])
        for a in names:
            if a in tickets:
                value=loss(tickets[a].eta,y)
            else:
                row["p_"+a]=p[a]
                value=-math.log(p[a]) if y else -math.log1p(-p[a])
            losses[a].append(value)
            monthly[ts[:7]][a].append(value)
            regional[str(r)][a].append(value)
            positive=p[a]>=.5
            actions[a]["alerts"]+=int(positive)
            actions[a]["false_alarms"]+=int(positive and not y)
            actions[a]["misses"]+=int(not positive and y)
        if step==1:
            writer.writerow(row.keys())
        writer.writerow(row.values())
    final={a:m.accounting() for a,m in models.items()}
    report=None
    if detailed:
        totals={a:math.fsum(v) for a,v in losses.items()}
        paired={a:{b:math.fsum(x-y for x,y in zip(losses[a],losses[b],strict=True)) for b in names} for a in GROW}
        cells=lambda groups:{g:{a:math.fsum(terms) for a,terms in values.items()} for g,values in groups.items()}
        policies={a:account[a].finish(models[a],final[a]) for a in GROW}
        report=dict(n=len(rows),warm_n=len(warm),initial=initial,final=final,loss_nats=totals,paired_nats=paired,
                    paired_nats_per_1000={a:{b:v*1000/len(rows) for b,v in cell.items()} for a,cell in paired.items()},
                    duration_by_dictionary_interaction_nats=paired["filtered_early"]["filtered64"]-paired["raw_early"]["raw64"],
                    policies=policies,monthly_loss_nats=cells(monthly),route_loss_nats=cells(regional),actions_at_half=actions)
    return digest.hexdigest(),final,{"order":list(order),"operation_ns":clocks},report


def stream_run(stream,out):
    start=perf_counter_ns()
    dates,warm,rows,tree,shared=prepare_seattle() if stream=="seattle" else r8.prepare(stream)
    source_ns=perf_counter_ns()-start
    routes=[r for r,node in enumerate(tree.nodes) if not isinstance(node,tuple)]
    prior,archived,context,old_timing=earlier(stream,tree,warm,rows)
    allowed,dictionary,filter_cost=build_filters(tree)
    assert set(routes)==set(allowed)
    ledger=out/"ledgers"/(stream+".csv.gz")
    ledger.parent.mkdir(parents=True,exist_ok=True)
    warmfile=ledger.with_name(stream+"_warm.csv.gz")
    witness,rankings,selected,_,_=r8.warm_witness(dates,warm,routes,warmfile)
    tmp=ledger.with_suffix(".staging")
    stack,file=r8.gzip_text(tmp)
    with stack:
        h,final,t,report=replay(rows,routes,warm,allowed,prior,archived,0,csv.writer(file,lineterminator="\n"))
    assert final["fixed4"]["selected"]==selected
    times=[t]
    for pass_id in (1,2):
        h2,f2,t2,_=replay(rows,routes,warm,allowed,prior,archived,pass_id)
        assert h2==h and final==f2,"repeated forecasts or search trajectories differ"
        times.append(t2)
    tmp.replace(ledger)
    if archived is not None:
        assert r8.sha(warmfile)==r8.sha(R8/"ledgers"/warmfile.name)
        for a in prior[0]:
            assert abs(report["loss_nats"][a]-context["loss_nats"][a])<1e-8
    report.update(shared_work=shared,dictionary=dictionary,allowed_pairs={str(r):v.tolist() for r,v in allowed.items()},
        route_grid_rank={a:incremental_ranks(tree,final[a]["selected"]) for a in (*GROW,"fixed4")},
        earlier_controls=context,warm_screening=witness,warm_pair_scores=rankings,
        ledger_sha256=r8.sha(ledger),warm_ledger_sha256=r8.sha(warmfile),forecast_logit_sha256=h,identical_passes=3)
    costs={}
    for a in ARMS:
        raw=[ti["operation_ns"][a] for ti in times]
        median=lambda vals:statistics.median(vals)
        costs[a]=dict(commission_s=median(v["commission_ns"] for v in raw)/1e9,
                      forecast_us=median(v["forecast_ns"] for v in raw)/len(rows)/1000,
                      update_us=median(v["update_ns"] for v in raw)/len(rows)/1000,
                      total_us=median(v["forecast_ns"]+v["update_ns"] for v in raw)/len(rows)/1000)
    return report,dict(summary=costs,passes=times,filter_construction=filter_cost,
                       shared_input_preparation_ns=source_ns,historical_control_timing=old_timing)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group",choices=("reused","new"),default="reused")
    parser.add_argument("--output-dir",type=Path)
    args=parser.parse_args()
    out=args.output_dir or (HERE if args.group=="reused" else HERE/"new_source")
    out.mkdir(parents=True,exist_ok=True)
    assert require_lock(HERE/"protocol_lock.json")==LOCK
    code=HERE/"implementation_lock.json"
    frozen=require_lock(code)
    result=dict(protocol_sha256=LOCK,implementation_sha256=frozen,group=args.group,streams={})
    if args.group=="new":
        result["source_protocol_sha256"]=require_lock(HERE/"new_source/source_lock.json")
        result["new_implementation_sha256"]=require_lock(HERE/"new_source/implementation_lock.json")
    timing=dict(python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),streams={})
    streams=r8.STREAMS if args.group=="reused" else ("seattle",)
    for stream in streams:
        with (COORD.parent/"pivot_20261024/TRAINING.lock").open("rb") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            report,clocks=stream_run(stream,out)
        result["streams"][stream]=report
        timing["streams"][stream]=clocks
        print(f"{stream} {report['n']} complete, three identical passes",flush=True)
    assert require_lock(code)==frozen
    r8.write_doc(out/"results.json",result)
    r8.write_doc(out/"timing.json",timing)


if __name__=="__main__":
    main()
