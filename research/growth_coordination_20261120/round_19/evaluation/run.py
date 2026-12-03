"""Issue the registered paired pedestrian forecasts and retain all original comparison panels."""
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
sys.path.insert(0,str(HERE.parent/"prototype"))
from tree_head import JointTreeHead,OFFSETS
from joint_calendar import Calendar,CALENDARS,PREDICATES,STATES,month_index,panel
from storage import compact,compressed,sha,write_json

ARMS=("grow","root","marg_grow","marg_root","base","warm_root","warm_tree","topology","immediate","bank","month","pooled","product")
NATIVE={"grow":"conditional","root":"root","marg_grow":"marginal","marg_root":"marginal_root","base":"base","warm_root":"warm_root",
        "warm_tree":"warm_tree","topology":"topology","immediate":"immediate","bank":"bank"}
MODES=tuple(NATIVE)
CLOCKS={"delayed":2,"prompt":1}
WARM,BLOCKS=60,96
FIRST=month_index(2018,1)
NATIVE_FIELDS=("tree","ranking","nominee_tree","shadow_tree","review_origin","shadow_index","pending_review_block","immediate_edit","parent_tree")
DETERMINISTIC=("panels.csv.gz","calendar_counts.jsonl.gz","issues.jsonl.gz","shadows.csv.gz","split_service.csv.gz","bank_weights.csv.gz",
               "bounds_inputs.csv.gz","commission.json","domain.json","work.json")


def month(t):
    year,m=divmod(FIRST+t,12)
    return f"{year:04d}-{m+1:02d}"


def read_source(out):
    from source.issue_grid import iter_missingness
    blocks=[panel(FIRST+t) for t in range(BLOCKS)]
    arrivals=iter(iter_missingness())
    ys=[]
    with compressed(out/"bounds_inputs.csv.gz") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(("timestamp","y_north","y_south","north_reason","south_reason"))
        for t,block in enumerate(blocks):
            raw=[]
            for stamp in block.stamps:
                got,n,s,nr,sr=next(arrivals)
                assert stamp.isoformat()==got.isoformat()
                raw.append((-1 if n is None else n,-1 if s is None else s))
                if t>=WARM:w.writerow((stamp.isoformat(),n,s,nr,sr))
            ys.append(np.asarray(raw,dtype=np.int8))
    assert next(arrivals,None) is None and sum(map(len,ys[:WARM]))==43814 and sum(map(len,ys[WARM:]))==26298
    return blocks,ys


def metadata(v):
    row={k:getattr(v,k) for k in NATIVE_FIELDS}
    row["service_comparisons"]=[{k:x for k,x in z.items() if k not in ("probabilities","parent_probabilities")} for z in v.service_comparisons]
    return row


class Ledgers:
    def __init__(self,stack,d):
        def table(name,fields):
            w=csv.writer(stack.enter_context(compressed(d/name)),lineterminator="\n")
            w.writerow(fields)
            return w
        self.panels=table("panels.csv.gz",("clock","phase","block","month","issue_time","timestamp","cell","y_north","y_south",
                   *(f"p_{a}_{s}" for a in ARMS for s in STATES)))
        self.shadows=table("shadows.csv.gz",("clock","block","month","arm","origin","shadow_index","timestamp",
                          *(f"{v}_{s}" for v in ("inc","nom","parent") for s in STATES)))
        self.services=table("split_service.csv.gz",("clock","block","month","arm","source","origin","comparison_index","timestamp",
                          *(f"{v}_{s}" for v in ("tree","parent") for s in STATES)))
        self.bank=table("bank_weights.csv.gz",("clock","block","month","expert_index","weight"))
        self.issues=stack.enter_context(compressed(d/"issues.jsonl.gz"))
        self.cal=stack.enter_context(compressed(d/"calendar_counts.jsonl.gz"))

    def issue(self,clock,t,block,ys,p,native,rec,calendars):
        self.issues.write(compact(rec)+"\n")
        stamps=[v.isoformat() for v in block.stamps]
        columns=np.column_stack([p[a] for a in ARMS]).tolist()
        for st,cell,(n,s),values in zip(stamps,block.cells,ys,columns,strict=True):
            self.panels.writerow((clock,rec["phase"],t,month(t),stamps[0],st,int(cell),None if n<0 else int(n),None if s<0 else int(s),*values))
        self.cal.write(compact(dict(clock=clock,block=t,month=month(t),pooled=calendars["pooled"].pooled.tolist(),
                         quarter=calendars["base"].groups.tolist(),month_of_year=calendars["month"].groups.tolist()))+"\n")
        weights=native["bank"].bank_weights
        if weights is not None:
            for j,weight in enumerate(weights):self.bank.writerow((clock,t,month(t),j,float(weight)))
        for a,v in native.items():
            if v.shadow_probabilities is not None:
                par=v.parent_probabilities.tolist() if v.parent_probabilities is not None else [[None]*4]*len(stamps)
                for st,inc,nom,parent in zip(stamps,v.probabilities.tolist(),v.shadow_probabilities.tolist(),par,strict=True):
                    self.shadows.writerow((clock,t,month(t),a,v.review_origin,v.shadow_index,st,*inc,*nom,*parent))
            for i,serv in enumerate(v.service_comparisons):
                for st,p1,p2 in zip(stamps,serv["probabilities"].tolist(),serv["parent_probabilities"].tolist(),strict=True):
                    self.services.writerow((clock,t,month(t),a,serv["source"],serv["origin"],i,st,*p1,*p2))


