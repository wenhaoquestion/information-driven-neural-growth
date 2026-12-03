"""Reduce the original public quotes and settlements into prefix and exposure frontiers."""
import argparse
import csv
import gzip
from itertools import groupby
import json
import math
from pathlib import Path

import numpy as np

from storage import write_json,sha

GUARDED=("protect05","protect01","protect20","no_reinvest")
MIX=(*GUARDED,"half","bayes")
M=1488


def load(directory):
    receipts={}
    with gzip.open(directory/"issues.jsonl.gz","rt") as stream:
        for line in stream:
            rec=json.loads(line)
            receipts.setdefault(rec["clock"],[]).append(rec)
    panels={}
    with gzip.open(directory/"panels.csv.gz","rt",newline="") as stream:
        for (clock,t),group in groupby(csv.DictReader(stream),lambda r:(r["clock"],int(r["block"]))):
            rows=list(group)
            if rows[0]["phase"]=="warm":continue
            cols={a:np.array([float(r["p_"+a]) for r in rows]) for a in ("reference","proposal",*MIX)}
            y=np.array([int(r["y"]) if r["y"] else -1 for r in rows])
            panels[clock,t]=(rows[0]["month"],y,cols)
    return receipts,panels


def save(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=tuple(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def observed_loss(p,y):
    return float(np.sum(np.where(y[y>=0]==1,-np.log(p[y>=0]),-np.log1p(-p[y>=0]))))


def report(directory):
    receipts,panels=load(directory)
    all_prefix=[]
    quotes=[]
    summaries={}
    for clock,records in receipts.items():
        summaries[clock]={}
        for a in MIX:
            protected=a in GUARDED
            outstanding={}
            known_gain=missing_charge=0.
            rows=[]
            ordered=[]
            lanes={}
            for rec in records:
                if rec["due"] is not None and (clock,rec["due"]) in panels:
                    t=rec["due"]
                    period,y,values=panels[clock,t]
                    rr=rec["mix_release"][a]
                    m,r,p=values[a],values["reference"],values["proposal"]
                    gain=observed_loss(r,y)-observed_loss(m,y)
                    known_gain+=gain
                    if a=="bayes":
                        lane=rr["lane"]
                        sums=lanes.setdefault(lane,np.zeros(3))
                        sums+=np.array([observed_loss(v,y) for v in (r,p,m)])
                        assert sums[2]-min(sums[:2])<=M*math.log(2)+1e-8
                    if protected:
                        original=outstanding.pop(t)
                        missing_charge+=rr["missing_charge"]
                        assert abs(rr["realized_gain"]-gain)<3e-9
                        assert abs(original-rr["reservation"])<3e-9
                        ordered.append((t,period,"terminal_release" if rr["terminal"] else "release",rr,known_gain,missing_charge,sum(outstanding.values())))
                if rec["kind"]!="issue" or rec["phase"]!="scored":continue
                t=rec["block"]
                period,y,values=panels[clock,t]
                m,r,p=values[a],values["reference"],values["proposal"]
                rr=rec["wrappers"][a]
                lam=rr["exposure"]
                delta=np.abs(p-r)
                paid=np.abs(m-r)
                identical_states=all(rec["arms"]["reference"][k]==rec["arms"]["proposal"][k] for k in ("anchor_id","incumbent_id","incumbent_coef"))
                q=dict(clock=clock,policy=a,block=t,month=period,intended=len(y),settled=int(np.sum(y>=0)),exposure=lam,
                       reference_proposal_identical_state=identical_states,reference_proposal_bitwise_equal=np.array_equal(r,p),
                       reference_proposal_material_rows=int(np.sum(delta>1e-12)),sent_reference_material_rows=int(np.sum(paid>1e-12)),
                       proposal_max_abs_delta=float(max(delta)),sent_max_abs_delta=float(max(paid)),
                       all_case_mean_abs_sent_minus_reference=float(np.mean(paid)),all_case_mean_abs_sent_minus_proposal=float(np.mean(abs(m-p))),
                       reference_proposal_lower_rows=int(np.sum(p<r)),reference_proposal_equal_rows=int(np.sum(p==r)),
                       reference_proposal_higher_rows=int(np.sum(p>r)),proposal_loss_minus_reference=observed_loss(p,y)-observed_loss(r,y),
                       sent_loss_minus_reference=observed_loss(m,y)-observed_loss(r,y),sent_loss_minus_proposal=observed_loss(m,y)-observed_loss(p,y),
                       worst_full_charge=rr["worst_full_charge"],reservation=rr["reservation"],unique_prices=rr["unique_prices"],
                       price_iterations=rr["price_iterations"],capacity=rr["capacity"],capital_before=rr["capital_before"],
                       free_before=rr["free_before"],free_after=rr["free_after"],outstanding_after=rr["outstanding_after"])
                rows.append(q)
                if protected:
                    outstanding[t]=rr["reservation"]
                    ordered.append((t,period,"issue",rr,known_gain,missing_charge,sum(outstanding.values())))
            quotes.extend(rows)
            for t,period,event,x,observed,missing,pending in ordered:
                assert abs(x["outstanding_after"]-pending)<1e-8
                worst_loss=pending+missing-observed
                budget=x["budget"]
                assert worst_loss<=budget+1e-8 and x["free_after"]>=-1e-8
                all_prefix.append(dict(clock=clock,policy=a,chronological_event=len(all_prefix)+1,kind=event,origin_block=t,origin_month=period,
                    exposure=x["exposure"],budget=budget,capital_before=x["capital_before"],capital_after=x["capital_after"],
                    outstanding_before=x["outstanding_before"],outstanding_after=pending,free_before=x["free_before"],free_after=x["free_after"],
                    observed_cumulative_gain=observed,missing_charge_cumulative=missing,pessimistic_settled_cumulative_gain=observed-missing,
                    worst_completed_prefix_loss_above_reference=worst_loss,slack_to_lifetime_allowance=budget-worst_loss))
            assert not outstanding
            es=[v["exposure"] for v in rows]
            divergent=[v for v in rows if v["reference_proposal_material_rows"]]
            def first(pred):
                return next((v["month"] for v in rows if pred(v)),None)
            cat=dict(zero=sum(x==0 for x in es),near_zero=sum(0<x<=1e-6 for x in es),interior=sum(1e-6<x<1-1e-6 for x in es),
                     near_one=sum(1-1e-6<=x<1 for x in es),one=sum(x==1 for x in es))
            x=dict(issues=len(rows),material_issues=len(divergent),exposure_categories=cat,mean_exposure=float(np.mean(es)),mean_exposure_divergent=float(np.mean([v["exposure"] for v in divergent])) if divergent else None,
                   first_nonzero=first(lambda v:v["exposure"]>0),first_material_nonzero=first(lambda v:v["exposure"]>1e-12),
                   first_material_below_one=first(lambda v:v["exposure"]<1-1e-12),first_material_proposal=first(lambda v:v["reference_proposal_material_rows"]),
                   first_material_sent=first(lambda v:v["sent_reference_material_rows"]),realized_gain_nats=known_gain,missing_charge=missing_charge,
                   pessimistic_gain_nats=known_gain-missing_charge)
            if ordered:
                events=[v for v in all_prefix if v["clock"]==clock and v["policy"]==a]
                x.update(min_free=min(v["free_after"] for v in events),max_outstanding=max(v["outstanding_after"] for v in events),
                         worst_completion_prefix_loss=max(0.,*[v["worst_completed_prefix_loss_above_reference"] for v in events]),
                         final_capital=ordered[-1][3]["capital_after"],budget=ordered[-1][3]["budget"],
                         final_free=ordered[-1][3]["free_after"],valid_plus_returned=ordered[-1][3]["cumulative_realized_gain"])
            if a=="bayes":
                x["valid_only_lane_losses"]={i:dict(reference=v[0],proposal=v[1],bayes=v[2],excess_to_best=v[2]-min(v[:2]),per_lane_bound=M*math.log(2)) for i,v in lanes.items()}
            summaries[clock][a]=x
    save(directory/"exposure.csv",quotes)
    save(directory/"prefixes.csv",all_prefix)
    write_json(directory/"exposure.json",dict(clocks=summaries,material_threshold=1e-12,prefixes=len(all_prefix),monthly_quotes=len(quotes),
                  row_liabilities_sha256=sha(directory/"row_liabilities.csv.gz"),panel_sha256=sha(directory/"panels.csv.gz"),
                  scope="One issued scalar per complete scored month. Prefix loss includes outstanding original charges and permanent missing charges. Bayes regret uses only valid rows in each lane."))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory",type=Path,default=Path(__file__).resolve().parent)
    report(parser.parse_args().directory)
