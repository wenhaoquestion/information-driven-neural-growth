"""Trace each public residual nomination from its released ranking history through actual service."""
from collections import Counter, defaultdict
import argparse
import csv
from dataclasses import dataclass, field
from datetime import datetime
import gzip
import hashlib
import io
from itertools import groupby
import json
import math
from pathlib import Path

import numpy as np


GATED=("fit8","coarse8","fit1","coarse1","fine8","pair8")
EMPTY=(0,0.)
HEADS=(*GATED,"immediate","fixed_fit","anchor","base")
MIXED=("bank","quarter","cell144")
CLOCKS=("delayed","prompt")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def same(x,y):
    if not math.isclose(x,y,rel_tol=0.,abs_tol=1e-7):
        raise ValueError(f"loss reconciliation failed: {x} vs {y}")


def nats(p,y):
    eligible=y>=0
    pos=y[eligible]==1
    p=p[eligible]
    return float(np.where(pos,-np.log(p),-np.log1p(-p)).sum())


def offsets(entries):
    values=np.zeros((len(entries),144))
    for cell in range(144):
        hour,tail=divmod(cell,6)
        day,side=divmod(tail,2)
        z=[1 if hour>=k else -1 for k in range(1,24)]
        z += [1 if day==k else -1 for k in range(3)]+[1 if side==0 else -1]
        for idx,entry in enumerate(entries[1:],1):
            *coords, coefficient=entry
            values[idx,cell]=coefficient*math.prod(z[k] for k in coords)
    return values


@dataclass
class Block:
    month:str
    stamps:list
    directions:list
    cell:np.ndarray
    y:np.ndarray
    p:dict
    shadow:dict
    shadow_inc:dict
    table:np.ndarray
    phys:np.ndarray
    cache:dict=field(default_factory=dict)

    def probabilities(self,anchor,residual):
        key=(anchor,residual)
        if key not in self.cache:
            q=self.p["base"]
            idx,coeff=residual
            if not anchor and not idx:
                self.cache[key]=q
            else:
                eta=np.log(q)-np.log1p(-q)+self.table[anchor,self.cell]
                eta+=coeff*self.phys[idx,self.cell]
                m=np.exp(-np.abs(eta))
                self.cache[key]=np.where(eta>=0,1./(1.+m),m/(1.+m))
        return self.cache[key]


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
                for arm in (*GATED,"immediate"):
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


def effect(data,blocks,anchor,old,new):
    old_loss=[];new_loss=[];intended=settled=changed=changed_valid=0
    first_stamp=first_direction=None
    for t in blocks:
        b=data[t]
        v=b.y>=0
        a=b.probabilities(anchor,old)
        c=b.probabilities(anchor,new)
        difference=np.abs(a-c)>1.e-12
        intended+=len(v);settled+=int(v.sum())
        changed+=int(difference.sum());changed_valid+=int((difference & v).sum())
        if first_stamp is None and difference.any():
            i=int(np.flatnonzero(difference)[0]);first_stamp=b.stamps[i];first_direction=b.directions[i]
        old_loss.append(nats(a,b.y));new_loss.append(nats(c,b.y))
    before=math.fsum(old_loss);after=math.fsum(new_loss)
    return dict(months=len(blocks),intended=intended,settled=settled,missing=intended-settled,
                changed_issued=changed,changed_valid=changed_valid,first_changed_stamp=first_stamp,first_changed_direction=first_direction,
                old_nats=before,new_nats=after,gain_nats=before-after)


def prefixed(prefix,fields):
    return {prefix+"_"+k:v for k,v in fields.items()}


def direction_of(gain,known):
    if not known:return "unobserved"
    return "better" if gain>0 else "worse" if gain<0 else "equal"


def state(r,prefix):
    idx=r[prefix+"_id"];coef=r[prefix+"_coef"]
    if idx is None:
        assert coef is None
        return None
    if not -1.<=coef<=1. or (idx==0)!=(coef==0.):
        raise ValueError("invalid correction")
    return idx,coef


