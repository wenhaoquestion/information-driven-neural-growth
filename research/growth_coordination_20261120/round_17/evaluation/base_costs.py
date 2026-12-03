"""Benchmark each directional calendar base on its own and match every original issued probability."""
import argparse
import csv
from dataclasses import dataclass
import gc
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path
from statistics import median
from time import perf_counter_ns
import tracemalloc

import numpy as np


MODES=("base","quarter","cell144")
CLOCKS={"delayed":2,"prompt":1}
PROB={"base":"p_base","quarter":"p_quarter","cell144":"p_cell144"}


@dataclass(frozen=True)
class Block:
    index: int
    month: int
    phase: str
    cells: np.ndarray
    labels: np.ndarray
    expected: dict


def load_panels(path):
    grouped={clock:{} for clock in CLOCKS}
    with gzip.open(path,"rt",newline="") as h:
        for (clock,k),records in groupby(csv.DictReader(h),lambda r:(r["clock"],int(r["block"]))):
            if k in grouped[clock]:
                raise ValueError("non-contiguous or duplicate ledger block")
            rows=list(records)
            first=rows[0]
            year,month=map(int,first["month"].split("-"))
            phase=first["phase"]
            assert phase in ("warm","scored") and all(r["phase"]==phase and r["month"]==first["month"] for r in rows)
            cells=np.asarray([int(r["cell"]) for r in rows],dtype=np.int64)
            labels=np.asarray([-1 if r["y"]=="" else int(r["y"]) for r in rows],dtype=np.int64)
            assert np.all((cells>=0)&(cells<144)) and np.all((labels>=-1)&(labels<=1))
            if len(rows)%2:
                raise ValueError("paired month has odd direction-hour count")
            for i in range(0,len(rows),2):
                north,south=rows[i],rows[i+1]
                if ((north["direction"],south["direction"])!=("northbound","southbound") or
                    north["timestamp"]!=south["timestamp"] or cells[i]%2 or cells[i]+1!=cells[i+1]):
                    raise ValueError("direction order, timestamp or cell mismatch")
            expected={m:np.asarray([float(r[c]) for r in rows]) for m,c in PROB.items()}
            grouped[clock][k]=Block(k,year*12+month-1,phase,cells.astype(np.uint8),labels.astype(np.int8),expected)
    return {c:[g[i] for i in range(len(g))] for c,g in grouped.items()}


class SingleBase:
    def __init__(self,mode):
        self.mode=mode
        self.counts=np.zeros((144,2),dtype=np.int64)
        self.groups=(np.zeros((12 if mode=="base" else 4,144,2),dtype=np.int64) if mode!="cell144" else None)
        self.pending={}
        self.state_bytes=self.counts.nbytes+(self.groups.nbytes if self.groups is not None else 0)
        self.pending_bytes=0
        self.peak_bytes=self.state_bytes

    def issue(self,k,month,cells):
        n,s=self.counts.T
        p=(s+.5)/(n+1)
        group=None
        if self.groups is not None:
            group=month%12 if self.mode=="base" else (month%12)//3
            n,s=self.groups[group].T
            p=(s+32*p)/(n+32)
        result=p[cells]
        # Store only the byte-sized cell assignment to align later labels to counts.
        saved=cells.copy()
        self.pending[k]=(group,saved)
        self.pending_bytes+=saved.nbytes
        self.peak_bytes=max(self.peak_bytes,self.state_bytes+self.pending_bytes)
        return result

    def release(self,k,labels):
        group,cells=self.pending[k]
        if len(labels)!=len(cells) or np.any((labels < -1)|(labels > 1)):
            raise ValueError("invalid base release")
        valid=labels>=0
        cells=cells[valid]
        y=labels[valid]
        counts=(self.counts,) if self.groups is None else (self.counts,self.groups[group])
        for arr in counts:
            np.add.at(arr[:,0],cells,1)
            np.add.at(arr[:,1],cells,y)
        self.pending_bytes-=self.pending.pop(k)[1].nbytes


