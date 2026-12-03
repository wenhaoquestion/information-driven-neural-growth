"""Replay the same unregistered two-route benchmark in rotated native call order."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import gc
import json
import math
from pathlib import Path
import platform
import random
from statistics import median
from time import perf_counter_ns
import tracemalloc

import numpy as np

from birth_head import commission

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ARMS = ("selected","blind","explicit","rank1","rank2","cut","exact","linear","full_scaled","base")
GATED = ("selected","blind","explicit")
WITH_DICT = (*GATED,"cut","exact")
WIDTH, WARM, N = 12,384,2048


def digest(f):
    return sha256(f.read_bytes()).hexdigest()


def fixture():
    rng = random.Random(894703)
    allowed = {r:list(combinations(range(WIDTH),2)) for r in (0,1)}
    rows=[]
    for step in range(WARM+N):
        route=step%2
        z=np.array([2*rng.getrandbits(1)-1 for _ in range(WIDTH)],dtype=np.int8)
        offset=.4*(2*rng.getrandbits(1)-1)
        eta=offset+.65*z[3]+1.2*z[4]*z[7]
        if step>=WARM+320 and route==0:
            eta-=2.8*z[5]*z[8]
        rows.append((route,1/(1+math.exp(-offset)),(z+1)//2,int(rng.random()<1/(1+math.exp(-eta)))))
    return allowed,rows[:WARM],rows[WARM:]


def replay(arm, warm, rows, allowed, *, memory=False):
    if memory:
        gc.collect()
        tracemalloc.start()
    def before():
        if memory:
            tracemalloc.reset_peak()
            live=tracemalloc.get_traced_memory()[0]
            return live
        return perf_counter_ns()
    maxima={}
    def after(start,name):
        if memory:
            end,peak=tracemalloc.get_traced_memory()
            m=maxima.setdefault(name,dict(calls=0,peak_over_endpoints=0,peak_minus_entry=0))
            m['calls']+=1
            m['peak_over_endpoints']=max(m['peak_over_endpoints'],peak-max(end,start))
            m['peak_minus_entry']=max(m['peak_minus_entry'],peak-start)
            return 0
        return perf_counter_ns()-start
    t=before()
    head=commission(WIDTH,(0,1),warm,arm,allowed_pairs=allowed if arm in WITH_DICT else None) if arm!="base" else None
    commissioning=after(t,"commission") if head is not None else 0
    probabilities=np.empty(N)
    duration=Counter()
    phase_counts=Counter()
    births={}
    for n,(r,q,x,y) in enumerate(rows):
        phase="after_birth" if r in births else "before_or_at_birth"
        t=before()
        if head is None:
            p=q
        else:
            p,ticket=head.forecast(r,q,x)
        d=after(t,"forecast")
        duration["forecast"]+=d
        if arm in GATED:
            duration["forecast_"+phase]+=d
        probabilities[n]=p
        if head is None:
            continue
        t=before()
        head.update(r,q,x,y,ticket)
        # Stop the timing window before inspecting outcome metadata.
        d=after(t,"update")
        duration["update"]+=d
        if arm in GATED:
            duration["update_"+phase]+=d
            phase_counts[phase]+=1
            event=head.last_birth
            if event is not None and event['step']==n+1:
                births[r]=event.copy()
    if memory:
        tracemalloc.stop()
    work=head.accounting() if head is not None else {"issued_predictions":N,"supplied_probability_reads":N}
    identity=dict(predictions_sha256=sha256(probabilities.astype(">f8").tobytes()).hexdigest(),
                  work=work,births=births,phase_counts=dict(phase_counts))
    times=dict(commission_ms=commissioning/1e6,forecast_us=duration["forecast"]/(N*1000),update_us=duration["update"]/(N*1000))
    for phase,count in phase_counts.items():
        for key in ("forecast","update"):
            times[key+"_"+phase+"_us"]=duration[key+"_"+phase]/(1000*count)
    return identity,times,maxima


def main():
    lock=HERE/"model_lock.json"
    pinned=json.loads(lock.read_text())["sha256"]
    assert all(digest(ROOT/name)==v for name,v in pinned.items())
    allowed,warm,rows=fixture()
    orders=[ARMS[i:]+ARMS[:i] for i in (0,3,6)]
    identities,samples,memory={},{m:[] for m in ARMS},{}
    for order in orders:
        for m in order:
            ident,times,_=replay(m,warm,rows,allowed)
            assert ident==identities.setdefault(m,ident)
            samples[m].append(times)
    for m in ARMS:
        ident,_,memory[m]=replay(m,warm,rows,allowed,memory=True)
        assert ident==identities[m]
    ev=[[(r,b["step"],b["pair"]) for r,b in identities[m]["births"].items()] for m in GATED]
    assert ev[0] and ev[0]==ev[1]==ev[2]
    report=dict(status="PASS",fixture_seed=894703,width=WIDTH,warm_rows=WARM,rows=N,routes=[0,1],
        allowed_counts={r:len(a) for r,a in allowed.items()},scope="Three serial rotated repetitions on precomputed data. Public call elapsed times include validation, creating tickets, native counters and clocks. External event logging, generating inputs and archiving histories are excluded. Separate tracemalloc pass reports traced allocations, including Python-traced array allocations, per call in bytes, excluding pre-built inputs, native untraced memory and process RSS. Under tracemalloc the forecast and update outputs are checked against all three normal repetitions. Phase summaries use each route's own gate. Closing labels belong to the pre-birth phase.",
        orders=orders,python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),
        model_lock_sha256=digest(lock),timing_source_sha256=digest(Path(__file__)),outcomes=identities,
        timing_samples=samples,median={m:{k:median(t[k] for t in a) for k in a[0]} for m,a in samples.items()},
        traced_allocations_bytes=memory)
    (HERE/"timing.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print("Checked all 10 native paths across timing rotations and separate memory tracing.")


if __name__=="__main__":
    main()