def action(old,new):
    if old==new:raise ValueError("no change in a nomination")
    if not old[0]:return "fill"
    if not new[0]:return "delete"
    return "refit" if old[0]==new[0] else "swap"


def unpack(physical,prefix,x):
    idx,coef=x
    return {prefix+"_id":idx,prefix+"_coef":coef,prefix+"_term":json.dumps(physical[idx],separators=(",",":")) if idx else "empty"}


def decision_rows(clock,arm,origin,issues,keys,progress,closed,data,anchor,physical):
    delay={"prompt":1,"delayed":2}[clock];horizon=1 if arm in ("fit1","coarse1") else 8
    opening=issues[origin]["arms"][arm]
    old=state(opening,"incumbent");new=state(opening,"nominee")
    rank=opening["ranking"];assert rank["strict"] and state(rank,"winner")==new and state(rank,"incumbent")==old
    history=rank["history_block_ids"]
    assert all(t<=origin-delay for t in history)
    hist=effect(data,history,anchor,old,new)
    same(hist["old_nats"],rank["incumbent_loss"]);same(hist["new_nats"],rank["winner_loss"])
    assert hist["settled"]==rank["history_valid_rows"]
    issued=keys[origin]
    assert issued==list(range(origin,origin+len(issued))) and 1<=len(issued)<=horizon
    closing,review=closed.pop(origin)
    assert (state(review,"incumbent"),state(review,"nominee"))==(old,new)
    assert review["issued_issue_ids"]==issued
    threshold=math.log(10.);same(threshold,review["threshold"])
    all_stages=[];total_gain=0.;total_valid=0;used=0;stop=None;discarded=[]
    for index,t in enumerate(issued,1):
        b=data[t];record,stage=progress.pop(t)
        meta=issues[t]["arms"][arm]
        assert (meta["review_origin"],meta["shadow_index"],meta["pending_review_block"])==(origin,index,origin)
        assert state(meta,"incumbent")==old and state(meta,"shadow")==new
        assert (stage["origin"],stage["block_id"],stage["shadow_index"],state(stage,"incumbent"),state(stage,"nominee"))==(origin,t,index,old,new)
        s=b.shadow_inc[arm];c=b.shadow[arm]
        np.testing.assert_allclose(s,b.probabilities(anchor,old),rtol=0,atol=2e-15)
        np.testing.assert_allclose(c,b.probabilities(anchor,new),rtol=0,atol=2e-15)
        assert np.array_equal(s,b.p[arm])
        valid=int((b.y>=0).sum());ls=nats(s,b.y);lt=nats(c,b.y)
        terminal=record["kind"]=="terminal";retired=stop is not None
        assert record["due"]==t and (terminal or record["block"]==t+delay)
        assert stage["used"]==(not retired) and stage["discarded"]==retired
        if retired:
            discarded.append(t)
            assert all(stage[k] is None for k in ("gain","incumbent_loss","challenger_loss","cumulative_gain","cumulative_valid","panels_used"))
            reason="discarded_after_"+stop
        else:
            same(ls,stage["incumbent_loss"]);same(lt,stage["challenger_loss"]);same(ls-lt,stage["gain"])
            total_gain+=stage["gain"];total_valid+=valid;used+=1
            same(total_gain,stage["cumulative_gain"])
            assert (total_valid,used)==(stage["cumulative_valid"],stage["panels_used"])
            if total_valid and total_gain>=threshold:stop="upper"
            elif total_valid and total_gain<=-threshold:stop="lower"
            elif used==horizon:stop="horizon"
            elif terminal and index==len(issued):stop="terminal_censored"
            reason=stop or "continue"
            if stop:
                assert closing==record and review["block_id"]==t and review["reason"]==stop
        all_stages.append(dict(clock=clock,arm=arm,horizon=horizon,origin_block=origin,origin_month=data[origin].month,
             shadow_index=index,issue_block=t,issue_month=b.month,release_block=None if terminal else record["block"],
             release_month=None if terminal else record["month"],terminal_release=terminal,anchor_id=anchor,
             **unpack(physical,"old",old),**unpack(physical,"new",new),intended=len(b.y),settled=valid,used=not retired,discarded=retired,
             status=reason,original_old_nats=ls,original_new_nats=lt,original_gain_nats=ls-lt,
             cumulative_used_gain_nats=None if retired else total_gain,cumulative_used_valid=None if retired else total_valid))
    assert stop and discarded==review["discarded_issue_ids"]
    assert (used,total_valid,len(issued))==(review["panels_used"],review["cumulative_valid"],review["shadow_issues"])
    same(total_gain,review["cumulative_gain"])
    terminal=closing["kind"]=="terminal";qual=stop=="upper";install=qual and not terminal
    eff=closing["block"] if install else None
    kind=action(old,new)
    assert (qual,install,eff,terminal,kind if install else None)==(review["qualified"],review["installed"],review["effective_issue_id"],review["terminal"],review["action"])
    r=dict(clock=clock,arm=arm,kind="gated",origin_block=origin,origin_month=data[origin].month,
           anchor_id=anchor,**unpack(physical,"old",old),**unpack(physical,"new",new),proposed_action=kind,
           history_blocks=" ".join(map(str,history)),history_settled=hist["settled"],historical_gain_nats=hist["gain_nats"],
           horizon=horizon,shadow_issues=len(issued),stages_used=used,stages_discarded=len(discarded),valid_used=total_valid,
           discarded_valid=sum(r["settled"] for r in all_stages if r["discarded"]),
           discarded_uncredited_gain_nats=math.fsum(r["original_gain_nats"] for r in all_stages if r["discarded"]),
           validation_gain_nats=total_gain,validation_direction=direction_of(total_gain,total_valid),threshold=threshold,
           stop_reason=stop,last_used_block=review["block_id"],qualified=qual,terminal=terminal,installed=install,
           effective_block=eff,effective_month=data[eff].month if eff is not None else None)
    return r,all_stages


