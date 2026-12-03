"""Exact population and representation audits, conditioning on the actual commissioned pair."""
import csv
import json
import math
import random
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
LAWS = ("shared", "one_overlap", "disjoint", "pair", "stationary")
MODES = ("base", "warm_anchor", "warm_two", "warm_child", "warm_flat", "immediate",
         "served_parent", "flat", "shifted_parent", "ranked_generator", "pair_residual")
DELTAS = (-1., -.5, .5, 1.)
WIDTH = 12
TUPLES = tuple(combinations(range(WIDTH), 2)) + tuple(combinations(range(WIDTH), 3))
ENTRIES = (((), 0.),) + tuple((term, delta) for term in TUPLES for delta in DELTAS)
MASKS = np.array([sum(1 << i for i in term) for term in TUPLES])
SIGNS = ((np.arange(1 << WIDTH)[:, None] >> np.arange(WIDTH)) % 2 * 2 - 1).astype(np.int8)
PARITY = np.array([(-1)**len(term) for term in TUPLES])


def correction(entry):
    term, delta = ENTRIES[entry]
    return delta * SIGNS[:, term].prod(axis=1)


def walsh(values):
    """E[f(X) product_{i in term} X_i] for every eligible physical tuple."""
    x = values.copy()
    span = 1
    while span < len(x):
        blocks = x.reshape(-1, 2, span)
        a, b = blocks[:, 0].copy(), blocks[:, 1].copy()
        blocks[:, 0], blocks[:, 1] = a + b, a - b
        span *= 2
    return PARITY * x[MASKS] / len(x)


def all_totals(baseline, theta, truth_eta):
    """Both exogenous signs and the entire feature cube, exact uniform expectation."""
    def values(logit):
        return (np.logaddexp(0., logit) - theta * logit,
                np.square(logit - truth_eta))
    origin = values(baseline)
    out = [np.empty(len(ENTRIES)), np.empty(len(ENTRIES))]
    for field, v in enumerate(origin):
        out[field][0] = np.mean(v)
    for j, d in enumerate(DELTAS):
        plus, minus = values(baseline+d), values(baseline-d)
        for field, (u, v) in enumerate(zip(plus, minus)):
            out[field][1+j::4] = (u+v).mean()/2 + walsh((u-v).mean(axis=0)/2)
    return out


def geometry(seed, law):
    coords = list(range(WIDTH))
    random.Random(seed+1_000_000).shuffle(coords)
    h, a, b, c, d, e = coords[:6]
    child = {"shared":(a,b,c), "one_overlap":(a,c,d), "disjoint":(c,d,e),
             "pair":(c,d), "stationary":()}[law]
    u = ENTRIES.index((tuple(sorted((a,b))), 1.))
    v = ENTRIES.index((tuple(sorted(child)), -1.)) if child else 0
    return h, u, v


def family(mode, anchor, ranked, v, fixed):
    a = ENTRIES[anchor][0]
    shifted = tuple(sorted((i+1)%WIDTH for i in a))
    if mode == "named":
        term = ENTRIES[v][0]
        keep = {term} if term and a != term else set()
    elif mode in ("flat", "immediate"):
        keep = {t for t in TUPLES if len(t)==3}
    elif mode in ("served_parent", "ranked_generator", "shifted_parent"):
        parent = ENTRIES[ranked][0] if mode == "ranked_generator" else shifted if mode == "shifted_parent" else a
        keep = {t for t in TUPLES if parent and len(t)==3 and set(parent)<=set(t)}
    elif mode == "pair_residual":
        keep = {t for t in TUPLES if len(t)==2 and t!=a}
    else:
        return np.array([fixed], dtype=int)
    return np.array([0]+[i for i,(t,d) in enumerate(ENTRIES) if t in keep])


def evaluate_cube(main, u, v, a):
    q_logit = .4*np.array([[-1.], [1.]]) + .65*SIGNS[:, main]
    truth_eta = q_logit + correction(u) + correction(v)
    theta = 1 / (1+np.exp(-truth_eta))
    baseline = q_logit + correction(a)
    risks, errors = all_totals(baseline, theta, truth_eta)
    bayes = np.mean(np.logaddexp(0., truth_eta) - theta*truth_eta)
    true_terms = sorted(i for i in (u, v) if i)
    true_coeffs = {ENTRIES[i][0]:ENTRIES[i][1] for i in true_terms}
    for residual, (term, delta) in enumerate(ENTRIES):
        coef = Counter({ENTRIES[a][0]: ENTRIES[a][1]}) if a else Counter()
        if residual:
            coef[term] += delta
        err = sum((coef[t]-true_coeffs.get(t,0))**2 for t in coef.keys() | true_coeffs.keys())
        assert abs(err-errors[residual]) < 1e-12
    return risks, abs(errors)<1e-12, float(bayes), baseline, theta


