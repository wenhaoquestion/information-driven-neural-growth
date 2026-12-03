"""Run the precommitted fixed contingency estimator on all five chronological sources."""
from collections import defaultdict
import csv
import fcntl
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys
from time import perf_counter_ns

import numpy as np
from table_model import CalendarLag

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
EVAL = ROUND / "evaluation"
SIX = ROUND.parent / "round_06/evaluation"
sys.path[:0] = [str(SIX), str(EVAL)]
from data_adapter import iter_stream as old_stream, SOURCES
from fresh_source import load_stream
from new_source.source import iter_stream as bridge_stream

STREAMS = ("seattle","i94","beijing","jc","air")


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def source(name):
    if name == "seattle":
        return [(t,b,y,d) for t,b,_,y,d in bridge_stream()]
    if name == "air":
        return [(t,b,y,d) for t,b,_,y,d in load_stream()[0]]
    return [(r.timestamp,r.bits,r.y,r.deployed) for r in old_stream(name)]


def replay(rows):
    start=perf_counter_ns()
    head=CalendarLag()
    init_ns=perf_counter_ns()-start
    timing=np.zeros((2,2),dtype=np.int64)
    reads=[0,0]
    counts=[0,0]
    ps=[]
    warm_state=None
    for _,bits,y,deployed in rows:
        d=int(deployed)
        if deployed and warm_state is None:
            warm_state=head.state()
        if not deployed and warm_state is not None:
            raise ValueError("unexpected warm row after deployment")
        tick=perf_counter_ns()
        p,t=head.forecast(bits)
        issued=perf_counter_ns()
        head.update(y,t)
        updated=perf_counter_ns()
        timing[d,0]+=issued-tick
        timing[d,1]+=updated-issued
        reads[d]+=t.reads
        counts[d]+=1
        if d:
            ps.append(p)
    audit={"warm_state":warm_state, "terminal_state":head.state()}
    for i,k in enumerate(("warm","deployment")):
        n=counts[i]
        audit[k]={"rows":n,"physical_bit_reads":reads[i],"count_estimates":7*n,
                  "KT_positive_negative_counter_reads":14*n,"count_increments":7*n,
                  "posterior_mixes":8*n,"mixture_log_odds_updates":8*n,
                  "sensitivity_to_declared_missing_lag":"missing has a separate cell"}
    return np.asarray(ps),audit,{"initialize_ns":init_ns,"phase_forecast_update_ns":timing.tolist()}


def stable(eta,y):
    z=(1-2*y)*eta
    return max(0.,z)+math.log1p(math.exp(-abs(z)))


def stream(name):
    rows=source(name)
    phase=[r for r in rows if r[3]]
    predictions,work,times=replay(rows)
    measurements=[times]
    for _ in range(2):
        again,work2,t2=replay(rows)
        assert work==work2 and np.array_equal(predictions,again)
        measurements.append(t2)
    ll=[]
    diffs=defaultdict(list)
    control_losses=defaultdict(list)
    months=defaultdict(list)
    alerts=misses=false_alarms=0
    ledger=(EVAL/"new_source" if name=="seattle" else EVAL)/"ledgers"/(name+".csv.gz")
    with gzip.open(ledger,"rt",newline="") as f:
        reader=csv.DictReader(f)
        controls=[k.removeprefix("p_") for k in reader.fieldnames if k.startswith("p_")]
        columns={m:"eta_"+m if "eta_"+m in reader.fieldnames else "p_"+m for m in controls}
        for p,(t,bits,y,_),line in zip(predictions,phase,reader,strict=True):
            assert t.isoformat()==line["timestamp"] and y==int(line["y"])
            nll=-math.log(p) if y else -math.log1p(-p)
            ll.append(nll)
            months[t.strftime("%Y-%m")].append(nll)
            alarm=p>=.5
            alerts+=int(alarm)
            misses+=int(not alarm and y)
            false_alarms+=int(alarm and not y)
            for m,c in columns.items():
                x=float(line[c])
                other=stable(x,y) if c.startswith("eta_") else (-math.log(x) if y else -math.log1p(-x))
                diffs[m].append(nll-other)
                control_losses[m].append(other)
    normalized={}
    for i,k in enumerate(("warm","deployment")):
        n=work[k]["rows"]
        columns=[[z["phase_forecast_update_ns"][i][op] for z in measurements] for op in range(2)]
        normalized[k]={"mean_forecast_us_median_pass":statistics.median(columns[0])/(1000*n),
                       "mean_update_us_median_pass":statistics.median(columns[1])/(1000*n),
                       "median_forecast_plus_update_s":statistics.median(a+b for a,b in zip(*columns))/1e9}
    result={"loss_nats":math.fsum(ll),"prior_and_policy_losses":{m:math.fsum(v) for m,v in control_losses.items()},
            "paired_table_minus":{m:math.fsum(v) for m,v in diffs.items()},"work":work,
            "months":{m:{"n":len(v),"loss":math.fsum(v)} for m,v in months.items()},
            "p_at_least_half":{"alerts":alerts,"misses":misses,"false_alarms":false_alarms},
            "ledger_sha256":sha(ledger),"table_forecast_sha256":hashlib.sha256(predictions.astype(">f8").tobytes()).hexdigest()}
    return predictions,result,{"pass_ns":measurements,"median_times":normalized}


def main():
    frozen=HERE/"table_lock.json"
    for path,value in json.loads(frozen.read_bytes())["sha256"].items():
        assert sha(ROUND/path)==value,path
    results={"freeze_sha256":sha(frozen),"streams":{}}
    timing={}
    probabilities={}
    for name in STREAMS:
        with (ROUND.parents[1]/"pivot_20261024/TRAINING.lock").open("rb") as f:
            fcntl.flock(f,fcntl.LOCK_EX)
            p,r,tm=stream(name)
        results["streams"][name]=r
        probabilities[name]=p
        timing[name]=tm
        print(name,r["loss_nats"],{k:round(v,2) for k,v in r["paired_table_minus"].items()
                                  if k in ("prior_ftrl","raw64","filtered_early","fixed4","prior_full_share")},flush=True)
    (HERE/"table_results.json").write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
    (HERE/"table_timing.json").write_text(json.dumps(timing,indent=2,allow_nan=False)+"\n")
    np.savez_compressed(HERE/"table_forecasts.npz",**probabilities)


if __name__=="__main__":
    main()
