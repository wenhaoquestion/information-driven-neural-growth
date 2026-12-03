"""Verify the public common-opportunity results via scalar odds on the sealed panel rows."""

from collections import defaultdict
import csv
import gzip
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path


HERE=Path(__file__).resolve().parent
EVAL=HERE.parent/"evaluation"


def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def probability(state,entries,q,t,side):
    odds=q/(1-q)
    def sign(index):
        if index<23:yes=t.hour>index
        else:yes=(t.weekday()<5,t.weekday()==5,t.weekday()==6,side=="northbound")[index-23]
        return 1 if yes else -1
    for i in state:
        l,r,a=entries[i]
        odds*=math.exp(a*sign(l)*sign(r))
    return odds/(1+odds)


def main():
    result=HERE/"next_issue_public_results.json"
    j=json.loads(result.read_text())
    assert j["pins"]["panels.csv.gz"]==digest(EVAL/"panels.csv.gz")
    domain=json.loads((EVAL/"domain.json").read_text())["entries"]
    effective={}
    origins={}
    for c,clock in j["clocks"].items():
        for e in clock["replacements"]:
            origins[c,e["origin"]]=e
            if not e["terminal"]:
                key=c,e["effective_block"]
                assert key not in effective
                effective[key]=e
            else:assert e["effective_block"] is None and e["next_issue"]["combined"]["issued"]==0
    close=defaultdict(lambda:defaultdict(list))
    losses=defaultdict(lambda:defaultdict(list))
    valid=defaultdict(int)
    diff=0.
    with gzip.open(EVAL/"panels.csv.gz","rt",newline="") as f:
        for r in csv.DictReader(f):
            key=(r["clock"],int(r["block"]))
            if r["phase"]!="scored" or (key not in effective and key not in origins):continue
            t=datetime.fromisoformat(r["timestamp"])
            side=r["direction"] if r["direction"].endswith("bound") else r["direction"]+"bound"
            q=float(r["p_base"])
            for which,entries in (("origin",origins),("eligible",effective)):
                if key not in entries:continue
                e=entries[key]
                actual={s:probability(ids,domain,q,t,side) for s,ids in e["states"].items()}
                if which=="origin":
                    diff=max(diff,abs(actual["T"]-float(r["shadow_joint"])),abs(actual["S"]-float(r["p_joint"])))
                else:
                    diff=max(diff,abs(actual[e["choice"]["standard"]]-float(r["p_joint"])))
                if r["y"]=="":continue
                correct={s:(p if r["y"]=="1" else 1-p) for s,p in actual.items()}
                if which=="origin":
                    for s in ("S","T","K"):close[key][s].append(-math.log(correct[s]))
                else:
                    out=(key[0],e["origin"],side)
                    valid[out]+=1
                    std=correct[e["choice"]["standard"]]
                    for mode,selected in e["choice"].items():
                        losses[out][mode].append(math.log(std/correct[selected]))
    max_gain=max_loss=0.
    for key,e in origins.items():
        sums={s:math.fsum(close[key][s]) for s in ("S","K","T")}
        st,sk,kt=(sums["S"]-sums["T"],sums["S"]-sums["K"],sums["K"]-sums["T"])
        for k,v in zip(("S_to_T","S_to_K","K_to_T"),(st,sk,kt)):
            max_gain=max(max_gain,abs(v-e["validation_gain"][k]))
        threshold=(math.log(10),math.log(20))
        proposals={"standard":"T" if st>=threshold[0] else "S","stricter":"T" if st>=threshold[1] else "S"}
        proposals["incremental_no_fallback"]="T" if proposals["stricter"]=="T" and kt>=threshold[0] else "S"
        proposals["incremental_fallback"]=("K" if proposals["incremental_no_fallback"]=="S" and sk>=threshold[1]
                                           else proposals["incremental_no_fallback"])
        assert proposals==e["choice"]
        for side in ("northbound","southbound"):
            out=(*key,side)
            note=e["next_issue"][side]
            assert valid[out]==note["valid"]
            for mode,v in note["delta_vs_standard"].items():
                max_loss=max(max_loss,abs(v-math.fsum(losses[out][mode])))
    assert max_gain<1e-8 and max_loss<1e-8 and diff<2e-13
    receipt=dict(pass_all=True,source_sha256=digest(result),code_sha256=digest(Path(__file__)),
                 reviews=len(origins),effective_opportunities=len(effective),max_probability_error=diff,
                 max_validation_gain_error=max_gain,max_directional_next_loss_error=max_loss)
    out=HERE/"next_issue_public_verification.json"
    out.write_text(json.dumps(receipt,indent=2)+"\n");print("PASS",out.name)


if __name__=="__main__":main()
