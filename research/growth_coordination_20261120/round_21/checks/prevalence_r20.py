"""Match issued north probability totals, then score fixed Round 20 forecast panels."""
import csv
import gzip
import hashlib
import json
import math
from collections import defaultdict
from itertools import groupby
from operator import itemgetter
from pathlib import Path
from time import perf_counter

import numpy as np

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent.parent / "round_20/evaluation"
ARMS = ("obs", "complete", "bank_obs")
DIRECTIONS = ("00","10","01","11")
TOL = 2e-12


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def forecast_panels():
    receipt = json.loads((EVAL/"execution_receipt.json").read_text())
    pins = {name:sha(EVAL/name) for name in ("panels.csv.gz","commitments.jsonl.gz")}
    assert all(receipt["sha256"][name]==digest for name,digest in pins.items())
    commits = {}
    with gzip.open(EVAL/"commitments.jsonl.gz","rt") as f:
        for line in f:
            c = json.loads(line)
            if c["kind"]=="issue" and 96<=c["origin"]<104:
                commits[c["scenario"],c["clock"],c["origin"]] = c
    assert len(commits)==32
    panels = {}
    with gzip.open(EVAL/"panels.csv.gz","rt",newline="") as f:
        reader = csv.DictReader(line for i,line in enumerate(f) if i==0 or ",scored," in line[:35])
        for key, group in groupby(reader, itemgetter("scenario","clock","month","block")):
            scenario,clock,month,block = key
            c = commits.pop((scenario,clock,int(block)))
            rows = list(group)
            assert len(rows)==c["rows"]
            stamps = [r["timestamp"] for r in rows]
            assert len(stamps)==len(set(stamps)) and all(st.startswith(month) for st in stamps)
            arms = {}
            for arm in ARMS:
                joint = np.array([[float(r[f"p_{arm}_{s}"]) for s in DIRECTIONS] for r in rows])
                assert np.all((joint>0)&(joint<1))
                assert np.max(np.abs(joint.sum(axis=1)-1))<2e-12
                assert hashlib.sha256(joint.astype(">f8").tobytes()).hexdigest()==c["arm_sha256"][arm]
                arms[arm] = joint[:,1]+joint[:,3]
            panels[scenario,clock,month] = stamps,arms
    assert not commits and len(panels)==32
    return panels, pins


def assess():
    path = EVAL/"source/assessment.csv.gz"
    pin = sha(path)
    expected = json.loads((EVAL/"source/source_verification.json").read_text())
    assert expected["assessed_tables"][path.name]["sha256"]==pin
    assessment = {}
    with gzip.open(path,"rt",newline="") as f:
        for r in csv.DictReader(f):
            t = r["timestamp"]
            if "2026-01" <= t[:7] <= "2026-08":
                assert t not in assessment and r["north"] in ("0","1","")
                hidden = hashlib.sha256(("R20-public-outage|"+t[:10]).encode()).digest()[0] >=160
                assessment[t] = (int(r["north"]) if r["north"] else -1, hidden)
    assert len(assessment)==5831 and sum(y>=0 for y,_ in assessment.values())==5590
    assert sum(y>=0 and hidden for y,hidden in assessment.values())==2351
    return assessment,pin


def shift_to(p, target):
    # Solve using only the two issued forecast vectors, represented by p and the
    # target's sum. Count every evaluation, including bracketing and final output.
    original = math.fsum(p)
    if original==target:
        return p.copy(),dict(shift=0., matched_sum=original, residual=0., evaluations=0, rounded_tie_mergers=0)
    assert 0 < target < len(p) and np.all((p>0)&(p<1))
    z = np.log(p)-np.log1p(-p)
    n_eval = 0
    def trial(a):
        nonlocal n_eval
        n_eval += 1
        shifted = np.exp(-np.logaddexp(0., -(z+a)))
        return shifted, math.fsum(shifted)
    low, high = -1., 1.
    while trial(low)[1] > target:
        low *= 2
    while trial(high)[1] < target:
        high *= 2
    for _ in range(90):
        mid = (low+high)/2
        shifted, qsum = trial(mid)
        if abs(qsum-target) <= 1e-13 or mid==low or mid==high:
            break
        if qsum<target:
            low = mid
        else:
            high = mid
    assert abs(qsum-target) <= TOL and np.all((shifted>0)&(shifted<1))
    ix = np.argsort(p,kind="stable")
    assert np.all(np.diff(shifted[ix])>=0) and np.all(np.diff(shifted[ix])[np.diff(p[ix])==0]==0)
    mergers = int(np.count_nonzero((np.diff(p[ix])>0)&(np.diff(shifted[ix])==0)))
    return shifted,dict(shift=mid, matched_sum=qsum, residual=qsum-target, evaluations=n_eval,
                        rounded_tie_mergers=mergers)