def replay(mode,delay,blocks,*,trace=False):
    if trace:
        gc.collect()
        tracemalloc.start()
    try:
        begin=perf_counter_ns()
        head=SingleBase(mode)
        times={"construction":perf_counter_ns()-begin}
        launch_peak=head.peak_bytes
        ledger_hash=hashlib.sha256()
        work={phase:dict(issues=0,issued_rows=0,releases=0,released_rows=0,valid_labels=0,positives=0,
                         count_additions=0,cell_probability_evaluations=0,smoothed_probability_evaluations=0,
                         cell_id_bytes_written=0,cell_id_bytes_read=0,issued_probability_bytes=0)
              for phase in ("warm","scored","terminal")}
        peak_traced_native=0
        peak_scratch_native=0
        def clocked(tag,function,*args):
            nonlocal peak_traced_native,peak_scratch_native
            if trace:
                tracemalloc.reset_peak()
                before=tracemalloc.get_traced_memory()[0]
            start=perf_counter_ns()
            result=function(*args)
            times[tag]=times.get(tag,0)+perf_counter_ns()-start
            if trace:
                after,peak=tracemalloc.get_traced_memory()
                peak_traced_native=max(peak_traced_native,peak-before)
                peak_scratch_native=max(peak_scratch_native,peak-max(before,after))
            return result
        def release(b,phase):
            clocked(phase+"_release",head.release,b.index,b.labels)
            v=work[phase]
            valid=int(np.count_nonzero(b.labels>=0))
            v["releases"]+=1
            v["released_rows"]+=len(b.labels)
            v["valid_labels"]+=valid
            v["positives"]+=int(np.count_nonzero(b.labels==1))
            v["count_additions"]+=(2 if mode=="cell144" else 4)*valid
            v["cell_id_bytes_read"]+=len(b.labels)

        for i,b in enumerate(blocks):
            if i>=delay:
                past=blocks[i-delay]
                release(past,past.phase)
            result=clocked(b.phase+"_issue",head.issue,b.index,b.month,b.cells)
            if result.dtype!=np.float64 or not np.array_equal(result,b.expected[mode]):
                raise ValueError(f"{mode}: mismatch on block {i} at delay {delay}")
            ledger_hash.update(result.astype(">f8").tobytes())
            v=work[b.phase]
            v["issues"]+=1
            v["issued_rows"]+=len(result)
            v["issued_probability_bytes"]+=result.nbytes
            v["cell_id_bytes_written"]+=len(result)
            v["cell_probability_evaluations"]+=144
            v["smoothed_probability_evaluations"]+=144*int(mode!="cell144")
            if b.phase=="warm":
                launch_peak=head.peak_bytes
            del result
        held=head.state_bytes+head.pending_bytes
        for k in sorted(head.pending):
            release(blocks[k],"terminal")
        assert not head.pending and head.pending_bytes==0
    finally:
        if trace:
            tracemalloc.stop()
    counts=dict(state_count_array_bytes=head.state_bytes,peak_warm_retained_numeric_bytes=launch_peak,
                peak_total_retained_numeric_bytes=head.peak_bytes,before_terminal_retained_numeric_bytes=held,
                after_terminal_retained_numeric_bytes=head.state_bytes,issued_sha256_be_f64=ledger_hash.hexdigest(),
                warm=work["warm"],scored=work["scored"],terminal=work["terminal"])
    allocation=dict(largest_native_call_traced_peak_above_entry_bytes=peak_traced_native,
                    largest_native_call_temporary_above_both_endpoints_bytes=peak_scratch_native)
    return counts,times,allocation


def run(grouped):
    out={}
    for clock,delay in CLOCKS.items():
        blocks=grouped[clock]
        assert blocks and all(i==b.index and b.month==blocks[0].month+i for i,b in enumerate(blocks))
        phases=[b.phase for b in blocks]
        assert phases==sorted(phases, key=("warm","scored").index) and set(phases)=={"warm","scored"}
        rows={}
        for rep in range(3):
            for m in MODES[rep:]+MODES[:rep]:
                counts,t,_=replay(m,delay,blocks)
                if rep==0:
                    rows[m]={"work":counts,"timing_pass_ns":[]}
                elif counts!=rows[m]["work"]:
                    raise ValueError("standalone base numerical state or forecast mismatch")
                rows[m]["timing_pass_ns"].append(t)
        for m,data in rows.items():
            counts,_,alloc=replay(m,delay,blocks,trace=True)
            assert counts==data["work"]
            data["traced_allocation"]=alloc
            times=data["timing_pass_ns"]
            data["median_ns"]={k:median(t.get(k,0) for t in times) for k in times[0]}
            data["median_warm_s"]=median((t["construction"]+t.get("warm_issue",0)+t.get("warm_release",0))/1e9 for t in times)
            data["median_scored_issue_us_per_direction_hour"]=median(t.get("scored_issue",0) for t in times)/(1000*counts["scored"]["issued_rows"])
            total_rows=counts["scored"]["released_rows"]+counts["terminal"]["released_rows"]
            data["median_scored_release_us_per_direction_hour_including_terminal"]=median(
                t.get("scored_release",0)+t.get("terminal_release",0) for t in times)/(1000*total_rows)
        out[clock]=rows
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory",type=Path,default=Path(__file__).resolve().parent)
    args=parser.parse_args()
    path=args.directory/"panels.csv.gz"
    result=dict(ledger_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                base_costs_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                timing_passes=3,traced_passes=1,
                scope="Separate numeric issue/release operations for each base on the original paired northbound/southbound cells. All per-case times use intended direction-hours. Each label mask is applied separately by direction on the same release. All returned vectors match official values exactly. Work groups release by origin phase and separates terminal settlements. Warm time includes late-arriving warm labels. Native state retains outstanding per-hour cell IDs. Ledger, string parsing, calendar discovery, output inspection and metric collection are outside timed calls. Traced peak is per native call, not RSS.",
                clocks=run(load_panels(path)))
    (args.directory/"base_costs.json").write_text(json.dumps(result,allow_nan=False,indent=2)+"\n")


if __name__=="__main__":
    main()
