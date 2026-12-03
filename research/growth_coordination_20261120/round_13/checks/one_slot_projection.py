"""Outcome-blind monthly one-term KL projection and later paired evaluation."""
import argparse
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np

from calendar_capacity import HERE, I, J, calendar_panel, month_index

PROTOCOL = "43f4e658adfb166a633f9391fe963184cdf881ddaa0c81023c4e1cf7895f998f"
EVAL = HERE.parent / "evaluation"


def logit(p):
    return np.log(p)-np.log1p(-p)


def project(bits, q, teacher):
    if not (np.all((q>0)&(q<1)) and np.all((teacher>0)&(teacher<1))):
        raise ValueError("noninterior forecast")
    # Exact grouping including both issued probabilities. Weights are intended
    # hours and cannot depend on availability of a target label.
    group, back, counts = np.unique(np.column_stack((bits, q, teacher)), axis=0,
                                    return_inverse=True, return_counts=True)
    z = 2*group[:,:-2].astype(np.int8)-1
    p = group[:,-1]
    h = logit(group[:,-2])
    products = z[:,I]*z[:,J]
    shifts = (products[:,:,None]*np.array([-2,-1,1,2],np.int8)).reshape(len(p),-1)
    shifts = np.column_stack((np.zeros(len(p),dtype=np.int8),shifts))
    profiles, first = np.unique(shifts.T, axis=0, return_index=True)
    forecast_logits = h[None,:] + profiles/2
    # Bernoulli KL evaluated in logits; duplicate forecast profiles share their
    # earliest original ID. Equal rounded objective values use that same rule.
    teacher_logits = logit(p)
    divergences = (np.logaddexp(0.,forecast_logits) - np.logaddexp(0.,teacher_logits)
                   + p*(teacher_logits-forecast_logits)) @ counts
    chosen = int(np.lexsort((first,np.round(divergences,12)))[0])
    logits = forecast_logits[chosen,back.ravel()]
    return int(first[chosen]), logits, dict(logical_entries=len(shifts.T),
                 distinct_profiles=len(first), distinct_forecast_cells=len(p),
                 profile_cell_kl_evaluations=len(first)*len(p),
                 candidate_hour_predictions=len(shifts.T)*len(q))


def score(teacher, student_logits, y):
    student = np.exp(-np.logaddexp(0.,-student_logits))
    valid = y >= 0
    p, u, s, observed = teacher[valid], student[valid], student_logits[valid], y[valid]
    h = logit(p)
    kl = np.logaddexp(0.,s)-np.logaddexp(0.,h)+p*(h-s)
    remainder = (observed-p)*(h-s)
    loss_p = np.where(observed==1,-np.log(p),-np.log1p(-p))
    loss_u = np.where(observed==1,-np.log(u),-np.log1p(-u))
    delta = math.fsum(loss_u-loss_p)
    assert abs(delta-math.fsum(kl)-math.fsum(remainder)) < 1e-8
    actions = {}
    for t in (.2,.5,.8):
        a,b = teacher>=t,student>=t
        actions[str(t)] = dict(issued_disagreements=int(np.sum(a!=b)),
             teacher_false_alarms=int(np.sum(a & (y==0))),teacher_misses=int(np.sum(~a & (y==1))),
             projected_false_alarms=int(np.sum(b & (y==0))),projected_misses=int(np.sum(~b & (y==1))))
    return dict(intended=len(y), valid=int(valid.sum()), events=int(observed.sum()), teacher_loss=math.fsum(loss_p),
                projected_loss=math.fsum(loss_u), projected_minus_teacher=delta,
                valid_kl=math.fsum(kl), valid_calibration_remainder=math.fsum(remainder),
                maximum_probability_gap=float(np.max(np.abs(teacher-student))),
                paired_nats_per_valid_hour=delta/len(observed) if len(observed) else None, actions=actions)


