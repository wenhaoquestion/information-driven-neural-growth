"""Sharp missing-label gain ranges for each issued 2025 Spokane gated review."""
from collections import Counter, defaultdict
import argparse
import csv
import gzip
import hashlib
from itertools import product
import json
import math
from pathlib import Path


GATED=("mutable_two","protected_two","mutable_one")
THRESHOLD=math.log(10.)
HERE=Path(__file__).resolve().parent


def gains(p,a):
    return math.log1p(-a)-math.log1p(-p), math.log(a)-math.log(p)


def classification(bounds):
    lower,upper=bounds
    if lower>=THRESHOLD:
        return "pass"
    if upper<THRESHOLD:
        return "fail"
    return "both"


def ranges(rows):
    known=[]
    free=[[],[]]
    bracket=[[],[]]
    width=[]
    for p,a,y,allowed in rows:
        g=gains(p,a)
        if y is not None:
            assert allowed==(y,)
            known.append(g[y])
        else:
            free[0].append(min(g))
            free[1].append(max(g))
            bracket[0].append(min(g[i] for i in allowed))
            bracket[1].append(max(g[i] for i in allowed))
            width.append(abs(g[1]-g[0]))
    observed=math.fsum(known)
    f=tuple(observed+math.fsum(part) for part in free)
    b=tuple(observed+math.fsum(part) for part in bracket)
    assert abs(f[1]-f[0]-math.fsum(width))<1e-8
    assert f[0]-1e-10<=b[0]<=b[1]<=f[1]+1e-10
    return observed,f,b


def small_check():
    data=[(.51,.74,1,(1,)),(.15,.2,None,(0,)),(.8,.32,None,(0,1)),
          (.35,.56,None,(1,)),(.1,.25,None,(0,1))]
    observed,free,bracket=ranges(data)
    for use_brackets,expected in ((True,bracket),(False,free)):
        choices=[allowed if use_brackets or y is not None else (0,1) for _,_,y,allowed in data]
        exact=[math.fsum(gains(p,a)[v] for v,(p,a,_,_) in zip(y,data))
               for y in product(*choices)]
        assert abs(min(exact)-expected[0])<1e-14 and abs(max(exact)-expected[1])<1e-14
    assert abs(observed-math.log(.74/.51))<1e-15
    assert classification((THRESHOLD,THRESHOLD+1))=="pass"
    assert classification((THRESHOLD-1,THRESHOLD-.001))=="fail"
    assert classification((THRESHOLD-.001,THRESHOLD))=="both"


