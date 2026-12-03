"""Verify the sealed 2024–2025 pedestrian H=8 issues and reviews without fitting."""

from collections import Counter, defaultdict
import csv
from datetime import datetime
import gzip
import hashlib
from itertools import groupby
import json
import math
from pathlib import Path

import numpy as np


EVAL = Path(__file__).resolve().parents[1] / "evaluation"
RECEIPT = "42989fe40ceddef96d0b83f7c0753e1ade672322678b352c0d484c49d0f9ab7c"
PRIMARY = ("fit8", "coarse8")
SCORED = (*PRIMARY, "fit1", "base", "fixed_fit", "bank")


def sha(name):
    with (EVAL / name).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read_json(name):
    return json.loads((EVAL / name).read_bytes())


def check():
    receipt = read_json("execution_receipt.json")
    assert sha("execution_receipt.json") == RECEIPT
    for name in ("panels.csv.gz", "issues.jsonl.gz", "work.json", "domain.json"):
        assert sha(name) == receipt["sha256"][name]
    assert receipt["protocol_lock_sha256"] == sha("protocol_lock.json")
    work = read_json("work.json")["clocks"]
    results = read_json("results.json")
    assert results["source_panel_sha256"] == sha("panels.csv.gz")
    domain = read_json("domain.json")
    terms = domain["physical_terms"]
    issues = {}
    reviews = {}
    progresses = {}
    with gzip.open(EVAL / "issues.jsonl.gz", "rt") as fh:
        for line in fh:
            obj = json.loads(line)
            clock = obj["clock"]
            if obj["kind"] == "issue":
                issues[clock, obj["block"]] = obj
            for arm in PRIMARY:
                arrival = obj["release"].get(arm)
                if not arrival:
                    continue
                if (p := arrival["progress"]) is not None:
                    key = (clock, arm, p["block_id"])
                    assert key not in progresses
                    progresses[key] = p
                if (r := arrival["review"]) is not None:
                    key = (clock, arm, r["origin"])
                    assert key not in reviews and r["terminal"] == (obj["kind"] == "terminal")
                    reviews[key] = r
    preliminary = defaultdict(Counter)
    sums = defaultdict(lambda: defaultdict(list))
    states = defaultdict(list)
    gains = {}
    nrows = {}
    fit_nom = []
    panelmeta = {}
    with gzip.open(EVAL / "panels.csv.gz", "rt") as fh:
        for (clock, t), group in groupby(
            csv.DictReader(fh), key=lambda row: (row["clock"], int(row["block"]))
        ):
            rows = list(group)
            valid = np.array([r["y"] != "" for r in rows])
            nrows[clock, t] = int(sum(valid))
            if t < 24:
                continue
            assert len(rows) % 2 == 0 and valid.all()
            dirn = np.array([r["direction"] for r in rows])
            times = [datetime.fromisoformat(r["timestamp"]) for r in rows]
            assert times[::2] == times[1::2] and all(a < b for a, b in zip(times[::2], times[2::2]))
            assert np.all(dirn[::2] == "northbound") and np.all(dirn[1::2] == "southbound")
            y = np.array([int(r["y"]) for r in rows])
            assert np.isin(y, [0, 1]).all()
            signature = (tuple(times[::2]), y.tobytes())
            if clock == "delayed":
                panelmeta[t] = signature
            else:
                assert panelmeta[t] == signature
            signs = (
                2
                * np.array(
                    [
                        [tm.hour >= j for j in range(1, 24)]
                        + [
                            tm.weekday() < 5,
                            tm.weekday() == 5,
                            tm.weekday() == 6,
                            d == "northbound",
                        ]
                        for tm, d in zip(times, dirn)
                    ],
                    dtype=np.int8,
                )
                - 1
            )
            pred = {a: np.array([float(row["p_" + a]) for row in rows]) for a in SCORED}
            assert all(((p > 0) & (p < 1)).all() for p in pred.values())

            def ll(p):
                return np.where(y == 1, np.log(p), np.log1p(-p))

            llh = {a: ll(p) for a, p in pred.items()}
            for a in SCORED:
                sums[clock][a].extend(-llh[a])
            delta = llh["coarse8"] - llh["fit8"]
            sums[clock]["delta"].extend(delta)
            sums[clock]["north"].extend(delta[::2])
            sums[clock]["south"].extend(delta[1::2])
            logq = np.log(pred["base"]) - np.log1p(-pred["base"])

            def original(ident, d):
                eta = logq.copy()
                if ident:
                    eta += d * np.prod(signs[:, terms[ident]], axis=1)
                return 1 / (1 + np.exp(-eta))

            for a in PRIMARY:
                info = issues[clock, t]["arms"][a]
                w = preliminary[clock, a]
                assert info["anchor_id"] == 0
                state = (info["incumbent_id"], info["incumbent_coef"])
                states[clock, a].append(state)
                np.testing.assert_allclose(pred[a], original(*state), atol=4e-16, rtol=0)
                if not state[0]:
                    assert np.array_equal(pred[a], pred["base"])
                w["served_residual_products"] += len(rows) * bool(state[0])
                w["nonempty_issues"] += bool(state[0])
                if ranking := info["ranking"]:
                    w["history_searches"] += 1
                    h = sum(nrows[clock, b] for b in ranking["history_block_ids"])
                    assert h == ranking["history_valid_rows"]
                    w["history_reread_valid_rows"] += h
                    w["ranked_entries"] += ranking["neighborhood_size"]
                if info["nominee_id"] is not None:
                    r = reviews[clock, a, t]
                    assert (info["nominee_id"], info["nominee_coef"]) == (
                        r["nominee_id"],
                        r["nominee_coef"],
                    )
                    w["nominations"] += 1
                    if a == "fit8":
                        fit_nom.append(abs(info["nominee_coef"]))
                has_shadow = info["shadow_id"] is not None
                assert all(bool(row["shadow_" + a]) == has_shadow for row in rows)
                if has_shadow:
                    shadow = np.array([float(row["shadow_" + a]) for row in rows])
                    inc = np.array([float(row["shadow_inc_" + a]) for row in rows])
                    assert np.array_equal(inc, pred[a])
                    np.testing.assert_allclose(
                        shadow, original(info["shadow_id"], info["shadow_coef"]), atol=4e-16, rtol=0
                    )
                    p = progresses[clock, a, t]
                    assert (p["origin"], p["shadow_index"]) == (
                        info["review_origin"],
                        info["shadow_index"],
                    )
                    w["shadow_panels"] += 1
                    w["shadow_rows_issued"] += len(rows)
                    key = "used" if p["used"] else "discarded"
                    w[key + "_shadow_panels"] += 1
                    w[key + "_shadow_rows"] += len(rows)
                    if p["used"]:
                        g = math.fsum(ll(shadow) - llh[a])
                        assert abs(g - p["gain"]) < 2e-10
                        gains[clock, a, t] = g
                    else:
                        assert p["discarded"] and p["gain"] is None
    print("absolute H=8 fitted nominee range", min(fit_nom), max(fit_nom))
    for clock in ("delayed", "prompt"):
        totals = {k: math.fsum(v) for k, v in sums[clock].items()}
        expected = results["clocks"][clock]["all"]
        assert len(sums[clock]["delta"]) == expected["intended"] == expected["settled"] == 35080
        assert (
            abs(totals["delta"] - expected["comparisons"]["fit8_minus_coarse8"]["paired_nats"])
            < 1e-9
        )
        assert all(abs(totals[a] - expected["arms"][a]["loss_nats"]) < 1e-9 for a in SCORED)
        print(clock, "losses and directional fit-minus-coarse", totals)
        for a in PRIMARY:
            w = preliminary[clock, a]
            counters = work[clock]["after_terminal"]["arms"][a]["scored"]
            for (c, arm, t), r in reviews.items():
                if (c, arm) != (clock, a):
                    continue
                used = [b for b in r["issued_issue_ids"] if b not in r["discarded_issue_ids"]]
                assert len(used) == r["panels_used"] and used[-1] == r["block_id"]
                trail = np.cumsum([gains[c, arm, b] for b in used])
                assert (
                    np.all(abs(trail[:-1]) < math.log(10))
                    and abs(trail[-1] - r["cumulative_gain"]) < 1e-9
                )
                reason = (
                    "upper"
                    if trail[-1] >= math.log(10)
                    else "lower"
                    if trail[-1] <= -math.log(10)
                    else "horizon"
                    if len(used) == 8
                    else "terminal_censored"
                )
                assert r["reason"] == reason and r["qualified"] == (reason == "upper")
                assert r["installed"] == (reason == "upper" and not r["terminal"])
                w["reviews"] += 1
                w[
                    {
                        "upper": "upper_crossings",
                        "lower": "lower_crossings",
                        "horizon": "horizon_stops",
                        "terminal_censored": "terminal_censored",
                    }[reason]
                ] += 1
                if r["installed"]:
                    w["installations"] += 1
                    idx = r["effective_issue_id"]
                    assert states[clock, a][idx - 24] == (r["nominee_id"], r["nominee_coef"])
                    print(
                        "  first service",
                        issues[clock, idx]["month"],
                        r["nominee_id"],
                        r["nominee_coef"],
                        len(used),
                        trail[-1],
                    )
            for k, v in w.items():
                if k != "nonempty_issues":
                    assert counters[k] == v, (clock, a, k)
            assert (
                counters["pending_payload_bytes_written"]
                == 35 * 35080 + 16 * w["shadow_rows_issued"]
            )
            if a == "coarse8":
                assert counters["history_candidate_rows"] == 277 * w["history_reread_valid_rows"]
                assert counters["history_offset_losses"] == 4 * w["history_reread_valid_rows"]
            else:
                n = 69 * w["history_searches"]
                assert counters["fit_physical_tuples"] == counters["fit_interior_terms"] == n
                assert (
                    counters["fit_bisect_steps"] == 41 * n
                    and counters["fit_derivative_evaluations"] == 43 * n
                )
            print(" ", a, dict(w), "pending writes", counters["pending_payload_bytes_written"])


if __name__ == "__main__":
    check()
