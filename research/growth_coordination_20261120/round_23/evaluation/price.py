"""Replay a single standalone policy at a time on its scenario tape and check every original emission."""
import argparse
from collections import Counter
import gc
import gzip
import json
from pathlib import Path
from statistics import median
from time import perf_counter_ns
import tracemalloc

from worker import ARMS,NATIVE,CLOCKS,WARM,month_start,SITES,BLOCKS,Calendar,GateHead,panel,write_json,ReleaseTape,array_sha


def one(a,c,blocks,tape,expected,traced=False):
    delay=CLOCKS[c]
    ticks=Counter();peak=Counter()
    if traced:
        gc.collect();tracemalloc.start()
    def measure(op,fn,*args):
        if traced:
            tracemalloc.reset_peak();before=tracemalloc.get_traced_memory()[0]
        start=perf_counter_ns();value=fn(*args);ticks[op]+=perf_counter_ns()-start
        if traced:
            now,top=tracemalloc.get_traced_memory()
            peak["total_traced_bytes"]=max(peak["total_traced_bytes"],top)
            peak["over_entry_bytes"]=max(peak["over_entry_bytes"],top-before)
            peak["temporary_above_endpoints_bytes"]=max(peak["temporary_above_endpoints_bytes"],top-max(now,before))
        return value
    try:
        def construct():
            table=Calendar(a if a in ("month","pooled","rolling") else "base")
            h=GateHead(26,NATIVE[a],delay,WARM) if a in NATIVE and a!="base" else None
            return table,h
        table,h=measure("construct",construct)
        def issue(t,b):
            raw=table.issue(t,b)
            if h:
                v=h.issue(t,raw.auxiliary,b.bits,m=raw.marginal)
                return v.probabilities,v.a_probabilities
            return raw.probabilities,raw.marginal
        def release(t,y,terminal):
            if h:h.release(t,y,terminal=terminal)
            table.release(t,y)
        for t,b in enumerate(blocks):
            u=t-delay
            if u>=0:measure("warm_release" if u<WARM else "scored_release",release,u,tape.release(u,blocks[u]),False)
            p,m=measure("warm_issue" if t<WARM else "cut_issue" if t==WARM else "scored_issue",issue,t,b)
            assert [array_sha(p,">f8"),array_sha(m,">f8")]==expected["issued"][c][t][a],(a,c,t)
        for u in range(len(blocks)-delay,len(blocks)):measure("terminal_release",release,u,tape.release(u,blocks[u]),True)
        tape.exhausted()
    finally:
        if traced:tracemalloc.stop()
    work=expected["work"][c]
    assert json.loads(json.dumps(table.accounting()))==work["calendars"][table.mode]
    native=h.accounting() if h else {}
    if h:assert json.loads(json.dumps(native))==work["arms"][a]
    return dict(ticks),dict(peak),table.peak_bytes,native.get("peak_state_array_bytes",0),native.get("peak_group_workspace_bytes",0)


def main(site,feedback,expectations,out):
    expected=json.loads(expectations.read_bytes())
    blocks=[panel(month_start(site)+t) for t in range(BLOCKS)]
    total=sum(len(b.stamps) for b in blocks[WARM:]);later=total-len(blocks[WARM].stamps)
    rows={c:{a:dict(passes_ns=[]) for a in ARMS} for c in CLOCKS}
    for c in CLOCKS:
        for rep in range(4):
            for a in ARMS[3*rep:]+ARMS[:3*rep]:
                with gzip.open(feedback,"rt",newline="") as stream:
                    tick,trace,cal,h,scratch=one(a,c,blocks,ReleaseTape(stream,site),expected,traced=rep==3)
                entry=rows[c][a]
                if rep<3:entry["passes_ns"].append(tick)
                else:
                    times=entry["passes_ns"]
                    entry.update(trace=trace,calendar_peak_numeric_bytes=cal,head_peak_numeric_bytes=h,head_peak_group_workspace_bytes=scratch,
                      median_ns={k:median(t[k] for t in times) for k in times[0]},
                      median_scored_issue_us_per_hour=median(t["cut_issue"]+t["scored_issue"] for t in times)/(1000*total),
                      median_post_cut_issue_us_per_hour=median(t["scored_issue"] for t in times)/(1000*later),
                      median_scored_release_us_per_hour=median(t["terminal_release"]+t["scored_release"] for t in times)/(1000*total))
    write_json(out/"standalone_costs.json",dict(clocks=rows,scope="Three reordered direct calendar-plus-model replays, one independent traced pass. Original per-arm probability hashes and terminal model work verified for every issue. The calendar-only base avoids a redundant model. Time excludes reading the visible tape and checking hashes. Tracemalloc reports Python-visible per-call activity; total traced bytes include live reader and benchmark overhead."))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument("--feedback",type=Path,required=True)
    cli.add_argument("--expectations",type=Path,required=True);cli.add_argument("--output-dir",type=Path,required=True)
    cli.add_argument("--site",choices=tuple(SITES),required=True)
    args=cli.parse_args();main(args.site,args.feedback,args.expectations,args.output_dir)
