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


GATED=("parent","flat","shifted","ranked","pair")
HEADS=(*GATED,"immediate","fixed_pair","fixed_child","fixed_flat","anchor","base")
CALENDARS=("quarter","cell144")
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
    table:np.ndarray
    cache:dict=field(default_factory=dict)

    def probabilities(self,anchor,residual):
        key=(anchor,residual)
        if key not in self.cache:
            q=self.p["base"]
            if not any(key):
                self.cache[key]=q
            else:
                eta=np.log(q)-np.log1p(-q)+self.table[anchor,self.cell]
                eta+=self.table[residual,self.cell]
                m=np.exp(-np.abs(eta))
                self.cache[key]=np.where(eta>=0,1./(1.+m),m/(1.+m))
        return self.cache[key]


def read_inputs(directory):
    domain=json.loads((directory/"domain.json").read_bytes())
    table=offsets(domain["entries"])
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
            p={a:np.array([float(r["p_"+a]) for r in rows]) for a in ((*HEADS,*CALENDARS) if scored else ("base",))}
            shadows={a:np.array([float(r["shadow_"+a]) for r in rows]) for a in GATED
                     if scored and rows[0]["shadow_"+a]!=""}
            for a in GATED:
                if scored and not all(bool(r["shadow_"+a])==(a in shadows) for r in rows):
                    raise ValueError("partially issued shadow")
            cells=np.array([int(r["cell"]) for r in rows])
            stamps=[r["timestamp"] for r in rows]
            directions=[r["direction"] for r in rows]
            for cell,stamp,direction in zip(cells,stamps,directions,strict=True):
                dt=datetime.fromisoformat(stamp)
                assert cell==(3*dt.hour+max(0,dt.weekday()-4))*2+("north","south").index(direction)
            labels=np.array([int(r["y"]) if r["y"]!="" else -1 for r in rows],dtype=np.int8)
            if not np.isin(labels,(-1,0,1)).all():
                raise ValueError("invalid settled label")
            data[clock][block]=Block(rows[0]["month"],stamps,directions,cells,labels,p,shadows,table)
    for clock in CLOCKS:
        assert set(data[clock])==required[clock]
    return recs,data,domain["entries"]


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


def text_state(entries,idx):
    return json.dumps(entries[idx],separators=(",",":")) if idx else "empty"


