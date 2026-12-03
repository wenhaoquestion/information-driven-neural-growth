"""Reconstruct all-single comparisons on the released supplemental Spokane panels."""

import csv
from datetime import datetime
import gzip
import hashlib
from itertools import combinations, groupby
import json
import math
from pathlib import Path

import numpy as np


EVAL = Path(__file__).resolve().parents[1]/"evaluation"
THRESHOLD = math.log(10.)
TABLE_OFFSETS = (-1., -.5, .5, 1.)
LOCK = "6b5003256f53475588ae26c5ee3c0d6681f005917128975b120658b837a96c6f"
HASHES = {"panels.csv.gz": "34f77cf438ded1e24b4b64c0fa78d3a098cbd11277bb458511f56cc711ec002f",
          "issues.jsonl.gz": "c29bcbd3f1d0574b95d1316ec98e28c80243e2c6ed4f9b83ee01c7d8410dc0dd",
          "domain.json": "4e3cc3e909e6d51a62adfefafcafcaa78be496d0a66d3854c54b202a9b191cd8"}


def sealed_inputs():
    receipt = json.loads((EVAL/"execution_receipt.json").read_text())
    assert receipt["original_status"] == "unavailable_under_original_source_registration"
    assert receipt["analysis_status"] == "supplemental_after_source_resolution_amendment"
    assert receipt["supplemental_lock_sha256"] == LOCK
    assert hashlib.sha256((EVAL/"supplemental_lock.json").read_bytes()).hexdigest() == LOCK
    for path, digest in HASHES.items():
        assert hashlib.sha256((EVAL/path).read_bytes()).hexdigest() == receipt["sha256"][path] == digest
    domain = json.loads((EVAL/"domain.json").read_text())
    axes = [0]*23+[1]*11+[2]*3
    pairs = [(i, j) for i, j in combinations(range(37), 2) if axes[i] != axes[j]]
    assert domain["entries"] == [None]+[[i, j, d] for i, j in pairs for d in TABLE_OFFSETS]
    with gzip.open(EVAL/"issues.jsonl.gz", "rt") as stream:
        issues = {}
        for line in stream:
            event = json.loads(line)
            if event["kind"] == "issue" and event["phase"] == "scored":
                key = (event["clock"], int(event["block"]))
                assert key not in issues
                issues[key] = event
    assert len(issues) == 48
    return domain, np.array(pairs), issues


def score_month(rows, event, domain, pairs):
    stamps = [datetime.fromisoformat(row["timestamp"]) for row in rows]
    assert all(row["month"] == event["month"] and row["issue_time"] == event["issue_time"] for row in rows)
    assert len(stamps) == len(set(stamps)) and stamps == sorted(stamps)
    z = np.array([[s.hour >= h for h in range(1, 24)]+[s.month >= m for m in range(2, 13)]
                  +[s.weekday() < 5, s.weekday() == 5, s.weekday() == 6] for s in stamps], dtype=np.int8).reshape(-1, 37)
    z = 2*z-1
    q = np.array([float(row["p_base"]) for row in rows])
    base_logit = np.log(q)-np.log1p(-q)
    products = z[:, pairs[:, 0]]*z[:, pairs[:, 1]]
    offsets = np.column_stack((np.zeros(len(rows)), (products[:, :, None]*TABLE_OFFSETS).reshape(len(rows), 1420)))
    assert offsets.shape == (len(rows), 1421)
    labels = np.array([int(row["y"]) if row["y"] else -1 for row in rows])
    assert np.isin(labels, [-1,0,1]).all()
    mask = labels >= 0
    label_sign = 1-2*labels[mask]
    prob = {arm: np.array([float(row[f"p_{arm}"]) for row in rows]) for arm in domain["policies"]}

    panel_hash = hashlib.sha256()
    for a in domain["policies"]:
        panel_hash.update(prob[a].astype(">f8").tobytes())
    for a in ("protected", "repair"):
        column = [row[f"shadow_{a}"] for row in rows]
        if any(column):
            assert all(column)
            panel_hash.update(np.array(column, dtype=">f8").tobytes())
    assert panel_hash.hexdigest() == event["panel_sha256"]

    logits = {}
    err = 0.
    for arm in ("protected", "repair", "fixed", "anchor", "immediate"):
        eta = base_logit.copy()
        for idx in event["arms"][arm]["served_ids"]:
            eta += offsets[:, idx]
        logits[arm] = eta
        exp = np.exp(-np.abs(eta))
        predicted = np.where(eta >= 0, 1/(1+exp), exp/(1+exp))
        err = max(err, float(np.max(np.abs(prob[arm]-predicted), initial=0.)))
    assert err <= 5e-15
    a, b = (event["arms"]["protected"][key] for key in ("anchor_id", "residual_id"))
    data = {"month": event["month"], "a": a, "b": b, "intended": len(rows), "n": int(mask.sum()),
            "max_probability_error": err}
    if not a or not b:
        return data

    single = np.logaddexp(0., label_sign[:, None]*(base_logit[mask, None]+offsets[mask])).sum(axis=0)
    # Independent odds calculation. For each original pair, split the rows
    # by its sign and aggregate four loss increments over the issued base.
    ds = np.array(TABLE_OFFSETS)
    q_valid = q[mask, None]
    y_valid = labels[mask, None]
    plus = np.log1p(q_valid*np.expm1(ds))-y_valid*ds
    minus = np.log1p(q_valid*np.expm1(-ds))+y_valid*ds
    paired = (products[mask] > 0).T @ plus + (products[mask] < 0).T @ minus
    base_loss = -np.where(labels[mask], np.log(q[mask]), np.log1p(-q[mask])).sum()
    verified = base_loss+np.r_[0., paired.ravel()]
    np.testing.assert_allclose(single, verified, atol=2e-10, rtol=0.)
    losses = {name: float(np.logaddexp(0., label_sign*eta[mask]).sum()) for name, eta in logits.items()}
    for arm, value in losses.items():
        stored = -np.where(labels[mask], np.log(prob[arm][mask]), np.log1p(-prob[arm][mask])).sum()
        assert math.isclose(value, stored, rel_tol=0, abs_tol=1e-10)
    assert abs(losses["anchor"]-single[a]) < 1e-10
    data.update(single=single, loss=losses)
    return data


