"""Numerical worker consuming only first-due scenario feedback. No source or assessment imports."""
import argparse
from collections import Counter
from contextlib import ExitStack
import csv
from datetime import datetime,timezone
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
from statistics import median
import sys
from time import perf_counter_ns

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.append(str(HERE.parents[1]/"round_18/evaluation"))
sys.path.insert(0,str(HERE.parents[1]/"round_22/prototype"))
from gate_head import GateHead
from tree_head import OFFSETS
sys.path.append(str(HERE.parents[1]/"round_19/evaluation"))
from direct_calendar import Calendar,CALENDARS,PREDICATES,STATES,month_index,panel
from storage import compact,compressed,sha,write_json

ARMS=("guarded","unguarded","bank","root","immediate","base","pooled","month","rolling")
NATIVE={a:a for a in ARMS if a not in ("pooled","month","rolling")}
MODES=tuple(NATIVE)
CLOCKS={"delayed":2,"prompt":1}
WARM,BLOCKS=24,48
SITES={"fremont":(2013,"fremont_bridge_sb","fremont_bridge_nb"),
       "thomas":(2022,"pedestrian_northbound","pedestrian_southbound")}
def month_start(site):
    return month_index(SITES[site][0],1)
NATIVE_FIELDS=("tree","ranking","nominee_tree","shadow_tree","review_origin","shadow_index","pending_review_block","immediate_edit","parent_tree")
DETERMINISTIC=("bases.csv.gz","panels.csv.gz","calendar_counts.jsonl.gz","issues.jsonl.gz","shadows.csv.gz","split_service.csv.gz","bank_weights.csv.gz",
               "commitments.jsonl.gz","commission.json","domain.json","work.json")


def month(block):
    year,m=divmod(block.month_index,12)
    return f"{year:04d}-{m+1:02d}"


class ReleaseTape:
    """Consume exactly one chronological block, only on the original first due release."""
    def __init__(self,handle,site):
        self.fields=SITES[site][1:]
        self.rows=csv.DictReader(handle)
        if self.rows.fieldnames!=["timestamp",*self.fields]:
            raise ValueError("feedback tape must only expose timestamp and the two registered field IDs")
        self.next=0

    def release(self,block_id,block):
        if block_id!=self.next:raise ValueError("release tape order mismatch")
        vals=np.empty((len(block.stamps),2),dtype=np.int8)
        for i,stamp in enumerate(block.stamps):
            row=next(self.rows)
            if row["timestamp"]!=stamp.isoformat() or None in row:raise ValueError("invalid feedback timestamp or shape")
            for j,side in enumerate(self.fields):
                vals[i,j]={"":-1,"0":0,"1":1}[row[side]]
        vals.setflags(write=False)
        self.next+=1
        return vals

    def exhausted(self):
        if next(self.rows,None) is not None:raise ValueError("trailing feedback rows")

def array_sha(array,dtype):
    return hashlib.sha256(np.asarray(array,dtype=dtype).tobytes()).hexdigest()


def metadata(v):
    row={k:getattr(v,k) for k in NATIVE_FIELDS}
    row["service_comparisons"]=[{k:x for k,x in z.items() if not k.endswith("probabilities")} for z in v.service_comparisons]
    return row