def audit_clock(clock,records,data,entries):
    issues={r["block"]:r for r in records if r["kind"]=="issue"}
    blocks=sorted(issues)
    assert blocks==list(range(blocks[0],blocks[-1]+1))
    start,end=blocks[0],blocks[-1]+1
    closed={}
    for r in records:
        for a in GATED:
            release=(r.get("release") or {}).get(a)
            if release and release.get("review"):
                review=release["review"]
                key=(a,review["block_id"])
                assert key not in closed and r["due"]==key[1]
                closed[key]=(r,review)
    all_reviews=[];all_runs=[];by_arm={}
    for arm in HEADS:
        meta={t:issues[t]["arms"][arm] for t in blocks}
        anchor=meta[start]["anchor_id"] or 0
        reference="base" if arm=="base" else "anchor"
        ids={t:meta[t]["incumbent_id"] for t in blocks}
        reviews=[];nominee_counts=Counter();edge_counts=Counter();installed={}
        for t in blocks:
            b=data[t];m=meta[t];current=ids[t]
            assert (m["anchor_id"] or 0)==anchor
            assert list(m["served_state"])==[i for i in (anchor,current) if i]
            np.testing.assert_allclose(b.p[arm],b.probabilities(anchor,current),rtol=0,atol=2e-15)
            rank=m["ranking"]
            nominee=m["nominee_id"]
            immediate=m["immediate_edit"]
            if nominee is None and immediate is None:
                assert arm not in b.shadow
                continue
            assert rank and rank["strict"] and rank["block_id"]==t
            old=rank["incumbent_id"];new=rank["winner_id"]
            assert old!=new and rank["incumbent_rounded_loss"]>rank["winner_rounded_loss"]
            hist=list(rank["history_block_ids"])
            assert all(h<=t-({"delayed":2,"prompt":1}[clock]) for h in hist)
            h=effect(data,hist,anchor,old,new)
            same(h["old_nats"],rank["incumbent_loss"]);same(h["new_nats"],rank["winner_loss"])
            assert h["settled"]==rank["history_valid_rows"]
            candidate_action="fill" if not old else "delete" if not new else "swap"
            row=dict(clock=clock,arm=arm,origin_block=t,origin_month=b.month,anchor_id=anchor,old_id=old,new_id=new,
                     old_term=text_state(entries,old),new_term=text_state(entries,new),action=candidate_action,
                     prior_nominations_of_new=nominee_counts[new],prior_tests_of_same_edge=edge_counts[old,new],
                     new_id_previously_served=any(ids[k]==new for k in blocks if k<t),
                     history_blocks=" ".join(map(str,hist)),history_settled=h["settled"],
                     historical_old_nats=h["old_nats"],historical_new_nats=h["new_nats"],historical_gain_nats=h["gain_nats"])
            nominee_counts[new]+=1;edge_counts[old,new]+=1
            if immediate is not None:
                assert arm=="immediate" and nominee is None and current==new
                assert (immediate["old_id"],immediate["new_id"],immediate["effective_issue_id"],immediate["action"])==(old,new,t,candidate_action)
                row.update(kind="immediate",fresh_settled=None,fresh_old_nats=None,fresh_new_nats=None,fresh_gain_nats=None,
                           fresh_direction=None,threshold=None,release_block=None,release_month=None,terminal=False,
                           qualified=None,installed=True,effective_block=t)
            else:
                assert arm in GATED and old==current and new==nominee and m["pending_review_block"]==t
                assert list(m["nominee_state"])==[i for i in (anchor,new) if i]
                np.testing.assert_allclose(b.shadow[arm],b.probabilities(anchor,new),rtol=0,atol=2e-15)
                closing,r=closed.pop((arm,t))
                valid=int((b.y>=0).sum());ls=nats(b.p[arm],b.y);lt=nats(b.shadow[arm],b.y)
                same(ls,r["incumbent_loss"]);same(lt,r["challenger_loss"]);same(ls-lt,r["gain"])
                assert (r["incumbent_id"],r["nominee_id"],r["anchor_id"],r["valid_count"])==(old,new,anchor,valid)
                threshold=math.log(10);same(r["threshold"],threshold)
                qualified=bool(valid and r["gain"]>=threshold);terminal=closing["kind"]=="terminal"
                due=t+({"delayed":2,"prompt":1}[clock])
                assert terminal==(due>=end) and (terminal or closing["block"]==due)
                assert (qualified,terminal,qualified and not terminal)==(r["qualified"],r["terminal"],r["installed"])
                effective=closing["block"] if r["installed"] else None
                assert r["effective_issue_id"]==effective and r["action"]==(candidate_action if r["installed"] else None)
                row.update(kind="gated",fresh_settled=valid,fresh_old_nats=ls,fresh_new_nats=lt,fresh_gain_nats=ls-lt,
                           fresh_direction=direction_of(ls-lt,valid),threshold=threshold,release_block=None if terminal else closing["block"],
                           release_month=None if terminal else closing["month"],terminal=terminal,qualified=qualified,
                           installed=r["installed"],effective_block=effective)
            if row["installed"]:
                k=row["effective_block"]
                assert ids[k]==new and (ids[k-1] if k>start else 0)==old and k not in installed
                installed[k]=row
            reviews.append(row)

        changes=[t for t in blocks if t==start or ids[t]!=ids[t-1]]
        if arm in (*GATED,"immediate"):
            assert set(installed)=={t for t in changes if ids[t]!=(ids[t-1] if t>start else 0)}
        else:
            assert len(changes)==1
        runs=[];suffixes=[]
        for begin,stop in zip(changes,(*changes[1:],end),strict=True):
            old=ids[begin-1] if begin>start else 0
            current=ids[begin]
            span=list(range(begin,stop));suffix=list(range(begin,end))
            interval=effect(data,span,anchor,old,current)
            later=effect(data,suffix,anchor,old,current)
            suffixes.append(later["gain_nats"])
            source=installed.get(begin)
            if source:
                source.update(effective_month=data[begin].month,**prefixed("service",interval),**prefixed("suffix",later))
            runs.append(dict(clock=clock,arm=arm,anchor_id=anchor,residual_id=current,term=text_state(entries,current),previous_id=old,
                             start_block=begin,start_month=data[begin].month,end_block=stop-1,end_month=data[stop-1].month,
                             first_issued_timestamp=data[begin].stamps[0],last_issued_timestamp=data[stop-1].stamps[-1],
                             cause=source["kind"] if source else "commission",origin_block=None if not source else source["origin_block"],
                             earlier_runs_of_same_id=sum(r["residual_id"]==current for r in runs),
                             **prefixed("service",interval),**prefixed("suffix",later)))
        for r in reviews:
            if not r["installed"]:
                empty=effect(data,[],anchor,r["old_id"],r["new_id"])
                r.update(effective_month=None,**prefixed("service",empty),**prefixed("suffix",empty))
            r["service_direction"]=direction_of(r["service_gain_nats"],r["service_settled"])
            r["suffix_direction"]=direction_of(r["suffix_gain_nats"],r["suffix_settled"])
        served_loss=math.fsum(nats(data[t].p[arm],data[t].y) for t in blocks)
        reference_loss=math.fsum(nats(data[t].p[reference],data[t].y) for t in blocks)
        suffix_gain=math.fsum(suffixes)
        same(suffix_gain,reference_loss-served_loss)
        same(math.fsum(r["service_new_nats"] for r in runs),served_loss)
        nonempty=[r for r in runs if r["residual_id"]]
        by_arm[arm]=dict(anchor_id=anchor,reference=reference,observed_nats=served_loss,reference_nats=reference_loss,
            telescope_gain_nats=suffix_gain,telescope_residual_nats=suffix_gain-(reference_loss-served_loss),
            runs=len(runs),reviews=sum(r["kind"]=="gated" for r in reviews),edits=len(installed),
            terminal_reviews=sum(r["terminal"] for r in reviews),terminal_qualified_without_service=sum(r["terminal"] and r["qualified"] for r in reviews),
            repeated_nominations=sum(r["prior_nominations_of_new"]>0 for r in reviews),
            repeated_tests_of_same_edge=sum(r["prior_tests_of_same_edge"]>0 for r in reviews),
            first_residual_month=nonempty[0]["start_month"] if nonempty else None,
            first_residual_id=nonempty[0]["residual_id"] if nonempty else None,
            first_residual_run_months=nonempty[0]["service_months"] if nonempty else 0,
            total_nonempty_months=sum(r["service_months"] for r in nonempty),
            total_nonempty_issued=sum(r["service_intended"] for r in nonempty),total_nonempty_settled=sum(r["service_settled"] for r in nonempty))
        all_reviews.extend(reviews);all_runs.extend(runs)
    assert not closed
    for arm in CALENDARS:
        by_arm[arm]=dict(model="fixed calendar",scored_months=len(blocks),observed_nats=math.fsum(nats(data[t].p[arm],data[t].y) for t in blocks))
    pair=by_arm["flat"]["observed_nats"]-by_arm["parent"]["observed_nats"]
    same(by_arm["parent"]["telescope_gain_nats"]-by_arm["flat"]["telescope_gain_nats"],pair)
    return all_reviews,all_runs,dict(arms=by_arm,observed_parent_minus_flat_nats=-pair,
         telescope_parent_minus_flat_nats=by_arm["flat"]["telescope_gain_nats"]-by_arm["parent"]["telescope_gain_nats"])