def best(losses):
    # Return the first canonical ID at a numerical tie (the gain uses the actual minimum).
    minimum = float(losses.min())
    return int(np.flatnonzero(losses <= minimum+1e-10)[0]), minimum


def summarize(months):
    observed = [m for m in months if m["a"] and m["b"]]
    scored = [m for m in observed if m["n"]]
    counts = {"both_positive": 0, "both_threshold": 0, "best_positive": 0, "best_threshold": 0}
    monthly_min = 0.
    print("Month    intended valid A     B   A-only−G B-only−G  best-ID  best−G")
    for m in observed:
        if not m["n"]:
            print(m["month"], m["intended"], 0, "no valid labels")
            continue
        idx, least = best(m["single"])
        g = m["loss"]["protected"]
        ga, gb, all_gain = m["single"][m["a"]]-g, m["single"][m["b"]]-g, least-g
        counts["both_positive"] += int(min(ga, gb) > 1e-10)
        counts["both_threshold"] += int(min(ga, gb) >= THRESHOLD)
        counts["best_positive"] += int(all_gain > 1e-10)
        counts["best_threshold"] += int(all_gain >= THRESHOLD)
        monthly_min += least
        print(f"{m['month']} {m['intended']:5} {m['n']:5} {m['a']:4} {m['b']:4} "
              f"{ga:9.3f} {gb:9.3f} {idx:7} {all_gain:9.3f}")
    pooled = np.sum([m["single"] for m in scored], axis=0) if scored else np.zeros(1421)
    idx, least = best(pooled)
    total = math.fsum(m["loss"]["protected"] for m in scored)
    gain = {name: math.fsum(m["loss"][name] for m in scored)-total for name in ("repair", "fixed", "anchor")}
    gain["residual_only"] = math.fsum(m["single"][m["b"]] for m in scored)-total
    print("A+B months, nonempty, intended, valid:", len(observed),len(scored),
          sum(m["intended"] for m in observed), sum(m["n"] for m in observed))
    print("Qualification counts:", counts)
    print(f"Protected {total:.9f}, pooled fixed-single {idx} loss {least:.9f} gain {least-total:.9f}, "
          f"monthwise-best gain {monthly_min-total:.9f}")
    print("Pooled control minus protected:", {k: round(v, 9) for k,v in gain.items()})
    print("Maximum issued-probability reconstruction error:", max(m["max_probability_error"] for m in months))


def main():
    domain, pairs, issues = sealed_inputs()
    data = {clock: [] for clock in ("delayed","prompt")}
    seen = set()
    with gzip.open(EVAL/"panels.csv.gz", "rt") as stream:
        for key, batch in groupby(csv.DictReader(stream), lambda r: (r["clock"], int(r["block"]))):
            if key in issues:
                assert key not in seen
                seen.add(key)
                data[key[0]].append(score_month(list(batch), issues[key], domain, pairs))
    for key in set(issues)-seen:
        assert issues[key]["panel_sha256"] == hashlib.sha256(b"").hexdigest()
        data[key[0]].append(score_month([], issues[key], domain, pairs))
    for clock, months in data.items():
        assert len(months) == 24
        print("\n"+clock)
        summarize(sorted(months, key=lambda m: m["month"]))


if __name__ == "__main__":
    main()
