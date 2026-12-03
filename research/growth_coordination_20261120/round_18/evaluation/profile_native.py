"""Measure traced state on isolated Thomas Street directional arm replays and match the timed run's issues and work."""
import argparse
import csv
from dataclasses import dataclass
import gc
import gzip
from itertools import groupby
import json
from pathlib import Path
import tracemalloc

import numpy as np

from contract import WRAPPERS, head_factory, wrapper_factory
from run import CLOCKS, FIRST, GATED, NATIVE, PAIRS, TRIPLES, WARM, calendar_panel, sha, write_json


@dataclass(frozen=True)
class Issued:
    q: np.ndarray
    z: np.ndarray
    y: np.ndarray
    probabilities: dict
    shadows: dict
    weights: np.ndarray | None


def inputs(directory):
    records = {clock: [] for clock in CLOCKS}
    sign_cache = {}
    bank={}
    with gzip.open(directory/"bank_weights.csv.gz","rt",newline="") as stream:
        for key, group in groupby(csv.DictReader(stream), lambda r:(r["clock"],int(r["block"]))):
            bank[key]=np.asarray([float(r["weight"]) for r in group])
    with gzip.open(directory/"panels.csv.gz", "rt", newline="") as f:
        groups = groupby(csv.DictReader(f), lambda r: (r["clock"], int(r["block"])))
        for (clock,t), gen in groups:
            rows = list(gen)
            if t!=len(records[clock]):
                raise ValueError("out-of-order ledger")
            if t not in sign_cache:
                panel=calendar_panel(FIRST+t)
                assert [row["timestamp"] for row in rows] == [s.isoformat() for s in panel.stamps]
                assert [row["direction"] for row in rows]==list(panel.directions)
                sign_cache[t]=2*panel.bits-1
            p={a:np.asarray([float(row["p_"+a]) for row in rows]) for a in (*NATIVE,*WRAPPERS)}
            y=np.asarray([int(row["y"]) if row["y"] else -1 for row in rows],dtype=np.int8)
            shadows={a:None if not rows[0]["shadow_"+a] else np.asarray([float(row["shadow_"+a]) for row in rows])
                     for a in GATED}
            for arm,values in shadows.items():
                if values is not None:
                    assert np.array_equal(p[arm],np.asarray([float(r["shadow_inc_"+arm]) for r in rows]))
            records[clock].append(Issued(p["base"],sign_cache[t],y,p,shadows,bank.get((clock,t))))
    return records


def profile(mode, delay, blocks, expected):
    gc.collect()
    traces={}
    tracemalloc.start()
    def traced(op, fn, *args, **kwargs):
        tracemalloc.reset_peak()
        entering=tracemalloc.get_traced_memory()[0]
        value=fn(*args,**kwargs)
        end,peak=tracemalloc.get_traced_memory()
        rec=traces.setdefault(op,dict(calls=0,peak_above_entry=0,peak_above_both_endpoints=0,
                                      peak_total_traced=0))
        rec["calls"]+=1
        rec["peak_above_entry"]=max(rec["peak_above_entry"],peak-entering)
        rec["peak_above_both_endpoints"]=max(rec["peak_above_both_endpoints"],peak-max(entering,end))
        rec["peak_total_traced"]=max(rec["peak_total_traced"],peak)
        return value
    try:
        head=(traced("constructor",wrapper_factory,mode,delay,WARM) if mode in WRAPPERS else
              traced("constructor",head_factory,mode,delay,WARM,PAIRS,TRIPLES))
        for t,b in enumerate(blocks):
            origin=t-delay
            if origin>=0:
                traced("warm_release" if origin<WARM else "scored_release",head.release,origin,blocks[origin].y)
            op="warm_issue" if t<WARM else "cut_issue" if t==WARM else "scored_issue"
            issued=(traced(op,head.issue,t,b.probabilities["reference"],b.probabilities["proposal"]) if mode in WRAPPERS
                    else traced(op,head.issue,t,b.q,b.z))
            assert np.array_equal(b.probabilities[mode],issued.probabilities)
            if mode=="bank":
                assert np.array_equal(b.weights,issued.bank_weights)
            if mode in GATED:
                s=b.shadows[mode]
                assert (s is None)==(issued.shadow_probabilities is None)
                if s is not None:
                    assert np.array_equal(s,issued.shadow_probabilities)
            del issued
        for t in range(len(blocks)-delay,len(blocks)):
            traced("terminal_release",head.release,t,blocks[t].y,terminal=True)
        assert json.loads(json.dumps(head.accounting()))==expected
    finally:
        tracemalloc.stop()
    return traces


def main(directory):
    records=inputs(directory)
    original=json.loads((directory/"work.json").read_bytes())
    traces={}
    for clock,delay in CLOCKS.items():
        traces[clock]={}
        for mode in (*NATIVE,*WRAPPERS):
            expected=original["clocks"][clock]["after_terminal"]["arms"][mode]
            traces[clock][mode]=profile(mode,delay,records[clock],expected)
    write_json(directory/"allocations.json",dict(
        scope="One separate replay per native head and clock with preconstructed inputs. Traced peaks record Python allocator activity (including NumPy allocations visible to tracemalloc; wrapper traces consume the original shared two-ingredient forecasts). Total traced peaks include the model and the small measurement wrapper. Input preparation, untraced native allocations, process RSS and disk are outside scope. Equality tests check every forecast, prospective challenger vector bank weight and native work counter.",
        panel_sha256=sha(directory/"panels.csv.gz"),work_sha256=sha(directory/"work.json"),
        script_sha256=sha(Path(__file__)),clock_mode_operations=traces))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",required=True,type=Path)
    main(p.parse_args().directory)
