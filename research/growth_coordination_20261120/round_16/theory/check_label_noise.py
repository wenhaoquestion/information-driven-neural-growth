"""Realized minus predictable paired loss, using the frozen Round 16 synthetic archives."""

import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np


RESULTS = Path(__file__).resolve().parents[1] / "prototype" / "results"
LAMBDAS = 2.0 ** -np.arange(11)
ALPHA = .05


def file_hash(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def boundary(cumulants, threshold):
    """Nonnegative crossing of an equally weighted one-sided e-mixture."""
    log_threshold = math.log(threshold)

    def crossed(x):
        values = LAMBDAS * x - cumulants
        peak = values.max()
        return peak + math.log(np.exp(values - peak).mean()) >= log_threshold

    lo, hi = 0., 1.
    while not crossed(hi):
        hi *= 2
    for _ in range(70):
        mid = (lo + hi) / 2
        if crossed(mid):
            hi = mid
        else:
            lo = mid
    return hi


def contrast_rows(parent, flat, truth, labels):
    ll_one = np.log(flat) - np.log(parent)
    ll_zero = np.log1p(-flat) - np.log1p(-parent)
    observed = np.where(labels, ll_one, ll_zero).sum()
    expected = (truth * ll_one + (1 - truth) * ll_zero).sum()
    d = ll_one - ll_zero
    centered = ((labels - truth) * d).sum()
    assert np.isclose(observed - expected, centered, atol=1e-9, rtol=0)
    return observed, expected, d


def adaptive_sanity_check():
    # For two fair outcomes the second coefficient depends on the first label.
    # Conditioning on both chosen coefficients reveals the first outcome.
    vals = []
    for first in (0, 1):
        d = np.array([1., float(first)])
        k = np.log1p(.5 * np.expm1(d)) - .5 * d
        for second in (0, 1):
            m = (np.array([first, second]) - .5) @ d
            vals.append((first, m, np.exp(m - k.sum())))
    assert np.isclose(np.mean([e for _, _, e in vals]), 1)
    assert np.isclose(np.mean([m for first, m, _ in vals if first]), .5)


def audit():
    receipt = json.loads((RESULTS / "runtime.json").read_text())
    manifest_path = RESULTS / "controlled.json"
    assert file_hash(manifest_path) == receipt["controlled_sha256"]
    manifest = json.loads(manifest_path.read_text())
    policies = [manifest["policies"].index(s) for s in ("served_parent", "flat")]
    seeds, laws, delays = (manifest[k] for k in ("seeds", "laws", "delays"))
    assert seeds == list(range(91600, 91624)) and delays == [2, 1] and len(laws) == 5
    start = manifest["warm_blocks"]
    assert (start, manifest["scored_blocks"], manifest["block_rows"]) == (24, 192, 64)
    with (RESULTS / "seed_contrasts.csv").open(newline="") as f:
        official = {(r["law"], int(r["seed"]), int(r["delay"])): r for r in csv.DictReader(f)
                    if (r["window"], r["left"], r["right"]) == ("full", "served_parent", "flat")}
    assert len(official) == len(seeds) * len(laws) * len(delays)
    print("law delay differing_rows nonidentical_seeds realized expected deviation sqrtV/24 lower95 upper95")
    for law in laws:
        name = manifest["conditions"][law]["archive"]
        assert file_hash(RESULTS / name) == manifest["ledgers"][name]
        by_clock = []
        for _ in delays:
            by_clock.append(dict(realized=0., expected=0., variance=0., different=0, seeds=0,
                                 cumulants=np.zeros((2, len(LAMBDAS))), support=np.zeros(2)))
        with np.load(RESULTS / name, allow_pickle=False) as archive:
            for seed in seeds:
                def load(field):
                    return archive[f"seed_{seed}_{field}"]

                truth = load("true_probabilities")[start:].ravel()
                labels = load("labels")[start:].ravel()
                uniforms = load("label_uniforms")[start:].ravel()
                assert np.array_equal(labels, uniforms < truth) and load("valid")[start:].all()
                issued = load("probabilities")
                archived_risk = load("expected_losses")
                for di, delay in enumerate(delays):
                    parent, flat = issued[di, policies, start:].reshape(2, -1)
                    realized, expected, d = contrast_rows(parent, flat, truth, labels)
                    row = official[law, seed, delay]
                    assert math.isclose(float(row["observed"]), realized, abs_tol=1e-8, rel_tol=0)
                    assert math.isclose(float(row["expected"]), expected, abs_tol=1e-8, rel_tol=0)
                    risk_left, risk_right = archived_risk[di, policies, start:]
                    assert math.isclose((risk_left - risk_right).sum(), expected, abs_tol=1e-9)
                    tot = by_clock[di]
                    tot["realized"] += realized
                    tot["expected"] += expected
                    different = parent != flat
                    tot["different"] += different.sum()
                    tot["seeds"] += int(different.any())
                    delta = d[different]
                    p = truth[different]
                    tot["variance"] += (p * (1 - p) * delta**2).sum()
                    for si, sign in enumerate((-1, 1)):
                        z = sign * LAMBDAS[:, None] * delta
                        tot["cumulants"][si] += (np.log1p(p * np.expm1(z)) - p * z).sum(axis=1)
                        tot["support"][si] += np.maximum(sign * (1 - p) * delta, -sign * p * delta).sum()
        for delay, tot in zip(delays, by_clock):
            n = len(seeds)
            mean_obs, mean_exp = tot["realized"] / n, tot["expected"] / n
            deviation = mean_obs - mean_exp
            threshold = 2 * len(laws) * len(delays) / ALPHA
            bounds = [min(boundary(k, threshold), s) / n
                      for k, s in zip(tot["cumulants"], tot["support"])]
            print(f"{law:11s} {delay} {tot['different']:6d} {tot['seeds']:2d} "
                  f"{mean_obs:12.6f} {mean_exp:12.6f} {deviation:10.6f} "
                  f"{math.sqrt(tot['variance'])/n:9.6f} {-bounds[0]:10.6f} {bounds[1]:10.6f}")
    print("Verified manifest SHA-256, all five archive SHA-256s, and all 240 released paired seed scores.")


if __name__ == "__main__":
    adaptive_sanity_check()
    audit()
