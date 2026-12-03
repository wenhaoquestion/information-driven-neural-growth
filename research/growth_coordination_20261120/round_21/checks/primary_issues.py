"""Lead audit of the two registered A-support versus legacy loss contrasts."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path
from statistics import mean, stdev

import numpy as np


HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "evaluation"
CONTROL = HERE.parent / "prototype/results"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def gains(candidate, reference, labels, mask):
    p, q, y = (np.asarray(x)[mask] for x in (candidate,reference,labels))
    assert np.all((p>0)&(p<1)&(q>0)&(q<1)) and np.all(np.isin(y,(-1,0,1)))
    high = np.log(p/q)
    low = np.log((1-p)/(1-q))
    busy = float(high[y==1].sum())
    quiet = float(low[y==0].sum())
    missing = y==-1
    return dict(intended=len(y), busy=int((y==1).sum()), quiet=int((y==0).sum()),
                gain=busy+quiet, busy_gain=busy, quiet_gain=quiet,
                lower=busy+quiet+float(np.minimum(high[missing],low[missing]).sum()),
                upper=busy+quiet+float(np.maximum(high[missing],low[missing]).sum()))


def public():
    source = EVAL / "source/assessment.csv.gz"
    panel = EVAL / "panels.csv.gz"
    assert (EVAL / "execution_receipt.json").is_file()
    with gzip.open(source, "rt") as stream:
        y = {r["timestamp"]:int(r["west"]) if r["west"] else -1 for r in csv.DictReader(stream)
             if "2018" <= r["timestamp"][:4] <= "2021"}
    assert len(y)==35056
    totals, months = defaultdict(Counter), defaultdict(dict)
    seen = defaultdict(set)
    with gzip.open(panel,"rt") as stream:
        rows=(r for r in csv.DictReader(stream) if r["phase"]=="scored")
        for (scenario,clock,month), group in groupby(rows,lambda r:(r["scenario"],r["clock"],r["month"])):
            group=list(group)
            stamps=[r["timestamp"] for r in group]
            slots=np.array([hashlib.sha256(f"R21-west-audit|{t[:10]}".encode()).digest()[0]<64 for t in stamps])
            observed=np.array([y[t] for t in stamps])
            assert len(set(stamps))==len(stamps) and seen[scenario,clock].isdisjoint(stamps)
            seen[scenario,clock].update(stamps)
            a=np.array([float(r["m_a_support"]) for r in group])
            for arm in ("legacy","root","bank","base","pooled","month","rolling","immediate","warm_root","warm_tree","topology"):
                ref=np.array([float(r["m_"+arm]) for r in group])
                k="/".join((scenario,clock,arm))
                r=gains(a,ref,observed,slots)
                months[k][month]=r
                totals[k].update(r)
    assert len(seen)==4 and all(stamps==y.keys() for stamps in seen.values())
    published=EVAL/"results.json"
    official=json.loads(published.read_bytes())["scenarios"] if published.is_file() else None
    for k,v in totals.items():
        s,c,arm=k.split("/")
        assert (v["intended"],v["busy"],v["quiet"])==(8661,142,7632)
        if official:
            o=official[s]["clocks"][c]["all"]["comparisons"]["a_support_vs_"+arm]["west"]["withheld"]
            assert all(abs(v[ours]-o[theirs])<1e-8 for ours,theirs in
                       (("gain","observed_nats"),("lower","lower_nats"),("upper","upper_nats")))
        assert len(months[k])==48
    return dict(assessment_sha256=sha(source),panels_sha256=sha(panel),comparisons=totals,months=months,
                crosschecked_official_results=official is not None)


def controlled():
    path=CONTROL/"subgroup_permanent.npz"
    assert (CONTROL/"controlled.json").is_file()
    comparisons=defaultdict(list)
    with np.load(path) as z:
        for seed in range(92100,92124):
            prefix=f"seed_{seed}_"
            audit=np.asarray([[hashlib.sha256(f"R21-A|{seed}|{t}|{h}".encode()).digest()[0]<64
                               for h in range(64)] for t in range(24,216)])
            assert np.array_equal(audit,z[prefix+"assessment_mask"][24:])
            labels=z[prefix+"labels"][24:,:,0].astype(np.int8)
            released=z[prefix+"released_labels"][24:]
            assert (released[:,:,1]==-1).all() and np.array_equal(released[:,:,0],np.where(audit,-1,labels))
            probs=z[prefix+"a_probabilities"][:,:,24:]
            true=z[prefix+"true_a"][24:][audit]
            for d,clock in enumerate(("delayed","prompt")):
                p=probs[d,5]
                for idx,arm in ((6,"legacy"),(7,"root"),(8,"bank"),(0,"base"),(4,"immediate")):
                    ref=probs[d,idx]
                    row=gains(p,ref,labels,audit)
                    a,b=p[audit],ref[audit]
                    expected=np.sum(true*np.log(a/b)+(1-true)*np.log((1-a)/(1-b)))
                    comparisons[clock+"/"+arm].append(dict(seed=seed,expected_gain=float(expected),**row))
    score_file=CONTROL/"seed_scores.csv"
    official={}
    if score_file.is_file():
        with score_file.open() as stream:
            official={(r["seed"],r["delay"],r["policy"]):r for r in csv.DictReader(stream)
                      if (r["law"],r["scenario"],r["window"])==("subgroup","permanent","full")}
    out={}
    for k,rows in comparisons.items():
        if official:
            clock,arm=k.split("/")
            delay="2" if clock=="delayed" else "1"
            for r in rows:
                key=(str(r["seed"]),delay)
                for field,ours in (("held_a_loss","gain"),("held_positive_loss","busy_gain"),
                                   ("held_negative_loss","quiet_gain"),("held_expected_a_loss","expected_gain")):
                    v=float(official[(*key,arm)][field])-float(official[(*key,"a_support")][field])
                    assert abs(r[ours]-v)<1e-8
        g=[r["gain"] for r in rows]
        half=1.96*stdev(g)/len(g)**.5
        out[k]=dict(seeds=rows,mean=mean(g),interval=[mean(g)-half,mean(g)+half],
                    higher=sum(v>1e-8 for v in g),lower=sum(v< -1e-8 for v in g),
                    expected_mean=mean(r["expected_gain"] for r in rows))
    return dict(archive_sha256=sha(path),comparisons=out,crosschecked_official_results=bool(official))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part",choices=("public","controlled"))
    part=parser.parse_args().part
    result=public() if part=="public" else controlled()
    path=HERE/("primary_"+part+".json")
    path.write_text(json.dumps(result,indent=2)+"\n")
    primary=result["comparisons"]["permanent/delayed/legacy" if part=="public" else "delayed/legacy"]
    print({k:v for k,v in primary.items() if k!="seeds"})
