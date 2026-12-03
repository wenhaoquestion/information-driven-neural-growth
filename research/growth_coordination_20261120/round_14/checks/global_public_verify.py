"""Check published global shadow probabilities, clocks, endpoints, and cumulative loss."""

from collections import defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
EVAL = HERE.parent/"evaluation"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with gzip.open(path,"rt",newline="") as handle:
        yield from csv.DictReader(handle)


def signed(index, time):
    if index < 23:
        positive = time.hour > index
    elif index < 34:
        positive = time.month >= index-21
    else:
        positive = (time.weekday()<5, time.weekday()==5, time.weekday()==6)[index-34]
    return 1 if positive else -1


def main():
    f=HERE/"global_public_forecasts.csv.gz"
    src=HERE/"global_public_results.json"
    j=json.loads(src.read_text())
    assert j["hourly_sha256"]==sha(f)
    assert j["pins"]["panels.csv.gz"]==sha(EVAL/"panels.csv.gz")
    assert j["pins"]["domain.json"]==sha(EVAL/"domain.json")
    entries=json.loads((EVAL/"domain.json").read_text())["entries"]
    decisions={(c,v["month"]):tuple(v["global_best"]["state"])
               for c,parts in j["clocks"].items() for v in parts["months"]}
    issued=defaultdict(int)
    scores=defaultdict(list)
    error=0.
    final=(r for r in rows(EVAL/"panels.csv.gz") if r["phase"]=="scored")
    for shadow,original in zip(rows(f),final,strict=True):
        c=shadow["clock"]
        assert (c,shadow["timestamp"],shadow["y"])==(original["clock"],original["timestamp"],original["y"])
        assert shadow["historical_issue_time"]==original["issue_time"]
        q=float(original["p_base"])
        p=float(shadow["p_global"])
        t=datetime.fromisoformat(original["timestamp"])
        state=tuple(int(i) for i in shadow["global_state"].split(",") if i)
        assert state==decisions[c,original["month"]]
        odds=q/(1-q)
        for i in state:
            l,r,d=entries[i]
            odds*=math.exp(d*signed(l,t)*signed(r,t))
        error=max(error,abs(p-odds/(1+odds)))
        local=float(shadow["p_registered_immediate"])
        assert local==float(original["p_immediate"])
        issued[c]+=1
        if original["y"]!="":
            y=int(original["y"])
            diff=math.log(local/p) if y else math.log((1-local)/(1-p))
            scores[c].append(diff)
    total_error={}
    for c,a in j["clocks"].items():
        total=a["all"]
        assert issued[c]==total["issued"] and len(scores[c])==total["settled"]
        total_error[c]=abs(math.fsum(scores[c])-total["global_minus_immediate"])
    assert error<2e-12 and max(total_error.values())<1e-8
    receipt=dict(pass_all=True,source_sha256=sha(src),verification_sha256=sha(Path(__file__)),
                 issued=dict(issued),maximum_probability_discrepancy=error,paired_total_discrepancy=total_error)
    dest=HERE/"global_public_verification.json"
    dest.write_text(json.dumps(receipt,indent=2)+"\n")
    print("PASS",dest.name)


if __name__=="__main__":
    main()
