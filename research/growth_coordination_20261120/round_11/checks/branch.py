"""Verify the primary contrast and compare continued versus capped branching."""

from collections import defaultdict
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
from statistics import fmean

import numpy as np

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "prototype/results"
PUBLIC = HERE.parent / "evaluation"


def verified(path, expected):
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == expected


def assess(y, probabilities, birth):
    loss = {k: -np.where(y, np.log(p), np.log1p(-p)) for k,p in probabilities.items()}
    table = {k: math.fsum(v) for k,v in loss.items()}
    stop = len(y) if birth is None else min(len(y), birth+1)
    for k in ("selected", "explicit", "blind"):
        assert np.array_equal(probabilities[k][:stop], probabilities["rank1"][:stop])
    start = len(y) if birth is None else birth
    f, e = loss["selected"][start:], loss["explicit"][start:]
    y = y[start:]
    delta = e - f
    prefix = np.r_[0., np.cumsum(delta)]
    weight = np.exp(-np.logaddexp(0, -prefix[:-1]))
    m = weight * probabilities["selected"][start:] + (1-weight)*probabilities["explicit"][start:]
    mixture = -np.where(y, np.log(m), np.log1p(-m))
    before = math.fsum(loss["rank1"][:start])
    lf, le = math.fsum(f), math.fsum(e)
    mix = math.fsum(mixture)
    oracle = min(lf,le)
    assert abs(mix - (math.log(2)-np.logaddexp(-lf,-le))) < 1e-8
    assert -1e-8 <= mix-oracle <= math.log(2)+1e-8
    table.update(mixture=before+mix, oracle=before+oracle)
    kept = {}
    for t in (64,256):
        n = min(t,len(f))
        use_factor = prefix[n] > 0
        table[f"commit{t}"] = before + math.fsum(mixture[:n]) + math.fsum((f if use_factor else e)[n:])
        kept[t] = dict(dual_visits=n, kept=("selected" if use_factor else "explicit") if n<len(f) else None)
    return dict(birth=birth, exposed=len(f), losses=table, commit=kept)


def compact(rows, aggregate):
    return {key: aggregate([row["losses"][key] for row in rows]) for key in rows[0]["losses"]}


def simulated():
    study = json.loads((STUDY/"controlled.json").read_bytes())
    pair_ids = list(itertools.combinations(range(12), 2))
    results = {}
    for law in study["laws"]:
        path = STUDY/f"{law}.npz"
        verified(path,study["ledgers"][path.name])
        records = []
        with np.load(path,allow_pickle=False) as z:
            for published in study["conditions"][law]["seeds"]:
                seed = published["seed"]
                key = f"seed_{seed}_"
                y = z[key+"labels"][study["warm"]:].astype(bool)
                p = dict(zip(study["policies"], z[key+"probabilities"], strict=True))
                index = study["search_policies"].index("selected")
                ids, logs = z[key+"probe_ids"][index], z[key+"log_e5"][index]
                closes = np.arange(63,len(y),64)
                passed = closes[(ids[closes]>=0) & (logs[closes]>=math.log(10))]
                assert len(passed) <= 1
                b = int(passed[0])+1 if len(passed) else None
                claimed = published["search"]["selected"]["birth"]
                assert b == (claimed["route_visit"] if claimed else None)
                features = list(range(12))
                random.Random(seed+1000000).shuffle(features)
                true_pair = tuple(sorted(features[3:5]))
                correct = (b is not None and b>=study["onset"] and
                           pair_ids[int(ids[b-1])] == true_pair and law in ("strong_disjoint","weak_disjoint"))
                cols = {k:p[k] for k in ("selected","blind","explicit","rank1","rank2","exact")}
                row = assess(y,cols,b)
                records.append({**row,"seed":seed,"new_edge_confirmed":correct})
        results[law] = dict(seeds=records, mean_losses=compact(records, fmean))
    return results


def public():
    result = json.loads((PUBLIC/"results.json").read_bytes())
    ledger = PUBLIC/"ledgers/seattle.csv.gz"
    verified(ledger,result["ledger_sha256"])
    routes = defaultdict(list)
    with gzip.open(ledger,"rt",newline="") as stream:
        for row in csv.DictReader(stream):
            key = int(row["route"])
            assert int(row["local_visit"]) == len(routes[key])+1
            routes[key].append(row)
    records = []
    for route, rows in sorted(routes.items()):
        births = [i+1 for i,row in enumerate(rows) if row["selected_exit"]=="admitted"]
        assert len(births)<=1
        y = np.array([int(row["y"]) for row in rows], dtype=bool)
        p = {k:np.array([float(row["p_"+k]) for row in rows])
             for k in ("selected","explicit","blind","rank1","rank2","exact","prior_additive4")}
        records.append(dict(route=route, **assess(y,p,births[0] if births else None)))
    total = compact(records,math.fsum)
    for k in p:
        assert abs(total[k]-result["loss_nats"][k]) < 1e-8
    return dict(routes=records,losses=total)


if __name__=="__main__":
    sim, seattle = simulated(), public()
    (HERE/"branch.json").write_text(json.dumps(dict(synthetic=sim,seattle=seattle),indent=2)+"\n")
    for law, block in sim.items():
        m = block["mean_losses"]
        print(law,{k:round(m[k]-m["selected"],3) for k in ("mixture","commit64","commit256","explicit","rank2")})
    print("Seattle",seattle["losses"])