def loss(y,p):
    return math.fsum(-np.log(p[y==1]))+math.fsum(-np.log1p(-p[y==0]))


def decomposition(y, g, c, g_at_c, c_at_g):
    lg,lc,lgc,lcg = (loss(y,p) for p in (g,c,g_at_c,c_at_g))
    delta = lg-lc
    level_first = lcg-lc
    shape_after = lg-lcg
    shape_first = lgc-lc
    level_after = lg-lgc
    level = (level_first+level_after)/2
    shape = (shape_first+shape_after)/2
    assert max(abs(level+shape-delta),abs(shape_first+level_after-delta),
               abs(level_first+shape_after-delta)) < 1e-10
    return dict(grow_loss=lg, comparison_loss=lc, grow_at_comparison_loss=lgc, comparison_at_grow_loss=lcg,
                total=delta, level_first=level_first, shape_after_level=shape_after, shape_first=shape_first,
                level_after_shape=level_after, symmetric_level=level, symmetric_shape=shape)


def run():
    start=perf_counter()
    panels,pins=forecast_panels()
    read_end=perf_counter()
    forecasts = {}
    shifts = []
    for (sc,cl,m),(st,arms) in panels.items():
        g=arms["obs"]
        for name in ARMS[1:]:
            c=arms[name]
            gsum, csum=math.fsum(g),math.fsum(c)
            gc, info_g=shift_to(g,csum)
            cg, info_c=shift_to(c,gsum)
            forecasts[sc,cl,m,name]=(st,(g,c,gc,cg))
            shifts.append(dict(scenario=sc,clock=cl,month=m,comparison=name,hours=len(st),
                               grow_sum=gsum,comparison_sum=csum,grow_at_comparison=info_g,comparison_at_grow=info_c))
    shifted_end=perf_counter()
    # First access to the north assessment is after the full set of shifts is fixed.
    assessment, pins["assessment.csv.gz"]=assess()
    monthly=[]
    for (sc,cl,m,name),(st,probs) in forecasts.items():
        labels,hidden=map(np.asarray,zip(*(assessment[t] for t in st),strict=True))
        for subset,sel in (("all_known",labels>=0),("withheld_cohort",(labels>=0)&hidden)):
            key=dict(scenario=sc,clock=cl,comparison=name,month=m,subset=subset)
            monthly.append(dict(**key,readings=int(sel.sum()),busy=int(labels[sel].sum()),
                                **decomposition(labels[sel],*(p[sel] for p in probs))))
    score_end=perf_counter()
    totals=defaultdict(list)
    for row in monthly:
        totals[tuple(row[k] for k in ("scenario","clock","comparison","subset"))].append(row)
    summary=[]
    for key,rows in totals.items():
        assert len(rows)==8
        vals={field:math.fsum(r[field] for r in rows) for field in rows[0] if field not in ("scenario","clock","comparison","month","subset")}
        vals["readings"]=int(vals["readings"]);vals["busy"]=int(vals["busy"])
        assert vals["readings"] == (2351 if key[3]=="withheld_cohort" else 5590)
        assert abs(vals["symmetric_level"]+vals["symmetric_shape"]-vals["total"]) < 1e-10
        summary.append(dict(zip(("scenario","clock","comparison","subset"),key),**vals))
    path=Path(__file__).with_suffix(".csv")
    with path.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(monthly[0]));writer.writeheader();writer.writerows(monthly)
    all_shifts=[r[p] for r in shifts for p in ("grow_at_comparison","comparison_at_grow")]
    data=dict(scope="Round 20 public 2026 original north marginals only, all intended issue hours used to fix shifts before assessment.",
              sign="Grow loss minus comparison loss in natural-log units; negative favors the grower.",
              source_sha256=pins, monthly_csv_sha256=sha(path), issue_arm_digests_verified=32*3,
              maximum_allowed_sum_error=TOL,max_absolute_sum_error=max(abs(s["residual"]) for s in all_shifts),
              machine_tie_mergers=sum(s["rounded_tie_mergers"] for s in all_shifts),
              costs=dict(solved_vectors=sum(s["evaluations"]>0 for s in all_shifts),total_vectors=len(all_shifts),
                         dense_vector_evaluations=sum(s["evaluations"] for s in all_shifts),
                         dense_row_evaluations=sum(r["hours"]*(r["grow_at_comparison"]["evaluations"]+
                         r["comparison_at_grow"]["evaluations"]) for r in shifts),
                         read_and_verify_seconds=read_end-start,shift_seconds=shifted_end-read_end,
                         assessment_and_scoring_seconds=score_end-shifted_end), issues=shifts, totals=summary)
    Path(__file__).with_suffix(".json").write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")
    for r in summary:
        print(*(r[k] for k in ("scenario","clock","comparison","subset")),*(round(r[k],3) for k in ("total","symmetric_level","symmetric_shape")))


if __name__=="__main__":
    run()