class Ledgers:
    def __init__(self,stack,d,scenario):
        self.scenario=scenario
        def table(name,fields):
            w=csv.writer(stack.enter_context(compressed(d/name)),lineterminator="\n")
            w.writerow(("scenario",*fields))
            return w
        self.panels=table("panels.csv.gz",("clock","phase","block","month","issue_time","timestamp","cell",
                   *(f"p_{a}_{s}" for a in ARMS for s in STATES),*(f"m_{a}" for a in ARMS)))
        self.shadows=table("shadows.csv.gz",("clock","block","month","arm","origin","shadow_index","timestamp",
                          *(f"{v}_{s}" for v in ("inc","nom","parent") for s in STATES),"m_inc","m_nom","m_parent"))
        self.services=table("split_service.csv.gz",("clock","block","month","arm","source","origin","comparison_index","timestamp",
                          *(f"{v}_{s}" for v in ("tree","parent","inc","served") for s in STATES),"m_tree","m_parent","m_inc","m_served","decision_role"))
        self.original=table("bases.csv.gz",("clock","block","timestamp","q00","q10","q01","q11","m"))
        self.bank=table("bank_weights.csv.gz",("clock","block","month","arm","expert_index","weight"))
        self.issues=stack.enter_context(compressed(d/"issues.jsonl.gz"))
        self.commits=stack.enter_context(compressed(d/"commitments.jsonl.gz"))
        self.cal=stack.enter_context(compressed(d/"calendar_counts.jsonl.gz"))

    def issue(self,clock,t,block,p,m,raw,native,rec,calendars):
        self.issues.write(compact(rec)+"\n")
        stamps=[v.isoformat() for v in block.stamps]
        columns=np.column_stack([*(p[a] for a in ARMS),*(m[a] for a in ARMS)]).tolist()
        for st,cell,values in zip(stamps,block.cells,columns,strict=True):
            self.panels.writerow((self.scenario,clock,rec["phase"],t,month(block),stamps[0],st,int(cell),*values))
        for st,q,north in zip(stamps,raw.auxiliary.tolist(),raw.marginal.tolist(),strict=True):
            self.original.writerow((self.scenario,clock,t,st,*q,north))
        self.cal.write(compact(dict(scenario=self.scenario,clock=clock,block=t,month=month(block),
              direct_pooled=calendars["pooled"].pooled.tolist(),direct_quarter=calendars["base"].groups.tolist(),
              direct_month=calendars["month"].groups.tolist(),rolling=list(calendars["rolling"].window),
              joint_pooled=calendars["base"].aux.pooled.tolist(),joint_quarter=calendars["base"].aux.groups.tolist()))+"\n")
        for bank in ("bank",):
            weights=native[bank].bank_weights
            if weights is not None:
                for j,weight in enumerate(weights):self.bank.writerow((self.scenario,clock,t,month(block),bank,j,float(weight)))
        for a,v in native.items():
            if v.shadow_probabilities is not None:
                par=v.parent_probabilities.tolist() if v.parent_probabilities is not None else [[None]*4]*len(stamps)
                mp=v.parent_a_probabilities.tolist() if v.parent_a_probabilities is not None else [None]*len(stamps)
                for st,inc,nom,parent,mi,mn,mpar in zip(stamps,v.probabilities.tolist(),v.shadow_probabilities.tolist(),par,v.a_probabilities,v.shadow_a_probabilities,mp,strict=True):
                    self.shadows.writerow((self.scenario,clock,t,month(block),a,v.review_origin,v.shadow_index,st,*inc,*nom,*parent,mi,mn,mpar))
            for i,serv in enumerate(v.service_comparisons):
                vectors=np.column_stack((serv["nominee_probabilities"],serv["parent_probabilities"],
                           serv["incumbent_probabilities"],v.probabilities,serv["nominee_a_probabilities"],
                           serv["parent_a_probabilities"],serv["incumbent_a_probabilities"],v.a_probabilities)).tolist()
                for st,values in zip(stamps,vectors,strict=True):
                    self.services.writerow((self.scenario,clock,t,month(block),a,serv["source"],serv["origin"],i,st,*values,serv["decision_role"]))


