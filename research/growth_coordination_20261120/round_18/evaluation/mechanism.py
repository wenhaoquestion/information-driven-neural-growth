"""Audit R18 public proposal and empty-start H8 reviews, opportunities, terminal decisions and service."""
import argparse
from collections import Counter,defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
import importlib.util
from itertools import groupby
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
PREVIOUS=HERE.parents[1]/"round_17/evaluation/mechanism.py"
if hashlib.sha256(PREVIOUS.read_bytes()).hexdigest()!="c5ac9acc62d2e2a7da7ed46e48bb5534226df18fe0244a3e5ef4f9309e15631f":
    raise ValueError("Round 17 sequential review verifier changed")
spec=importlib.util.spec_from_file_location("thomas_r17_review",PREVIOUS)
audit=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=audit
spec.loader.exec_module(audit)
CLOCKS,EMPTY=audit.CLOCKS,audit.EMPTY
effect,state,unpack,prefixed=audit.effect,audit.state,audit.unpack,audit.prefixed
sha,nats,same=audit.sha,audit.nats,audit.same
encode,publish=audit.encode,audit.publish
offsets,Block=audit.offsets,audit.Block
decision_rows,direction_of=audit.decision_rows,audit.direction_of
GATED=("proposal","empty8")
HEADS=(*GATED,"reference","anchor","base")
MIXED=("bank","quarter","cell144","protect05","protect01","protect20","no_reinvest","half","bayes")


def read_inputs(directory):
    domain=json.loads((directory/"domain.json").read_bytes())
    table=offsets(domain["entries"])
    terms=domain["physical_terms"]
    phys=offsets([None,*[(*v,1.) for v in terms[1:]]])
    recs=defaultdict(list)
    required=defaultdict(set)
    with gzip.open(directory/"issues.jsonl.gz","rt") as f:
        for line in f:
            r=json.loads(line)
            if r["phase"]=="warm":
                continue
            clock=r["clock"]
            recs[clock].append(r)
            if r["kind"]=="issue":
                required[clock].add(r["block"])
                for arm in GATED:
                    rank=r["arms"][arm]["ranking"]
                    if rank:
                        required[clock].update(rank["history_block_ids"])
    data=defaultdict(dict)
    with gzip.open(directory/"panels.csv.gz","rt",newline="") as f:
        for (clock,block),chunk in groupby(csv.DictReader(f),lambda r:(r["clock"],int(r["block"]))):
            if block not in required[clock]:
                continue
            rows=list(chunk)
            scored=rows[0]["phase"]=="scored"
            p={a:np.array([float(r["p_"+a]) for r in rows]) for a in ((*HEADS,*MIXED) if scored else ("base",))}
            shadows={a:np.array([float(r["shadow_"+a]) for r in rows]) for a in GATED
                     if scored and rows[0]["shadow_"+a]!=""}
            originals={a:np.array([float(r["shadow_inc_"+a]) for r in rows]) for a in shadows}
            for a in GATED:
                if scored and not all(bool(r["shadow_"+a])==(a in shadows) for r in rows):
                    raise ValueError("partially issued shadow")
            cells=np.array([int(r["cell"]) for r in rows])
            stamps=[r["timestamp"] for r in rows]
            directions=[r["direction"] for r in rows]
            for cell,stamp,direction in zip(cells,stamps,directions,strict=True):
                dt=datetime.fromisoformat(stamp)
                assert cell==(3*dt.hour+max(0,dt.weekday()-4))*2+("northbound","southbound").index(direction)
            labels=np.array([int(r["y"]) if r["y"]!="" else -1 for r in rows],dtype=np.int8)
            if not np.isin(labels,(-1,0,1)).all():
                raise ValueError("invalid settled label")
            data[clock][block]=Block(rows[0]["month"],stamps,directions,cells,labels,p,shadows,originals,table,phys)
    for clock in CLOCKS:
        assert set(data[clock])==required[clock]
    return recs,data,terms


