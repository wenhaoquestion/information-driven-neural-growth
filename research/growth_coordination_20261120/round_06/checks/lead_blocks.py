"""Integrate every expert's joint label likelihood over each fixed-membership block."""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
R6 = HERE.parent
APP = R6.parents[1] / "continuation_20261120/application"
sys.path[:0] = [str(R6 / "evaluation"), str(APP / "shared_offset")]
from data_adapter import OnlineLogistic, iter_stream
from branch import CalibratedGrowth

OFFSETS = np.arange(-2., 3.)
lse = np.logaddexp.reduce


def get_rows(name):
    if name == "air":
        from fresh_source import load_stream
        return load_stream()[0]
    return ((r.timestamp, r.bits, r.tags, r.y, r.deployed) for r in iter_stream(name))


def commission(name):
    tree, base, visits = None, OnlineLogistic(), defaultdict(list)
    for stamp, bits, tags, y, deployed in get_rows(name):
        q = base.forecast(tags)
        if tree is None:
            tree = CalibratedGrowth(len(bits))
        if deployed:
            node = 0
            while isinstance(tree.nodes[node], tuple):
                feature, left = tree.nodes[node]
                node = left + int(bits[feature])
            visits[node].append((stamp.isoformat(), q, bits, y))
        else:
            _, node = tree.forecast(q, bits)
            tree.update(q, bits, y, node)
        base.update(tags, q, y)
    return tree, visits


def initial_log_prior(n):
    return np.log([.5] + [.5/n] * n)


def side_evidence(weights, bits, loglik):
    """Predictive block evidence, integrated over independent offsets on the two sides."""
    gain = 0.
    for side in (0, 1):
        previous = weights[side]
        updated = previous + loglik[bits == side].sum(axis=0)
        gain += lse(updated) - lse(previous)
        weights[side] = updated
    return gain


def route_loss(leaf, rows, mode, online_events=None):
    stamps, q, x, y = zip(*rows)
    bits, labels, base = np.array(x), np.array(y), np.array(q)
    logits = np.log(base) - np.log1p(-base)
    loglik = -np.logaddexp(0., (1 - 2*labels[:, None]) * (logits[:, None] + OFFSETS))
    j = bits.shape[1]
    score = lse(leaf.searches, axis=2).sum(axis=1)
    ranking = sorted(range(j), key=lambda f: (-score[f], f))
    serves = ranking[:] if mode == "full" else ranking[:4] if mode == "fixed" else ranking[:3]
    probe = ranking[3] if mode in ("replace", "admit") else None
    acquired = serves + ([] if probe is None else [probe])
    weights = {f: leaf.searches[f].copy() for f in acquired}
    parent = leaf.weights.copy()
    mix = initial_log_prior(len(serves))
    counters = Counter()
    events = []
    losses = []
    for start in range(0, len(rows), 64):
        end = min(start + 64, len(rows))
        block = loglik[start:end]
        previous = lse(parent)
        parent += block.sum(axis=0)
        effects = [lse(parent) - previous]
        effects.extend(side_evidence(weights[f], bits[start:end, f], block) for f in serves)
        effects = np.asarray(effects)
        evidence = lse(mix + effects) - lse(mix)
        losses.append(-evidence)
        mix += effects
        n = len(block)
        counters["served_candidate_pairs"] += n * len(serves)
        if mode == "admit" and len(serves) == 4:
            counters["visits_after_admission"] += n
        if probe is None:
            continue
        shadow_score = side_evidence(weights[probe], bits[start:end, probe], block)
        counters["shadow_candidate_pairs"] += n
        if n < 64:
            continue
        counters["reviews"] += 1
        worst = int(np.argmin(effects[1:]))
        previous_probe = probe
        if online_events is not None:
            reference = online_events.get(end)
            if reference is not None:
                assert reference["incoming"] == probe
                chosen = serves.index(reference["outgoing"])
                assert abs(effects[chosen+1] - effects[worst+1]) < 1e-8
                if chosen != worst:
                    counters["roundoff_tie_resolutions"] += 1
                worst = chosen
            assert bool(reference) == (shadow_score - effects[worst+1] >= math.log(10))
        if shadow_score - effects[worst + 1] >= math.log(10):
            event = {"after_visit": end, "time": stamps[end-1], "incoming": probe}
            if mode == "admit":
                serves.append(probe)
                mix = np.r_[mix - lse(mix) - math.log(2), -math.log(2)]
                events.append(event)
                probe = None
                continue
            old = serves[worst]
            del weights[old]
            event["outgoing"] = old
            serves[worst] = probe
            mix = initial_log_prior(len(serves))
            events.append(event)
        else:
            del weights[probe]
        probe = (previous_probe + 1) % j
        while probe in serves:
            probe = (probe + 1) % j
        weights[probe] = np.zeros((2, len(OFFSETS)))
    return math.fsum(losses), counters, events


def study(name):
    tree, visits = commission(name)
    result = {"n": sum(map(len, visits.values())), "routes": len(visits), "arms": {}}
    for mode in ("full", "fixed", "replace", "admit", "fixed_three"):
        stats, events, losses = Counter(), {}, []
        for node, rows in visits.items():
            loss, counts, history = route_loss(tree.nodes[node], rows, mode)
            stats.update(counts)
            events[node] = history
            losses.append(loss)
        pairs = stats["served_candidate_pairs"] + stats["shadow_candidate_pairs"]
        assert pairs == result["n"] * (tree.j if mode == "full" else 3 if mode == "fixed_three" else 4)
        result["arms"][mode] = dict(loss=math.fsum(losses), candidate_forecasts=pairs,
                                    candidate_updates=pairs, work=dict(stats), events=events)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", default=["i94", "beijing", "jc", "air"])
    args = parser.parse_args()
    for stream in args.names:
        report = study(stream)
        (HERE / f"lead_{stream}.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
        print(stream, report["n"], {k: round(a["loss"], 8) for k,a in report["arms"].items()}, flush=True)
