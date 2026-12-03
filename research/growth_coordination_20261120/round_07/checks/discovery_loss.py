"""Recompute fixed-share likelihoods for the archived and count-based evictions."""
from pathlib import Path
import json
import math
import statistics

import numpy as np

import discovery as d


def loss(setup, schedule, initial, events):
    _, prefix, logs, _ = setup
    resident = list(initial)
    starts = [0,0,0]
    by_step = {e["visit"]: e for e in events}
    warm = d.W//d.B
    prior = np.array([.5, 1/6, 1/6, 1/6])
    log_w = np.log(prior)
    base_q = 1/(1+np.exp(-np.array([-.4,-.4,.4,.4])))
    base_ll = np.log(np.where([False,True,False,True],base_q,1-base_q))
    def predictive(initial, block):
        scored_prior = initial @ logs
        norm = np.logaddexp.reduce(scored_prior,axis=-1,keepdims=True)
        return np.logaddexp.reduce(scored_prior - norm + block @ logs, axis=-1).sum()
    total = float((prefix[-1,0] - prefix[warm,0]).sum(axis=0) @ base_ll)
    for b in range(d.T//d.B):
        k = warm+b
        inc = prefix[k+1] - prefix[k]
        values = [predictive(prefix[k,0].sum(axis=0),inc[0].sum(axis=0))]
        for j,s in zip(resident,starts,strict=True):
            values.append(predictive(prefix[k,j]-prefix[s,j], inc[j]))
        post = log_w + values
        z = np.logaddexp.reduce(post)
        total += z
        log_w = post - z
        sweep,candidate = divmod(b,d.J)
        review = (schedule == "dense" or math.isqrt(sweep)**2 == sweep) and candidate not in resident
        event = by_step.get((b+1)*d.B)
        if event:
            assert review and candidate == event["incoming"]
            slot = resident.index(event["outgoing"])
            resident[slot], starts[slot] = candidate,k
        if review:
            log_w = np.logaddexp(math.log(.95)+log_w,math.log(.05)+np.log(prior))
    return -float(total)


if __name__ == "__main__":
    data = json.loads((d.HERE.parent/"prototype"/"results.json").read_text())
    result = {}
    for condition,source in data["conditions"].items():
        archived,alternate = [],[]
        err = 0.
        for row in source["seeds"]:
            setup = d.draws(row["seed"],condition)
            values = []
            for timing in ("dense","square"):
                arm = row["policies"][timing+"_share"]
                original = [dict(visit=e["step"],outgoing=e["outgoing"],incoming=e["incoming"])
                            for e in arm["admissions"]]
                replayed = loss(setup,timing,arm["initial_served"],original)
                err = max(err,abs(replayed-arm["loss_nats"]))
                alternative = d.oracle(setup,timing)
                different = original != alternative["events"]
                free = loss(setup,timing,alternative["initial"],alternative["events"]) if different else replayed
                values.append((replayed,free))
            archived.append(values[1][0]-values[0][0])
            alternate.append(values[1][1]-values[0][1])
        assert err < 1e-6
        result[condition] = dict(registered_square_minus_dense=statistics.mean(archived),
                                 count_based_square_minus_dense=statistics.mean(alternate),
                                 max_ledger_discrepancy=err)
    text = json.dumps(result,indent=2)
    (Path(__file__).parent/"discovery_loss.json").write_text(text+"\n")
    print(text)