def audit_clock(clock,records,data,physical):
    issues={r["block"]:r for r in records if r["kind"]=="issue"}
    blocks=sorted(issues);start=blocks[0];end=blocks[-1]+1
    assert blocks==list(range(start,end))
    delay={"delayed":2,"prompt":1}[clock]
    ordinary_releases=[r for r in records if r["kind"]=="issue" and r["due"] in issues]
    terminal_releases=[r for r in records if r["kind"]=="terminal"]
    assert [r["due"] for r in ordinary_releases+terminal_releases]==blocks
    assert len(ordinary_releases)==max(0,len(blocks)-delay) and len(terminal_releases)==min(len(blocks),delay)
    for rec in ordinary_releases:assert rec["block"]-rec["due"]==delay
    reference_state=state(issues[start]["arms"]["reference"],"incumbent")
    for t in blocks:
        assert state(issues[t]["arms"]["reference"],"incumbent")==reference_state
    assert state(issues[start]["arms"]["proposal"],"incumbent")==reference_state
    assert state(issues[start]["arms"]["empty8"],"incumbent")==EMPTY
    reviews=[];stages=[];runs=[];stats={}
    for arm in HEADS:
        meta={t:issues[t]["arms"][arm] for t in blocks}
        anchor=meta[start]["anchor_id"] or 0
        states={t:state(meta[t],"incumbent") for t in blocks}
        baseline_state=reference_state if arm=="proposal" else EMPTY
        progress={};closed={};keys=defaultdict(list);events=[];installations={}
        for rec in records:
            release=(rec.get("release") or {}).get(arm)
            if not release:continue
            for k,dest,identifier in (("progress",progress,"block_id"),("review",closed,"origin")):
                value=release.get(k)
                if value:
                    idx=value[identifier];assert idx not in dest
                    dest[idx]=(rec,value)
        for t in blocks:
            m=meta[t];assert (m["anchor_id"] or 0)==anchor
            b=data[t]
            np.testing.assert_allclose(b.p[arm],b.probabilities(anchor,states[t]),rtol=0,atol=2e-15)
            if m["shadow_index"] is not None:
                assert arm in GATED
                keys[m["review_origin"]].append(t)
            else:assert arm not in b.shadow
        closed_records={t:r for t,(r,_) in closed.items()}
        nominations=Counter();edges=Counter();tuples=Counter()
        for t in blocks:
            m=meta[t]
            if m["nominee_id"] is not None:
                row,ss=decision_rows(clock,arm,t,issues,keys,progress,closed,data,anchor,physical)
                stages.extend(ss)
            else:continue
            old=(row["old_id"],row["old_coef"]);new=(row["new_id"],row["new_coef"])
            row.update(prior_exact_nominations=nominations[new],prior_physical_nominations=tuples[new[0]],prior_tests_of_same_edge=edges[old,new],
                       previously_served_exact=any(states[b]==new for b in blocks if b<t))
            nominations[new]+=1;tuples[new[0]]+=1;edges[old,new]+=1
            close=closed_records[t]
            effective_first=t+delay
            row.update(calendar_release_opportunities_after_open=end-t,available_stages_before_last_issue=max(0,end-t-delay),
                       max_possible_service_months_after_first_release=max(0,end-effective_first),
                       closing_release_month=None if close["kind"]=="terminal" else close["month"],
                       last_used_month=data[row["last_used_block"]].month)
            if row["installed"]:
                eff=row["effective_block"]
                assert eff not in installations and states[eff]==new and (states[eff-1] if eff>start else baseline_state)==old
                installations[eff]=row
            events.append(row)
        assert not progress and not closed
        changes=[t for t in blocks if t==start or states[t]!=states[t-1]]
        if arm in GATED:
            assert set(installations)=={t for t in changes if states[t]!=(states[t-1] if t>start else baseline_state)}
        else:
            assert len(changes)==1
        arm_runs=[]
        for begin,stop in zip(changes,(*changes[1:],end),strict=True):
            old=states[begin-1] if begin>start else baseline_state;current=states[begin]
            span=effect(data,list(range(begin,stop)),anchor,old,current)
            suffix=effect(data,list(range(begin,end)),anchor,old,current)
            event=installations.get(begin)
            if event:event.update(**prefixed("service",span),**prefixed("suffix",suffix))
            arm_runs.append(dict(clock=clock,arm=arm,anchor_id=anchor,**unpack(physical,"residual",current),**unpack(physical,"previous",old),
                         start_block=begin,start_month=data[begin].month,end_block=stop-1,end_month=data[stop-1].month,
                         first_issued_timestamp=data[begin].stamps[0],last_issued_timestamp=data[stop-1].stamps[-1],
                         cause="commission" if not event else event["kind"],action=None if not event else event["proposed_action"],
                         origin_block=None if not event else event["origin_block"],earlier_runs_of_same_state=sum(
                             r["residual_id"]==current[0] and r["residual_coef"]==current[1] for r in arm_runs),
                         **prefixed("service",span),**prefixed("suffix",suffix)))
        for row in events:
            if not row["installed"]:
                z=effect(data,[],anchor,EMPTY,EMPTY);row.update(**prefixed("service",z),**prefixed("suffix",z))
            row["service_direction"]=direction_of(row["service_gain_nats"],row["service_settled"])
            row["suffix_direction"]=direction_of(row["suffix_gain_nats"],row["suffix_settled"])
        reference="reference" if arm=="proposal" else "base" if arm=="base" else "anchor"
        reference_loss=math.fsum(nats(data[t].p[reference],data[t].y) for t in blocks)
        actual=math.fsum(nats(data[t].p[arm],data[t].y) for t in blocks)
        telescoped=math.fsum(r["suffix_gain_nats"] for r in arm_runs)
        same(reference_loss-actual,telescoped);same(math.fsum(r["service_new_nats"] for r in arm_runs),actual)
        nonempty=[r for r in arm_runs if r["residual_id"]]
        stats[arm]=dict(anchor_id=anchor,reference=reference,observed_nats=actual,telescope_gain_nats=telescoped,
            telescope_residual_nats=telescoped-(reference_loss-actual),state_runs=len(arm_runs),reviews=sum(r["kind"]=="gated" for r in events),
            decisions=dict(Counter(r["stop_reason"] for r in events)),installations=len(installations),
            installed_refits=sum(r["proposed_action"]=="refit" and r["installed"] for r in events),
            upper_terminal_zero_service=sum(r["stop_reason"]=="upper" and r["terminal"] for r in events),
            shadows_issued=sum(r["shadow_issues"] for r in events),shadows_used=sum(r["stages_used"] for r in events),
            shadows_discarded=sum(r["stages_discarded"] for r in events),nonempty_months=sum(r["service_months"] for r in nonempty),
            nonempty_settled=sum(r["service_settled"] for r in nonempty),
            first_residual_month=nonempty[0]["start_month"] if nonempty else None,
            first_residual_id=nonempty[0]["residual_id"] if nonempty else None,first_residual_coef=nonempty[0]["residual_coef"] if nonempty else None)
        stats[arm]["issue_timeline"]=[
            dict(block=t,month=data[t].month,residual_id=states[t][0],residual_coef=states[t][1],
                 installed_or_immediate=t in installations,opened_review=meta[t]["nominee_id"] is not None,
                 ranked=meta[t]["ranking"] is not None,strict_rank=bool(meta[t]["ranking"] and meta[t]["ranking"]["strict"]),
                 pending_origin=meta[t]["pending_review_block"],issued_shadow_origin=meta[t]["review_origin"],
                 issued_shadow_index=meta[t]["shadow_index"]) for t in blocks]
        stats[arm]["no_edit_months"]=[data[t].month for t in blocks if t not in installations]
        reviews.extend(events);runs.extend(arm_runs)
    for arm in MIXED:
        stats[arm]=dict(months=len(blocks),observed_nats=math.fsum(nats(data[t].p[arm],data[t].y) for t in blocks))
    for a in stats:
        stats[a]["observed_minus_reference_nats"]=stats[a]["observed_nats"]-stats["reference"]["observed_nats"]
    same(-stats["proposal"]["observed_minus_reference_nats"],stats["proposal"]["telescope_gain_nats"])
    panel_calendar=[dict(block=t,month=data[t].month,release_phase="ordinary" if t+delay<end else "terminal",
                        first_possible_effective_block=t+delay if t+delay<end else None,
                        first_possible_effective_month=data[t+delay].month if t+delay<end else None,
                        future_months_after_release=max(0,end-t-delay)) for t in blocks]
    return reviews,stages,runs,dict(arms=stats,holdout_release_opportunities=dict(
         total=len(blocks),before_another_issue=len(ordinary_releases),terminal=len(terminal_releases),
         outstanding_warm_releases_at_first_issue=sum(t<start for t in issues[start]["pending_origins"]),
         pending_warm_origins=[t for t in issues[start]["pending_origins"] if t<start],panel_calendar=panel_calendar),
         learned_reference=unpack(physical,"residual",reference_state),
         observed_proposal_minus_reference_nats=stats["proposal"]["observed_minus_reference_nats"],
         telescope_proposal_minus_reference_nats=-stats["proposal"]["telescope_gain_nats"])


