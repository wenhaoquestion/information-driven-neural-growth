"""Issue and settle 24 calendar-only monthly panels from the three registered Seattle editions."""
from array import array
from collections import Counter, defaultdict
import csv
from datetime import timezone
import gzip
import hashlib
import importlib.util
import io
import json
import math
from pathlib import Path
import struct
import sys


HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/"source"
OLD=HERE.parents[2]/"round_10/checks"
sys.path.insert(0,str(SOURCE))
import continuation
spec=importlib.util.spec_from_file_location("r10_calendar72",OLD/"calendar_scenarios.py")
original=importlib.util.module_from_spec(spec)
paths=sys.path[:]
try:
    spec.loader.exec_module(original)
finally:
    sys.path[:]=paths
KEYS=original.SCENARIOS
FIRST=2023*12
LAST=2025*12
LOCK="71f1adad3d16dc92ca87027d4dc46651e044e0044933b79b1928e07bc68c1375"
ROOT=HERE.parents[4]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate():
    if sha(HERE/"protocol_lock.json")!=LOCK:
        raise ValueError("monthly registration hash mismatch")
    for path in (HERE/"protocol_lock.json",HERE/"implementation_lock.json",SOURCE/"implementation_lock.json"):
        for name,wanted in json.loads(path.read_bytes())["sha256"].items():
            if sha(ROOT/name)!=wanted:
                raise ValueError(f"registered dependency changed: {name}")


def summarize(rows):
    if any(y is not None for _,_,y in rows):
        result=original.summarize(rows)
    else:
        result={"intended":len(rows),"scored":0,"positives":0,"missing_or_invalid_settlement":len(rows),
                "scenarios":{k:dict(n=0,loss_nats=0.,nats_per_1000=None,alerts=0,false_alarms=0,misses=0,exact_half=0) for k in KEYS},
                "comparisons":{a+"_minus_"+b:dict(paired_nats=0.,nats_per_1000=None,changed_probabilities=0,
                         action_flips=0,flip_rate=None,on_y0=0,on_y1=0,off_y0=0,off_y1=0) for a,b in original.PAIRS}}
    for s in result["scenarios"].values():
        s["unit_cost_errors"]=s["false_alarms"]+s["misses"]
    return result


def run():
    validate()
    labels={}
    groups=defaultdict(list)
    for stamp,_,_,y,_ in continuation.iter_stream():
        labels[stamp.isoformat()]=y
        groups[original.month_index(stamp)].append((original.cell(stamp),y))
    states={k:array("q",[0])*144 for k in KEYS}
    used_through=dict.fromkeys(KEYS,2017*12-1)
    stats={k:Counter() for k in KEYS}
    all_rows=[]
    years=defaultdict(list)
    months={}
    buf=io.StringIO(newline="")
    csvout=csv.writer(buf,lineterminator="\n")
    csvout.writerow(("simulated_issue_utc","target_local","settled_y",*KEYS))
    for m in range(FIRST,LAST):
        wall=original.start(m)
        month=wall.strftime("%Y-%m")
        issue=wall.replace(tzinfo=original.SEATTLE).astimezone(timezone.utc).isoformat()
        hours,fold,gap=original.calendar_hours(m)
        probabilities={}
        history={}
        for arm in KEYS:
            boundary=FIRST if arm.startswith("frozen_") else m
            cutoff=boundary-1-int(arm in ("delayed","frozen_delayed"))
            state=states[arm]
            while used_through[arm]<cutoff:
                used_through[arm]+=1
                for cell,y in groups[used_through[arm]]:
                    state[2*cell]+=1
                    state[2*cell+1]+=y
                    stats[arm]["training_labels"]+=1
            assert cutoff==used_through[arm]<m
            counts=state[::2]
            successes=state[1::2]
            probabilities[arm]=[(v+.5)/(n+1) for v,n in zip(successes,counts,strict=True)]
            history[arm]={"through":original.start(cutoff).strftime("%Y-%m"),"valid":sum(counts),
                          "positives":sum(successes),"covered_cells":sum(n>0 for n in counts),
                          "state_sha256":hashlib.sha256(b"".join(struct.pack(">II",n,s) for n,s in zip(counts,successes,strict=True))).hexdigest()}
            stats[arm]["monthly_cell_probability_evaluations"]+=72
            stats[arm]["issued_probabilities"]+=len(hours)
        # Construct every intended forecast using only the calendar and cutoff history.
        panel=[(stamp.isoformat(),{a:probabilities[a][original.cell(stamp)] for a in KEYS}) for stamp in hours]
        digest=hashlib.sha256()
        for stamp,p in panel:
            digest.update(stamp.encode()+b"\0"+struct.pack(">4d",*(p[a] for a in KEYS)))
        records=[(stamp,p,labels.get(stamp)) for stamp,p in panel]
        for stamp,p,y in records:
            csvout.writerow((issue,stamp,"" if y is None else y,*(p[k] for k in KEYS)))
        months[month]={"simulated_issue_utc":issue,"ambiguous_wall_hours_excluded":fold,
                       "nonexistent_wall_hours_excluded":gap,"history":history,"issued_forecast_sha256":digest.hexdigest(),
                       **summarize(records)}
        years[month[:4]].extend(records)
        all_rows.extend(records)
    binary=io.BytesIO()
    with gzip.GzipFile(filename="",mode="wb",fileobj=binary,mtime=0) as f:
        f.write(buf.getvalue().encode())
    original.write_repeatably(HERE/"calendar_panels.csv.gz",binary.getvalue())
    source=json.loads((SOURCE/"coverage.json").read_bytes())
    for a in KEYS:
        stats[a]["state_count_entries"]=144
        stats[a]["count_array_bytes"]=states[a].itemsize*len(states[a])
        stats[a]["training_count_additions"]=2*stats[a]["training_labels"]
        stats[a]["settled_probability_scores"]=sum(y is not None for _,_,y in all_rows)
    report={"source_raw_sha256":source["source_raw_sha256"],"sample_sha256":source["sample_sha256"],
            "monthly_protocol_sha256":LOCK,"monthly_implementation_lock_sha256":sha(HERE/"implementation_lock.json"),
            "source_implementation_lock_sha256":sha(SOURCE/"implementation_lock.json"),
            "ordered_arms":KEYS,"issued_ledger_sha256":sha(HERE/"calendar_panels.csv.gz"),"months":months,
            "years":{k:summarize(v) for k,v in years.items()},"all":summarize(all_rows),
            "per_separately_deployed_policy_work":stats,
            "assumed_release_clocks":"Prompt through m−1, delayed through m−2, frozen matched at December or November 2022."}
    original.write_repeatably(HERE/"calendar_results.json",(json.dumps(report,allow_nan=False,indent=2)+"\n").encode())
    print(report["issued_ledger_sha256"],report["all"]["scored"],report["all"]["intended"])


if __name__=="__main__":
    run()