def replay(scenario,clock,blocks,tape,order,ledgers=None):
    delay=CLOCKS[clock]
    keys=(*MODES,*("calendar_"+c for c in CALENDARS))
    timings={a:Counter() for a in keys}; calls={a:Counter() for a in keys}; cases={a:Counter() for a in keys}
    def call(a,op,n,fn,*args,**kw):
        start=perf_counter_ns()
        result=fn(*args,**kw)
        timings[a][op]+=perf_counter_ns()-start;calls[a][op]+=1;cases[a][op]+=n
        return result
    heads={a:call(a,"construct",0,GateHead,26,NATIVE[a],delay,WARM) for a in order}
    calendars={c:call("calendar_"+c,"construct",0,Calendar,c) for c in CALENDARS}
    cut={};ck={};bank_entries=None
    fingerprint=hashlib.sha256()
    def snapshot():
        return dict(arms={a:heads[a].accounting() for a in MODES},calendars={c:h.accounting() for c,h in calendars.items()})
    last_chain="0"*64
    def commit(event):
        nonlocal last_chain
        event.update(scenario=scenario,clock=clock,previous=last_chain)
        last_chain=hashlib.sha256(compact(event).encode()).hexdigest()
        event["sha256"]=last_chain
        fingerprint.update(compact(event).encode())
        if ledgers:ledgers.commits.write(compact(event)+"\n")
        return last_chain
    def release(u,terminal):
        y=tape.release(u,blocks[u])
        op="terminal_release" if terminal else "warm_release" if u<WARM else "scored_release"
        events={a:call(a,op,len(y),heads[a].release,u,y,terminal=terminal) for a in order}
        cr={c:call("calendar_"+c,op,len(y),calendars[c].release,u,y) for c in CALENDARS}
        assert all(v==cr["base"] for v in cr.values())
        fy=array_sha(y,"i1")
        assert all(events[a]["feedback_sha256"]==fy for a in MODES)
        release_commit=commit(dict(kind="release",origin=u,terminal=terminal,rows=len(y),feedback_sha256=fy,
                      mask_sha256=array_sha(y>=0,"u1"),release_receipt_sha256=hashlib.sha256(compact(events).encode()).hexdigest()))
        return events,cr["base"],release_commit
    for t,b in enumerate(blocks):
        due=t-delay;n=len(b.stamps)
        events,calendar_event,release_commit=release(due,False) if due>=0 else (dict.fromkeys(MODES),None,None)
        phase="warm" if t<WARM else "scored"
        op="cut_issue" if t==WARM else phase+"_issue"
        if t==WARM:ck["cut_after_due_release"]=snapshot()
        tables={c:call("calendar_"+c,op,n,calendars[c].issue,t,b) for c in CALENDARS}
        raw=tables["base"]
        q=raw.auxiliary
        native={a:call(a,op,n,heads[a].issue,t,q,b.bits,m=raw.marginal) for a in order}
        p={a:v.probabilities for a,v in native.items()}
        m={a:v.a_probabilities for a,v in native.items()}
        assert np.array_equal(raw.probabilities,p["base"]) and np.array_equal(m["base"],raw.marginal)
        m.update({c:tables[c].marginal for c in CALENDARS if c!="base"})
        p.update({c:tables[c].probabilities for c in CALENDARS if c!="base"})
        if t==WARM:
            ck["first_scored_issue"]=snapshot()
            cut={a:heads[a].commission_receipt for a in MODES}
            bank_entries=heads["bank"].bank_entries
            assert len(bank_entries)==2871
            fingerprint.update(compact(cut).encode())
        h=hashlib.sha256()
        def include(x):
            if x is not None:h.update(np.asarray(x,dtype=">f8").tobytes())
        for a in ARMS:include(p[a]);include(m[a])
        for a in ("bank",):include(native[a].bank_weights)
        for a in MODES:
            v=native[a]
            for x in (v.shadow_probabilities,v.parent_probabilities,v.shadow_a_probabilities,v.parent_a_probabilities):include(x)
            for serv in v.service_comparisons:
                for k in ("nominee_probabilities","parent_probabilities","incumbent_probabilities","nominee_a_probabilities","parent_a_probabilities","incumbent_a_probabilities"):include(serv[k])
        arm_sha={a:array_sha(p[a],">f8") for a in ARMS}
        histories={a:list(native[a].ranking["history_block_ids"]) if native[a].ranking is not None else None for a in MODES}
        issue_commit=commit(dict(kind="issue",origin=t,rows=n,panel_sha256=h.hexdigest(),arm_sha256=arm_sha,
                    arm_m_sha256={a:array_sha(m[a],">f8") for a in ARMS},original_m_sha256=array_sha(raw.marginal,">f8"),original_q_sha256=array_sha(q,">f8"),features_sha256=array_sha(b.bits,"i1"),history_block_ids=histories,
                    commissioned_sha256=hashlib.sha256(compact(cut).encode()).hexdigest() if t==WARM else None,
                    metadata_sha256=hashlib.sha256(compact({a:metadata(native[a]) for a in MODES}).encode()).hexdigest()))
        rec=dict(kind="issue",scenario=scenario,clock=clock,issue_commit=issue_commit,due_commit=release_commit,phase=phase,block=t,month=month(b),issue_time=b.stamps[0].isoformat(),
            due=due if due>=0 else None,arms={a:metadata(native[a]) for a in MODES},release=events,calendar_release=calendar_event,
            panel_sha256=h.hexdigest(),pending_origins=list(range(max(0,due+1),t+1)))
        fingerprint.update(compact(rec).encode())
        if ledgers:ledgers.issue(clock,t,b,p,m,raw,native,rec,calendars)
        if t==WARM-1:ck["last_warm_issue"]=snapshot()
    ck["last_scored_issue"]=snapshot()
    for u in range(len(blocks)-delay,len(blocks)):
        events,cal,release_commit=release(u,True)
        rec=dict(kind="terminal",scenario=scenario,clock=clock,due_commit=release_commit,phase="terminal",block=u,month=month(blocks[u]),due=u,release=events,
                 calendar_release=cal,arms={},pending_origins=list(range(u+1,len(blocks))))
        fingerprint.update(compact(rec).encode())
        if ledgers:ledgers.issues.write(compact(rec)+"\n")
    tape.exhausted()
    ck["after_terminal"]=snapshot()
    return fingerprint.hexdigest(),ck,cut,bank_entries,dict(elapsed_ns=timings,calls=calls,cases=cases,
            cut_commission_subset_ns={a:heads[a].commission_elapsed_ns for a in MODES})