def replay(clock,blocks,ys,order,ledgers=None):
    delay=CLOCKS[clock]
    keys=(*MODES,*("calendar_"+c for c in CALENDARS))
    timings={a:Counter() for a in keys}; calls={a:Counter() for a in keys}; cases={a:Counter() for a in keys}
    def call(a,op,n,fn,*args,**kw):
        start=perf_counter_ns()
        result=fn(*args,**kw)
        timings[a][op]+=perf_counter_ns()-start;calls[a][op]+=1;cases[a][op]+=n
        return result
    heads={a:call(a,"construct",0,JointTreeHead,26,NATIVE[a],delay,WARM) for a in order}
    calendars={c:call("calendar_"+c,"construct",0,Calendar,c) for c in CALENDARS}
    cut={};ck={};bank_entries=None
    fingerprint=hashlib.sha256()
    def snapshot():
        return dict(arms={a:heads[a].accounting() for a in MODES},calendars={c:h.accounting() for c,h in calendars.items()})
    def release(u,terminal):
        y=ys[u];op="terminal_release" if terminal else "warm_release" if u<WARM else "scored_release"
        events={a:call(a,op,len(y),heads[a].release,u,y,terminal=terminal) for a in order}
        cr={c:call("calendar_"+c,op,len(y),calendars[c].release,u,y) for c in CALENDARS}
        assert all(v==cr["base"] for v in cr.values())
        return events,cr["base"]
    for t,b in enumerate(blocks):
        due=t-delay;n=len(b.stamps)
        events,calendar_event=release(due,False) if due>=0 else (dict.fromkeys(MODES),None)
        phase="warm" if t<WARM else "scored"
        op="cut_issue" if t==WARM else phase+"_issue"
        if t==WARM:ck["cut_after_due_release"]=snapshot()
        tables={c:call("calendar_"+c,op,n,calendars[c].issue,t,b) for c in CALENDARS}
        q=tables["base"]
        native={a:call(a,op,n,heads[a].issue,t,q,b.bits) for a in order}
        p={a:v.probabilities for a,v in native.items()}
        assert np.array_equal(q,p["base"])
        p.update({c:tables[c] for c in CALENDARS if c!="base"})
        if t==WARM:
            ck["first_scored_issue"]=snapshot()
            cut={a:heads[a].commission_receipt for a in MODES}
            bank_entries=heads["bank"].bank_entries
            assert len(bank_entries)==2871
            fingerprint.update(compact(cut).encode())
        h=hashlib.sha256()
        def include(x):
            if x is not None:h.update(np.asarray(x,dtype=">f8").tobytes())
        for a in ARMS:include(p[a])
        include(native["bank"].bank_weights)
        for a in MODES:
            v=native[a]
            for x in (v.shadow_probabilities,v.parent_probabilities):include(x)
            for serv in v.service_comparisons:
                include(serv["probabilities"]);include(serv["parent_probabilities"])
        rec=dict(kind="issue",clock=clock,phase=phase,block=t,month=month(t),issue_time=b.stamps[0].isoformat(),
            due=due if due>=0 else None,arms={a:metadata(native[a]) for a in MODES},release=events,calendar_release=calendar_event,
            panel_sha256=h.hexdigest(),pending_origins=list(range(max(0,due+1),t+1)))
        fingerprint.update(compact(rec).encode())
        if ledgers:ledgers.issue(clock,t,b,ys[t],p,native,rec,calendars)
        if t==WARM-1:ck["last_warm_issue"]=snapshot()
    ck["last_scored_issue"]=snapshot()
    for u in range(len(blocks)-delay,len(blocks)):
        events,cal=release(u,True)
        rec=dict(kind="terminal",clock=clock,phase="terminal",block=u,month=month(u),due=u,release=events,
                 calendar_release=cal,arms={},pending_origins=list(range(u+1,len(blocks))))
        fingerprint.update(compact(rec).encode())
        if ledgers:ledgers.issues.write(compact(rec)+"\n")
    ck["after_terminal"]=snapshot()
    return fingerprint.hexdigest(),ck,cut,bank_entries,dict(elapsed_ns=timings,calls=calls,cases=cases,
            cut_commission_subset_ns={a:heads[a].commission_elapsed_ns for a in MODES})


