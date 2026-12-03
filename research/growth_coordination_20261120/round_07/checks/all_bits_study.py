"""Exploratory frozen all-bits comparator on released R7 streams."""
from collections import defaultdict
import csv
import gzip
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import statistics
import sys
from time import perf_counter_ns

import numpy as np
from all_bits_model import AllBits, sigmoid

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent
SIX = ROUND.parent / "round_06"
PROTO = ROUND / "prototype"
REAL = ROUND / "evaluation"
WARM, N = 384, 16384
MODES = ("additive", "dense_share", "square_share")


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def loss(p, y):
    return np.where(y, -np.log(p), -np.log1p(-p))


def ent(p):
    return -p*math.log(p) - (1-p)*math.log1p(-p)


def cost(j, n, routes):
    return {"issued_predictions": n, "forecast_feature_reads": j*n, "validation_feature_reads": j*n,
            "slope_updates": j*n, "bias_updates": n, "accumulator_updates": n,
            "state_numeric_bytes": 8*(j+2)*routes}


def lock():
    path = HERE / "all_bits_lock.json"
    for name, h in json.loads(path.read_bytes())["sha256"].items():
        assert sha(ROUND/name) == h, name
    return sha(path)


def recurrence_check():
    sys.path.insert(0, str(SIX / "checks"))
    from types import SimpleNamespace
    from fixed_additive import FixedFour
    from random import Random
    rng = Random(171)
    rows = [(.3+.4*rng.random(), [rng.randrange(2) for _ in range(7)], rng.randrange(2)) for _ in range(120)]
    ref = FixedFour(SimpleNamespace(j=7, nodes=[None]), rows[:80])
    chosen = list(ref.heads[0].indices)
    arm = AllBits(4, [0])
    for i, (base, bits, y) in enumerate(rows):
        sub = [bits[j] for j in chosen]
        p, t = arm.forecast(0, base, sub)
        if i >= 80:
            q, ticket = ref.forecast(base, bits)
            assert p == q
            ref.update(base, bits, y, ticket)
        arm.update(0, base, sub, y, t)
    assert list(arm.state[0]) == list(ref.heads[0].state)


def interval(values):
    n = len(values)
    mean = statistics.mean(values)
    delta = 1.96 * statistics.stdev(values) / math.sqrt(n)
    return {"mean": mean, "mc95": [mean-delta, mean+delta],
            "all_bits_wins_ties_losses": [sum(x < -1e-8 for x in values), sum(abs(x)<=1e-8 for x in values),
                                          sum(x > 1e-8 for x in values)]}


def true_law(row, q, bits, y):
    n = len(y)
    anchor = row["anchor"]
    signed = 2 * bits.astype(np.int8) - 1
    logit = np.log(q) - np.log1p(-q) + .65 * signed[:, anchor]
    active = 0
    for ep in row["policies"]["dense_share"]["episodes"]:
        j = ep["feature"]
        if j is not None:
            start, end = ep["start"] - 1, ep["end"]
            logit[start:end] += 1.8 * signed[start:end,j]
            active += end-start
    p = 1 / (1 + np.exp(-logit))
    expected_calm = statistics.mean(ent(sigmoid(.4*x + .65*z)) for x,z in product((-1,1),repeat=2))
    expected_active = statistics.mean(ent(sigmoid(.4*x + .65*z + 1.8*a)) for x,z,a in product((-1,1),repeat=3))
    exact_entropy = (n-active)*expected_calm + active*expected_active
    return loss(p,y), exact_entropy


def compare_probabilities(p, controls, y):
    ll = loss(p, y)
    return math.fsum(ll), {m:math.fsum(ll-loss(pred,y)) for m,pred in controls.items()}


