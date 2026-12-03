"""Evaluate all registered chronological deployments with matched, metered candidate work."""
import argparse
from collections import Counter
import copy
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
import sys
from time import perf_counter_ns

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
import data_adapter
import fresh_source

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
COORD = ROUND.parent
ROOT = COORD.parents[1]
APP = COORD.parent / "continuation_20261120/application"
sys.path[:0] = [str(ROUND/"prototype"), str(APP/"shared_offset")]
from benchmark import OnlineLogistic
from branch import CalibratedGrowth
from cost_bank import CostBank
from fixed_bank import FixedBank
from grow_bank import GrowBank

HEADS = ("full", "fixed", "adaptive", "grow")
ARMS = ("ftrl", *HEADS)
STREAMS = ("i94", "beijing", "jc", "air")
BUDGET, BLOCK, MARGIN = 4, 64, math.log(10)
LOCK_SHA = "7260d128716dcd827e8d7bb2eae195e598622922133587b87b89b63e94e7b733"
COLUMNS = ("sample","timestamp","y","route", *("p_"+a for a in ARMS), "grow_served", "adaptive_served")


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+"\n")


def inputs(stream):
    if stream == "air":
        rows, _ = fresh_source.load_stream()
    else:
        rows = [(r.timestamp,r.bits,r.tags,r.y,r.deployed) for r in data_adapter.iter_stream(stream)]
    cut = next(i for i,r in enumerate(rows) if r[4])
    if not all(not r[4] for r in rows[:cut]) or not all(r[4] for r in rows[cut:]):
        raise ValueError("deployment cut is not chronological")
    if any(l[0]>=r[0] for l,r in zip(rows,rows[1:])):
        raise ValueError("stream timestamps are not strictly increasing")
    return rows[:cut], rows[cut:]


def warm_up(rows):
    ftrl = OnlineLogistic()
    tree = CalibratedGrowth(45, cap=32, alpha=.05)
    n_search = n_reduced = 0
    times = Counter()
    for _, bits, tags, y, _ in rows:
        t = perf_counter_ns()
        base = ftrl.forecast(tags)
        a = perf_counter_ns()
        _, route = tree.forecast(base,bits)
        b = perf_counter_ns()
        node = tree.nodes[route]
        searching = 1+len(tree.events)<tree.cap
        tree.update(base,bits,y,route)
        c = perf_counter_ns()
        ftrl.update(tags,base,y)
        d = perf_counter_ns()
        times.update({"ftrl_forecast":a-t,"tree_forecast":b-a,"tree_update":c-b,"ftrl_update":d-c})
        if searching:
            n_search += 1
            n_reduced += int((node.branch_counts.min(axis=1)>=16).any())
    rank = {}
    arrays = tree.arange.nbytes
    for node_id,node in enumerate(tree.nodes):
        if isinstance(node,tuple):
            continue
        scores = np.logaddexp.reduce(node.searches,axis=2).sum(axis=1)
        rank[str(node_id)] = sorted(range(tree.j), key=lambda i: (-scores[i],i))
        arrays += sum(x.nbytes for x in (node.searches,node.weights,node.branch_counts,node.null_grid))
    warm = {"n":len(rows),"first":rows[0][0].isoformat(),"last":rows[-1][0].isoformat(),
            "positive":sum(r[3] for r in rows),"leaves":len(rank),"route_splits":tree.events,
            "ftrl_tag_predictions":ftrl.work,"ftrl_tag_updates":ftrl.work,"ftrl_keys":len(ftrl.state),
            "incumbent_forecasts":len(rows),"incumbent_updates":len(rows),"proposal_search_visits":n_search,
            "candidate_side_updates":n_search*tree.j,"candidate_evidence_reductions":n_reduced*tree.j,
            "null_grid_point_updates":n_search*33,"tree_numeric_bytes_at_cut":arrays}
    return ftrl,tree,rank,warm,dict(times)


def route_for(tree,bits):
    i=0
    while isinstance(tree.nodes[i],tuple):
        feature,left=tree.nodes[i]
        i=left+int(bits[feature])
    return i


