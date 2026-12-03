"""Compare the tree against batch likelihoods and replay a restored checkpoint."""
import argparse
import csv
import io
import json
import math
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zipfile import ZipFile

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from benchmark import ARCHIVE, HOUR, OnlineLogistic, location_tags
from features import feature_bits
from checkpoint import load_state
from residual_tree import OFFSETS, ResidualTree, log_ratios, mixture_forecast
import numpy as np


def shifted(base, theta):
    logit = math.log(base/(1-base))
    return 1 / (1 + math.exp(-logit-theta))


def batch_side(entries):
    totals = []
    for theta in OFFSETS:
        terms = []
        for b, y in entries:
            p = shifted(b, theta)
            terms.append(math.log(p/b) if y else math.log((1-p)/(1-b)))
        totals.append(math.fsum(terms))
    high = max(totals)
    marginal = high + math.log(sum(math.exp(k-high) for k in totals)/len(totals))
    assert marginal >= -math.log(5)-1e-10
    return marginal, np.array(totals)


def fixture():
    tree = ResidualTree(2, min_branch=4, max_leaves=4)
    logs = {}
    error = 0.0
    for t in range(320):
        bits = (t%2, (t//2)%2)
        y = bits[0] if t < 55 else bits[1]
        base = (.41, .43, .51, .53, .54)[t%5]
        visit = tree.forecast(base, bits)
        current = base
        for child, b in visit.edge_inputs:
            weights = tree.nodes[child].incoming
            scaled = [math.exp(w-max(weights)) for w in weights]
            assert abs(current-b) < 1e-14
            current = sum(w*shifted(current,s) for w,s in zip(scaled, OFFSETS))/sum(scaled)
        assert abs(current-visit.prediction) < 1e-14
        testing = tree.leaves < tree.max_leaves
        node = tree.nodes[visit.leaf]
        if testing:
            records = logs.setdefault(visit.leaf, [])
            records.append((bits, visit.prediction, y))
            table = [[[(p,y) for bits,p,y in records if bits[j]==side] for side in (0,1)]
                     for j in range(2)]
            batch = [[batch_side(side) for side in candidate] for candidate in table]
            scores = [sum(item[0] for item in candidate) if min(map(len,table[j]))>=4 else -math.inf
                      for j,candidate in enumerate(batch)]
            win = int(np.argmax(scores))
            boundary = math.log(2 * 2**node.depth * (node.depth+1)*(node.depth+2)/.05)
        before = tree.leaves
        tree.update(visit, y)
        if testing:
            assert (tree.leaves > before) == (scores[win] >= boundary)
            if tree.leaves > before:
                event = tree.events[-1]
                assert event["feature"] == win and event["branch_n"] == list(map(len,table[win]))
                error = max(error, abs(event["log_evidence"]-scores[win]))
                for side, child in enumerate(event["children"]):
                    born = tree.nodes[child]
                    error = max(error, float(np.max(abs(born.incoming-batch[win][side][1]))))
                    assert not born.shadows.any() and not born.counts.any()
            else:
                for j in range(2):
                    for side in range(2):
                        error = max(error,float(np.max(abs(node.shadows[j,side]-batch[j][side][1]))))
    assert tree.leaves == 4 and max(e["depth"] for e in tree.events) >= 1 and error < 1e-11
    return {"max_abs_direct_log_likelihood_error": error,
            "promotion_samples": [e["sample"] for e in tree.events],
            "promotion_depths": [e["depth"] for e in tree.events], "fixture_visits": tree.seen}


def replay():
    tree, ftrl, global_weights, previous, count = load_state(HERE/"state_2011.json", OnlineLogistic)
    previous = datetime.fromisoformat(previous)
    matched = 0
    with ZipFile(ARCHIVE) as archive, archive.open("hour.csv") as raw, \
         io.TextIOWrapper(raw, encoding="utf-8", newline="") as source, (HERE/"hourly.csv").open() as saved:
        saved_rows = csv.DictReader(saved)
        for row in csv.DictReader(source):
            if not row["dteday"].startswith("2012-"):
                continue
            now = datetime.fromisoformat(row["dteday"]) + timedelta(hours=int(row["hr"]))
            lag = count if now-previous == HOUR else None
            working = bool(int(row["workingday"]))
            tags = location_tags(now, working, lag)
            base = ftrl.forecast(tags)
            visit = tree.forecast(base, feature_bits(now, working, lag))
            control = mixture_forecast(base, global_weights)
            logged = next(saved_rows)
            assert now.isoformat() == logged["timestamp"] and tree.leaves == int(logged["leaves_before"])
            assert (base, visit.prediction, control) == tuple(float(logged[a]) for a in
                                                              ("ftrl","residual_tree","global_offset"))
            count = int(row["cnt"])
            y = int(count>=200)
            assert y == int(logged["target"])
            ftrl.update(tags,base,y)
            tree.update(visit,y)
            global_weights += log_ratios(base,y)
            assert tree.leaves == int(logged["leaves_after"])
            matched += 1
            previous = now
        assert next(saved_rows, None) is None
    final, final_ftrl, final_global, stamp, rentals = load_state(HERE/"state_2012.json", OnlineLogistic)
    assert matched == 8734 and stamp == previous.isoformat() and count == rentals
    assert ftrl.state == final_ftrl.state and np.array_equal(global_weights, final_global)
    assert tree.leaves == final.leaves and tree.edge_updates == final.edge_updates
    for a,b in zip(tree.nodes, final.nodes, strict=True):
        assert a.feature == b.feature and list(a.children or []) == list(b.children or [])
        for name in ("incoming","counts","shadows"):
            assert np.array_equal(getattr(a,name), getattr(b,name))
    return {"exact_forecast_triplets": matched, "all_final_predictor_arrays_equal": True}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fixture-only", action="store_true")
    args = p.parse_args()
    checks = {"fixture": fixture()}
    if not args.fixture_only:
        checks["checkpoint_replay"] = replay()
        (HERE/"verification.json").write_text(json.dumps(checks, indent=2)+"\n")
    print(json.dumps(checks))
