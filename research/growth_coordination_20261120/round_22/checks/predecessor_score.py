"""Evaluate the sealed predecessor forecasts without any model fitting."""
import csv
import gzip
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from predecessor_issue import HERE, E, ARMS, CLOCKS, digest, write_json, stamp


FIXED = ("bank","root","base","pooled","month","rolling")
CONTRASTS = [("guarded",a) for a in (*ARMS[1:],*FIXED)] + [
    ("guarded_no_fallback","unguarded_no_fallback"), ("unguarded","unguarded_no_fallback")]


def read_csv(path):
    with gzip.open(path,"rt",newline="") as f:
        yield from csv.DictReader(f)


def is_audit(ts):
    return hashlib.sha256(("R21-west-audit|"+ts[:10]).encode()).digest()[0] < 64


def delta(y,mask,target,ref):
    known = mask & (y>=0)
    high,low = mask & (y==1),mask & (y==0)
    miss = mask & (y<0)
    busy = np.log(target)-np.log(ref)
    quiet = np.log1p(-target)-np.log1p(-ref)
    h,l = math.fsum(busy[high]),math.fsum(quiet[low])
    return dict(known=int(known.sum()),busy=int(high.sum()),quiet=int(low.sum()),missing=int(miss.sum()),
                gain=h+l,busy_gain=h,quiet_gain=l,
                lower=h+l+math.fsum(np.minimum(busy[miss],quiet[miss])),
                upper=h+l+math.fsum(np.maximum(busy[miss],quiet[miss])))


def run():
    receipt = json.loads((HERE/"predecessor_issuance.json").read_text())
    for name,dg in receipt["output_sha256"].items():
        assert digest(HERE/name)==dg
    ex = json.loads((E/"execution_receipt.json").read_text())
    source = json.loads((E/"source/coverage.json").read_text())
    assert digest(E/"panels.csv.gz")==ex["sha256"]["panels.csv.gz"]
    assert digest(E/"source/assessment.csv.gz")==source["files"]["assessment.csv.gz"]["sha256"]
    labels={r["timestamp"]:int(r["west"]) if r["west"] else -1 for r in read_csv(E/"source/assessment.csv.gz")}
    raw=defaultdict(list)
    for r in read_csv(E/"panels.csv.gz"):
        if r["scenario"]=="permanent" and r["phase"]=="scored":
            raw[r["clock"]].append((r["timestamp"],int(r["block"]),*[float(r["m_"+a]) for a in ("a_support",*FIXED)]))
    events=defaultdict(lambda:defaultdict(list))
    with gzip.open(HERE/"predecessor_actions.jsonl.gz","rt") as f:
        for line in f:
            r=json.loads(line)
            for a,e in (r["release"] or {}).items():
                v=e["review"]
                if v is not None:
                    events[r["clock"]][a].append(v)
    summary,monthly={},[]
    with np.load(HERE/"predecessor_forecasts.npz",allow_pickle=False) as archive:
        for clock in CLOCKS:
            times,t,*marg=zip(*raw[clock],strict=True)
            times = np.array(times); b=np.array(t)
            assert np.all(np.diff(b)>=0)
            y=np.array([labels[ts] for ts in times]);mask=np.array([is_audit(ts) for ts in times])
            assert (len(y),int(mask.sum()),int((mask&(y>=0)).sum()),int((mask&(y==1)).sum())) == (35056,8661,7774,142)
            start=archive[clock+"_spans"][48]
            p={a:archive[clock+"_"+a][start:,0] for a in ARMS}
            assert np.array_equal(marg[0],p["original"])
            p.update({a:np.array(v) for a,v in zip(FIXED,marg[1:],strict=True)})
            losses={}
            for a,prob in p.items():
                v=np.where(y==1,-np.log(prob),-np.log1p(-prob))
                losses[a]=dict(held=math.fsum(v[mask&(y>=0)]),all_valid=math.fsum(v[y>=0]),
                    held_busy=math.fsum(v[mask&(y==1)]),held_quiet=math.fsum(v[mask&(y==0)]))
            comparisons={}
            for a,ref in CONTRASTS:
                different=np.flatnonzero(p[a]!=p[ref])
                changes=sorted(set(b[different].tolist()))
                key=a+"__"+ref
                comparisons[key]=dict(held=delta(y,mask,p[a],p[ref]),all_valid=delta(y,np.ones(len(y),bool),p[a],p[ref]),
                                      different_issued_hours=len(different),different_months=len(changes),
                                      different_valid_held_hours=int((mask[different]&(y[different]>=0)).sum()),
                                      first_different_timestamp=times[different[0]] if len(different) else None,
                                      first_different_block=changes[0] if changes else None)
                for t in range(48,96):
                    use=b==t
                    s=delta(y[use],mask[use],p[a][use],p[ref][use])
                    monthly.append(dict(clock=clock,alternative=a,reference=ref,block=t,month=times[use][0][:7],
                                        different_issued_hours=int((p[a][use]!=p[ref][use]).sum()),**s))
                assert math.isclose(losses[ref]["held"]-losses[a]["held"],comparisons[key]["held"]["gain"],abs_tol=2e-11)
            dispositions={}
            for a in ARMS:
                rows=events[clock][a]; splits=[r for r in rows if r["edit"]=="split"]
                assert all(r["origin"]>=48 for r in rows)
                matched=[r for r in splits if r["dispositions"] and all(v in ("T","P","I") for v in r["dispositions"].values())]
                dispositions[a]=dict(all_edit_reviews=len(rows),split_reviews=len(splits),
                    closure_reasons=dict(Counter(r["reason"] for r in splits)),
                    roles=dict(Counter(r["decision_role"] for r in splits)),
                    effective_split_dispositions=dict(Counter(r["installed_role"] for r in splits if r["installed"])),
                    effective_installs_all_edits=sum(r["installed"] for r in rows),
                    terminal_split_closures=sum(r["terminal"] for r in splits),
                    paired_gate_disagreements_on_this_history=sum(r["dispositions"]["guarded"]!=r["dispositions"]["unguarded"] for r in matched),
                    scored_splits=[dict(origin=r["origin"],closure_feedback=r["block_id"],effective=r["effective_issue_id"],role=r["decision_role"],
                                     terminal=r["terminal"],reason=r["reason"],dispositions=r["dispositions"]) for r in splits])
            summary[clock]=dict(losses=losses,contrasts=comparisons,dispositions=dispositions)
    with (HERE/"predecessor_months.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(monthly[0]));w.writeheader();w.writerows(monthly)
    write_json(HERE/"predecessor_results.json",dict(
        completed_utc=stamp(),issuance_sha256=digest(HERE/"predecessor_issuance.json"),scorer_sha256=digest(Path(__file__)),
        assessment_sha256=digest(E/"source/assessment.csv.gz"),previous_panels_sha256=digest(E/"panels.csv.gz"),
        month_table_sha256=digest(HERE/"predecessor_months.csv"),clocks=summary))
    for c,k in summary.items():
        print(c,k["contrasts"]["guarded__unguarded"])


if __name__=="__main__":
    run()