def audit_clock(clock,records,data,physical):
    issues={r["block"]:r for r in records if r["kind"]=="issue"}
    blocks=sorted(issues);start=blocks[0];end=blocks[-1]+1
    assert blocks==list(range(start,end))
    reviews=[];stages=[];runs=[];stats={}
    for arm in HEADS:
        meta={t:issues[t]["arms"][arm] for t in blocks}
        anchor=meta[start]["anchor_id"] or 0
        states={t:state(meta[t],"incumbent") for t in blocks}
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
        nominations=Counter();edges=Counter();tuples=Counter()
        for t in blocks:
            m=meta[t]
            if m["nominee_id"] is not None:
                row,ss=decision_rows(clock,arm,t,issues,keys,progress,closed,data,anchor,physical)
                stages.extend(ss)
            elif m["immediate_edit"] is not None:
                rank=m["ranking"];e=m["immediate_edit"]
                old=state(e,"old");new=state(e,"new");history=rank["history_block_ids"]
                assert arm=="immediate" and state(rank,"winner")==new==states[t] and state(rank,"incumbent")==old and rank["strict"]
                h=effect(data,history,anchor,old,new)
                same(h["old_nats"],rank["incumbent_loss"]);same(h["new_nats"],rank["winner_loss"])
                assert (e["action"],e["effective_issue_id"])==(action(old,new),t)
                row=dict(clock=clock,arm=arm,kind="immediate",origin_block=t,origin_month=data[t].month,anchor_id=anchor,
                         **unpack(physical,"old",old),**unpack(physical,"new",new),proposed_action=action(old,new),
                         history_blocks=" ".join(map(str,history)),history_settled=h["settled"],historical_gain_nats=h["gain_nats"],
                         horizon=None,shadow_issues=0,stages_used=0,stages_discarded=0,valid_used=0,discarded_valid=0,
                         discarded_uncredited_gain_nats=0.,validation_gain_nats=None,validation_direction=None,threshold=None,
                         stop_reason="immediate",last_used_block=None,qualified=None,terminal=False,installed=True,effective_block=t,effective_month=data[t].month)
            else:continue
            old=(row["old_id"],row["old_coef"]);new=(row["new_id"],row["new_coef"])
            row.update(prior_exact_nominations=nominations[new],prior_physical_nominations=tuples[new[0]],prior_tests_of_same_edge=edges[old,new],
                       previously_served_exact=any(states[b]==new for b in blocks if b<t))
            nominations[new]+=1;tuples[new[0]]+=1;edges[old,new]+=1
            if row["installed"]:
                eff=row["effective_block"]
                assert eff not in installations and states[eff]==new and (states[eff-1] if eff>start else EMPTY)==old
                installations[eff]=row
            events.append(row)
        assert not progress and not closed
        changes=[t for t in blocks if t==start or states[t]!=states[t-1]]
        if arm in (*GATED,"immediate"):
            assert set(installations)=={t for t in changes if states[t]!=(states[t-1] if t>start else EMPTY)}
        else:
            assert len(changes)==1
        arm_runs=[]
        for begin,stop in zip(changes,(*changes[1:],end),strict=True):
            old=states[begin-1] if begin>start else EMPTY;current=states[begin]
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
        reference="base" if arm=="base" else "anchor"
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
        stats[arm]=dict(model="fixed structural bank" if arm=="bank" else "fixed calendar",months=len(blocks),
                        observed_nats=math.fsum(nats(data[t].p[arm],data[t].y) for t in blocks))
    observed=stats["fit8"]["observed_nats"]-stats["coarse8"]["observed_nats"]
    telescoped=stats["coarse8"]["telescope_gain_nats"]-stats["fit8"]["telescope_gain_nats"]
    same(observed,telescoped)
    return reviews,stages,runs,dict(arms=stats,observed_fitted8_minus_coarse8_nats=observed,telescope_fitted8_minus_coarse8_nats=telescoped)