def fixture():
    output = {}
    for law in LAWS:
        h, u, v = geometry(6781, law)
        alternatives = (u, u-1, 0, 4 if (u-1)//4 != 0 else 8)
        for a in alternatives:
            risks, exact, bayes, baseline, theta = evaluate_cube(h, u, v, a)
            # Direct probability-domain Bernoulli loss for every possible residual.
            direct = []
            for r in range(len(ENTRIES)):
                eta = baseline + correction(r)
                p = 1/(1+np.exp(-eta))
                direct.append(np.mean(-theta*np.log(p)-(1-theta)*np.log1p(-p)))
            assert np.max(np.abs(risks-direct)) < 1e-14
            output[str((law,a))] = dict(bayes=bayes,anchor=a,truth=[u,v],
                max_error=float(np.max(np.abs(risks-direct))),exact_residuals=np.flatnonzero(exact).tolist())
    (HERE/"population_fixture.json").write_text(json.dumps(dict(status="PASS",seed=6781,
        cube_rows=8192, entries=len(ENTRIES), fixtures=output),indent=2)+"\n")


def process(law, seed, pack):
    main, u, v = geometry(seed, law)
    get = lambda k: pack[f"seed_{seed}_{k}"]
    active = get("active_ids")
    oracle = get("oracle_active_ids")
    assert np.array_equal(np.sort(get("true_entry_ids")[-1]), sorted([u,v]))
    a_path, p_path = get("anchor_ids"), get("ranked_parent_ids")
    rows = []
    cube = {}
    for ci, delay in enumerate((2,1)):
        a = int(a_path[ci,1,24])
        ranked = int(p_path[ci,1,24])
        anchor_kind = ("correct" if a==u else "empty" if a==0 else
                       "wrong_coefficient" if ENTRIES[a][0]==ENTRIES[u][0] else "wrong_pair")
        for phase, lo, hi, signal in (("stable",24,56,0),("changed",56,216,v)):
            for mi, mode in enumerate((*MODES,"named")):
                held = a if mode!="base" else 0
                key = held, signal
                if key not in cube:
                    cube[key] = evaluate_cube(main, u, signal, held)[:3]
                risks, exact, bayes = cube[key]
                states = active[ci,mi,lo:hi] if mi<len(MODES) else oracle[ci,lo:hi]
                residuals=[]
                for st in states:
                    terms=list(map(int,st))
                    if held:
                        terms.remove(held)
                    residuals.append(next((t for t in terms if t>0),0))
                ids=family(mode, a, ranked, v, residuals[0])
                assert set(residuals)<=set(ids)
                minimum=float(risks[ids].min())
                winners=ids[risks[ids]<minimum+1e-13]
                target_tuple=ENTRIES[signal][0]
                rows.append(dict(law=law,seed=seed,delay=delay,phase=phase,policy=mode,
                    actual_anchor=a,ranked_pair=ranked,anchor_stratum=anchor_kind,
                    physical_target_reachable=int(not signal or any(ENTRIES[i][0]==target_tuple for i in ids)),
                    signed_residual_reachable=int(signal in ids),exact_function_representable=int(exact[ids].any()),
                    library_size=len(ids),bayes=bayes,best_residual=int(min(winners)),
                    tied_best=len(winners),best_risk=minimum,excess_above_bayes=minimum-bayes,
                    exact_issued_blocks=int(exact[residuals].sum()),denominator_blocks=hi-lo,
                    mean_issued_population_risk=float(risks[residuals].mean()),
                    excess_over_library_optimum=float(risks[residuals].mean()-minimum)))
    return rows


def main():
    rows=[]
    for law in LAWS:
        with np.load(OUT/f"{law}.npz") as f:
            for seed in range(91600,91624):
                rows.extend(process(law,seed,f))
    with (OUT/"population.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print("Full-support population risks verified for",len(rows),"arm/phase/seed/clock records")


if __name__ == "__main__":
    import sys
    fixture() if "--fixture" in sys.argv else main()
