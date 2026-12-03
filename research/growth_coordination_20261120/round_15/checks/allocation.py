"""Allocate one directional observation shift in a fixed fraction of forecast hours."""
import argparse
import csv
import gzip
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
from time import perf_counter

HERE=Path(__file__).resolve().parent
EVAL=HERE.parent/"evaluation"
PROTOCOL="de4c8b9826bbdc184b2dc1118d7d7f1d2ef74c214e1205c3ea9e37f1baefd811"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def tie_key(case):
    stamp,direction=case
    return hashlib.sha256(f"BGT-R15-allocation-v1|{stamp}|{direction}".encode()).digest()


def allocate(probabilities, keys, budget):
    """Use only information available at issue. Apply the same ordering to every arm."""
    hours={}
    for case,p in probabilities.items():
        stamp,direction=case
        if not math.isfinite(p) or not 0<=p<=1 or direction not in ("north","south"):
            raise ValueError("invalid issued probability or direction")
        item=(-p,keys[case],case)
        if stamp not in hours or item < hours[stamp]:
            hours[stamp]=item
    assert len(probabilities)==2*len(hours) and 0<=budget<=len(hours)
    return frozenset(item[-1] for item in sorted(hours.values())[:budget])


def performance(chosen,labels):
    return dict(shifts=len(chosen),known_hits=sum(labels[i]==1 for i in chosen),
                unknown=sum(labels[i] is None for i in chosen))


def contrast(a,b,labels):
    only_a,only_b=a-b,b-a
    left,right=performance(only_a,labels),performance(only_b,labels)
    known=left["known_hits"]-right["known_hits"]
    return dict(shared=len(a&b),only_first=len(only_a),only_second=len(only_b),
                first_only_unknown=left["unknown"],second_only_unknown=right["unknown"],
                known_difference=known,lower=known-right["unknown"],upper=known+left["unknown"])


def fixture():
    cases=list(itertools.product(("a","b","c","d"),("north","south")))
    probabilities=dict(zip(cases,(.7,.8,.5,.5,.8,.1,.8,.8),strict=True))
    keys={c:tie_key(c) for c in cases}
    schedules=[frozenset(s) for s in itertools.combinations(cases,2) if s[0][0]!=s[1][0]]
    chosen=allocate(probabilities,keys,2)
    assert math.fsum(probabilities[c] for c in chosen)==max(math.fsum(probabilities[c] for c in s) for s in schedules)
    assert allocate(dict(reversed(list(probabilities.items()))),keys,2)==chosen
    labels=dict(zip(cases,(1,None,0,1,None,0,1,None),strict=True))
    unknown=[c for c in cases if labels[c] is None]
    for other in schedules:
        result=contrast(chosen,other,labels)
        possible=[]
        for y in itertools.product((0,1),repeat=len(unknown)):
            fill=labels|dict(zip(unknown,y,strict=True))
            possible.append(sum(fill[c] for c in chosen)-sum(fill[c] for c in other))
        assert (min(possible),max(possible))==(result["lower"],result["upper"])
    print("Verified 24 feasible schedules and every completion of three missing labels.")


def month_report(rows,arms):
    cases=[(r["timestamp"],r["direction"].lower()) for r in rows]
    assert len(set(cases))==len(cases) and all(t[:7]==rows[0]["month"] for t,_ in cases)
    hours=len(cases)//2
    keys={c:tie_key(c) for c in cases}
    budget=hours//10
    selected={}
    predicted={}
    for arm in arms:
        p={c:float(r["p_"+arm]) for c,r in zip(cases,rows,strict=True)}
        selected[arm]=allocate(p,keys,budget)
        predicted[arm]={c:p[c] for c in selected[arm]}
    labels={c:(int(r["y"]) if r["y"]!="" else None) for c,r in zip(cases,rows,strict=True)}
    assert all(y in (0,1,None) for y in labels.values())
    by_policy={}
    for arm,chosen in selected.items():
        by_policy[arm]=dict(all=performance(chosen,labels),vs_joint=contrast(chosen,selected["joint"],labels))
        for d in ("north","south"):
            by_policy[arm][d]=performance({c for c in chosen if c[1]==d},labels)
        by_policy[arm]["all"]["predicted_hits"]=math.fsum(predicted[arm].values())
    uniform=budget/(2*hours)
    rand_lower=uniform*sum(y==1 for y in labels.values())
    rand_upper=rand_lower+uniform*sum(y is None for y in labels.values())
    return (dict(hours=hours,budget=budget,arms=by_policy,random_lower=rand_lower,random_upper=rand_upper),
            [(arm,t,d,predicted[arm][t,d],labels[t,d]) for arm,chosen in selected.items() for t,d in sorted(chosen)])


def summarize(months,arms):
    total={"hours":sum(m["hours"] for m in months),"budget":sum(m["budget"] for m in months)}
    for k in ("random_lower","random_upper"):
        total[k]=math.fsum(m[k] for m in months)
    total["arms"]={}
    for arm in arms:
        result={}
        for group in ("all","north","south","vs_joint"):
            values=[m["arms"][arm][group] for m in months]
            result[group]={k:sum(v[k] for v in values) for k in values[0]}
        total["arms"][arm]=result
    return total


def run():
    panel=EVAL/"panels.csv.gz"
    receipt=json.loads((EVAL/"execution_receipt.json").read_text())
    assert digest(panel)==receipt["sha256"][panel.name]
    months={"delayed":{},"prompt":{}}
    buffer=io.StringIO(newline="")
    writer=csv.writer(buffer,lineterminator="\n")
    writer.writerow(("clock","month","policy","timestamp","direction","issued_probability","label"))
    seconds=0.
    with gzip.open(panel,"rt") as f:
        reader=csv.DictReader(f)
        arms=[k[2:] for k in reader.fieldnames if k.startswith("p_")]
        assert {"joint","separate","strict","no_fallback"}<=set(arms)
        for (clock,month),group in itertools.groupby((r for r in reader if r["phase"]=="scored"),
                                                   key=lambda r:(r["clock"],r["month"])):
            rows=list(group)
            start=perf_counter()
            report,chosen=month_report(rows,arms)
            seconds+=perf_counter()-start
            assert month not in months[clock]
            months[clock][month]=report
            writer.writerows((clock,month,*v) for v in chosen)
    all_results={}
    for clock,m in months.items():
        assert len(m)==24
        totals=summarize(list(m.values()),arms)
        assert totals["hours"]==17540
        all_results[clock]=dict(months=m,all=totals,years={
            year:summarize([v for k,v in m.items() if k.startswith(year)],arms) for year in ("2023","2024")})
        print(clock,totals["budget"],totals["arms"]["separate"]["vs_joint"])
    (HERE/"allocation_shifts.csv.gz").write_bytes(gzip.compress(buffer.getvalue().encode(),mtime=0))
    (HERE/"allocation.json").write_text(json.dumps(dict(protocol_sha256=PROTOCOL,panel_sha256=digest(panel),
                 clock_results=all_results),indent=2)+"\n")
    print(f"Grouped selection, action scoring and in-memory records took {seconds:.3f} seconds for both clocks.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--issued",action="store_true")
    args=parser.parse_args()
    assert digest(HERE/"allocation_protocol.md")==PROTOCOL
    fixture()
    if args.issued:
        run()
