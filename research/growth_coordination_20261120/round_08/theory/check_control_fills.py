"""Rebuild the growing-only admissions of all 72 synthetic runs from the registry."""
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import random
from statistics import median

import numpy as np


HERE = Path(__file__).resolve().parents[1] / "prototype"
SEEDS = range(90800, 90824)
J, W, T, ONSET, BLOCK = 12, 384, 12288, 2049, 64
PAIRS = list(combinations(range(J), 2))
OFFSETS = np.arange(-2., 3)
N = len(SEEDS)
INDEX = np.arange(N)


def inputs():
    masks = np.zeros((W + T, N), dtype=np.uint16)
    base_logit = np.empty_like(masks, dtype=float)
    draws = np.empty_like(base_logit)
    hidden = []
    for n, seed in enumerate(SEEDS):
        order = list(range(J))
        random.Random(seed + 1_000_000).shuffle(order)
        hidden.append(order[:3])
        rng = random.Random(seed)
        for t in range(W + T):
            masks[t, n] = sum(rng.getrandbits(1) << k for k in range(J))
            base_logit[t, n] = 0.4 * (2 * rng.getrandbits(1) - 1)
            draws[t, n] = rng.random()
    signs = 2 * ((masks[..., None].astype(int) >> np.arange(J)) & 1) - 1
    return masks, signs, base_logit, draws, np.array(hidden)


def run(name, raw, reference):
    masks, z, base, draws, hidden = raw
    u, a, b = hidden.T
    targets = np.array([PAIRS.index(tuple(sorted((int(i), int(j))))) for i, j in zip(a, b)])
    eta = base + 0.65 * z[:, INDEX, u]
    start = W + ONSET - 1
    if name == "parity":
        eta[start:] += 1.8 * z[start:, INDEX, a] * z[start:, INDEX, b]
    if name == "linear":
        eta[start:] += 1.8 * z[start:, INDEX, a]
    labels = draws < 1 / (1 + np.exp(-eta))
    path = HERE / (name + "_ledger.npz")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == reference["ledgers"][path.name]
    with np.load(path, allow_pickle=False) as ledger:
        served, probes = [], []
        for n, seed in enumerate(SEEDS):
            prefix = f"seed_{seed}_"
            assert np.array_equal(ledger[prefix+"feature_masks"], masks[:, n])
            assert np.array_equal(ledger[prefix+"labels"], labels[:, n])
            assert np.allclose(ledger[prefix+"bases"], 1/(1+np.exp(-base[:, n])), atol=1e-15, rtol=0)
            served.append(ledger[prefix+"probabilities"][0])
            probes.append(ledger[prefix+"probe_ids"])
        served, probes = np.array(served).T, np.array(probes).T
    intercept = np.zeros(N)
    main = np.zeros((N, J))
    weights = np.zeros((N, 4))
    resident = np.full((N, 4), -1)
    p1 = np.zeros_like(resident)
    p2 = np.zeros_like(resident)
    g = np.ones(N)
    used = np.zeros(N, dtype=int)
    ratios = np.zeros((N, 5))
    events = [[] for _ in SEEDS]
    target_windows = [[] for _ in SEEDS]
    reviews = false_reviews = 0
    max_error = 0.
    for t in range(W + T):
        x, y = z[t], labels[t]
        vals = x[INDEX[:, None], p1] * x[INDEX[:, None], p2]
        logit = base[t] + intercept + (main*x).sum(axis=1) + (weights*vals).sum(axis=1)
        prob = 1 / (1 + np.exp(-logit))
        delta = y - prob
        g += delta*delta
        move = 0.2 * delta / np.sqrt(g)
        intercept += move
        main += move[:, None]*x
        weights += move[:, None]*vals*(resident >= 0)
        if t < W:
            continue
        k = t - W
        max_error = max(max_error, float(np.max(np.abs(prob - served[k]))))
        current = k // BLOCK % len(PAIRS)
        eligible = (used < 4) & np.all(resident != current, axis=1)
        assert np.array_equal(probes[k], np.where(eligible, current, -1))
        i, j = PAIRS[current]
        shift = x[:, i, None] * x[:, j, None] * OFFSETS
        ratios += (y[:, None]*shift - np.log1p(prob[:, None]*np.expm1(shift))) * eligible[:, None]
        if (k+1) % BLOCK:
            continue
        score = np.logaddexp.reduce(ratios, axis=1) - math.log(5)
        truth = (targets == current) & (name == "parity") & (k + 1 >= ONSET)
        reviews += int(eligible.sum())
        false_reviews += int((eligible & ~truth).sum())
        for n in np.flatnonzero(eligible & (targets == current) & (k-BLOCK+2 >= ONSET)):
            target_windows[n].append(k + 1)
        selected = np.flatnonzero(eligible & (score >= math.log(10)))
        for n in selected:
            events[n].append((k + 1, current, float(score[n]), bool(truth[n])))
        resident[selected, used[selected]] = current
        p1[selected, used[selected]], p2[selected, used[selected]] = i, j
        used[selected] += 1
        ratios.fill(0)
    score_err = 0.
    for n, published in enumerate(reference["conditions"][name]["seeds"]):
        assert published["seed"] == SEEDS[n]
        assert list(hidden[n]) == [published[k] for k in ("anchor", "A", "B")]
        actual = events[n]
        expected = published["admissions"]
        assert len(actual) == len(expected)
        for (step, candidate, score, _), event in zip(actual, expected):
            assert (event["step"], tuple(event["pair"])) == (step, PAIRS[candidate])
            score_err = max(score_err, abs(event["log_lr"] - score))
    assert max_error < 1e-12 and score_err < 1e-10
    flat = [e for seq in events for e in seq]
    matching = [e for seq, target in zip(events, targets) for e in seq if e[1] == target]
    true = [e for e in flat if e[3]]
    false = [e for e in flat if not e[3]]
    false_pre = sum(e[0] < ONSET for e in false)
    return {"condition": name, "reviews": reviews, "noncausal_pair_reviews": false_reviews,
            "true_admissions": len(true), "false_admissions": len(false), "false_pre": false_pre,
            "false_post": len(false) - false_pre, "occupied": int(used.sum()), "unused": int(4*N-used.sum()),
            "occupancy_histogram_0_through_4": np.bincount(used, minlength=5).tolist(),
            "seeds_with_false_admission": sum(any(not e[3] for e in seq) for seq in events),
            "seeds_with_full_post_onset_window_for_designated_AB": sum(bool(ws) for ws in target_windows),
            "completed_post_onset_windows_for_designated_AB": sum(map(len, target_windows)),
            "designated_AB_event_pre_post": [sum(e[0] < ONSET for e in matching), sum(e[0] >= ONSET for e in matching)],
            "inclusive_labels_to_true_admission_min_median_max": ([min(e[0]-ONSET+1 for e in true),
                median(e[0]-ONSET+1 for e in true), max(e[0]-ONSET+1 for e in true)] if true else None),
            "max_served_probability_error": max_error, "max_admission_score_error": score_err}


if __name__ == "__main__":
    reference = json.loads((HERE/"results.json").read_text())
    assert reference["policies"][0] == "growing" and reference["seeds"] == list(SEEDS)
    raw = inputs()
    print(json.dumps([run(name, raw, reference) for name in ("parity", "linear", "stationary")],
                     indent=2, allow_nan=False))
