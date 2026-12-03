"""Matched block-level cost measurements for both frozen release clocks."""
from collections import Counter
import gc
import hashlib
import json
from pathlib import Path
import platform
from statistics import median
from time import perf_counter_ns
import tracemalloc

import numpy as np

from gate_head import GateHead, MODES
from a_head import lift_joint, predict_a

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
WARM, BLOCKS, WIDTH = 12, 48, 12


def fixture():
    rng=np.random.default_rng(892337)
    rows=[]
    for t in range(BLOCKS):
        n=(48,56,64)[t%3]
        x=rng.integers(0,2,size=(n,WIDTH),dtype=np.uint8)
        v=2*rng.integers(0,2,size=n)-1
        eta=.35*(2*x[:,2].astype(float)-1)+.10*v
        agg=np.exp(np.stack((np.zeros(n),.8*v,np.log(2)-.4*v),axis=1))
        agg/=agg.sum(axis=1,keepdims=True)
        s=1/(1+np.exp(-eta))
        q=np.stack((agg[:,0],agg[:,2]*s,agg[:,2]*(1-s),agg[:,1]),axis=1)
        adjust=np.where(x[:,3],1.,-1.) if t>=WARM+8 else 0.
        m=q[:,1]+q[:,3]
        ma=1/(1+np.exp(-(np.log(m)-np.log1p(-m)+adjust)))
        a=rng.random(n)<ma
        cb=np.where(a,q[:,3]/m,q[:,2]/(1-m))
        b=rng.random(n)<cb
        y=np.stack((a,b),axis=-1).astype(float)
        if t>=WARM:
            y[::4,0]=np.nan
            if t<WARM+18:y[:,1]=np.nan
        if t==WARM+10:y[:]=np.nan
        rows.append((q,x,y))
    return rows


def run(mode,delay,rows,profile=False):
    if profile:
        gc.collect()
        tracemalloc.start()
    times=Counter(); counts=Counter(); cases=Counter(); memory={}
    def call(name,n,fn,*args,**kw):
        if profile:
            tracemalloc.reset_peak()
            entry=tracemalloc.get_traced_memory()[0]
            value=fn(*args,**kw)
            end,peak=tracemalloc.get_traced_memory()
            m=memory.setdefault(name,{"peak_minus_entry_bytes":0,"peak_over_endpoints_bytes":0})
            m["peak_minus_entry_bytes"]=max(m["peak_minus_entry_bytes"],peak-entry)
            m["peak_over_endpoints_bytes"]=max(m["peak_over_endpoints_bytes"],peak-max(entry,end))
        else:
            before=perf_counter_ns()
            value=fn(*args,**kw)
            times[name]+=perf_counter_ns()-before
        counts[name]+=1; cases[name]+=n
        return value
    options={}
    h=call("construct",0,GateHead,WIDTH,mode,delay,WARM,**options)
    fingerprint=hashlib.sha256()
    for t,(q,z,y) in enumerate(rows):
        if t>=delay:
            origin=t-delay
            labels=rows[origin][2]
            call("warm_release" if origin<WARM else "scored_release",len(labels),h.release,origin,labels)
        phase="warm_issue" if t<WARM else "cut_issue" if t==WARM else "later_scored_issue"
        panel=call(phase,len(q),h.issue,t,q,z)
        fingerprint.update(np.asarray(panel.a_probabilities,dtype=">f8").tobytes())
        fingerprint.update(np.asarray(panel.probabilities,dtype=">f8").tobytes())
    for t in range(len(rows)-delay,len(rows)):
        y=rows[t][2]; call("terminal_release",len(y),h.release,t,y,terminal=True)
    if profile:
        tracemalloc.stop()
    work=h.accounting()
    return dict(forecast_sha256=fingerprint.hexdigest(),counts=dict(counts),cases=dict(cases),work=work),dict(times),memory


def sha(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()


def main():
    lock=HERE/"model_lock.json"
    assert all(sha(ROOT/path)==v for path,v in json.loads(lock.read_text())["sha256"].items())
    rows=fixture()
    keys=[(m,d) for d in (2,1) for m in MODES]
    orders=[keys[i:]+keys[:i] for i in (0,4,8)]
    out={f"{m}_{d}":dict(samples_ns=[]) for m,d in keys}
    for order in orders:
        for m,d in order:
            v,ns,_=run(m,d,rows)
            a=out[f"{m}_{d}"]
            assert v==a.setdefault("outcome",v)
            a["samples_ns"].append(ns)
    for m,d in keys:
        a=out[f"{m}_{d}"]
        v,_,mem=run(m,d,rows,profile=True)
        assert v==a["outcome"]
        a["allocation_high_water"]=mem
        a["median_us_per_call"]={k:median(s[k] for s in a["samples_ns"])/(1000*n) for k,n in v["counts"].items()}
        a["median_us_per_case"]={k:median(s[k] for s in a["samples_ns"])/(1000*n) for k,n in v["cases"].items() if n}
    kernel={}
    for label in ("a_correction","lift_joint"):
        passes=[]
        for repetition in range(3):
            before=perf_counter_ns()
            for q,x,y in rows:
                m=q[:,1]+q[:,3]
                if label=="a_correction":predict_a((1,3,(0,3),(0,7)),m,x)
                else:lift_joint(q,np.clip(m+.0125,.01,.99))
            passes.append((perf_counter_ns()-before)/len(rows)/1000)
        kernel[label]=dict(samples_us_per_panel=passes,median_us_per_panel=median(passes))
    record=dict(kernel_measures=kernel,status="PASS",fixture_seed=892337,dimensions=WIDTH,warm_blocks=WARM,scored_blocks=BLOCKS-WARM,
                block_lengths=[len(q) for q,_,_ in rows],valid=[int(np.isfinite(y).all(axis=1).sum()) for _,_,y in rows],
                clocks=[2,1],policies=MODES,orders=orders,model_lock_sha256=sha(lock),
                script_sha256=sha(Path(__file__)),python=platform.python_version(),numpy=np.__version__,
                scope="Three serial order-rotated native calls on identical precomputed inputs. Warm/scored release timing is assigned to the origin block. Terminal calls reported separately. Each duration excludes caller generation, output copying, audit and I/O. Construction includes the native tree or stump collection. The first scored issue includes warm commissioning, eligible four-release tree searches and any fixed-forecast construction. All arms receive exactly the same observed directions. Inputs include partial observations and all-missing releases. Separate tracemalloc replay measures peak traced allocations during each call relative to entry and to both endpoints. Native untraced allocations and process RSS are outside scope. Traced and untraced forecasts and native work counters match.",
                arms=out)
    (HERE/"timing.json").write_text(json.dumps(record,indent=2,allow_nan=False)+"\n")
    print("All twenty-four native arm/clock combinations reproduced across three timing passes and a separate allocation pass.")


if __name__=="__main__":
    main()
