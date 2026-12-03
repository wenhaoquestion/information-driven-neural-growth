"""What aggregate or individual evidence would narrow a fixed-panel loss comparison?"""
import argparse
import csv
import gzip
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
COORD = HERE.parents[1]
PROTOCOL = "4dc81738a0b1aeff7195379257c944af3cef886bb795a464ee1cd737059aac17"


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def frontiers(fixed, free):
    slopes = sorted(b-a for a,b in free)
    base = math.fsum((fixed,*(a for a,_ in free)))
    lower = list(itertools.accumulate(slopes,initial=base))
    upper = list(itertools.accumulate(reversed(slopes),initial=base))
    # Reverse accumulation keeps the small residual widths precise.
    widths = list(reversed(list(itertools.accumulate(sorted(map(abs,slopes)),initial=0.))))
    runs = []
    for k,(lo,hi) in enumerate(zip(lower,upper,strict=True)):
        if hi < -1e-9:
            sign = "first_lower"
        elif lo > 1e-9:
            sign = "second_lower"
        elif max(abs(lo),abs(hi)) <= 1e-9:
            sign = "tie_to_numerical_precision"
        else:
            sign = "tie_possible_or_unresolved"
        if runs and runs[-1]["sign"]==sign:
            runs[-1]["end_k"]=k
        else:
            runs.append(dict(start_k=k,end_k=k,sign=sign))
    m = len(free)
    summary = dict(free=m, nonzero_width=sum(abs(x)>1e-12 for x in slopes), known_k_sign_ranges=runs,
                   unrestricted_bounds=[min(lower),max(upper)], unrestricted_width=widths[0])
    for label,frac in (("half",.5),("quarter",.25)):
        b=next(i for i,w in enumerate(widths) if w<=frac*widths[0]+1e-10)
        summary[label+"_width"]=dict(optimal_labels=b, mean_random_labels_for_same_target=
                                    (math.ceil((1-frac)*m) if widths[0]>1e-10 else 0),
                                    optimal_width=widths[b],mean_random_width_at_optimal_budget=
                                    (widths[0]*(1-b/m) if m else 0.))
    assert abs(widths[0]-(max(upper)-min(lower))) < 1e-7
    return summary, list(zip(lower,upper,widths,strict=True))


def check_fixture():
    for free in ([],[(0.,0.)],[(1.,4.),(0.,-2.),(.5,.5),(-1.,1.)]):
        _,front=frontiers(-.25,free)
        for k,(lo,hi,w) in enumerate(front):
            vals=[-.25+sum(v[x] for v,x in zip(free,ys,strict=True))
                  for ys in itertools.product((0,1),repeat=len(free)) if sum(ys)==k]
            assert (lo,hi)==(min(vals),max(vals))
            best=min(sum(abs(b-a) for i,(a,b) in enumerate(free) if i not in known)
                     for known in itertools.combinations(range(len(free)),k))
            assert w==best


def allowed_labels(round_number):
    if round_number==13:
        sys.path.insert(0,str(COORD/"round_13/checks"))
        import missing_bounds
        categories,_=missing_bounds.source_categories()
        return {t:missing_bounds.BRACKET.get(category) for t,category in categories.items()}
    source=HERE.parent/"evaluation/source"
    f=source/"brackets_2025.csv.gz"
    assert sha(f)==json.loads((source/"source_verification.json").read_text())["bracket_file_sha256"]
    with gzip.open(f,"rt") as handle:
        return {r["timestamp"]:int(r["allowed_y"]) if r["allowed_y"] in ("0","1") else None
                for r in csv.DictReader(handle)}


def analyze(round_number):
    src=COORD/f"round_{round_number}"/"evaluation"
    arms=("protected","repair") if round_number==13 else ("mutable_two","protected_two")
    receipt=json.loads((src/"execution_receipt.json").read_text())
    panel=src/"panels.csv.gz"
    digest=sha(panel)
    assert digest==receipt["sha256"]["panels.csv.gz"]
    allowed=allowed_labels(round_number)
    rows={"delayed":{}, "prompt":{}}
    with gzip.open(panel,"rt") as fin:
        for r in csv.DictReader(fin):
            if r["phase"]!="scored":
                continue
            p,q=[float(r["p_"+n]) for n in arms]
            d0,d1=math.log1p(-q)-math.log1p(-p),math.log(q)-math.log(p)
            label=int(r["y"]) if r["y"]!="" else None
            bracket=allowed[r["timestamp"]]
            assert label is None or bracket==label
            dest=rows[r["clock"]]
            assert r["timestamp"] not in dest
            dest[r["timestamp"]]=(d0,d1,label,bracket)
    out=dict(round=round_number,first=arms[0],second=arms[1],panel_sha256=digest,clocks={})
    buffer=io.StringIO(newline="")
    writer=csv.writer(buffer,lineterminator="\n")
    writer.writerow(("clock","scenario","k_positives_or_audit_budget","lower_given_k","upper_given_k",
                     "optimal_width_after_audit_budget","mean_random_width_after_audit_budget"))
    for clock,values in rows.items():
        assert values.keys()==allowed.keys()
        out["clocks"][clock]={}
        for field,scenario in ((2,"unrestricted"),(3,"bracket")):
            fixed=math.fsum(v[v[field]] for v in values.values() if v[field] is not None)
            free=[v[:2] for v in values.values() if v[field] is None]
            summary,front=frontiers(fixed,free)
            out["clocks"][clock][scenario]=summary
            for k,(lo,hi,w) in enumerate(front):
                random_width=summary["unrestricted_width"]*(1-k/len(free)) if free else 0.
                writer.writerow((clock,scenario,k,lo,hi,w,random_width))
    if round_number==13:
        prior=json.loads((COORD/"round_13/checks/missing_bounds.json").read_text())
        for clock,values in out["clocks"].items():
            for scenario,old in (("unrestricted","unconstrained"),("bracket","bracket")):
                baseline=prior["clocks"][clock]["all"][old]
                for x,k in zip(values[scenario]["unrestricted_bounds"],("lower_nats","upper_nats"),strict=True):
                    assert abs(x-baseline[k])<1e-7
    dest=HERE/f"missing_evidence_r{round_number}"
    dest.with_suffix(".csv.gz").write_bytes(gzip.compress(buffer.getvalue().encode(),mtime=0))
    dest.with_suffix(".json").write_text(json.dumps(out,indent=2)+"\n")
    for clock,values in out["clocks"].items():
        a=values["unrestricted"]
        print(clock, a["known_k_sign_ranges"],a["half_width"]["optimal_labels"],a["quarter_width"]["optimal_labels"])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("round",type=int,choices=(13,14))
    args=parser.parse_args()
    assert sha(HERE/"missing_evidence_protocol.md")==PROTOCOL
    check_fixture()
    analyze(args.round)
