"""Replay every frozen pair order on the public archive streams."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics
import struct
import sys
from time import perf_counter_ns

import numpy as np
from order_adapter import OrderedHead, schedule
from pair_head import commission

HERE=Path(__file__).resolve().parent
ROUND=HERE.parent
R7=ROUND.parent/"round_07/evaluation"
sys.path.insert(0,str(R7))
from run import history, route_index

SEEDS=tuple(range(908100,908108))
STREAMS=("i94","beijing","jc","air")
J,B=45,64


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def verify_lock():
    path=HERE/"order_lock.json"
    lock=json.loads(path.read_bytes())
    assert tuple(lock["seeds"])==SEEDS
    for name,digest in lock["sha256"].items():
        assert sha(ROUND/name)==digest,name
    return sha(path)


def smooth_loss(eta,y):
    signed=(1-2*int(y))*eta
    return max(signed,0.)+math.log1p(math.exp(-abs(signed)))


def digest_warm(head):
    d=hashlib.sha256()
    for route,state in sorted(head.states.items()):
        d.update(struct.pack(">i",route))
        d.update(state.main.astype(">f8").tobytes())
        d.update(state.accumulator.astype(">f8").tobytes())
    return d.hexdigest()


def replay(model,cases,table):
    rows=[]
    events=[]
    pair_digest=hashlib.sha256()
    time_ns=[0,0]
    paths={r:{"slots":set(),"probed":set(),"reviewed":set()} for r in model.states}
    for step,(_,base,bits,y,route,local) in enumerate(cases,1):
        st=model.states[route]
        assert local==st.visits+1
        start=perf_counter_ns()
        p,t=model.forecast(route,base,bits)
        mid=perf_counter_ns()
        model.update(route,base,bits,y,t)
        stop=perf_counter_ns()
        time_ns[0]+=mid-start
        time_ns[1]+=stop-mid
        rows.append(smooth_loss(t.eta,y))
        pair_digest.update(struct.pack(">dd",p,t.eta))
        checked=t.candidate_pair
        # Up to four slots can be occupied after the closing label. A probe ticket proves
        # the old roster was below capacity even when this update just filled the route.
        if checked is not None or len(st.ids)<4:
            slot=(local-1)//B%len(table)
            pair=tuple(int(v) for v in table[slot])
            paths[route]["slots"].add(slot)
            if checked is not None:
                assert checked==pair
                paths[route]["probed"].add(pair)
        review=model.last_review
        if review and review["step"]==step:
            assert checked==review["pair"] and local%B==0
            paths[route]["reviewed"].add(checked)
            if review["admitted"]:
                events.append(dict(review))
    work=model.accounting()
    assert len(events)==work["admissions"]
    assert work["forecast_calls"]==work["update_calls"]==len(cases)
    assert work["shadow_evidence_updates"]==5*work["shadow_pair_products"]
    assert work["served_pair_products"]==work["served_pair_coefficient_updates"]
    assert work["shadow_pair_products"]+work["skipped_resident_visits"]+work["stopped_capacity_visits"]==len(cases)
    by_route={r:{"distinct_positions_reached":len(v["slots"]),"distinct_pairs_physically_probed":len(v["probed"]),
                 "distinct_pairs_completely_reviewed":len(v["reviewed"])} for r,v in paths.items()}
    union=lambda key: set().union(*(v[key] for v in paths.values()))
    stats={"stable_loss":math.fsum(rows),"issued_probability_logit_sha256":pair_digest.hexdigest(),
           "route_coverage":by_route,"distinct_pairs_probed_any_route":len(union("probed")),
           "distinct_pairs_reviewed_any_route":len(union("reviewed")),"admission_events":events,"accounting":work,
           "mean_forecast_update_us":[v/(1000*len(cases)) for v in time_ns]}
    return np.array(rows),stats


def stream(name):
    warm,cases,tree,_,shared=history(name)
    routes=[i for i,leaf in enumerate(tree.nodes) if not isinstance(leaf,tuple)]
    fitted=commission(J,routes,((route_index(tree,x),q,x,y) for q,x,y in warm),"growing",B)
    warm_hash=digest_warm(fitted)
    ident,table=schedule(J,None)
    reference=OrderedHead(fitted,table)
    assert digest_warm(reference)==warm_hash
    # Duplicate the ordinary deployed head only for this identity check.
    original=commission(J,routes,((route_index(tree,x),q,x,y) for q,x,y in warm),"growing",B)
    losses,baseline=replay(original,cases,table)
    comparison,check=replay(reference,cases,table)
    assert np.array_equal(losses,comparison)
    for key in ("stable_loss","issued_probability_logit_sha256","route_coverage","admission_events","accounting"):
        assert baseline[key]==check[key],key
    variants={}
    for seed in SEEDS:
        ids,table=schedule(J,seed)
        head=OrderedHead(fitted,table)
        assert digest_warm(head)==warm_hash
        new,result=replay(head,cases,table)
        result["paired_minus_canonical"]=math.fsum(new-losses)
        result["numeric_peak_including_permutation_bytes"]=result["accounting"]["peak_state_array_bytes"]+table.nbytes
        variants[str(seed)]=result
    delta=[r["paired_minus_canonical"] for r in variants.values()]
    return {"n":len(cases),"warm_n":len(warm),"warm_state_sha256":warm_hash,"shared_ftrl_router_and_features":shared,
            "canonical_identity_checked":True,"canonical":baseline,"all_eight":variants,
            "summary":{"mean_delta":statistics.mean(delta),"median_delta":statistics.median(delta),
                       "min_max":[min(delta),max(delta)],"wins_ties_losses":[sum(v<-1e-8 for v in delta),
                       sum(abs(v)<=1e-8 for v in delta),sum(v>1e-8 for v in delta)]}}


def dump(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=1,allow_nan=False)+"\n")


def main():
    import fcntl
    freeze=verify_lock()
    steps={}
    for seed in SEEDS:
        t=perf_counter_ns()
        ids,table=schedule(J,seed)
        order_time=perf_counter_ns()-t
        assert sorted(ids)==list(range(990)) and table.shape==(990,2) and table.nbytes==1980
        steps[str(seed)]={"ordered_pair_ids":ids,"id_sha256":hashlib.sha256(np.array(ids,dtype=">u2").tobytes()).hexdigest(),
                          "schedule_table_bytes":table.nbytes,"order_generation_us":order_time/1000}
    dump(HERE/"order_permutations.json",steps)
    out={"lock_sha256":freeze,"streams":{}}
    with (ROUND.parents[1]/"pivot_20261024/TRAINING.lock").open("rb") as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        for name in STREAMS:
            s=stream(name)
            out["streams"][name]=s
            dump(HERE/"order_results.json",out)
            print(name,s["canonical"]["stable_loss"],s["summary"],flush=True)


if __name__=="__main__":
    main()
