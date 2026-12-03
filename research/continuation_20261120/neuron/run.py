"""Reproduce the frozen two-world, finite-support split experiment."""
import argparse
import csv
import fcntl
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import platform
import resource
import sys
import time

for setting in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[setting] = "1"

import numpy as np

HERE = Path(__file__).resolve().parent
LOCK = HERE.parents[1] / "pivot_20261024" / "TRAINING.lock"
LEVELS = (-1., -.5, 0., .5, 1.)
X = np.array([(*x, 1.) for x in itertools.product(LEVELS, LEVELS, (-1., 1.), (-1., 1.), (-1., 1.))])
CHECKPOINTS = (512, 4096, 32768)
WAGERS = np.array([1/32, 1/16, 1/8, 1/4, 1/2, 3/4])
FIT_N = 1024
STEPS = 400
EPS = .8


def logistic(z):
    return np.exp(-np.logaddexp(0., -z))


def loss(logit, label):
    return np.logaddexp(0., logit) - label * logit


def forward(params):
    mid = np.tanh(X @ params[:-2])
    return mid @ params[-2] + params[-1, 0]


def make_init(rng, width):
    params = rng.normal(0., .4, (X.shape[1] + 2, width))
    params[-1, :] = 0.
    return params


def train(initial, counts, ones):
    """All data, one gradient per update. Duplicate support rows are aggregated."""
    params = initial.copy()
    m, s = np.zeros_like(params), np.zeros_like(params)
    for step in range(1, STEPS + 1):
        mid = np.tanh(X @ params[:-2])
        logit = mid @ params[-2] + params[-1, 0]
        errors = (counts * logistic(logit) - ones) / counts.sum()
        grad = np.zeros_like(params)
        grad[:-2] = X.T @ (errors[:, None] * params[-2] * (1.-mid**2))
        grad[-2] = errors @ mid
        grad[-1, 0] = errors.sum()
        m = .9 * m + .1 * grad
        s = .999 * s + .001 * grad**2
        params -= .025 * (m / (1.-.9**step)) / (np.sqrt(s / (1.-.999**step)) + 1e-8)
    return params


def split(parent, direction, amplitude):
    children = np.repeat(parent, 2, axis=1)
    children[:-2, 0] += amplitude * direction
    children[:-2, 1] -= amplitude * direction
    children[-2] *= .5
    return forward(children)


def sample(rng, probabilities, n):
    indices = rng.integers(len(X), size=n)
    labels = (rng.random(n) < probabilities[indices]).astype(int)
    return indices, labels


def histogram(indices, labels):
    return np.bincount(indices, minlength=len(X)), np.bincount(indices, weights=labels, minlength=len(X))


def gains_by_label(parent_logit, child_logit):
    return np.stack([loss(parent_logit, y) - loss(child_logit, y) for y in (0, 1)])


def approval(gains, indices, labels):
    scale = np.max(np.abs(gains))
    signed = gains[labels, indices]
    decisions = {}
    first = 0
    for n in CHECKPOINTS:
        # Accumulate grouped log factors to avoid holding n-by-number-of-wagers arrays.
        counts = np.bincount(2 * indices[:n] + labels[:n], minlength=2 * len(X))
        if scale > 0.:
            log_factors = np.log1p(gains.T.reshape(-1, 1) / scale * WAGERS)
            capitals = counts @ log_factors
            mixture = float(np.logaddexp.reduce(capitals) - math.log(len(WAGERS)))
        else:
            mixture = 0.
        if not first and mixture >= math.log(20):
            first = n
        decisions[f"approved_{n}"] = int(first > 0)
        decisions[f"log_e_{n}"] = mixture
        decisions[f"positive_mean_{n}"] = int(signed[:n].mean() > 0.)
    decisions["first_approval"] = first
    decisions["labels_used"] = first or CHECKPOINTS[-1]
    return decisions


