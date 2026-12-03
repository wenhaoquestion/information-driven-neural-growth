"""Rescore original public review panels at dependence-adjusted thresholds."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
from itertools import combinations, groupby
import json
import math
from pathlib import Path
import sys

import numpy as np


PUBLIC = Path(__file__).resolve().parents[1]/"evaluation"
RECEIPT_SHA = "a2adb0841590dd86c1690f3e0d9a000732ea65313c165750db6e3c7fbb4bbf93"
MODES = ("joint", "strict", "separate", "no_fallback", "protected_two", "mutable_one")
AXES = (0,)*23+(1,)*3+(2,)
ENTRIES = [None]+[(i,j,d) for i,j in combinations(range(27),2) if AXES[i]!=AXES[j]
                 for d in (-1.,-.5,.5,1.)]
A,B=math.log(10),math.log(20)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def branch(mode,action,count,gst,gsk,gkt,multiplier):
    if not count:
        return "S"
    simple=action!="replace" or mode in ("joint","protected_two","mutable_one")
    if simple:
        return "T" if gst>=multiplier*A else "S"
    if gst>=multiplier*B and (mode=="strict" or gkt>=multiplier*A):
        return "T"
    if mode=="separate" and gsk>=multiplier*B:
        return "K"
    return "S"


def reviews():
    records={}
    nominations={}
    with gzip.open(PUBLIC/"issues.jsonl.gz","rt") as f:
        for line in f:
            issue=json.loads(line)
            clock=issue["clock"]
            if issue["kind"]=="issue" and issue["phase"]=="scored":
                for mode in MODES:
                    opening=issue["arms"][mode]
                    if opening["nominee_state"] is not None:
                        key=clock,issue["block"],mode
                        assert key not in nominations
                        nominations[key]=opening
            for mode in MODES:
                release=issue["release"].get(mode)
                if not release or release.get("review") is None:
                    continue
                review=release["review"]
                key=clock,review["block_id"],mode
                assert key not in records
                assert review["terminal"]==(issue["kind"]=="terminal")
                records[key]=review
    assert records.keys()==nominations.keys()
    for key,r in records.items():
        o=nominations[key]
        assert (r["incumbent_state"],r["cut_state"],r["challenger_state"])==(
                o["served_state"],o["cut_state"],o["nominee_state"])
        assert set(r["cut_state"])==set(r["incumbent_state"])&set(r["challenger_state"])
    return records


def logs(state,q,bits):
    eta=np.log(q)-np.log1p(-q)
    for ident in state:
        a,b,d=ENTRIES[ident]
        eta+=d*bits[:,a]*bits[:,b]
    return eta


def score(clock,block,raw,records):
    counts=len(raw)
    assert counts%2==0
    stamps=[datetime.fromisoformat(r["timestamp"]) for r in raw]
    direction=[r["direction"] for r in raw]
    assert stamps[::2]==stamps[1::2] and direction==["north","south"]*(counts//2)
    assert all(a<b for a,b in zip(stamps[::2],stamps[2::2]))
    bits=2*np.asarray([[t.hour>=j for j in range(1,24)]+[t.weekday()<5,t.weekday()==5,
                    t.weekday()==6,d=="north"] for t,d in zip(stamps,direction)],dtype=np.int8)-1
    y=np.asarray([int(r["y"]) if r["y"] else -1 for r in raw])
    assert set(y)<=set((-1,0,1))
    valid=y>=0
    paired=(valid[::2]==valid[1::2]).all()
    q=np.array([float(r["p_base"]) for r in raw])
    nmonth=raw[0]["month"]
    for mode in MODES:
        key=clock,block,mode
        shadow="shadow_"+mode
        assert all(bool(r[shadow])==(key in records) for r in raw)
        if key not in records:
            continue
        r=records[key]
        probs=[]
        for kind,state in (("S",r["incumbent_state"]),("K",r["cut_state"]),("T",r["challenger_state"])):
            eta=logs(state,q,bits)
            p=1/(1+np.exp(-eta))
            field={"S":"p_"+mode,"T":shadow,"K":"cut_"+mode}[kind]
            if kind!="K" or mode in ("separate","no_fallback"):
                saved=np.array([float(row[field]) for row in raw])
                np.testing.assert_allclose(saved,p,rtol=0,atol=5e-16)
                p=saved
            probs.append(p)
        ll=np.where(y==1,np.log(probs),np.log1p(-np.array(probs)))
        ll[:,~valid]=0.
        diffs=ll[[2,1,2]]-ll[[0,0,1]]
        north=[math.fsum(a[::2]) for a in diffs]
        south=[math.fsum(a[1::2]) for a in diffs]
        gains=np.asarray(north)+south
        reference=[r["gain_st"],r["gain_sk"],r["gain_kt"]]
        np.testing.assert_allclose(gains,reference,rtol=0,atol=2e-8)
        assert abs(gains[0]-gains[1]-gains[2])<2e-10
        old,double=[branch(mode,r["proposed_action"],valid.sum(),*gains,m) for m in (1,2)]
        assert old==r["decision_branch"]
        assert old==branch(mode,r["proposed_action"],valid.sum(),*reference,1)
        assert double==branch(mode,r["proposed_action"],valid.sum(),*reference,2)
        assert r["installed"]==(old!="S" and not r["terminal"])
        assert r["valid_count"]==valid.sum()
        row=dict(clock=clock,month=nmonth,block=block,mode=mode,action=r["proposed_action"],
                 terminal=r["terminal"],valid_north=int(sum(valid[::2])),valid_south=int(sum(valid[1::2])),
                 paired_masks=bool(paired),original=old,doubled=double,
                 S=tuple(r["incumbent_state"]),K=tuple(r["cut_state"]),T=tuple(r["challenger_state"]))
        for name,values in (("north",north),("south",south),("total",gains)):
            row.update({name+"_"+g:float(value) for g,value in zip(("st","sk","kt"),values)})
        yield row


def audit():
    assert sha(PUBLIC/"execution_receipt.json")==RECEIPT_SHA
    with (PUBLIC/"execution_receipt.json").open() as handle:
        seal=json.load(handle)
    assert seal["protocol_lock_sha256"]==sha(PUBLIC/"protocol_lock.json")
    for file in ("panels.csv.gz","issues.jsonl.gz","domain.json"):
        assert seal["sha256"][file]==sha(PUBLIC/file)
    assert json.loads((PUBLIC/"domain.json").read_text())["entries"]==[None]+[list(e) for e in ENTRIES[1:]]
    records=reviews()
    result=[]
    scope=Counter()
    with gzip.open(PUBLIC/"panels.csv.gz","rt") as f:
        rr=(r for r in csv.DictReader(f) if r["phase"]=="scored")
        for (clock,block),group in groupby(rr,key=lambda r:(r["clock"],int(r["block"]))):
            rows=list(group)
            result.extend(score(clock,block,rows,records))
            scope[clock]+=len(rows)
    assert scope=={"delayed":35080,"prompt":35080}
    assert {(r["clock"],r["block"],r["mode"]) for r in result}==set(records)
    assert all(r["paired_masks"] for r in result)
    return result


def summary(rows):
    count=Counter((r["original"],r["doubled"]) for r in rows)
    return " ".join(f"{a}>{b}:{n}" for (a,b),n in sorted(count.items()))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviews",action="store_true",help="emit all original reviews and directional gains")
    args=parser.parse_args()
    rows=audit()
    if args.reviews:
        writer=csv.DictWriter(sys.stdout,fieldnames=rows[0])
        writer.writeheader();writer.writerows(rows)
    else:
        for clock in ("delayed","prompt"):
            for mode in MODES:
                group=[r for r in rows if r["clock"]==clock and r["mode"]==mode]
                rep=[r for r in group if r["action"]=="replace"]
                term=[r for r in group if r["terminal"]]
                print(clock,mode,"n, replacements, terminal, empty, changed",len(group),len(rep),len(term),
                      sum(r["valid_north"]+r["valid_south"]==0 for r in group),
                      sum(r["original"]!=r["doubled"] for r in group),"replacements",summary(rep),
                      "direct",summary([r for r in group if r["action"]!="replace"]),"terminal",summary(term))
        for r in rows:
            if r["original"]!=r["doubled"]:
                print("changed",r["clock"],r["mode"],r["month"],r["action"],r["original"],r["doubled"],
                      [[round(r[di+"_"+g],4) for g in ("st","sk","kt")] for di in ("north","south")])