def new_head(name,tree):
    if name=="grow":
        return GrowBank(tree, budget=BUDGET, block=BLOCK, margin=MARGIN)
    return CostBank(tree, mode=name, budget=BUDGET, block=BLOCK, margin=MARGIN)


def loss(p,y):
    if not 0 < p < 1:
        raise ValueError("non-interior model forecast")
    return -math.log(p) if y else -math.log1p(-p)


def summarize_losses(values):
    n=len(values)
    losses={a:[loss(row[4+i],row[2]) for row in values] for i,a in enumerate(ARMS)}
    total={a:math.fsum(v) for a,v in losses.items()}
    contrasts={}
    for a in ARMS:
        contrasts[a]={}
        for b in ("fixed","full"):
            d=math.fsum(x-y for x,y in zip(losses[a],losses[b]))
            contrasts[a][b]={"nats":d,"nats_per_1000":1000*d/n}
    return total,contrasts


def deploy(rows, start, warm_ftrl, tree, rankings, repeat):
    measured=(*HEADS,"full_native")
    order=measured[repeat%len(measured):]+measured[:repeat%len(measured)]
    ftrl=copy.deepcopy(warm_ftrl)
    arms,commission={},{}
    for a in order:
        t=perf_counter_ns()
        arms[a]=FixedBank(tree) if a=="full_native" else new_head(a,tree)
        commission[a]=perf_counter_ns()-t
    initial={a:arms[a].accounting() for a in HEADS}
    for a,n in (("fixed",4),("adaptive",3),("grow",1)):
        for route, ids in initial[a]["selected"].items():
            if sorted(ids)!=sorted(rankings[str(route)][:n]):
                raise ValueError(f"unexpected warm-only selection for {a} {route}")
    live={a:{int(r):list(v) for r,v in initial[a]["selected"].items()} for a in ("adaptive","grow")}
    peak={a:initial[a]["state_array_bytes"] for a in HEADS}
    times={a:Counter() for a in (*ARMS,"full_native")}
    visit=Counter()
    events=[]
    values=[]
    for i,(timestamp,bits,tags,y,_) in enumerate(rows,1):
        t=perf_counter_ns()
        base=ftrl.forecast(tags)
        times["ftrl"]["forecast"]+=perf_counter_ns()-t
        route=route_for(tree,bits)
        p={"ftrl":base}
        tickets={}
        for a in order:
            t=perf_counter_ns()
            prob,ticket=arms[a].forecast(base,bits)
            times[a]["forecast"]+=perf_counter_ns()-t
            p[a],tickets[a]=prob,ticket
        if p["full_native"]!=p["full"]:
            raise ValueError("metered and native exhaustive bank disagree")
        values.append((start+i,timestamp.isoformat(),y,route,*(p[a] for a in ARMS),
                       len(live["grow"][route]),len(live["adaptive"][route])))
        for a in order:
            t=perf_counter_ns()
            if a=="full_native":
                arms[a].update(base,y,tickets[a])
            else:
                arms[a].update(base,bits,y,tickets[a])
            times[a]["update"]+=perf_counter_ns()-t
        t=perf_counter_ns()
        ftrl.update(tags,base,y)
        times["ftrl"]["update"]+=perf_counter_ns()-t
        visit[route]+=1
        if visit[route]%BLOCK==0:
            for a in ("adaptive","grow"):
                report=arms[a].accounting()
                peak[a]=max(peak[a],report["state_array_bytes"])
                current=list(report["selected"][str(route)])
                prior=live[a][route]
                if set(current)!=set(prior):
                    events.append({"arm":a,"sample":start+i,"case":i,"timestamp":timestamp.isoformat(),
                                   "route":route,"route_visit":visit[route],"before":prior,"after":current,
                                   "kind":"expansion" if len(current)>len(prior) else "replacement"})
                    live[a][route]=current
    final={a:arms[a].accounting() for a in HEADS}
    for a,report in final.items():
        expected=(45 if a=="full" else BUDGET)*len(rows)
        assert report["candidate_forecasts"]==report["candidate_updates"]==expected
        assert report["forecast_calls"]==report["update_calls"]==len(rows)
        assert report["promotions"]==sum(e["arm"]==a for e in events)
        peak[a]=max(peak[a],report["state_array_bytes"])
    months={}
    for value in values:
        months.setdefault(value[1][:7],[]).append(value)
    total,contrasts=summarize_losses(values)
    out={"deployment":{"n":len(rows),"positive":sum(r[3] for r in rows),"first":values[0][1],"last":values[-1][1],
                       "ftrl_tag_forecasts":ftrl.work-warm_ftrl.work,"ftrl_tag_updates":ftrl.work-warm_ftrl.work,
                       "ftrl_final_keys":len(ftrl.state),"visits_by_route":{str(k):v for k,v in visit.items()}},
         "accounting_initial":initial,"accounting_final":final,"peak_state_array_bytes":peak,"events":events,
         "loss_nats":total,"mean_loss_nats":{a:v/len(rows) for a,v in total.items()},"contrasts":contrasts,
         "within_full_tolerance":{a:c["full"]["nats_per_1000"]<=1 for a,c in contrasts.items()},
         "months":{k:{"n":len(v),"positive":sum(x[2] for x in v),"loss_nats":summarize_losses(v)[0]} for k,v in months.items()}}
    return values,out,{"arm_order":list(order),"commission_ns":commission,"deploy_ns":times}


