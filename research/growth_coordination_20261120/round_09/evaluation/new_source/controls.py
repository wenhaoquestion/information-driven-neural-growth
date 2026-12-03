"""Issue and measure the four predeclared historical controls on the new Seattle stream."""
from collections import Counter
from functools import lru_cache
import hashlib
import importlib.util
import itertools
import math
from pathlib import Path
import statistics
import struct
import sys
from time import perf_counter_ns


HERE = Path(__file__).resolve().parent
COORD = HERE.parents[2]
FTRL = "prior_ftrl"
ADD = "prior_additive4"
FULL = "prior_full_share"
DENSE = "prior_dense_common_clock"
ARMS = (FTRL, ADD, FULL, DENSE)


def _module(alias, path):
    spec = importlib.util.spec_from_file_location(alias, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@lru_cache(maxsize=1)
def _implementations():
    original = sys.path[:]
    try:
        source = _module("seattle_hourly_for_controls", HERE / "source.py")
        baseline = _module("seattle_original_baseline", COORD / "round_07/evaluation/baselines.py")
        common = _module("seattle_original_dense", COORD / "round_07/checks/common_clock.py")
        from benchmark import OnlineLogistic
        return source, OnlineLogistic, baseline.make_baseline, common.ShareEveryBlock
    finally:
        sys.path[:] = original


def _cost(model, a, visits):
    return model.accounting() if a == DENSE else model.accounting(visits)


def _ftrl(source, ftrl_type, warm, cases):
    """Time just the shared FTRL arithmetic, verifying every source case and issued base."""
    ftrl = ftrl_type()
    ns = Counter()
    warm_keys = None
    issued = []
    for idx, (observation, case) in enumerate(zip(source.iter_stream(), itertools.chain(warm,cases),strict=True)):
        stamp,bits,tags,y,deployed = observation
        if deployed != (idx >= len(warm)):
            raise ValueError("FTRL warm/deployment cut mismatch")
        if deployed:
            stamp0, p0, bits0, y0, _, _ = case
            if stamp0.isoformat() != stamp.isoformat():
                raise ValueError("FTRL case timestamp mismatch")
            if warm_keys is None:
                warm_keys = len(ftrl.state)
        else:
            _, p0, bits0, y0 = case
        if tuple(bits0) != tuple(bits) or y != y0:
            raise ValueError("FTRL historical inputs changed")
        phase = "deployment" if deployed else "warm"
        start = perf_counter_ns()
        p = ftrl.forecast(tags)
        ns[phase+"_forecast_ns"] += perf_counter_ns()-start
        if p != p0:
            raise ValueError("FTRL pre-label historical probability disagrees")
        if deployed:
            issued.append({FTRL:p})
        start = perf_counter_ns()
        ftrl.update(tags,p,y)
        ns[phase+"_update_ns"] += perf_counter_ns()-start
    def accounting(keys,n):
        return {"forecast_calls":n,"update_calls":n,"forecast_tag_reads":8*n,"update_tags":8*n,
                "state_keys":keys,"numeric_payload_lower_bound_bytes":24*keys,
                "scope":"Three float64 values per tag, excluding Python containers, tuples and keys."}
    if ftrl.work != 8*(len(warm)+len(cases)):
        raise ValueError("FTRL tag work mismatch")
    return issued, accounting(warm_keys,0), accounting(len(ftrl.state),len(cases)), dict(ns)


def historical_controls(tree, warm, cases):
    """Return row-aligned probability dictionaries, deterministic cost receipt and timings.

    warm consists of (final warm route, historical FTRL base, bits, label).
    cases consists of (timestamp, base, bits, label, final warm route, local visit).
    """
    source, ftrl_type, make_baseline, common_type = _implementations()
    issued, f0, f1, ftrl_times = _ftrl(source,ftrl_type,warm,cases)
    triples = [(q,x,y) for _,q,x,y in warm]
    n=len(cases)
    visits = Counter(case[4] for case in cases)
    raw = []
    expected_initial = expected_final = None
    for rep in range(3):
        arms = [ADD,FULL,DENSE]
        arms = arms[rep:]+arms[:rep]
        models, costs = {}, {}
        for a in arms:
            start = perf_counter_ns()
            if a == DENSE:
                model = common_type(tree,"dense_share")
            else:
                model = make_baseline("additive" if a == ADD else "full_share", tree, triples)
            costs[a] = {"commission_ns":perf_counter_ns()-start,"forecast_ns":0,"update_ns":0}
            models[a] = model
        initial = {a:_cost(models[a],a,{}) for a in arms}
        for i, (_,base,bits,y,route,_) in enumerate(cases):
            tickets = {}
            for a in arms:
                m = models[a]
                start = perf_counter_ns()
                p, ticket = m.forecast(base,bits)
                costs[a]["forecast_ns"] += perf_counter_ns()-start
                if not 0<p<1 or (a == DENSE and ticket.route != route):
                    raise ValueError(f"{a} invalid historical issue")
                if rep == 0:
                    issued[i][a] = float(p)
                elif issued[i][a] != p:
                    raise ValueError(f"{a} rotated-pass forecasts disagree")
                tickets[a] = ticket
            for a in arms:
                model,ticket = models[a],tickets[a]
                if a == FULL:
                    start = perf_counter_ns()
                    model.native_update(base,y,ticket)
                else:
                    start = perf_counter_ns()
                    model.update(base,bits,y,ticket)
                costs[a]["update_ns"] += perf_counter_ns()-start
        final = {a:_cost(models[a],a,visits) for a in arms}
        if rep and (initial!=expected_initial or final!=expected_final):
            raise ValueError("historical head accounting disagrees between passes")
        expected_initial,expected_final = initial,final
        raw.append({"order":arms,"operation_ns":costs})
    prior_initial = {FTRL:f0,**expected_initial}
    prior_final = {FTRL:f1,**expected_final}
    sums = {a:math.fsum(-math.log(r[a]) if row[3] else -math.log1p(-r[a])
                        for r,row in zip(issued,cases,strict=True)) for a in ARMS}
    hashes = {}
    for arm in ARMS:
        digest = hashlib.sha256()
        for row in issued:
            digest.update(struct.pack(">d",row[arm]))
        hashes[arm] = digest.hexdigest()
    summary = {}
    for a in ARMS[1:]:
        samples = [rep["operation_ns"][a] for rep in raw]
        fields = {}
        for label,values in [
            ("commission_s",[x["commission_ns"]/1e9 for x in samples]),
            ("forecast_us",[x["forecast_ns"]/(1000*n) for x in samples]),
            ("update_us",[x["update_ns"]/(1000*n) for x in samples]),
            ("total_us",[(x["forecast_ns"]+x["update_ns"])/(1000*n) for x in samples])]:
            fields[label] = {"median":statistics.median(values),"range":[min(values),max(values)]}
        summary[a] = fields
    f_elapsed = lambda key: ftrl_times[key]/(1000*n)
    f_summary = {"commission_s":(ftrl_times["warm_forecast_ns"]+ftrl_times["warm_update_ns"])/1e9,
                 "forecast_us":f_elapsed("deployment_forecast_ns"), "update_us":f_elapsed("deployment_update_ns")}
    f_summary["total_us"] = f_summary["forecast_us"]+f_summary["update_us"]
    summary[FTRL] = {k:{"median":v,"range":[v,v]} for k,v in f_summary.items()}
    return issued, {"n":n,"warm_n":len(warm),"arm_order":list(ARMS),"loss_nats":sums,
                    "issued_sha256_be_float64":hashes,"initial":prior_initial,"final":prior_final,
                    "warm_ftrl_tag_reads":8*len(warm),"warm_ftrl_tag_updates":8*len(warm),
                    "source_lock_sha256":source.LOCK,"raw_csv_sha256":source.RAW,
                    "scope":"Four predefined historical controls retrained on Seattle; no predesignated historical winner."}, {
                        "summary":summary,"passes":raw,"shared_ftrl_once_ns":ftrl_times}
