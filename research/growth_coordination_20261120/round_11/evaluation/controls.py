"""Three native historical controls, fitted anew on the supplied six-year chronology."""
from collections import Counter
import hashlib
import importlib.util
import math
from pathlib import Path
from statistics import median
import struct
from time import perf_counter_ns

import numpy as np


HERE=Path(__file__).resolve().parent
PATH=HERE.parents[1]/"round_10/evaluation/controls.py"
SPEC=importlib.util.spec_from_file_location("r10_native_control_factory",PATH)
previous=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(previous)
FTRL,ADD,FULL=previous.FTRL,previous.ADD,previous.FULL
ARMS=(FTRL,ADD,FULL)


def warm_router(reference,warm):
    """Time the shared calibration tree fit separately and prove its state is identical."""
    start=perf_counter_ns()
    tree=type(reference)(reference.j,cap=reference.cap,alpha=reference.alpha)
    times=Counter(construction_ns=perf_counter_ns()-start)
    search_rows=offset_reductions=0
    for _,base,bits,y in warm:
        start=perf_counter_ns()
        _,node=tree.forecast(base,bits)
        times["forecast_ns"]+=perf_counter_ns()-start
        leaf=tree.nodes[node]
        searching=len(tree.events)+1<tree.cap
        start=perf_counter_ns()
        tree.update(base,bits,y,node)
        times["update_ns"]+=perf_counter_ns()-start
        if searching:
            search_rows+=1
            offset_reductions+=int((leaf.branch_counts.min(axis=1)>=16).any())
    if tree.events!=reference.events or len(tree.nodes)!=len(reference.nodes):
        raise ValueError("warm router split history differs from the supplied tree")
    arrays=tree.arange.nbytes
    for node,expected in zip(tree.nodes,reference.nodes,strict=True):
        if isinstance(node,tuple):
            if node!=expected:
                raise ValueError("warm split mismatch")
        else:
            if isinstance(expected,tuple) or (node.depth,node.visits)!=(expected.depth,expected.visits):
                raise ValueError("warm leaf clock mismatch")
            for field in ("weights","searches","branch_counts","null_grid"):
                value=getattr(node,field)
                if not np.array_equal(value,getattr(expected,field)):
                    raise ValueError("warm numerical state mismatch")
                arrays+=value.nbytes
    receipt=dict(forecasts=len(warm),updates=len(warm),candidate_search_rows=search_rows,
                 candidate_side_updates=tree.j*search_rows,candidate_reductions=tree.j*offset_reductions,
                 fine_grid_point_updates=33*search_rows,retained_numeric_bytes=arrays,
                 warm_routes=1+len(tree.events))
    return tree,receipt,dict(times)


def actual_tags(warm,cases,tags):
    from itertools import chain
    out=[]
    for row,source in zip(chain(warm,cases),tags,strict=True):
        bits=row[2]
        keys=tuple(map(tuple,source))
        if keys!=previous.ftrl_tags(bits):
            raise ValueError("source FTRL keys disagree with registered predicates")
        out.append(keys)
    return out


def fit_ftrl(warm,keys,kind):
    start=perf_counter_ns()
    ftrl=kind()
    times=Counter(construction_ns=perf_counter_ns()-start)
    for (_,base,_,y),tag in zip(warm,keys):
        start=perf_counter_ns()
        p=ftrl.forecast(tag)
        times["warm_forecast_ns"]+=perf_counter_ns()-start
        if p!=base:
            raise ValueError("warm FTRL base differs from independent chronological refit")
        start=perf_counter_ns()
        ftrl.update(tag,p,y)
        times["warm_update_ns"]+=perf_counter_ns()-start
    times["commission_ns"]=times["construction_ns"]+times["warm_forecast_ns"]+times["warm_update_ns"]
    return ftrl,times


