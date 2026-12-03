"""Measure complete public deployments including their own calendar, and verify each original forecast."""
import argparse
from collections import Counter
import csv
import gc
import gzip
from itertools import groupby
from pathlib import Path
from statistics import median
from time import perf_counter_ns
import tracemalloc

import numpy as np
from run import ARMS,NATIVE,CLOCKS,WARM,FIRST,Calendar,JointTreeHead,STATES,panel,write_json,sha

def inputs(path):
    data={c:[] for c in CLOCKS}
    grid={}
    with gzip.open(path/"panels.csv.gz","rt",newline="") as f:
        for (c,t),g in groupby(csv.DictReader(f),lambda r:(r["clock"],int(r["block"]))):
            rows=list(g)
            if t not in grid:grid[t]=panel(FIRST+t)
            b=grid[t]
            assert len(rows)==len(b.stamps) and t==len(data[c])
            ye=np.array([[int(r[k]) if r[k] else -1 for k in ("y_north","y_south")] for r in rows],np.int8)
            prob={a:np.array([[float(r[f"p_{a}_{s}"]) for s in STATES] for r in rows]) for a in ARMS}
            data[c].append((b,ye,prob))
    return data


def one(a,c,blocks,traced=False):
    delay=CLOCKS[c]
    ticks=Counter()
    peak=Counter()
    if traced:
        gc.collect();tracemalloc.start()
    def measure(op,fn,*args,**kwargs):
        if traced:
            tracemalloc.reset_peak();before=tracemalloc.get_traced_memory()[0]
        tic=perf_counter_ns();value=fn(*args,**kwargs);ticks[op]+=perf_counter_ns()-tic
        if traced:
            now,top=tracemalloc.get_traced_memory()
            peak["total_traced_bytes"]=max(peak["total_traced_bytes"],top)
            peak["over_entry_bytes"]=max(peak["over_entry_bytes"],top-before)
            peak["temporary_above_endpoints_bytes"]=max(peak["temporary_above_endpoints_bytes"],top-max(now,before))
        return value
    try:
        has_head=a in NATIVE and a!="base"
        def construct():
            tables=Calendar(a if a in ("month","pooled","product") else "base")
            head=JointTreeHead(26,NATIVE[a],delay,WARM) if has_head else None
            return tables,head
        calendar,head=measure("construct",construct)
        def issue(t,b):
            q=calendar.issue(t,b)
            return head.issue(t,q,b.bits).probabilities if has_head else q
        def release(t,y,tail):
            if has_head:head.release(t,y,terminal=tail)
            calendar.release(t,y)
        for t,(b,y,forecasts) in enumerate(blocks):
            u=t-delay
            if u>=0:measure("warm_release" if u<WARM else "scored_release",release,u,blocks[u][1],False)
            op="warm_issue" if t<WARM else "cut_issue" if t==WARM else "scored_issue"
            actual=measure(op,issue,t,b)
            assert np.array_equal(actual,forecasts[a]),(c,t,a)
        for u in range(len(blocks)-delay,len(blocks)):measure("terminal_release",release,u,blocks[u][1],True)
    finally:
        if traced:tracemalloc.stop()
    return dict(ticks),dict(peak),calendar.accounting(),head.accounting() if head else None


def main(path):
    import json,platform
    data=inputs(path);work=json.loads((path/"work.json").read_bytes())["clocks"]
    rows={}
    for c,blocks in data.items():
        rows[c]={a:dict(passes_ns=[]) for a in ARMS}
        total=sum(len(y) for b,y,p in blocks[WARM:]);after=sum(len(y) for b,y,p in blocks[WARM+1:])
        for i in range(3):
            for a in ARMS[4*i:]+ARMS[:4*i]:
                times,_,cal,h=one(a,c,blocks)
                expected=work[c]["after_terminal"]
                assert cal==expected["calendars"][a if a in ("month","pooled","product") else "base"]
                if h:assert json.loads(json.dumps(h))==expected["arms"][a]
                rows[c][a]["passes_ns"].append(times)
        for a,rec in rows[c].items():
            _,p,cal,h=one(a,c,blocks,True)
            sample=rec["passes_ns"]
            rec.update(trace=p,calendar_peak_numeric_bytes=cal["peak_numeric_bytes"],
                       median_ns={k:median(v[k] for v in sample) for k in sample[0]},
                       median_scored_issue_us_per_hour=median(v["cut_issue"]+v["scored_issue"] for v in sample)/(1000*total),
                       median_post_cut_issue_us_per_hour=median(v["scored_issue"] for v in sample)/(1000*after),
                       median_scored_release_us_per_hour=median(v["scored_release"]+v["terminal_release"] for v in sample)/(1000*total))
    write_json(path/"standalone_costs.json",dict(clocks=rows,panels_sha256=sha(path/"panels.csv.gz"),python=platform.python_version(),numpy=np.__version__,
              scope="Three reordered raw calendar-plus-head replays and one separate traced replay per operational policy and clock on the original labels and cases. All emitted probabilities and final work match the original run. Direct quarterly base needs only the calendar. Construct/issue/release timings include the relevant calendar operations. Scored issue includes warm commissioning. Post-cut excludes the first scored month. Traces cover Python-visible allocations including NumPy arrays reported to tracemalloc. Separate counters record numeric state, grouped and dense-equivalent work. Data discovery, archives, scoring and schedule costs are external."))

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument("--directory",type=Path,default=Path(__file__).resolve().parent)
    main(cli.parse_args().directory)