def load_reviews(directory):
    receipt=json.loads((directory/"execution_receipt.json").read_text())
    for name in ("panels.csv.gz","issues.jsonl.gz","bounds_inputs.csv.gz"):
        with (directory/name).open("rb") as f:
            assert hashlib.file_digest(f,"sha256").hexdigest()==receipt["sha256"][name]
    with gzip.open(directory/"bounds_inputs.csv.gz","rt") as f:
        masks={r["timestamp"]:(int(r["y"]) if r["y"] else None,tuple(map(int,r["labels"])))
               for r in csv.DictReader(f)}
    assert len(masks)==8758
    with gzip.open(HERE.parent/"evaluation/source/brackets_2025.csv.gz","rt") as f:
        source_masks={r["timestamp"]:(int(r["official_y"]) if r["official_y"] else None,
                                      tuple(map(int,r["allowed_y"].split("|")))) for r in csv.DictReader(f)}
    assert source_masks==masks
    issues={}
    closures={}
    with gzip.open(directory/"issues.jsonl.gz","rt") as f:
        for line in f:
            rec=json.loads(line)
            if rec["kind"]=="issue" and rec["phase"]=="scored":
                for arm in GATED:
                    proposal=rec["arms"][arm]
                    if proposal["nominee_state"] is not None:
                        key=(rec["clock"],int(rec["block"]),arm)
                        assert key not in issues
                        issues[key]=(rec["month"],tuple(proposal["served_state"]),tuple(proposal["nominee_state"]))
            if rec["release"]:
                for arm in GATED:
                    arm_receipt=rec["release"][arm]
                    review=arm_receipt["review"] if arm_receipt is not None else None
                    if review is not None:
                        key=(rec["clock"],int(review["block_id"]),arm)
                        assert key not in closures
                        closures[key]=review
    assert set(issues)==set(closures)
    by_review=defaultdict(list)
    seen=Counter()
    missing=Counter()
    with gzip.open(directory/"panels.csv.gz","rt") as f:
        for row in csv.DictReader(f):
            if row["phase"]!="scored":
                continue
            clock=row["clock"]
            block=int(row["block"])
            y,allowed=masks[row["timestamp"]]
            assert y==(int(row["y"]) if row["y"] else None)
            seen[clock]+=1
            if y is None:
                missing[(row["month"],allowed)]+=1
            for arm in GATED:
                key=(clock,block,arm)
                shadow=row["shadow_"+arm]
                assert (shadow!="")==(key in issues)
                if shadow:
                    by_review[key].append((float(row["p_"+arm]),float(shadow),y,allowed))
    assert seen=={"prompt":8758,"delayed":8758} and set(by_review)==set(issues)
    outputs=[]
    for key,rows in sorted(by_review.items(),key=lambda item:(item[0][0],item[0][1],GATED.index(item[0][2]))):
        clock,block,arm=key
        month,old,new=issues[key]
        review=closures[key]
        valid=sum(y is not None for _,_,y,_ in rows)
        observed,free,bracket=ranges(rows)
        assert valid==review["valid_count"] and abs(observed-review["gain"])<1e-8
        assert (valid>0 and observed>=THRESHOLD)==review["qualified"]
        assert (review["qualified"] and not review["terminal"])==review["installed"]
        assert old==tuple(review["incumbent_state"]) and new==tuple(review["challenger_state"])
        informative=sum(y is None and abs(p-a)>1e-12 for p,a,y,_ in rows)
        outputs.append(dict(clock=clock,month=month,arm=arm,old=old,new=new,rows=len(rows),valid=valid,
                            informative_missing=informative,
                            observed=observed,qualified=review["qualified"],terminal=review["terminal"],
                            effective=review["effective_issue_id"],free=free,bracket=bracket))
    return outputs,{(m,a):n//2 for (m,a),n in missing.items()}


def table(rows):
    def state(s):
        return "+".join(map(str,s)) if s else "∅"
    print("| Clock | Month | Arm | Incumbent → nominee IDs | Valid / issued | Valid gain | Free range | Bracket range | Full-panel test | Actual effect |")
    print("|---|---|---|---|---:|---:|---|---|---|---|")
    for r in rows:
        def interval(bounds):
            return f"[{bounds[0]:+.3f}, {bounds[1]:+.3f}]"
        test=classification(r["free"])
        if classification(r["bracket"])!=test:
            test+="/"+classification(r["bracket"])
        if r["terminal"]:
            effect="terminal pass, unserved" if r["qualified"] else "terminal fail"
        else:
            effect="installed" if r["effective"] is not None else "rejected"
        print(f"| {r['clock']} | {r['month']} | {r['arm']} | {state(r['old'])} → {state(r['new'])} | "
              f"{r['valid']}/{r['rows']} | {r['observed']:+.3f} | {interval(r['free'])} | "
              f"{interval(r['bracket'])} | {test} | {effect} |")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test",action="store_true",help="run the finite label-completion fixture only")
    parser.add_argument("--evaluation",type=Path,default=HERE.parent/"evaluation")
    args=parser.parse_args()
    small_check()
    if args.self_test:
        print("Exhaustive missing-label fixture passed.")
    else:
        reviews,missing=load_reviews(args.evaluation)
        assert len(reviews)==49 and all(r["free"]==r["bracket"] for r in reviews)
        ambiguous=[r for r in reviews if classification(r["free"])=="both"]
        assert len(ambiguous)==6 and sum(r["effective"] is not None for r in ambiguous)==5
        assert sum(r["terminal"] and r["qualified"] for r in reviews)==3
        assert missing=={("2025-05",(0,1)):106,("2025-07",(0,1)):591}
        print("Missing labels per clock:",missing)
        print("Review counts:",Counter((r["clock"],r["arm"]) for r in reviews))
        table(reviews)
