"""Recover first-label newborn coefficients from frozen issued ledgers, without fitting."""

from collections import Counter, defaultdict
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import random
import statistics

import numpy as np


PROTOTYPE = Path(__file__).resolve().parents[1] / "prototype"
RESULTS = PROTOTYPE / "results"
LAWS = ("strong_disjoint", "weak_disjoint", "linear_c", "reverse_ab", "stationary")
MODES = ("selected", "blind", "explicit")
EDGE_NAMES = ("AB", "CD")
FROZEN = "4d0d3f2e13f51ddab263926939bec0d50dfa9645d3c2ffc354827bf6fbe20ec0"
CONTROLLED = "c465707274cc95a345e9d610c1393651536161cd9023b946c6bcb182e94d1dae"


def file_hash(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def float_hash(x):
    return hashlib.sha256(x.astype(">f8").tobytes()).hexdigest()


def factor_coefficient(r, z, edge, anchor):
    c = 1/math.sqrt(len(z)-1)
    c1 = c - .1*.0001*c/math.sqrt(1+(.0001*c)**2)
    dx = .1*r*c/math.sqrt(1+(r*c)**2)
    return (c1*dx if anchor in edge else dx*dx)*z[edge[0]]*z[edge[1]]


def audit_seed(meta, record, archive, counts, maxima, strong):
    seed, law = record["seed"], record["law"]
    width, warm, total = meta["width"], meta["warm"], meta["visits"]
    prefix = f"seed_{seed}_"
    policies = {name: meta["policies"].index(name) for name in (*MODES, "rank1")}
    search = {name: meta["search_policies"].index(name) for name in MODES}
    roster = list(combinations(range(width), 2))
    coordinate_order = list(range(width))
    random.Random(seed+1_000_000).shuffle(coordinate_order)
    assert record["coordinates"] == dict(zip(("anchor","A","B","C","D"), coordinate_order[:5]))
    edges = [tuple(sorted(coordinate_order[i:i+2])) for i in (1,3)]

    masks, labels = archive[prefix+"feature_masks"], archive[prefix+"labels"]
    assert int(max(masks)) < (1 << width)
    bits = ((masks[:, None] >> np.arange(width)) & 1).astype("u1")
    raw = np.empty(warm+total, dtype=[("base", ">f8"), ("bits","u1",(width,)), ("label","u1")])
    raw["base"], raw["bits"], raw["label"] = archive[prefix+"bases"], bits, labels
    assert hashlib.sha256(raw.tobytes()).hexdigest() == record["input_sha256"]
    forecasts, coefficients = archive[prefix+"probabilities"], archive[prefix+"effective_pairs"]
    for name, idx in policies.items():
        entry = record["policies"][name]
        assert float_hash(forecasts[idx]) == entry["forecast_sha256"]
        for e, ename in enumerate(EDGE_NAMES):
            assert float_hash(coefficients[idx,e]) == entry["coefficient_sha256"][ename]
    incumbent = policies["rank1"]
    births = {name: record["search"][name]["birth"] for name in MODES}
    first = births["selected"]
    b = first["route_visit"] if first else total
    counts["streams"] += 1
    for name in MODES:
        idx = policies[name]
        match = slice(None,min(b+1,total))  # 0-index record b is visit b+1.
        assert np.array_equal(forecasts[idx,match], forecasts[incumbent,match])
        assert np.array_equal(coefficients[idx,:,match], coefficients[incumbent,:,match])
        assert (births[name] is None) == (first is None)
        assert record["search"][name]["censored_at"] == (None if first else total)
    if first is None:
        counts["censored"] += 1
        return

    counts["births"] += 1
    counts["pre_onset"] += b < meta["onset"]
    pair = tuple(first["pair"])
    pair_id = roster.index(pair)
    selector = random.Random(916271)
    assigned = [p[selector.getrandbits(1)] for p in roster]
    anchors = {"selected": assigned[pair_id], "blind": random.Random(915271).choice(range(width)), "explicit": None}
    probe, log_e5 = archive[prefix+"probe_ids"], archive[prefix+"log_e5"]
    for name in MODES:
        birth, tests, h = births[name], record["search"][name]["tests"], search[name]
        assert birth["step"] == birth["route_visit"] == b and birth["route"] == 0
        assert tuple(birth["pair"]) == pair and birth["coordinate"] == anchors[name]
        assert tests[-1]["age"] == 64 and tests[-1]["end"] == b and tests[-1]["outcome"] == "admitted"
        assert (probe[h,b-64:b] == pair_id).all() and (probe[h,b:] == -1).all()
        assert abs(log_e5[h,b-1]-tests[-1]["log_e5"]) < 1e-10 and log_e5[h,b-1] >= math.log(10.)
    counts["birth_at_end"] += b == total
    counts["first_label_only"] += b == total-1
    if b+2 > total:
        return
    counts["verifiable"] += 1
    y = int(labels[warm+b])
    z = 2*bits[warm+b].astype(int)-1
    p = float(forecasts[incumbent,b])
    r = y-p
    logit = archive[prefix+"parent_logits"]
    assert len(set(float(logit[h,b]) for h in search.values())) == 1
    p_from_eta = 1/(1+math.exp(-float(logit[search["selected"],b])))
    maxima["sigmoid_vs_issued"] = max(maxima["sigmoid_vs_issued"], abs(p-p_from_eta))
    assert abs(p-p_from_eta) < 5e-16
    delta = {}
    for name in MODES:
        for e, edge in enumerate(edges):
            actual = float(coefficients[policies[name],e,b+1] - coefficients[incumbent,e,b+1])
            if name == "explicit":
                expected = .1*r*z[edge[0]]*z[edge[1]]/math.sqrt(1+r*r) if pair == edge else 0.
            else:
                expected = factor_coefficient(r,z,edge,anchors[name])
            err = abs(expected-actual)
            key = name+"_"+EDGE_NAMES[e]
            maxima[key] = max(maxima[key], float(err))
            assert err < 2e-14, (law, seed, b, key, actual, expected)
            delta[name,EDGE_NAMES[e]] = actual
    if law == "strong_disjoint" and b >= meta["onset"] and pair == edges[1]:
        assert anchors["selected"] in edges[1]
        strong.append(dict(seed=seed, blind_incident=anchors["blind"] in edges[1],
                           selected_C=anchors["selected"] == coordinate_order[3],
                           **{name:delta[name,"CD"] for name in MODES}))


def stats(rows):
    result = {"n": len(rows)}
    if not rows:
        return result
    for name in MODES:
        x = [row[name] for row in rows]
        result[name] = dict(mean=statistics.mean(x), negative=sum(v<0 for v in x),
                            nonzero=sum(v!=0 for v in x), min=min(x), max=max(x))
    ratio = [row["selected"]/row["explicit"] for row in rows]
    assert all(v>0 for v in ratio)
    result["selected_over_explicit"] = dict(mean=statistics.mean(ratio), min=min(ratio), max=max(ratio))
    return result


def main():
    verify = json.loads((PROTOTYPE/"ledger_verification.json").read_text())
    assert verify["status"] == "PASS"
    assert file_hash(PROTOTYPE/"freeze.json") == verify["freeze_sha256"] == FROZEN
    metadata = RESULTS/"controlled.json"
    assert file_hash(metadata) == verify["controlled_sha256"] == CONTROLLED
    meta = json.loads(metadata.read_text())
    assert meta["freeze_sha256"] == FROZEN and meta["ledgers"] == verify["ledger_sha256"]
    assert meta["laws"] == list(LAWS) and meta["edge_order"] == list(EDGE_NAMES)
    assert meta["seeds"] == list(range(91100, 91124))
    maxima, strong, by_law = defaultdict(float), [], {}
    for law in LAWS:
        ledger = RESULTS/(law+".npz")
        assert file_hash(ledger) == meta["ledgers"][ledger.name]
        counts = Counter(dict.fromkeys(("streams","births","verifiable","pre_onset","censored",
                                       "birth_at_end","first_label_only"), 0))
        with np.load(ledger, allow_pickle=False) as archive:
            records = meta["conditions"][law]["seeds"]
            assert [r["seed"] for r in records] == meta["seeds"] and all(r["law"] == law for r in records)
            for record in records:
                audit_seed(meta,record,archive,counts,maxima,strong)
        assert counts["streams"] == counts["censored"]+counts["births"]
        assert counts["births"] == counts["verifiable"]+counts["birth_at_end"]+counts["first_label_only"]
        by_law[law] = dict(counts)
    print(json.dumps(dict(by_law=by_law, maximum_error=dict(maxima),
                          strong_true_CD=stats(strong), selected_C=sum(row["selected_C"] for row in strong),
                          blind_incident=stats([r for r in strong if r["blind_incident"]]),
                          blind_disjoint=stats([r for r in strong if not r["blind_incident"]])),indent=2))


if __name__ == "__main__":
    main()
