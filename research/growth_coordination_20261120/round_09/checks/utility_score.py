"""Rescore already-issued empirical forecasts at three registered action thresholds."""

from contextlib import contextmanager
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
EVAL = HERE.parent / "evaluation"
PREVIOUS = HERE.parents[1] / "round_08/evaluation"
PROTOCOL_SHA = "8e393948579e5b719180ba22e91e1774f930cb5a2238419c2fe37a88e65b6d1d"
STREAMS = ("seattle", "i94", "beijing", "jc", "air")
FIXED = ("main", "fixed4", "full", "prior_ftrl", "prior_additive4", "prior_fixed3",
         "prior_fixed4", "prior_full", "prior_fixed3_share", "prior_fixed4_share", "prior_full_share")
TARGET = "filtered_early"
ALWAYS, NEVER = "always_act", "never_act"


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


@contextmanager
def source_outcomes(stream):
    if stream == "seattle":
        sys.path.insert(0, str(EVAL / "new_source"))
        from source import iter_stream
        yield ((t.isoformat(), y) for t, _, _, y, deployed in iter_stream() if deployed)
    else:
        with gzip.open(PREVIOUS / "ledgers" / f"{stream}.csv.gz", "rt", newline="") as f:
            yield ((r["timestamp"], int(r["y"])) for r in csv.DictReader(f))


def probabilities_and_labels(stream, path):
    with gzip.open(path, "rt", newline="") as f, source_outcomes(stream) as source:
        rows = csv.DictReader(f)
        arms = [k.removeprefix("p_") for k in rows.fieldnames if k.startswith("p_")]
        logits = [k.removeprefix("eta_") for k in rows.fieldnames if k.startswith("eta_")]
        p = {arm: [] for arm in arms}
        eta = {arm: [] for arm in logits}
        labels = []
        sample_start = None
        for i, (r, (stamp, y)) in enumerate(zip(rows, source, strict=True)):
            if i == 0:
                first_stamp, sample_start = stamp, int(r["sample"])
            assert (r["timestamp"], int(r["y"]), int(r["sample"])) == (stamp, y, sample_start + i)
            labels.append(y)
            for arm in p:
                p[arm].append(float(r["p_" + arm]))
            for arm in eta:
                eta[arm].append(float(r["eta_" + arm]))
        assert labels and set(labels) == {0, 1}
        return (np.asarray(labels), {a: np.asarray(v) for a, v in p.items()},
                {a: np.asarray(v) for a, v in eta.items()}, (first_stamp, stamp))


def reliability(p, y):
    idx = np.searchsorted(np.arange(1, 10) / 10, p, side="right")
    bins = []
    for i in range(10):
        mask = idx == i
        n = int(mask.sum())
        if n >= 100:
            bins.append(dict(tenths_index=i, n=n, mean_probability=float(p[mask].mean()),
                             observed_fraction=float(y[mask].mean())))
    return dict(bins=bins, observations_in_omitted_bins=len(y) - sum(b["n"] for b in bins))


def decision(d, y, fp_tenths):
    fp = int(np.count_nonzero(d & (y == 0)))
    fn = int(np.count_nonzero(~d & (y == 1)))
    cost = (fp_tenths * fp + (10 - fp_tenths) * fn) / 10
    return dict(alerts=int(d.sum()), fp=fp, fn=fn, weighted_cost=cost, cost_per_1000=cost*1000/len(y))


def changes(candidate, control, y, fp_tenths):
    alert, withdraw = candidate & ~control, ~candidate & control
    change = {"added_true": int((alert & (y == 1)).sum()), "added_false": int((alert & (y == 0)).sum()),
              "removed_true": int((withdraw & (y == 1)).sum()), "removed_false": int((withdraw & (y == 0)).sum())}
    change["changed"] = sum(change.values())
    delta_tenths = fp_tenths * (change["added_false"] - change["removed_false"]) + (
        10 - fp_tenths) * (change["removed_true"] - change["added_true"])
    change["cost_delta_per_1000"] = delta_tenths * 100 / len(y)
    return change


def score(stream, report):
    base = EVAL / "new_source" if stream == "seattle" else EVAL
    path = base / "ledgers" / f"{stream}.csv.gz"
    digest = sha(path)
    assert digest == report["ledger_sha256"]
    y, predictions, eta, span = probabilities_and_labels(stream, path)
    assert len(y) == report["n"]
    brier, log_loss, bins = {}, {}, {}
    for arm, p in predictions.items():
        assert np.isfinite(p).all() and np.all((p >= 0) & (p <= 1))
        if arm in eta:
            loss = np.logaddexp(0., (1 - 2*y) * eta[arm])
        else:
            observed_prob = np.where(y, p, 1-p)
            assert np.all(observed_prob > 0.)
            loss = -np.log(observed_prob)
        log_loss[arm] = math.fsum(loss)
        assert abs(log_loss[arm] - report["loss_nats"][arm]) < 1e-8
        brier[arm] = float(np.mean((p-y)**2))
        bins[arm] = reliability(p, y)
    fixed = sorted(set(FIXED).intersection(predictions))
    best_probability = min(fixed, key=log_loss.__getitem__)
    thresholds = {}
    for fp_tenths in (2, 5, 8):
        t = fp_tenths / 10
        ds = {arm: p >= t for arm, p in predictions.items()}
        ds.update({ALWAYS: np.ones(len(y), bool), NEVER: np.zeros(len(y), bool)})
        metrics = {arm: decision(d, y, fp_tenths) for arm, d in ds.items()}
        best_cost = min(fixed, key=lambda arm: metrics[arm]["weighted_cost"])
        contrasts = {}
        for arm, d in ds.items():
            m = metrics[arm]
            if t == .5 and arm in predictions:
                registered = report["actions_at_half"][arm]
                assert (m["alerts"], m["fp"], m["fn"]) == (
                    registered["alerts"], registered["false_alarms"], registered["misses"])
            if arm == TARGET:
                continue
            change = changes(ds[TARGET], d, y, fp_tenths)
            expected = metrics[TARGET]["cost_per_1000"] - m["cost_per_1000"]
            assert math.isclose(expected, change["cost_delta_per_1000"], abs_tol=1e-10)
            contrasts[arm] = change
        thresholds[f"{t:.2f}"] = {"metrics": metrics, "filtered_early_minus": contrasts,
                                 "lowest_cost_fixed": best_cost}
    return dict(ledger_sha256=digest, span=span, n=len(y), positives=int(y.sum()),
                lowest_log_loss_fixed=best_probability, fixed_candidates=fixed,
                log_loss_nats=log_loss, brier=brier, reliability=bins, thresholds=thresholds)


def main():
    assert sha(HERE / "utility_protocol.md") == PROTOCOL_SHA
    results = {}
    for stream in STREAMS:
        base = EVAL / "new_source" if stream == "seattle" else EVAL
        report = json.loads((base / "results.json").read_text())["streams"][stream]
        results[stream] = score(stream, report)
    (HERE / "utility_results.json").write_text(json.dumps(
        {"protocol_sha256": PROTOCOL_SHA, "streams": results}, separators=(",", ":"), allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