def fixture():
    bits = calendar_panel(month_index(2023,1)).bits
    z = 2*bits-1
    q = np.full(len(bits),.35)
    for shift, exact in ((np.zeros(len(q)), True),(.5*z[:,0]*z[:,34],True),
                         (.5*z[:,0]*z[:,34]+z[:,1]*z[:,35],False)):
        p = np.exp(-np.logaddexp(0.,-logit(q)-shift))
        entry, logits, work = project(bits,q,p)
        result = score(p, logits, np.arange(len(q))%3-1)
        assert (result["maximum_probability_gap"] < 1e-12) == exact
        assert work["logical_entries"]==1421 and work["distinct_profiles"]==381
        assert score(p,logits,np.full(len(q),-1))["paired_nats_per_valid_hour"] is None
        if not np.any(shift):
            assert entry==0
    print("Verified empty, equivalent and irreducible teachers, including missing labels.")


def run():
    paths = {k:EVAL/k for k in ("panels.csv.gz","issues.jsonl.gz","domain.json")}
    receipt = json.loads((EVAL/"execution_receipt.json").read_bytes())
    for name,path in paths.items():
        with path.open("rb") as f:
            assert hashlib.file_digest(f,"sha256").hexdigest()==receipt["sha256"][name]
    dictionary = json.loads(paths["domain.json"].read_text())["entries"]
    assert dictionary==[None,*[[int(i),int(j),d] for i,j in zip(I,J,strict=True) for d in (-1.,-.5,.5,1.)]]
    with gzip.open(paths["issues.jsonl.gz"],"rt") as f:
        issues = {(v["clock"],v["month"]):v for v in map(json.loads,f)
                  if v["phase"]=="scored" and v["kind"]=="issue"}
    results = {}
    with gzip.open(paths["panels.csv.gz"],"rt") as f:
        scored = (r for r in csv.DictReader(f) if r["phase"]=="scored")
        for (clock,month), group in itertools.groupby(scored,lambda r:(r["clock"],r["month"])):
            rows = list(group)
            dates = calendar_panel(month_index(*map(int,month.split("-"))))
            assert [t.isoformat() for t in dates.stamps]==[r["timestamp"] for r in rows]
            q,p = [np.array([float(r[col]) for r in rows]) for col in ("p_base","p_protected")]
            mode = issues[clock,month]["arms"]["protected"]
            entry, logits, work = project(dates.bits,q,p)
            y = np.array([int(r["y"]) if r["y"] else -1 for r in rows])
            anchor, residual = mode["anchor_id"],mode["incumbent_id"]
            active = [dictionary[i] for i in (anchor,residual) if i]
            directions = [dates.bits[:,i]==dates.bits[:,j] for i,j,_ in active]
            directions = {tuple(s==s[0]) for s in directions}
            row = dict(anchor_id=anchor,residual_id=residual,projected_id=entry,
                       distinct_active_directions=len(directions),work=work,**score(p,logits,y))
            results.setdefault(clock,{})[month]=row
    assert set(results)=={"delayed","prompt"} and all(len(rows)==24 for rows in results.values())
    totals = {}
    for clock,months in results.items():
        totals[clock] = {k:math.fsum(v[k] for v in months.values()) for k in
                         ("teacher_loss","projected_loss","projected_minus_teacher","valid_kl","valid_calibration_remainder")}
    (HERE/"one_slot_projection.json").write_text(json.dumps(dict(
        scope="Amended Spokane replay with mixed-resolution training hours withheld",
        protocol_sha256=PROTOCOL,panel_sha256=receipt["sha256"]["panels.csv.gz"],clocks=results,totals=totals),indent=2)+"\n")
    print(totals)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--issued",action="store_true")
    args = parser.parse_args()
    assert hashlib.sha256((HERE/"one_slot_projection.md").read_bytes()).hexdigest()==PROTOCOL
    fixture()
    if args.issued:
        run()