def csv_bytes(rows,header):
    stream=io.StringIO(newline="")
    writer=csv.DictWriter(stream,fieldnames=header,lineterminator="\n")
    writer.writeheader();writer.writerows(rows)
    return stream.getvalue().encode()


def write_immutable(path,contents):
    if path.exists():
        if path.read_bytes()!=contents:raise ValueError(f"existing {path.name} differs")
    else:
        with path.open("xb") as f:f.write(contents)


def run(directory):
    directory=Path(directory)
    recs,data,entries=read_inputs(directory)
    reviews=[];runs=[];summary={}
    for clock in CLOCKS:
        r,s,aggregates=audit_clock(clock,recs[clock],data[clock],entries)
        reviews.extend(r);runs.extend(s);summary[clock]=aggregates
    effects=tuple(effect({},[],0,0,0))
    review_fields=("clock","arm","origin_block","origin_month","anchor_id","old_id","new_id","old_term","new_term","action",
                   "prior_nominations_of_new","prior_tests_of_same_edge","new_id_previously_served","history_blocks","history_settled",
                   "historical_old_nats","historical_new_nats","historical_gain_nats","kind","fresh_settled","fresh_old_nats","fresh_new_nats",
                   "fresh_gain_nats","fresh_direction","threshold","release_block","release_month","terminal","qualified","installed",
                   "effective_block","effective_month",*("service_"+k for k in effects),*("suffix_"+k for k in effects),"service_direction","suffix_direction")
    outputs={"review_service.csv":csv_bytes(reviews,review_fields),"state_runs.csv":csv_bytes(runs,tuple(runs[0]))}
    result=dict(clocks=summary,review_rows=len(reviews),run_rows=len(runs),
                input_sha256={name:sha(directory/name) for name in ("domain.json","panels.csv.gz","issues.jsonl.gz")},
                output_sha256={name:hashlib.sha256(contents).hexdigest() for name,contents in outputs.items()},
                score_sign="Each gain is old loss minus new loss. Positive favors the new hypothesis. The primary contrast is parent loss minus flat loss.",
                exposure="Service ends immediately before the next residual change. Suffix uses the original future q and outcomes through the common last issue. Missing outcomes contribute zero to additive loss and no settled exposure.")
    for name,contents in outputs.items():write_immutable(directory/name,contents)
    write_immutable(directory/"mechanism.json",(json.dumps(result,indent=2,allow_nan=False)+"\n").encode())
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory",type=Path,required=True)
    run(parser.parse_args().directory)
