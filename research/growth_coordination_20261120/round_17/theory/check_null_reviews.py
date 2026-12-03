"""Read-only stopping and service audit of correct-incumbent reviews on stationary streams."""

from collections import Counter, defaultdict
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1] / "prototype"
RESULTS = ROOT / "results"
THRESHOLD = math.log(10.0)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def coefficient_map(catalog, physical, anchor, feature, coefficient):
    weights = {}
    if anchor:
        *term, beta = catalog[anchor]
        weights[tuple(term)] = beta
    if feature:
        term = tuple(physical[feature])
        weights[term] = weights.get(term, 0.0) + coefficient
    return {t: b for t, b in weights.items() if b != 0}


def score_path(meta, event, da, seed, delay, mode):
    ci = meta["delays"].index(delay)
    mi = meta["policies"].index(mode)
    gi = meta["search_policies"].index(mode)
    warm = meta["warm_blocks"]
    path = event["clocks"][str(delay)]["policies"][mode]
    a = da["anchor_ids"][ci, mi]
    r = da["residual_tuple_ids"][ci, mi]
    beta = da["residual_coefficients"][ci, mi]
    nblocks = len(a)
    true = coefficient_map(meta["pair_entries"], meta["physical_terms"], event["U"], 0, 0.0)
    exact = (
        lambda a, r, b: coefficient_map(meta["pair_entries"], meta["physical_terms"], a, r, b)
        == true
    )
    good = np.array([False] * warm + [exact(a[t], r[t], beta[t]) for t in range(warm, nblocks)])
    tally = Counter(seeds=1, exact_issues=int(good.sum()), correct_cut=int(a[warm] == event["U"]))
    np.testing.assert_allclose(
        da["probabilities"][ci, mi, good], da["true_probabilities"][good], rtol=0, atol=2e-15
    )
    stages = defaultdict(list)
    for s in path["progress"]:
        stages[s["origin"]].append(s)
    reviews = path["reviews"]
    opens = np.flatnonzero(da["nominee_tuple_ids"][ci, gi] >= 0)
    assert list(opens) == [e["origin"] for e in reviews]
    installs = [e["effective_issue_id"] for e in reviews if e["installed"]]
    assert installs == sorted(set(installs))
    horizon = int(mode.split("_h")[-1])
    for e in reviews:
        start = e["origin"]
        tally["all_reviews"] += 1
        if not good[start]:
            continue
        tally["null"] += 1
        assert (r[start], beta[start]) == (e["incumbent_id"], e["incumbent_coef"])
        target, coef = e["nominee_id"], e["nominee_coef"]
        assert (target, coef) == (
            da["nominee_tuple_ids"][ci, gi, start],
            da["nominee_coefficients"][ci, gi, start],
        )
        assert not exact(a[start], target, coef)
        gain = 0.0
        reason = None
        used = 0
        discarded = []
        for j, s in enumerate(stages[start], 1):
            t = s["block_id"]
            assert t == start + j - 1 and j == s["shadow_index"]
            assert (r[t], beta[t], a[t]) == (r[start], beta[start], a[start])
            assert (da["shadow_tuple_ids"][ci, gi, t], da["shadow_coefficients"][ci, gi, t]) == (
                target,
                coef,
            )
            p = da["shadow_incumbent_probabilities"][ci, gi, t]
            challenger = da["shadow_probabilities"][ci, gi, t]
            np.testing.assert_allclose(p, da["true_probabilities"][t], rtol=0, atol=2e-15)
            if reason is not None:
                assert s["discarded"] and not s["used"]
                discarded.append(t)
                continue
            assert s["used"] and not s["discarded"]
            y = da["labels"][t]
            val = da["valid"][t]
            assert val.all() and len(y) == 64

            def likelihood(q):
                return np.where(y, np.log(q), np.log1p(-q))[val].sum()

            gain += likelihood(challenger) - likelihood(p)
            assert abs(gain - s["cumulative_gain"]) < 1e-10
            used += 1
            if gain >= THRESHOLD:
                reason = "upper"
            elif gain <= -THRESHOLD:
                reason = "lower"
            elif used == horizon:
                reason = "horizon"
            last = t
        if reason is None:
            assert used < horizon and last + delay >= nblocks
            reason = "terminal_censored"
        assert reason == e["reason"] and discarded == e["discarded_issue_ids"]
        assert used == e["panels_used"] and len(stages[start]) == e["shadow_issues"]
        assert e["cumulative_valid"] == 64 * used and e["terminal"] == (last + delay >= nblocks)
        assert e["qualified"] == (reason == "upper") and e["installed"] == (
            reason == "upper" and not e["terminal"]
        )
        tally[reason] += 1
        tally["used"] += used
        tally["discarded"] += len(discarded)
        tally["terminal_upper"] += int(e["terminal"] and e["qualified"])
        if e["installed"]:
            eff = e["effective_issue_id"]
            assert eff == last + delay
            stop = next((t for t in installs if t > eff), nblocks)
            assert np.all(r[eff:stop] == target) and np.all(beta[eff:stop] == coef)
            assert not good[eff:stop].any()
            tally["installs"] += 1
            tally["direct_blocks"] += stop - eff
            recover = next((t for t in range(eff, nblocks) if good[t]), nblocks)
            tally["excursion_blocks"] += recover - eff
            tally["recovered"] += int(recover < nblocks)
    tally["seeds_null"] = int(tally["null"] > 0)
    tally["seeds_upper"] = int(tally["upper"] > 0)
    tally["seeds_install"] = int(tally["installs"] > 0)
    if good[warm]:
        assert tally["excursion_blocks"] == nblocks - warm - tally["exact_issues"], (
            seed,
            delay,
            mode,
        )
    return tally


