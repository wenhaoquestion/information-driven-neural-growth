"""Profile matched reached-candidate quotas and persistent numeric storage.

Reuse the full I-94 training history, then time the first 4,096 deployment
examples. Timings are diagnostic and independent of published loss rankings.
"""
import hashlib
import json
from pathlib import Path
import platform
import statistics
import sys
import time
from types import FunctionType, ModuleType

import numpy as np

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
PROJECT = ROUND.parent
sys.path[:0] = [str(ROUND/"prototype"),str(ROUND/"evaluation"),str(PROJECT/"round_03/checks")]
from prior_deployments import CalibratedGrowth, FEATURE_NAMES, OnlineLogistic, traffic_rows

WINDOW = 4096
MODES = ("adaptive", "growth", "fixed", "full", "original_full")
ROTATIONS = tuple(MODES[k:]+MODES[:k] for k in range(len(MODES)))


def arrays(obj):
    """Every distinct reachable NumPy backing allocation. Skip class/module globals."""
    seen, found = set(), {}
    def visit(x):
        if id(x) in seen:
            return
        seen.add(id(x))
        if isinstance(x, np.ndarray):
            while isinstance(x.base, np.ndarray):
                x = x.base
            found[id(x)] = x.nbytes
        elif isinstance(x, dict):
            for item in x.values():
                visit(item)
        elif isinstance(x, (list,tuple,set)):
            for item in x:
                visit(item)
        elif not isinstance(x,(type,FunctionType,ModuleType)):
            if hasattr(x,"__dict__"):
                visit(vars(x))
            for cls in type(x).__mro__:
                slots=cls.__dict__.get("__slots__", ())
                for field in ((slots,) if isinstance(slots,str) else slots):
                    if field not in ("__dict__","__weakref__") and hasattr(x,field):
                        visit(getattr(x,field))
    visit(obj)
    return found


def data():
    warm=CalibratedGrowth(len(FEATURE_NAMES))
    ftrl=OnlineLogistic()
    sample=[]
    warm_count=warm_work=0
    for stamp,tags,bits,y,deployed in traffic_rows():
        p=ftrl.forecast(tags)
        if deployed:
            sample.append((p,bits,y))
        else:
            _,node=warm.forecast(p,bits)
            warm_work+=warm.j * int(len(warm.events)+1<warm.cap)
            warm.update(p,bits,y,node)
            warm_count+=1
        ftrl.update(tags,p,y)
        if len(sample)==WINDOW:
            break
    return warm,sample,dict(hours=warm_count,candidate_side_updates=warm_work,
                            live_leaves=len(warm.events)+1,
                            bytes_in_warm_tree_arrays=sum(arrays(warm).values()))


def timed(mode, warm, sample):
    from cost_bank import CostBank
    from fixed_bank import FixedBank
    from grow_bank import GrowBank

    start=time.perf_counter_ns()
    raw = mode == "original_full"
    if raw:
        bank=FixedBank(warm)
    elif mode=="growth":
        bank=GrowBank(warm,budget=4)
    else:
        bank=CostBank(warm,mode=mode,budget=4)
    commission=time.perf_counter_ns()-start
    at_cut=arrays(bank)
    warm_ids=set(arrays(warm))
    forecast_time=update_time=0
    ticket_payload=None
    ticket_candidates=0
    predictions=np.empty(len(sample))
    for i,(q,bits,y) in enumerate(sample):
        start=time.perf_counter_ns()
        p,ticket=bank.forecast(q,bits)
        split=time.perf_counter_ns()
        if ticket_payload is None:
            reached=arrays(ticket)
            ticket_payload=sum(n for k,n in reached.items() if k not in at_cut)
            # Inspecting the ticket is outside the update timer.
            upd_start=time.perf_counter_ns()
        else:
            upd_start=split
        if raw:
            bank.update(q,y,ticket)
        else:
            bank.update(q,bits,y,ticket)
        done=time.perf_counter_ns()
        predictions[i]=p
        components=ticket[2] if raw else ticket.components
        ticket_candidates+=components.size-1
        forecast_time+=split-start
        update_time+=done-upd_start
    report=bank.accounting() if not raw else {}
    end=arrays(bank)
    return dict(ticket_candidate_components=ticket_candidates, commission_us=commission/1e3, forecast_us=forecast_time/1e3/len(sample),
                update_us=update_time/1e3/len(sample), total_us=(forecast_time+update_time)/1e3/len(sample),
                at_cut_numpy_bytes=sum(at_cut.values()), final_numpy_bytes=sum(end.values()),
                forecast_sha256=hashlib.sha256(predictions.astype("<f8").tobytes()).hexdigest(),
                final_bytes_shared_with_warm=sum(n for k,n in end.items() if k in warm_ids),
                first_ticket_additional_numpy_bytes=ticket_payload, reported=report)


def profile():
    warm,sample,common=data()
    warm_total=common["candidate_side_updates"]
    result={}
    for order in ROTATIONS:
        for mode in order:
            result.setdefault(mode,[]).append(timed(mode,warm,sample))
    summary={}
    count=len(sample)
    for mode, records in result.items():
        r=records[0]
        c=r["reported"]
        budget=warm.j if mode in ("full","original_full") else 4
        if mode!="original_full":
            assert c["candidate_forecasts"]==c["candidate_updates"]==count*budget
            assert c["proposal_forecasts"]==c["proposal_updates"]
            if mode!="growth":
                assert c["proposal_updates"]==(count if mode=="adaptive" else 0)
        assert r["ticket_candidate_components"]==count*budget
        assert all(x["reported"]==c and x["forecast_sha256"]==r["forecast_sha256"] for x in records)
        numbers={k:r[k] for k in ("at_cut_numpy_bytes","final_numpy_bytes","final_bytes_shared_with_warm",
                                    "first_ticket_additional_numpy_bytes")}
        summary[mode]=dict(**numbers, reported_numeric_bytes=c.get("state_array_bytes"),
                           forecast_sha256=r["forecast_sha256"], candidate_side_updates=count*budget,
                           candidates_forecast=count*budget,
                           challenger_only_updates=c.get("proposal_updates",0), block_reviews=c.get("proposal_reviews",0),
                           width_increases=c.get("width_increases",0),
                           promotions=c.get("promotions",0), commission=c.get("commission"),
                           warm_plus_deployment_candidate_updates=warm_total+count*budget,
                           microseconds={k:{"median":statistics.median(x[k] for x in records),
                                            "min":min(x[k] for x in records),"max":max(x[k] for x in records)}
                                         for k in ("commission_us","forecast_us","update_us","total_us")})
    assert summary["original_full"]["forecast_sha256"] == summary["full"]["forecast_sha256"]
    return dict(source="Previously studied I-94 stream, full original warm-up then first 4096 deployment rows",
                machine=platform.machine(), python=sys.version.split()[0],numpy=np.__version__,
                prototype_sha256=hashlib.sha256((ROUND/"prototype/cost_bank.py").read_bytes()).hexdigest(),
                growing_width_sha256=hashlib.sha256((ROUND/"evaluation/grow_bank.py").read_bytes()).hexdigest(),
                warm=common,measurement_rows=count,orders=ROTATIONS,policies=summary)


if __name__=="__main__":
    report=profile()
    output=json.dumps(report,indent=2,allow_nan=False)+"\n"
    (HERE/"resource_audit.json").write_text(output)
    print(output)
