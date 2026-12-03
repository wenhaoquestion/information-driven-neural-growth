"""Independent prefix-count comparison for a single late root interaction. Prints JSON.

Run with the project's .venv/bin/python -B and this script's path. Pass
--prototype to check the rounded strong-signal path against the online policies.
"""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import sys

import numpy as np


FOLDER = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("count_likelihood", FOLDER.parents[1] / "theory/check_delay.py")
count_likelihood = importlib.util.module_from_spec(spec)
spec.loader.exec_module(count_likelihood)
score = count_likelihood.score  # Five side experts, 33 common offsets, n/2048 envelope.
THRESHOLD = math.log(40)
CUT = 4096
QUIET = 8192
ONSET = CUT + QUIET  # number of old labels, first new label is ONSET+1
MODES = ("lifetime", "reset_once", "epoch")
STRONG = 1 / (1 + math.exp(-1))
SEEDS = range(179000, 179096)


def epoch_length(e):
    return math.ceil(128 * (1 + math.log(e)))


def windows(end):
    offset, e = CUT, 1
    while offset < end:
        stop = min(end, offset + epoch_length(e))
        yield e, offset, stop
        offset, e = stop, e + 1


def crossings(prefix):
    """Prefix is absolute counts [number on side 0, its ones, side 1, ones]."""
    end = len(prefix) - 1

    def first(start, stop, threshold, epoch=None):
        n0, k0, n1, k1 = (prefix[start + 1:stop + 1] - prefix[start]).T
        s = score(n0, k0, n1, k1)
        reaches = np.flatnonzero((n0 >= 16) & (n1 >= 16) & (s >= threshold))
        if len(reaches):
            j = int(reaches[0])
            return {"row": start + j + 1, "bank_visit": j + 1, "epoch": epoch,
                    "score": float(s[j]), "threshold": threshold}
        return None

    lifetime = first(0, end, THRESHOLD)
    if lifetime and lifetime["row"] <= CUT:
        return {name: lifetime for name in MODES}  # common pre-commission opening
    once = first(CUT, end, THRESHOLD)
    epoch = None
    for e, start, stop in windows(end):
        epoch = first(start, stop, THRESHOLD + math.log(e * (e + 1)), e)
        if epoch:
            break
    return {"lifetime": lifetime, "reset_once": once, "epoch": epoch}


def counts(bits, labels):
    r = np.column_stack((1 - bits, (1 - bits) * labels, bits, bits * labels))
    return np.vstack((np.zeros(4, dtype=int), np.cumsum(r, axis=0)))


def population(end, p):
    t = np.arange(end + 1)
    new = np.maximum(t - ONSET, 0)
    k1 = (t - new) / 4 + new * p / 2
    return np.column_stack((t / 2, t / 2 - k1, t / 2, k1))


def rounded(end, p):
    bits = np.arange(end) % 2
    labels = np.arange(end) // 2 % 2
    for b, rate in enumerate((1 - p, p)):
        ix = np.flatnonzero(bits[ONSET:] == b) + ONSET
        labels[ix] = np.diff(np.floor(0.5 + rate * np.arange(len(ix) + 1)))
    return bits, labels


def paired_mc():
    horizon = 2400
    end = ONSET + horizon
    cohorts = {}
    for tag, p in (("strong", STRONG), ("weak", 0.63)):
        events = {name: [] for name in MODES}
        for seed in SEEDS:
            rng = np.random.Generator(np.random.PCG64(seed))
            bits = rng.integers(0, 2, size=end)
            aligned = rng.random(end) < np.where(np.arange(end) < ONSET, 0.5, p)
            labels = np.where(aligned, bits, 1 - bits)
            record = crossings(counts(bits, labels))
            for name, hit in record.items():
                events[name].append(None if hit is None else hit["row"])
        modes = {}
        for name, times in events.items():
            pre_cut = sum(t is not None and t <= CUT for t in times)
            pre_change = sum(t is not None and CUT < t <= ONSET for t in times)
            at_risk = len(times) - pre_cut - pre_change
            d = sorted(t - ONSET for t in times if t is not None and t > ONSET)
            missing = at_risk - len(d)
            # All right-censoring is administrative at horizon; conventional lower
            # empirical survival median. Return null if half have not split.
            middle = math.ceil(at_risk / 2)
            modes[name] = {"common_pre_cut": pre_cut, "post_cut_pre_change": pre_change,
                           "at_risk_at_onset": at_risk, "detected": len(d), "censored": missing,
                           "detected_by_delay": {s: sum(v <= s for v in d) for s in (128, 256, 512, 1024, 2400)},
                           "survival_median": d[middle - 1] if 0 < middle <= len(d) else None}
        cohorts[tag] = {"aligned_probability": p, "policies": modes}
    return {"seeds": [SEEDS.start, SEEDS.stop - 1], "post_horizon": horizon, "cohorts": cohorts}