def main():
    manifest = json.loads((RESULTS / "controlled.json").read_text())
    assert manifest["freeze_sha256"] == digest(ROOT / "freeze.json")
    archives = {k: digest(RESULTS / k) for k in ("stationary.npz", "stationary.jsonl.gz")}
    assert archives["stationary.npz"] == manifest["ledgers"]["stationary.npz"]
    assert archives["stationary.jsonl.gz"] == manifest["event_ledgers"]["stationary.jsonl.gz"]
    seeds = list(range(91700, 91724))
    assert manifest["seeds"] == seeds
    totals = defaultdict(Counter)
    keys = (
        "true_anchor_ids",
        "true_residual_tuple_ids",
        "true_residual_coefficients",
        "anchor_ids",
        "residual_tuple_ids",
        "residual_coefficients",
        "nominee_tuple_ids",
        "nominee_coefficients",
        "shadow_tuple_ids",
        "shadow_coefficients",
        "shadow_incumbent_probabilities",
        "shadow_probabilities",
        "labels",
        "valid",
        "true_probabilities",
        "probabilities",
    )
    with (
        np.load(RESULTS / "stationary.npz", allow_pickle=False) as arrays,
        gzip.open(RESULTS / "stationary.jsonl.gz", "rt") as lines,
    ):
        for seed, line in zip(seeds, lines, strict=True):
            event = json.loads(line)
            assert event["seed"] == seed and event["law"] == "stationary"
            da = {k: arrays[f"seed_{seed}_{k}"] for k in keys}
            assert np.all(da["true_anchor_ids"] == event["U"])
            assert (
                not da["true_residual_tuple_ids"].any()
                and not da["true_residual_coefficients"].any()
            )
            for delay in manifest["delays"]:
                for mode in manifest["search_policies"]:
                    totals[delay, mode].update(score_path(manifest, event, da, seed, delay, mode))
    columns = (
        "correct_cut",
        "exact_issues",
        "all_reviews",
        "null",
        "upper",
        "lower",
        "horizon",
        "terminal_censored",
        "used",
        "discarded",
        "terminal_upper",
        "installs",
        "direct_blocks",
        "excursion_blocks",
        "recovered",
        "seeds_null",
        "seeds_upper",
        "seeds_install",
    )
    print("hashes", archives)
    print("lag arm", " ".join(columns))
    for (delay, mode), c in totals.items():
        assert c["seeds"] == 24 and c["null"] == sum(
            c[x] for x in ("upper", "lower", "horizon", "terminal_censored")
        )
        print(delay, mode, *(c[v] for v in columns))


if __name__ == "__main__":
    main()