def run(directory):
    directory=Path(directory)
    recs,data,terms=read_inputs(directory)
    reviews=[];stages=[];runs=[];clocks={}
    for clock in CLOCKS:
        r,s,t,agg=audit_clock(clock,recs[clock],data[clock],terms)
        reviews.extend(r);stages.extend(s);runs.extend(t);clocks[clock]=agg
    effect_keys=tuple(effect({},[],0,EMPTY,EMPTY))
    ids=("old_id","old_coef","old_term","new_id","new_coef","new_term")
    review_cols=("clock","arm","kind","origin_block","origin_month","anchor_id",*ids,"proposed_action","history_blocks","history_settled","historical_gain_nats",
        "horizon","shadow_issues","stages_used","stages_discarded","valid_used","discarded_valid","discarded_uncredited_gain_nats","validation_gain_nats",
        "validation_direction","threshold","stop_reason","last_used_block","qualified","terminal","installed","effective_block","effective_month",
        "calendar_release_opportunities_after_open","available_stages_before_last_issue","max_possible_service_months_after_first_release","closing_release_month","last_used_month",
        "prior_exact_nominations","prior_physical_nominations","prior_tests_of_same_edge","previously_served_exact",*("service_"+k for k in effect_keys),
        *("suffix_"+k for k in effect_keys),"service_direction","suffix_direction")
    stage_cols=("clock","arm","horizon","origin_block","origin_month","shadow_index","issue_block","issue_month","release_block","release_month",
        "terminal_release","anchor_id",*ids,"intended","settled","used","discarded","status","original_old_nats","original_new_nats","original_gain_nats",
        "cumulative_used_gain_nats","cumulative_used_valid")
    files={"review_service.csv":encode(reviews,review_cols),"stage_service.csv":encode(stages,stage_cols),"state_runs.csv":encode(runs,tuple(runs[0]))}
    out=dict(opportunity_scope="Opening counts include its own prospective panel. Ordinary holdout releases permit at least one subsequent issue; terminal releases permit zero. Shadow panels discarded after stopping have no decision credit.",shared_review_verifier_sha256=sha(PREVIOUS),clocks=clocks,review_rows=len(reviews),stage_rows=len(stages),run_rows=len(runs),
        input_sha256={k:sha(directory/k) for k in ("domain.json","issues.jsonl.gz","panels.csv.gz")},
        output_sha256={k:hashlib.sha256(v).hexdigest() for k,v in files.items()},
        signs="Gain is old loss minus new loss. Service ends immediately before the next state change; suffix uses the unchanged horizon. Scores of discarded panels are retrospective and never enter validation.")
    for name,contents in files.items():publish(directory/name,contents)
    publish(directory/"mechanism.json",(json.dumps(out,indent=2,allow_nan=False)+"\n").encode())
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--directory",type=Path,required=True)
    run(parser.parse_args().directory)