def encode(rows,column_names):
    stream=io.StringIO(newline="")
    writer=csv.DictWriter(stream,fieldnames=column_names,lineterminator="\n");writer.writeheader();writer.writerows(rows)
    return stream.getvalue().encode()


def publish(path,contents):
    if path.exists():
        if path.read_bytes()!=contents:raise ValueError(f"existing {path.name} differs")
    else:
        with path.open("xb") as f:f.write(contents)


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
        "prior_exact_nominations","prior_physical_nominations","prior_tests_of_same_edge","previously_served_exact",*("service_"+k for k in effect_keys),
        *("suffix_"+k for k in effect_keys),"service_direction","suffix_direction")
    stage_cols=("clock","arm","horizon","origin_block","origin_month","shadow_index","issue_block","issue_month","release_block","release_month",
        "terminal_release","anchor_id",*ids,"intended","settled","used","discarded","status","original_old_nats","original_new_nats","original_gain_nats",
        "cumulative_used_gain_nats","cumulative_used_valid")
    files={"review_service.csv":encode(reviews,review_cols),"stage_service.csv":encode(stages,stage_cols),"state_runs.csv":encode(runs,tuple(runs[0]))}
    out=dict(clocks=clocks,review_rows=len(reviews),stage_rows=len(stages),run_rows=len(runs),
        input_sha256={k:sha(directory/k) for k in ("domain.json","issues.jsonl.gz","panels.csv.gz")},
        output_sha256={k:hashlib.sha256(v).hexdigest() for k,v in files.items()},
        signs="Gain is old loss minus new loss. Service ends immediately before the next state change; suffix uses the unchanged horizon. Scores of discarded panels are retrospective and never enter validation.")
    for name,contents in files.items():publish(directory/name,contents)
    publish(directory/"mechanism.json",(json.dumps(out,indent=2,allow_nan=False)+"\n").encode())
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--directory",type=Path,required=True)
    run(parser.parse_args().directory)