def experiment(world, seed):
    children = np.random.SeedSequence([20261120, int(world == "capacity"), seed]).spawn(5)
    fit_rng, gate_rng, init_rng, wide_rng, random_rng = map(np.random.default_rng, children)
    oracle = np.array([1.6, 0, 0, 0, 0, .35, 4., -.2])[:, None]
    teacher = forward(oracle)
    if world == "capacity":
        axis = np.eye(X.shape[1])[1]
        teacher = split(oracle, axis, 2.4)
    p = logistic(teacher)
    indices, labels = sample(fit_rng, p, FIT_N)
    counts, ones = histogram(indices, labels)
    parent = train(make_init(init_rng, 1), counts, ones) if world == "capacity" else oracle
    parent_logit = forward(parent)
    mid = np.tanh(X @ parent[:-2, 0])
    score = (logistic(parent_logit) * counts - ones) / FIT_N
    weights = score * parent[-2, 0] * (-2 * mid * (1. - mid**2))
    values, vectors = np.linalg.eigh(X.T @ (weights[:, None] * X))
    noise = random_rng.normal(size=X.shape[1])
    noise /= np.linalg.norm(noise)
    directions = (("spectral", vectors[:, 0]), ("random", noise))
    assert np.allclose(split(parent, noise, 0.), parent_logit, atol=1e-12, rtol=0.)
    parent_risk = loss(parent_logit, p).mean()
    assert abs(loss(teacher, p).mean() + np.mean(p*np.log(p) + (1-p)*np.log1p(-p))) < 2e-14
    tiny = 1e-3
    test_gains = gains_by_label(parent_logit, split(parent, vectors[:, 0], tiny))
    numeric = -2 * ((counts-ones) @ test_gains[0] + ones @ test_gains[1]) / FIT_N / tiny**2
    assert abs(numeric - values[0]) < 3e-6, (numeric, values[0])
    # The audit stream starts after the candidate and its independent random comparator are fixed.
    audit_i, audit_y = sample(gate_rng, p, CHECKPOINTS[-1])
    row = dict(world=world, seed=seed, fit_labels=FIT_N, lambda_min=values[0],
               bayes_risk=loss(teacher, p).mean(), parent_risk=parent_risk)
    for method, direction in directions:
        child_logit = split(parent, direction, EPS)
        gains = gains_by_label(parent_logit, child_logit)
        check_gains = (1.-p)*gains[0] + p*gains[1]
        child_risk = loss(child_logit, p).mean()
        gain = parent_risk - child_risk
        assert abs(check_gains.mean()-gain) < 2e-14
        assert world != "oracle" or gain <= 2e-14
        row[f"{method}_risk"] = child_risk
        row[f"{method}_gain"] = gain
        decisions = approval(gains, audit_i, audit_y)
        row.update({f"{method}_{key}": val for key, val in decisions.items()})
        row[f"{method}_gated_risk"] = child_risk if decisions["first_approval"] else parent_risk
    row["fixed_fit_risk"] = row["fixed_all_risk"] = ""
    if world == "capacity":
        initial = make_init(wide_rng, 2)
        add_count, add_ones = histogram(audit_i[:row["spectral_labels_used"]], audit_y[:row["spectral_labels_used"]])
        for key, c, s in (("fit", counts, ones), ("all", counts + add_count, ones + add_ones)):
            model = train(initial, c, s)
            row[f"fixed_{key}_risk"] = loss(forward(model), p).mean()
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["smoke", "run"])
    ap.add_argument("--out", type=Path, default=HERE)
    args = ap.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    started = time.perf_counter()
    with LOCK.open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        smoke = args.stage == "smoke"
        seeds = [9981] if smoke else range(32)
        rows = [experiment(world, seed) for seed in seeds for world in ("oracle", "capacity")]
        if not smoke:
            with (args.out / "per_seed.csv").open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
        memory = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        peak = memory / (1024**2 if sys.platform == "darwin" else 1024)
        seconds = time.perf_counter() - started
        receipt = dict(stage=args.stage, rows=len(rows), seconds=seconds, peak_rss_mib=peak,
                       python=platform.python_version(), numpy=np.__version__,
                       protocol_sha256=hashlib.sha256((HERE/"PROTOCOL.md").read_bytes()).hexdigest(),
                       script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
        (args.out / f"{args.stage}_receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
        print(json.dumps(receipt))
        assert peak <= 128 and seconds <= (30 if smoke else 270)


if __name__ == "__main__":
    main()