def main(site,scenario,feedback,out):
    out.mkdir(exist_ok=True)
    blocks=[panel(month_start(site)+i) for i in range(BLOCKS)]
    assert sum(len(b.stamps) for b in blocks[:WARM])==17516 and sum(len(b.stamps) for b in blocks[WARM:])==17540
    ck={};cuts={};digests={};domain=None
    timing=dict(passes=[],medians={})
    for i in range(3):
        order=MODES[3*i:]+MODES[:3*i]
        clock_order=tuple(CLOCKS) if i!=1 else tuple(reversed(CLOCKS))
        measured=dict(order=order,clock_order=clock_order,clocks={})
        with ExitStack() as stack:
            led=Ledgers(stack,out,scenario) if i==0 else None
            for c in clock_order:
                with gzip.open(feedback,"rt",newline="") as f:
                    dg,work,cut,bank,elapsed=replay(scenario,c,blocks,ReleaseTape(f,site),order,led)
                measured["clocks"][c]=elapsed
                if domain is None:domain=bank
                assert domain==bank
                if i==0:
                    ck[c]=work;cuts[c]=cut;digests[c]=dg
                else:
                    assert dg==digests[c] and cut==cuts[c] and work==ck[c]
        timing["passes"].append(measured)
    for c in CLOCKS:
        times=[v["clocks"][c]["elapsed_ns"] for v in timing["passes"]]
        timing["medians"][c]={a:{op:median(v[a][op] for v in times) for op in times[0][a]} for a in times[0]}
    write_json(out/"domain.json",dict(site=site,fields=SITES[site][1:],arms=ARMS,native_modes=NATIVE,state_order=STATES,predicates=PREDICATES,
                  offsets=list(OFFSETS),bank_entries=domain,raw_stumps=3146,raw_plus_base=3147,distinct_stump_functions=len(domain)))
    write_json(out/"commission.json",dict(clocks=cuts))
    write_json(out/"work.json",dict(clocks=ck,calendar_grids=[dict(block=t,intended_hours=len(b.stamps),month=month(b),
               ambiguous=b.ambiguous,nonexistent=b.nonexistent,feature_bytes=b.bits.nbytes,cell_bytes=b.cells.nbytes) for t,b in enumerate(blocks)]))
    write_json(out/"timing.json",timing)
    write_json(out/"worker_receipt.json",dict(site=site,scenario=scenario,identical_passes=3,forecast_fingerprints=digests,
               feedback_sha256=sha(feedback),sha256={name:sha(out/name) for name in DETERMINISTIC}))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--site",choices=tuple(SITES),required=True)
    cli.add_argument("--feedback",required=True,type=Path)
    cli.add_argument("--scenario",choices=("permanent",),required=True)
    cli.add_argument("--output-dir",type=Path,required=True)
    args=cli.parse_args()
    main(args.site,args.scenario,args.feedback,args.output_dir)
