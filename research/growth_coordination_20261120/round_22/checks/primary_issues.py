"""Independently score the two predeclared guard comparisons on original probabilities."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
from statistics import mean,stdev

import numpy as np


HERE=Path(__file__).resolve().parent
EVAL=HERE.parent/"evaluation"
CONTROL=HERE.parent/"prototype/results"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def rows(path):
    with gzip.open(path,"rt") as stream:
        yield from csv.DictReader(stream)


def source():
    folder=EVAL/"source"
    raw=folder/"chief_sealth_2014_2020.csv.gz"
    received={}
    for r in rows(raw):
        if "2017"<=r["date"][:4]<="2020":
            assert not r["ped_north"].strip() and not r["ped_south"].strip()
            received[r["date"][:13]]=True
    assessment=folder/"assessment.csv.gz"
    stamps={}
    reasons=Counter()
    for r in rows(assessment):
        t=r["timestamp"]
        if "2017"<=t[:4]<="2020":
            assert not r["north"] and not r["south"]
            why="invalid_pedestrian_direction" if t[:13] in received else "absent"
            assert why==r["north_reason"]==r["south_reason"]
            reasons[why]+=1
            assert t not in stamps
            stamps[t]=hashlib.sha256(f"R22-north-audit|{t[:10]}".encode()).digest()[0]<64
    assert len(stamps)==35056 and sum(stamps.values())==8615
    assert sorted(reasons.values())==[5135,29921]
    return stamps,dict(reasons=reasons,intended=len(stamps),audit_hours=sum(stamps.values()),
                       raw_sha256=digest(raw),assessment_sha256=digest(assessment))


def public():
    stamps,report=source()
    assert (EVAL/"execution_receipt.json").is_file()
    path=EVAL/"panels.csv.gz"
    seen=defaultdict(set)
    for r in rows(path):
        if r["phase"]!="scored":
            continue
        c,t=r["clock"],r["timestamp"]
        assert t in stamps and t not in seen[c]
        seen[c].add(t)
        # Check the prediction directly, including the joint needed for exclusive schedules.
        for col in ["m_{}",*["p_{}_"+s for s in ("00","10","01","11")]]:
            assert float(r[col.format("guarded")])==float(r[col.format("unguarded")])
    assert set(seen)=={"delayed","prompt"} and all(ts==stamps.keys() for ts in seen.values())
    report.update(observed_audit_loss_gain=None,observed_valid_readings=0,all_completions_gain=[0,0],
                  equal_issue_hours_by_clock={k:len(v) for k,v in seen.items()},panel_sha256=digest(path))
    result=EVAL/"results.json"
    if result.is_file():
        j=json.loads(result.read_bytes())
        for c in seen:
            v=j["scenarios"]["permanent"]["clocks"][c]["all"]["comparisons"]["guarded_vs_unguarded"]["north"]["withheld"]
            assert v["observed_nats"] is None and v["valid"]==0 and v["lower_nats"]==v["upper_nats"]==0
    report["crosschecked_official_result"]=result.is_file()
    return report


def summarize(entries):
    g=[x["gain"] for x in entries]
    avg=mean(g)
    half=1.96*stdev(g)/len(g)**.5
    return dict(seeds=entries,mean_gain=avg,interval=[avg-half,avg+half],
                positive=sum(v>1.e-8 for v in g),tied=sum(abs(v)<=1.e-8 for v in g),
                mean_expected_gain=mean(x["expected_gain"] for x in entries),
                nats_per_reading=sum(g)/sum(x["readings"] for x in entries))


def controlled():
    assert (CONTROL/"controlled.json").is_file()
    groups=defaultdict(list)
    hashes={}
    masks={s:np.array([[hashlib.sha256(f"R22-A|{s}|{t}|{h}".encode()).digest()[0]<64
                        for h in range(64)] for t in range(24,216)]) for s in range(92200,92224)}
    windows={"full":slice(0,192),"phase_one":slice(32,96),"phase_two":slice(96,192)}
    for law in ("common_subgroup","common","persistent","transient","stationary"):
        path=CONTROL/(law+"_permanent.npz")
        hashes[law]=digest(path)
        with np.load(path) as archive:
            for seed,mask in masks.items():
                prefix=f"seed_{seed}_"
                y=archive[prefix+"labels"][24:,:,0].astype(np.int8)
                supplied=archive[prefix+"released_labels"][24:]
                assert np.array_equal(supplied[:,:,0],np.where(mask,-1,y)) and (supplied[:,:,1]==-1).all()
                assert np.array_equal(mask,archive[prefix+"assessment_mask"][24:])
                prob=archive[prefix+"a_probabilities"][:,:,24:]
                truth=archive[prefix+"true_a"][24:]
                for axis,clock in enumerate(("delayed","prompt")):
                    candidate=prob[axis,7]
                    for name,i in (("unguarded",6),("previous",5),("root",10),("bank",11)):
                        ref=prob[axis,i]
                        pos=np.log(candidate/ref)
                        neg=np.log((1-candidate)/(1-ref))
                        for w,sl in windows.items():
                            keep=mask[sl]
                            a=y[sl][keep]
                            high=pos[sl][keep]
                            low=neg[sl][keep]
                            theta=truth[sl][keep]
                            b=float(high[a==1].sum())
                            q=float(low[a==0].sum())
                            groups["/".join((law,clock,name,w))].append(dict(seed=seed,readings=len(a),
                                  busy=int(a.sum()),busy_gain=b,quiet_gain=q,gain=b+q,
                                  expected_gain=float((theta*high+(1-theta)*low).sum())))
    scored={k:summarize(v) for k,v in groups.items()}
    path=CONTROL/"paired_intervals.csv"
    checked=0
    if path.is_file():
        aliases={"previous":"original"}
        with path.open() as f:
            for r in csv.DictReader(f):
                arm=r["reference"]
                if (r["policy"]=="guarded" and r["metric"]=="held_a_loss" and r["window"] in windows
                    and arm in ("unguarded","original","root","bank")):
                    clock="delayed" if r["delay"]=="2" else "prompt"
                    arm=next((k for k,v in aliases.items() if v==arm),arm)
                    v=scored["/".join((r["law"],clock,arm,r["window"]))]
                    assert abs(v["mean_gain"]-float(r["mean"]))<1e-8
                    checked+=1
    return dict(archives_sha256=hashes,comparisons=scored,official_summaries_checked=checked)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part",choices=("source","public","controlled"))
    key=parser.parse_args().part
    out=source()[1] if key=="source" else public() if key=="public" else controlled()
    (HERE/("primary_"+key+".json")).write_text(json.dumps(out,indent=2)+"\n")
    result=out if key!="controlled" else out["comparisons"]["common_subgroup/delayed/unguarded/full"]
    print({k:v for k,v in result.items() if k!="seeds"})