def pack_ledger(values):
    s=io.StringIO(newline="")
    writer=csv.writer(s,lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(values)
    buf=io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0, filename="") as f:
        f.write(s.getvalue().encode())
    return buf.getvalue()


def timing_report(runs,n,warm_ns):
    micro={}
    for a in (*ARMS,"full_native"):
        micro[a]={}
        for phase in ("forecast","update"):
            values=[r["deploy_ns"][a][phase]/(n*1000) for r in runs]
            micro[a][phase]={"median":statistics.median(values),"range":[min(values),max(values)]}
    return {"passes":runs,"microseconds_per_case":micro,"warm_ns":warm_ns}


def locked_sources():
    path=HERE/"protocol_lock.json"
    if sha(path)!=LOCK_SHA:
        raise ValueError("registration receipt differs")
    for rel,h in json.loads(path.read_text())["sha256"].items():
        if sha(HERE/rel)!=h:
            raise ValueError(f"registration mismatch: {rel}")
    freeze=HERE/"implementation_lock.json"
    for rel,h in json.loads(freeze.read_text())["sha256"].items():
        if sha(ROOT/rel)!=h:
            raise ValueError(f"scoring implementation changed: {rel}")
    return sha(freeze)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir",type=Path,default=HERE)
    out=parser.parse_args().output_dir
    (out/"ledgers").mkdir(exist_ok=True,parents=True)
    frozen=locked_sources()
    results={"protocol_lock_sha256":LOCK_SHA,"implementation_lock_sha256":frozen,"streams":{}}
    timing={"python":platform.python_version(),"numpy":np.__version__,"platform":platform.platform(),"streams":{}}
    for stream in STREAMS:
        warm,observed=inputs(stream)
        with (COORD.parent/"pivot_20261024/TRAINING.lock").open("rb") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            ftrl,tree,rankings,meta,warm_ns=warm_up(warm)
            times=[]
            for repeat in range(3):
                vals,stats,clock=deploy(observed,len(warm),ftrl,tree,rankings,repeat)
                blob=pack_ledger(vals)
                fingerprint=hashlib.sha256(blob).hexdigest()
                if repeat==0:
                    recorded,compare=stats,fingerprint
                    (out/"ledgers"/(stream+".csv.gz")).write_bytes(blob)
                elif fingerprint!=compare or stats!=recorded:
                    raise ValueError(f"nondeterministic replay: {stream}, pass {repeat+1}")
                times.append(clock)
        results["streams"][stream]={"status":"fresh retrospective" if stream=="air" else "reused",
                                    "ledger_sha256":compare,"warmup":meta,"warm_rankings":rankings,**recorded}
        timing["streams"][stream]=timing_report(times,len(observed),warm_ns)
        print(f"{stream}: {len(observed):,} cases, three identical replays, {compare}",flush=True)
    assert locked_sources()==frozen
    write_json(out/"results.json",results)
    write_json(out/"timing.json",timing)


if __name__=="__main__":
    main()