def simulate_condition(name, registered):
    path = PROTO/(name+"_ledger.npz")
    assert sha(path) == registered["ledgers"][path.name]
    order = registered["policies"]
    rows = registered["conditions"][name]["seeds"]
    scored = []
    with np.load(path) as ledger:
        for row in rows:
            prefix = "seed_" + str(row["seed"]) + "_"
            q, packed, y, preds = (ledger[prefix+k] for k in ("bases","feature_masks","labels","probabilities"))
            x = ((packed[:,None] >> np.arange(16,dtype=np.uint16)) & 1).astype(np.int8)
            issued = []
            model = AllBits(16,[0])
            for i,(base,bits,label) in enumerate(zip(q.tolist(),x.tolist(),y.tolist(),strict=True)):
                p,t = model.forecast(0,base,bits)
                if i >= WARM:
                    issued.append(p)
                model.update(0,base,bits,label,t)
            p = np.array(issued)
            controls = {m:preds[order.index(m)] for m in MODES}
            total,delta = compare_probabilities(p, controls, y[WARM:])
            oracle, expected_entropy = true_law(row, q[WARM:], x[WARM:], y[WARM:])
            delta["true_law"] = math.fsum(loss(p,y[WARM:])-oracle)
            assert model.numeric_bytes() == 144
            scored.append({"seed": row["seed"], "total_nats":total, "paired_all_bits_minus":delta,
                           "realized_oracle_loss":math.fsum(oracle), "expected_oracle_entropy_nats":expected_entropy,
                           "forecast_sha256":hashlib.sha256(p.astype(">f8").tobytes()).hexdigest()})
    summary = {m:interval([r["paired_all_bits_minus"][m] for r in scored]) for m in (*MODES,"true_law")}
    return {"mean":statistics.mean(r["total_nats"] for r in scored),
            "mean_realized_oracle":statistics.mean(r["realized_oracle_loss"] for r in scored),
            "expected_conditional_entropy":scored[0]["expected_oracle_entropy_nats"], "paired":summary, "seeds":scored}


def real_stream(name):
    sys.path.insert(0,str(REAL))
    from run import history, route_index
    warm,cases,tree,_,common = history(name)
    routes = [i for i,leaf in enumerate(tree.nodes) if not isinstance(leaf,tuple)]
    arm=AllBits(45,routes)
    start=perf_counter_ns()
    for q,bits,y in warm:
        route=route_index(tree,bits)
        _,t=arm.forecast(route,q,bits)
        arm.update(route,q,bits,y,t)
    warm_seconds=(perf_counter_ns()-start)/1e9
    ns=[0,0]
    p=[]
    ys=[]
    controls=defaultdict(list)
    path=REAL/"ledgers"/(name+".csv.gz")
    with gzip.open(path,"rt",newline="") as f:
        for (stamp,q,bits,y,route,_),record in zip(cases,csv.DictReader(f),strict=True):
            assert stamp.isoformat()==record["timestamp"] and route==int(record["route"]) and y==int(record["y"])
            assert q==float(record["p_ftrl"])
            a=perf_counter_ns()
            prediction,t=arm.forecast(route,q,bits)
            b=perf_counter_ns()
            arm.update(route,q,bits,y,t)
            c=perf_counter_ns()
            ns[0]+=b-a
            ns[1]+=c-b
            p.append(prediction)
            ys.append(y)
            for m,column in (("additive","p_additive"),("dense_share","dense_share_p"),("square_share","square_share_p")):
                controls[m].append(float(record[column]))
    p=np.array(p)
    total,delta=compare_probabilities(p,{m:np.array(vals) for m,vals in controls.items()},np.asarray(ys))
    assert arm.numeric_bytes()==cost(45,len(cases),len(routes))["state_numeric_bytes"]
    return {"warm":len(warm),"n":len(cases),"routes":len(routes),"total_nats":total,"paired_all_bits_minus":delta,
            "forecast_sha256":hashlib.sha256(p.astype(">f8").tobytes()).hexdigest(),
            "registered_ledger_sha256":sha(path),"warm_replay_seconds":warm_seconds,
            "mean_deploy_forecast_update_us_after_common_routing":[v/(1000*len(cases)) for v in ns],
            "warm_all_bits":cost(45,len(warm),len(routes)), "deployed_all_bits":cost(45,len(cases),len(routes)),
            "shared_warm_bank_candidate_side_updates":common["warm_candidate_side_updates"]}


def main():
    import argparse
    import fcntl
    parser=argparse.ArgumentParser()
    parser.add_argument("part",choices=("synthetic","real"))
    part=parser.parse_args().part
    freeze=lock()
    recurrence_check()
    with (ROUND.parents[1]/"pivot_20261024/TRAINING.lock").open("rb") as handle:
        fcntl.flock(handle,fcntl.LOCK_EX)
        out={"all_bits_freeze_sha256":freeze,"r6_four_coordinate_exact_fixture":True}
        if part=="synthetic":
            source=json.loads((PROTO/"results.json").read_bytes())
            out["warm_all_bits"]=cost(16,WARM,1)
            out["deployed_all_bits"]=cost(16,N,1)
            out["regimes"]={}
            for regime in ("lasting","recurring","stationary"):
                result=simulate_condition(regime,source)
                out["regimes"][regime]=result
                print(regime,result["mean"],{k:round(v["mean"],3) for k,v in result["paired"].items()},flush=True)
        else:
            out["streams"]={}
            for name in ("i94","beijing","jc","air"):
                result=real_stream(name)
                out["streams"][name]=result
                print(name,result["total_nats"],result["paired_all_bits_minus"],flush=True)
        (HERE/("all_bits_"+part+".json")).write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
