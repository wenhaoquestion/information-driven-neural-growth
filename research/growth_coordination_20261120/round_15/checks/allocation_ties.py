"""Average optimal directional schedules under the registered two-stage tie rule."""

import argparse
import csv
import gzip
import hashlib
import json
import math
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, groupby
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
EVAL = HERE.parent/"evaluation"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


@dataclass
class Allocation:
    weights: np.ndarray  # Each direction's integer numerator. One denominator for the whole month/arm.
    denominator: int
    above: np.ndarray
    cutoff: np.ndarray
    directions: np.ndarray
    slots: int
    k: int
    threshold: float | None


def inclusion(p, k):
    """Use only original binary64 probabilities and budget; no outcome or validity input."""
    p = np.asarray(p,dtype=np.float64)
    if p.ndim!=2 or p.shape[1]!=2 or not np.isfinite(p).all() or not ((p>=0)&(p<=1)).all():
        raise ValueError("supply finite issued probabilities for exactly two directions per hour")
    if not 0<=k<=len(p):
        raise ValueError("budget outside hour count")
    maxima=p.max(axis=1)
    directions=p==maxima[:,None]
    if k==0:
        empty=np.zeros(len(p),dtype=bool)
        return Allocation(np.zeros(p.shape,np.int64),1,empty,empty,directions,0,k,None)
    threshold=float(np.partition(maxima,len(p)-k)[len(p)-k])
    above,cutoff=maxima>threshold,maxima==threshold
    n,slots=int(cutoff.sum()),int(k-above.sum())
    denominator=2*n
    hourly=np.where(above,denominator,np.where(cutoff,2*slots,0))
    weights=directions*(hourly//directions.sum(axis=1))[:,None]
    assert int(weights.sum())==k*denominator and (weights.sum(axis=1)<=denominator).all()
    return Allocation(weights,denominator,above,cutoff,directions,slots,k,threshold)


def arm_score(allocation,y):
    w,den=allocation.weights,allocation.denominator
    above,cutoff,r=allocation.above,allocation.cutoff,allocation.slots
    positive=y==1
    missing=y<0
    known=Fraction(int(w[positive].sum()),den)
    unknown=Fraction(int(w[missing].sum()),den)
    # For each admissible hour, first minimize/maximize across its maximizing directions.
    low=np.where(allocation.directions,positive.astype(int),2).min(axis=1)
    high=np.where(allocation.directions,(positive|missing).astype(int),-1).max(axis=1)
    least=int(low[above].sum()+np.sort(low[cutoff])[:r].sum())
    greatest=int(high[above].sum()+np.sort(high[cutoff])[::-1][:r].sum())
    dir_ties=(allocation.directions.sum(axis=1)==2)&(above|cutoff)
    assert least<=known<=known+unknown<=greatest
    return dict(shifts=allocation.k,expected_hits_lower=known,expected_hits_upper=known+unknown,
                expected_missing_shifts=unknown,attainable_hits_min=least,attainable_hits_max=greatest,
                expected_north_shifts=Fraction(int(w[:,0].sum()),den),
                expected_south_shifts=Fraction(int(w[:,1].sum()),den),
                eligible_direction_tie_hours=int(dir_ties.sum()),strictly_above_hours=int(above.sum()),
                cutoff_hours=int(cutoff.sum()),cutoff_slots=r,
                partial_cutoff=int(r>0 and r<int(cutoff.sum())))


def paired_score(a,b,y):
    den=math.lcm(a.denominator,b.denominator)
    u=a.weights*(den//a.denominator)
    v=b.weights*(den//b.denominator)
    diff=u-v
    obs=Fraction(int(diff[y==1].sum()),den)
    unknown=diff[y<0]
    upper=obs+Fraction(int(np.maximum(unknown,0).sum()),den)
    lower=obs+Fraction(int(np.minimum(unknown,0).sum()),den)
    return dict(expected_known_hit_difference=obs,lower=lower,upper=upper,
                shared_selection_mass=Fraction(int(np.minimum(u,v).sum()),den),
                shared_missing_selection_mass=Fraction(int(np.minimum(u,v)[y<0].sum()),den))


def month(rows,models):
    grid = {}
    for row in rows:
        h,d=row["timestamp"],row["direction"].lower()
        directions=grid.setdefault(h,{})
        assert d in ("north","south") and d not in directions
        directions[d]=row
    grouped=[(ds["north"],ds["south"]) for h,ds in sorted(grid.items())]
    h=len(grouped)
    reports={}
    distributions={}
    predicted={}
    for name in [*models,"uniform"]:
        p=(np.full((h,2),.5) if name=="uniform" else
           np.array([[float(row["p_"+name]) for row in ds] for ds in grouped]))
        distributions[name]=inclusion(p,h//10)
        if name!="uniform":
            a=distributions[name]
            predicted[name]=float(np.sum(p*(a.weights/a.denominator)))
    # Outcomes are read only after every arm's issue-time probabilities of inclusion are fixed.
    y=np.array([[int(row["y"]) if row["y"]!="" else -1 for row in ds] for ds in grouped])
    assert np.isin(y,(-1,0,1)).all()
    for name,a in distributions.items():
        reports[name]=arm_score(a,y)
        reports[name]["threshold"]=a.threshold if name!="uniform" else None
        if name in predicted:
            reports[name]["predicted_hits"]=predicted[name]
    pairs={}
    names=["separate","joint",*(m for m in models if m not in ("separate","joint")),"uniform"]
    for first,second in combinations(names,2):
        pairs[first+"_minus_"+second]=paired_score(distributions[first],distributions[second],y)
    return dict(hours=h,models=reports,contrasts=pairs,missing_direction_hours=int((y<0).sum()))


def combine(periods):
    result=dict(hours=sum(v["hours"] for v in periods),missing_direction_hours=sum(v["missing_direction_hours"] for v in periods))
    for section in ("models","contrasts"):
        result[section]={}
        for key,table in periods[0][section].items():
            result[section][key]={k:sum(v[section][key][k] for v in periods) for k in table if k!="threshold"}
    return result


def serial(value):
    if isinstance(value,dict):
        return {key:serial(entry) for key,entry in value.items()}
    if isinstance(value,Fraction):
        return int(value) if value.denominator==1 else str(value)
    return value


def run():
    panel=EVAL/"panels.csv.gz"
    receipt_path=EVAL/"execution_receipt.json"
    receipt=json.loads(receipt_path.read_bytes())
    assert receipt["identical_passes"]==3 and receipt["sha256"][panel.name]==digest(panel)
    metadata={"panel_sha256":receipt["sha256"][panel.name],"execution_receipt_sha256":digest(receipt_path),
              "tie_protocol_sha256":digest(HERE/"allocation_ties_protocol.md"),
              "exact_expected_values":"integers or rational numerator/denominator strings",
              "uniform":"Equiprobable 10% feasible-schedule reference. All hours and directions tie for this reference."}
    months={"delayed":{},"prompt":{}}
    with gzip.open(panel,"rt",newline="") as stream:
        reader=csv.DictReader(stream)
        models=[s[2:] for s in reader.fieldnames if s.startswith("p_")]
        assert {"joint","separate","strict","no_fallback"}<=set(models) and "uniform" not in models
        for (clock,label),group in groupby((r for r in reader if r["phase"]=="scored"),
                                          key=lambda r:(r["clock"],r["month"])):
            rows=list(group)
            assert label not in months[clock] and all(r["timestamp"].startswith(label) for r in rows)
            months[clock][label]=month(rows,models)
    output={}
    for clock,data in months.items():
        assert set(data)=={f"{y}-{m:02d}" for y in (2023,2024) for m in range(1,13)}
        total=combine(list(data.values()))
        assert total["hours"]==17540
        output[clock]=dict(months=data,years={y:combine([v for label,v in data.items() if label.startswith(y)])
                                               for y in ("2023","2024")},all=total)
    # Optional consistency check with the separately released deterministic calculation.
    primary=HERE/"allocation.json"
    if primary.is_file():
        deterministic=json.loads(primary.read_bytes())
        assert deterministic["panel_sha256"]==metadata["panel_sha256"]
        checked=0
        for clock,data in output.items():
            for label,summary in data["months"].items():
                source=deterministic["clock_results"][clock]["months"][label]
                for arm in models:
                    ours=summary["models"][arm]
                    theirs=source["arms"][arm]["all"]
                    assert theirs["shifts"]==ours["shifts"]
                    assert abs(ours["predicted_hits"]-theirs["predicted_hits"])<1e-10
                    assert ours["attainable_hits_min"]<=theirs["known_hits"]<=theirs["known_hits"]+theirs["unknown"]<=ours["attainable_hits_max"]
                    checked+=1
        metadata.update(deterministic_sha256=digest(primary),deterministic_month_model_checks=checked)
    payload=serial(dict(**metadata,clocks=output))
    (HERE/"allocation_ties.json").write_text(json.dumps(payload,indent=1,allow_nan=False)+"\n")
    for k,data in output.items():
        print(k,serial(data["all"]["contrasts"]["separate_minus_joint"]))
    return output


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--issued",action="store_true",required=True,help="read the receipt-verified archive")
    parser.parse_args()
    run()