def favorable_type():
    # A rounded independent-cell type with exact multinomial mass and genuine
    # score lets one inspect the subcritical example without simulation.
    p, q = 0.63, 0.65
    kl = q * math.log(q / p) + (1 - q) * math.log((1 - q) / (1 - p))
    examples = []
    for e in (100, 10**6, 10**12):
        n = epoch_length(e)
        n0, n1 = n // 2, n - n // 2
        k0, k1 = round((1 - q) * n0), round(q * n1)
        cells, probs = [n0 - k0, k0, n1 - k1, k1], [p / 2, (1 - p) / 2, (1 - p) / 2, p / 2]
        log_mass = math.lgamma(n + 1) + sum(k * math.log(s) - math.lgamma(k + 1)
                                            for k, s in zip(cells, probs))
        endpoint = float(score(*np.array([n0, k0, n1, k1])))
        threshold = THRESHOLD + math.log(e * (e + 1))
        assert endpoint > threshold
        examples.append({"epoch": e, "size": n, "type_cells": cells,
                         "score": endpoint, "threshold": threshold, "log_type_probability": log_mass})
    # +1 overtakes 0 at q=.63 on the limiting mixed likelihood.
    slope = lambda a: a - 0.5 - math.log(math.cosh(0.5)) - 1 / 2048
    return {"p": p, "q": q, "typical_slope": slope(p), "tilted_slope": slope(q),
            "threshold_slope": 2 / 128, "128_KL_q_p": 128 * kl, "examples": examples}


def online_replay(bits, labels, exact):
    sys.path.insert(0, str(FOLDER.parent / "prototype"))
    from epoch import make_policy
    from branch import CalibratedGrowth

    tree = CalibratedGrowth(1)
    for bit, y in zip(bits[:CUT], labels[:CUT]):
        _, node = tree.forecast(0.5, (int(bit),))
        tree.update(0.5, (int(bit),), int(y), node)
    assert not tree.events
    errors = {}
    for name in MODES:
        model = make_policy(tree, name)
        for bit, y in zip(bits[CUT:], labels[CUT:]):
            path = (int(bit),)
            _, visit = model.forecast(0.5, path)
            model.update(0.5, path, int(y), visit)
            if model.local.hard.events:
                break
        event = model.local.hard.events[0]
        rec = exact[name]
        assert event["sample"] == rec["row"] and event["visits"] == rec["bank_visit"]
        disagreement = abs(event["log_evidence"] - rec["score"])
        assert disagreement < 1e-7
        errors[name] = {"event_row": event["sample"], "score_disagreement": disagreement}
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prototype", action="store_true")
    args = parser.parse_args()
    end = ONSET + 16000
    bits, labels = rounded(end, STRONG)
    exact = crossings(counts(bits, labels))
    predictions = crossings(population(end, STRONG))
    for table in (exact, predictions):
        for hit in table.values():
            hit["delay"] = hit["row"] - ONSET
    onset_epoch, start, stop = next(window for window in windows(end) if window[1] <= ONSET < window[2])
    out = {"warm_before_cut": CUT, "quiet_after_cut": QUIET, "single_fair_gate": True,
           "onset_epoch": onset_epoch, "old_visits_in_onset_epoch": ONSET - start,
           "remaining_visits_in_onset_epoch": stop - ONSET,
           "strong_expected_counts": predictions, "strong_rounded_track": exact,
           "paired_iid": paired_mc(), "favorable_type": favorable_type()}
    if args.prototype:
        out["prototype_replay_on_rounded_track"] = online_replay(bits, labels, exact)
    print(json.dumps(out, indent=2, allow_nan=False))