def main(out):
    out.mkdir(parents=True,exist_ok=True)
    seal=HERE/"implementation_lock.json"
    locked=json.loads(seal.read_bytes())["sha256"]
    def verify():
        for name,digest in locked.items():
            if sha(ROOT/name)!=digest:raise ValueError("changed sealed input "+name)
    verify()
    started=datetime.now(timezone.utc).isoformat()
    with (ROOT/"research/pivot_20261024/TRAINING.lock").open("rb") as mutex:
        fcntl.flock(mutex,fcntl.LOCK_EX)
        tic=perf_counter_ns();blocks,ys=read_source(out);prep=perf_counter_ns()-tic
        work=dict(clocks={},calendar_grids=[dict(block=t,month=month(t),intended_hours=len(b.stamps),feature_bytes=b.bits.nbytes,
              cell_bytes=b.cells.nbytes,ambiguous=b.ambiguous,nonexistent=b.nonexistent) for t,b in enumerate(blocks)])
        times=dict(python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),machine=platform.machine(),
            logical_cpus=os.cpu_count(),thread_settings={k:os.getenv(k) for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS")},
            preparation_ns=prep,passes=[],medians={})
        digests={};cuts={};entries=None
        for i in range(3):
            order=MODES[3*i:]+MODES[:3*i]
            clocks=tuple(CLOCKS) if i!=1 else tuple(reversed(CLOCKS))
            measured=dict(order=order,clock_order=clocks,clocks={})
            with ExitStack() as stack:
                ledgers=Ledgers(stack,out) if i==0 else None
                for clock in clocks:
                    digest,ck,cut,domain,native=replay(clock,blocks,ys,order,ledgers)
                    if entries is None:entries=domain
                    assert entries==domain
                    if i==0:
                        digests[clock]=digest;work["clocks"][clock]=ck;cuts[clock]=cut
                    else:
                        assert digest==digests[clock] and ck==work["clocks"][clock] and cut==cuts[clock]
                    measured["clocks"][clock]=native
            times["passes"].append(measured)
            print("Verified chronological pass",i+1,flush=True)
        for c in CLOCKS:
            times["medians"][c]={}
            sample=[v["clocks"][c]["elapsed_ns"] for v in times["passes"]]
            for a in sample[0]:times["medians"][c][a]={op:median(t[a][op] for t in sample) for op in sample[0][a]}
        verify()
    write_json(out/"domain.json",dict(arms=ARMS,native_modes=NATIVE,state_order=STATES,predicates=PREDICATES,
          offsets=list(OFFSETS),bank_entries=entries,raw_stumps=26*11*11,raw_plus_base=26*11*11+1,distinct_stump_functions=len(entries)))
    write_json(out/"work.json",work);write_json(out/"commission.json",cuts);write_json(out/"timing.json",times)
    sizes={}
    for name in (*DETERMINISTIC,"timing.json"):
        path=out/name;size=dict(file_bytes=path.stat().st_size)
        if name.endswith(".gz"):
            with gzip.open(path,"rb") as f:size["uncompressed_bytes"]=sum(map(len,iter(lambda:f.read(1048576),b"")))
        sizes[name]=size
    write_json(out/"audit_storage.json",dict(files=sizes,scope="Retrospective audit archives outside operational state."))
    write_json(out/"execution_receipt.json",dict(status="passed",started_utc=started,finished_utc=datetime.now(timezone.utc).isoformat(),
           implementation_lock_sha256=sha(seal),protocol_lock_sha256=sha(HERE/"protocol_lock.json"),identical_passes=3,forecast_fingerprints=digests,
           deterministic=DETERMINISTIC,sha256={n:sha(out/n) for n in (*DETERMINISTIC,"timing.json","audit_storage.json")}))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument("--output-dir",required=True,type=Path)
    main(cli.parse_args().output_dir)