def controls(tree,warm,cases,*,tags):
    """Return row-aligned predictions, deterministic costs, and measured native timings.

    Warm rows are (route, base, bits, label). Scored rows are
    (timestamp, base, bits, label, route, one-based local visit).
    Source tags contain the eight FTRL keys per row in warm-then-scored order.
    """
    if not cases:
        raise ValueError("the control replay needs a nonempty deployment")
    Ftrl,_,make_baseline,_=previous.implementations()
    keys=actual_tags(warm,cases,tags)
    triples=[(base,bits,y) for _,base,bits,y in warm]
    issued=[]
    passes=[]
    reference=None
    for rep in range(3):
        order=ARMS[rep:]+ARMS[:rep]
        fitted,router_work,router_ns=warm_router(tree,warm)
        models={}
        costs={}
        for a in order:
            if a==FTRL:
                models[a],costs[a]=fit_ftrl(warm,keys,Ftrl)
            else:
                start=perf_counter_ns()
                models[a]=make_baseline("full_share" if a==FULL else "additive",fitted,triples)
                elapsed=perf_counter_ns()-start
                costs[a]=Counter(commission_ns=elapsed,construction_ns=elapsed)
        initial={FTRL:previous._ftrl_work(models[FTRL],0),ADD:models[ADD].accounting({}),FULL:models[FULL].accounting({})}
        warm_ftrl=previous._ftrl_work(models[FTRL],len(warm))
        visits=Counter()
        for i,(_,base,bits,y,r,local) in enumerate(cases):
            visits[r]+=1
            if visits[r]!=local:
                raise ValueError("scored route clock mismatch")
            tag=keys[len(warm)+i]
            pred={}
            tickets={}
            for a in order:
                model=models[a]
                if a==FTRL:
                    start=perf_counter_ns()
                    p=model.forecast(tag)
                    costs[a]["forecast_ns"]+=perf_counter_ns()-start
                    if p!=base:
                        raise ValueError("scored FTRL base differs from independent chronological refit")
                else:
                    start=perf_counter_ns()
                    p,ticket=model.forecast(base,bits)
                    costs[a]["forecast_ns"]+=perf_counter_ns()-start
                    if (ticket.route if a==ADD else ticket[0])!=r:
                        raise ValueError("routed prediction disagrees with the frozen partition")
                    tickets[a]=ticket
                if not 0<p<1:
                    raise ValueError("non-interior historical forecast")
                pred[a]=float(p)
            if rep==0:
                issued.append({a:pred[a] for a in ARMS})
            elif pred!=issued[i]:
                raise ValueError("forecast differed between native timing passes")
            for a in order:
                model=models[a]
                if a==FTRL:
                    start=perf_counter_ns()
                    model.update(tag,pred[FTRL],y)
                elif a==FULL:
                    start=perf_counter_ns()
                    model.native_update(base,y,tickets[a])
                else:
                    start=perf_counter_ns()
                    model.update(base,bits,y,tickets[a])
                costs[a]["update_ns"]+=perf_counter_ns()-start
        final={FTRL:previous._ftrl_work(models[FTRL],len(cases)),
               ADD:models[ADD].accounting(visits),FULL:models[FULL].accounting(visits)}
        if models[FTRL].work!=8*(len(warm)+len(cases)):
            raise ValueError("FTRL work mismatch")
        observed=dict(initial=initial,final=final,warm={FTRL:warm_ftrl,ADD:initial[ADD]["commission"],
                      FULL:initial[FULL]["commission"]},shared_warm_router=router_work)
        if rep and reference!=observed:
            raise ValueError("accounting differed between native timing passes")
        reference=observed
        router_total=sum(router_ns.values())
        ftrl_total=costs[FTRL]["commission_ns"]
        for a in ARMS:
            costs[a]["standalone_warm_ns"]=costs[a]["commission_ns"]+(0 if a==FTRL else router_total+ftrl_total)
        passes.append(dict(order=list(order),operation_ns={a:dict(c) for a,c in costs.items()},shared_router_ns=router_ns))
    hashes={}
    losses={}
    summary={}
    n=len(cases)
    for a in ARMS:
        h=hashlib.sha256()
        for row in issued:
            h.update(struct.pack(">d",row[a]))
        hashes[a]=h.hexdigest()
        losses[a]=math.fsum(-math.log(row[a]) if case[3] else -math.log1p(-row[a])
                            for row,case in zip(issued,cases,strict=True))
        times=[p["operation_ns"][a] for p in passes]
        samples={"commission_s":[v["commission_ns"]/1e9 for v in times],
                 "standalone_warm_s":[v["standalone_warm_ns"]/1e9 for v in times]}
        for phase in ("forecast","update","total"):
            samples[phase+"_us"]=[(v["forecast_ns"]+v["update_ns"] if phase=="total" else v[phase+"_ns"])/(1000*n) for v in times]
        summary[a]={k:dict(median=median(v),range=[min(v),max(v)]) for k,v in samples.items()}
    receipt=dict(n=n,warm_n=len(warm),arm_order=list(ARMS),identical_passes=3,
                 issued_sha256_be_float64=hashes,loss_nats=losses,**reference,
                 scope="Native head timing excludes source/ledger/accounting. Routed head commission uses fresh calibrated warm tree and pre-label FTRL history. Standalone warm seconds add that same pass's independently timed router and FTRL fits to incremental head commission. Router and FTRL can be shared when policies run together. Routed deployment timings consume precomputed FTRL bases.")
    return issued,receipt,dict(summary=summary,passes=passes)
