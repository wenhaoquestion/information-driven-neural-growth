"""Attribute served-parent minus flat loss on original controlled issue paths."""

from collections import defaultdict
import csv
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path

import numpy as np


PROTOTYPE = Path(__file__).resolve().parents[1] / "prototype"
RESULTS = PROTOTYPE / "results"
ARMS = ("served_parent", "flat")
CUBE = np.tile(np.array(list(product((-1,1), repeat=12)), dtype=np.int8),(2,1))
EXO = np.repeat((-.4,.4), len(CUBE)//2)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def contribution(entries, identifier):
    if identifier == 0:
        return 0.
    *coordinates, coefficient = entries[identifier]
    return coefficient*np.prod(CUBE[:,coordinates],axis=1)


def score_released(ph, y):
    return -(y*np.log(ph)+(1.-y)*np.log1p(-ph)).sum(axis=-1)


def group(entries, r, signal):
    if r == signal:
        return "exact residual"
    if r == 0:
        return "empty"
    if signal and entries[r][:-1] == entries[signal][:-1]:
        return "half, right sign" if entries[r][-1]*entries[signal][-1] > 0 else "opposite sign"
    return "other term"


def check():
    manifest = json.loads((RESULTS/"controlled.json").read_text())
    assert digest(PROTOTYPE/"freeze.json")==manifest["freeze_sha256"]
    receipt = json.loads((PROTOTYPE/"ledger_verification.json").read_text())
    assert receipt["status"]=="PASS" and receipt["case_archives"]==manifest["ledgers"]
    assert digest(RESULTS/"controlled.json")==receipt["manifest_sha256"]
    entries = manifest["entries"]
    paired = {}
    with (RESULTS/"seed_contrasts.csv").open() as f:
        for r in csv.DictReader(f):
            if (r["left"],r["right"])==ARMS:
                paired[r["law"],int(r["seed"]),int(r["delay"]),r["window"]] = r
    with (RESULTS/"population.csv").open() as f:
        population = {(r["law"],int(r["seed"]),int(r["delay"]),r["phase"],r["policy"]):r
                      for r in csv.DictReader(f) if r["policy"] in ARMS}
    primary = [manifest["policies"].index(a) for a in ARMS]
    path_values, occupancy = defaultdict(list), defaultdict(float)
    for law in manifest["laws"]:
        source = RESULTS/manifest["conditions"][law]["archive"]
        assert digest(source)==manifest["ledgers"][source.name]
        with np.load(source,allow_pickle=False) as ledger:
            for rec in manifest["conditions"][law]["seeds"]:
                seed, u, v = (rec[k] for k in ("seed","U","V"))
                prefix = f"seed_{seed}_"
                theta, y = (ledger[prefix+k] for k in ("true_probabilities","labels"))
                assert ledger[prefix+"valid"][24:].all()
                p = ledger[prefix+"probabilities"][:,primary]
                expected = score_released(p,theta)
                observed = score_released(p,y.astype(float))
                saved = ledger[prefix+"expected_losses"][:,primary].sum(axis=-1)
                np.testing.assert_allclose(expected,saved,rtol=0.,atol=2e-13)
                h = EXO+.65*CUBE[:,rec["coordinates"]["main"]]
                anchor_ids = ledger[prefix+"anchor_ids"][:,primary]
                residuals = ledger[prefix+"residual_ids"][:,primary]
                for ci,delay in enumerate(manifest["delays"]):
                    a = int(anchor_ids[ci,0,24])
                    assert np.all(anchor_ids[ci,:,24:]==a)
                    eta = h+contribution(entries,a)
                    all_phases=[]
                    for phase, signal in (("stable",0),("changed",v)):
                        lo,hi = manifest["phase_ranges"][phase]
                        target = h+contribution(entries,u)+contribution(entries,signal)
                        truth = 1/(1+np.exp(-target))
                        rs = residuals[ci,:,lo:hi]
                        is_triple = bool(signal and len(entries[signal])==4)
                        reachable = bool(a and is_triple and set(entries[a][:-1]) <= set(entries[signal][:-1]))
                        winners = [signal if reachable else 0, signal if is_triple else 0]
                        costs = {}
                        for r in set(rs.ravel())|set(winners):
                            f = eta+contribution(entries,r)
                            costs[r] = 64*np.mean(np.logaddexp(0.,f)-truth*f)
                        cube = np.array([[costs[r] for r in path] for path in rs])
                        optimum = np.array([costs[r] for r in winners])
                        tracking = cube-optimum[:,None]
                        assert np.min(tracking)>-1e-11
                        for i,arm in enumerate(ARMS):
                            record = population[law,seed,delay,phase,arm]
                            np.testing.assert_allclose(
                                [cube[i].mean()/64,optimum[i]/64],
                                [float(record["mean_issued_population_risk"]),float(record["best_risk"])],
                                atol=4e-14,rtol=0.)
                        capacity = (optimum[0]-optimum[1])*(hi-lo)
                        track = tracking.sum(axis=1)
                        pop = (cube[0]-cube[1]).sum()
                        panel = (expected[ci,0,lo:hi]-expected[ci,1,lo:hi]).sum()
                        obs = (observed[ci,0,lo:hi]-observed[ci,1,lo:hi]).sum()
                        row = np.array([capacity,*track,pop,panel-pop,obs-panel,obs])
                        assert abs(capacity+track[0]-track[1]-pop)<1e-9
                        ref = paired[law,seed,delay,phase]
                        np.testing.assert_allclose([obs,panel],[float(ref["observed"]),float(ref["expected"])],
                                                   atol=8e-11,rtol=0.)
                        path_values[law,delay,phase].append(row)
                        all_phases.append(row)
                        if phase=="changed" and law=="shared":
                            for i,arm in enumerate(ARMS):
                                for r in set(rs[i]):
                                    k = group(entries,r,signal)
                                    mask = rs[i]==r
                                    occupancy[delay,arm,k,"blocks"] += mask.sum()
                                    occupancy[delay,arm,k,"regret"] += tracking[i,mask].sum()
                    full = np.sum(all_phases,axis=0)
                    assert abs(full[-1]-float(paired[law,seed,delay,"full"]["observed"]))<8e-11
                    path_values[law,delay,"full"].append(full)
    print("Nats per seed: capacity, within-served, within-flat, cube contrast, input noise, label noise, observed")
    for key, rows in path_values.items():
        assert len(rows)==24
        print(*key,*[f"{x:.5f}" for x in np.mean(rows,axis=0)])
    print("Shared law, changed phase: mean blocks and full-cube regret (nats) per seed")
    for delay,arm,k in sorted({x[:3] for x in occupancy}):
        print(delay,arm,k,*[f"{occupancy[delay,arm,k,q]/24:.5f}" for q in ("blocks","regret")])


def check_public_identity():
    root = PROTOTYPE.parent / "evaluation"
    source = root / "panels.csv.gz"
    receipt = json.loads((root/"execution_receipt.json").read_text())
    assert digest(source)==receipt["sha256"][source.name]
    totals = defaultdict(lambda: np.zeros(3))
    with gzip.open(source,"rt") as f:
        for row in csv.DictReader(f):
            if row["phase"] != "scored":
                continue
            p = float(row["p_parent"])
            assert p == float(row["p_flat"]) == float(row["p_base"])
            stats = totals[row["clock"]]
            stats[0] += 1
            if row["y"] in ("0","1"):
                stats[1] += 1
                stats[2] -= np.log(p) if row["y"]=="1" else np.log1p(-p)
    assert set(totals)=={"delayed","prompt"}
    for clock,stats in totals.items():
        assert tuple(stats[:2])==(17516,14580)
        print("Seattle",clock,"issued, settled, parent=flat=seasonal loss",stats)


if __name__ == "__main__":
    check()
    check_public_identity()
