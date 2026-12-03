"""Exact fixed-membership forecast loss, varying only the timing of prior-weight injection."""
import json
import math
from collections import Counter
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "round_06/checks"))
from lead_blocks import OFFSETS, commission, initial_log_prior, lse, side_evidence
from schedule_exposure import visit_window


def calculate(name):
    warm, visits = commission(name)
    summed = {a: [] for a in ("dense", "square", "unchanged")}
    reviews = Counter()
    for route, rows in visits.items():
        leaf = warm.nodes[route]
        rank = np.argsort(-lse(leaf.searches, axis=2).sum(axis=1), kind="stable")[:3]
        sides, parent = leaf.searches[rank].copy(), leaf.weights.copy()
        prior = initial_log_prior(3)
        weights = {a: prior.copy() for a in summed}
        _, base, bits, y = zip(*rows)
        q, x = np.asarray(base), np.asarray(bits)
        logit = np.log(q) - np.log1p(-q)
        inc = -np.logaddexp(0., (1-2*np.asarray(y)[:,None])*(logit[:,None]+OFFSETS))
        for start in range(0,len(rows),64):
            end = min(start+64,len(rows))
            block = inc[start:end]
            before = lse(parent)
            parent += block.sum(axis=0)
            gains = np.array([lse(parent)-before] +
                             [side_evidence(sides[i], x[start:end,f], block) for i,f in enumerate(rank)])
            for arm, w in weights.items():
                summed[arm].append(lse(w) - lse(w+gains))
                w += gains
                if arm == "unchanged" or end-start != 64:
                    continue
                feature = (start//64) % warm.j if arm=="dense" else visit_window(start+1)
                if feature is not None and feature not in rank:
                    w[:] = np.logaddexp(w - lse(w) + math.log(.95), prior + math.log(.05))
                    reviews[arm] += 1
    losses = {k:math.fsum(v) for k,v in summed.items()}
    ref = json.loads((HERE.parents[1] / "round_06/checks" / f"lead_{name}.json").read_text())
    assert abs(losses["unchanged"]-ref["arms"]["fixed_three"]["loss"]) < 1e-8
    if name == "air":
        assert losses["dense"] == losses["square"] and reviews["dense"] == reviews["square"]
    return {"n":sum(map(len,visits.values())), "loss_nats":losses, "completed_reviews":dict(reviews),
            "square_minus_dense_nats": losses["square"]-losses["dense"]}


if __name__ == "__main__":
    results = {name:calculate(name) for name in ("i94","beijing","jc","air")}
    (HERE/"share_clock.json").write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
    print(json.dumps(results,indent=2))
