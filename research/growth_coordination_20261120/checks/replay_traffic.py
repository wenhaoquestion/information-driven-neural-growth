"""Replay the locked traffic protocol from raw counts without importing either learner.

Compute split times by scanning each candidate's likelihood at every prefix of
a leaf. Compute served losses by differencing cumulative Bayesian log marginals.
"""
import csv
import gzip
import hashlib
import heapq
import io
import json
import math
from bisect import bisect_right
from datetime import datetime, timedelta
from pathlib import Path
from zipfile import ZipFile

import numpy as np


ROUND = Path(__file__).resolve().parents[1]
ARCHIVE = ROUND / "evaluation/data/metro.zip"
LAG_EDGES = [500, 1000, 2000, 3000, 4000, 6000, 9000]
OFFSETS = np.arange(-2, 3)
FINE = np.linspace(-2, 2, 33)


def stream():
    with ZipFile(ARCHIVE) as archive:
        content = gzip.decompress(archive.read("Metro_Interstate_Traffic_Volume.csv.gz"))
    counts = {}
    for row in csv.DictReader(io.StringIO(content.decode())):
        counts.setdefault(datetime.fromisoformat(row["date_time"]), int(row["traffic_volume"]))
    stamps = sorted(counts)
    state = {}
    bits, logits, labels = [], [], []
    for stamp in stamps:
        lag = counts.get(stamp - timedelta(hours=1))
        bucket = len(LAG_EDGES) + 1 if lag is None else bisect_right(LAG_EDGES, lag)
        h, m, weekday = stamp.hour, stamp.month, stamp.weekday()
        work = weekday < 5
        daytype = 0 if work else weekday - 4
        bits.append([h >= i for i in range(1, 24)] + [m >= i for i in range(2, 13)]
                    + [work, weekday == 5, weekday == 6]
                    + [lag is not None and lag >= x for x in LAG_EDGES] + [lag is None])
        tags = [(), (h,), (m,), (daytype,), (bucket,), (h, work), (h, bucket), (m, bucket)]
        keys = list(enumerate(tags))
        logit = sum(state.get(k, (0, 0, 0))[2] for k in keys)
        logits.append(logit)
        y = int(counts[stamp] >= 4000)
        labels.append(y)
        gradient = 1 / (1 + math.exp(-logit)) - y
        for key in keys:
            n, z, weight = state.get(key, (0, 0, 0))
            updated = n + gradient**2
            z += gradient - (math.sqrt(updated) - math.sqrt(n)) * weight / .2
            state[key] = (updated, z, -z / (1 + (1 + math.sqrt(updated)) / .2))
    return stamps, np.asarray(bits), np.asarray(logits), np.asarray(labels)


def likelihoods(logits, labels, offsets):
    shifted = logits[:, None] + offsets
    return -np.logaddexp(0, (1 - 2 * labels[:, None]) * shifted)


def first_promotion(indices, depth, bits, coarse, fine):
    if len(indices) < 32:
        return None
    ages = np.arange(1, len(indices) + 1)
    penalty = np.cumsum(fine[indices], axis=0).max(axis=1) + ages / 2048
    threshold = math.log(45 * 2**depth * (depth + 1) * (depth + 2) / .05)
    increments = coarse[indices]
    best = None
    for j, side in enumerate(bits[indices].T):
        ones = np.cumsum(side)
        eligible = np.minimum(ones, ages - ones) >= 16
        if not np.any(eligible):
            continue
        marginals = np.zeros(len(indices))
        for mask in (side, ~side):
            sums = np.cumsum(increments * mask[:, None], axis=0)
            marginals += np.logaddexp.reduce(sums, axis=1) - math.log(5)
        scores = marginals - penalty
        crossings = np.flatnonzero(eligible & (scores >= threshold))
        if crossings.size:
            k = crossings[0]
            rank = (int(indices[k]), -float(scores[k]), j)
            if best is None or rank < best:
                best = rank
    return best


def schedule(bits, coarse, fine):
    groups = {"": np.arange(len(bits))}
    pending = []
    decisions = {}

    def search(address):
        event = first_promotion(groups[address], len(address), bits, coarse, fine)
        if event:
            heapq.heappush(pending, (*event, address))

    search("")
    while pending and len(decisions) < 31:
        stop, _, j, address = heapq.heappop(pending)
        decisions[address] = (stop, j)
        after = groups[address][groups[address] > stop]
        for side in (0, 1):
            child = address + str(side)
            groups[child] = after[bits[after, j] == side]
            search(child)
    return decisions


def served_losses(bits, coarse, decisions, structural_cut):
    losses = np.full(len(bits), np.nan)

    def visit(address, indices, inherited):
        stop, gate = decisions.get(address, (len(bits), None))
        if stop >= structural_cut:
            stop = len(bits)
        before = indices[indices <= stop]
        sums = np.vstack((inherited, inherited + np.cumsum(coarse[before], axis=0)))
        losses[before] = -np.diff(np.logaddexp.reduce(sums, axis=1))
        if stop == len(bits):
            return
        after = indices[indices > stop]
        for side in (0, 1):
            history = before[bits[before, gate] == side]
            visit(address + str(side), after[bits[after, gate] == side],
                  coarse[history].sum(axis=0))
    visit("", np.arange(len(bits)), np.zeros(5))
    assert np.isfinite(losses).all()
    return losses


def main():
    stamps, bits, logits, labels = stream()
    cut = next(i for i, stamp in enumerate(stamps) if stamp.year >= 2016)
    coarse = likelihoods(logits, labels, OFFSETS)
    decisions = schedule(bits, coarse, likelihoods(logits, labels, FINE))
    growing = served_losses(bits, coarse, decisions, len(stamps))[cut:]
    frozen = served_losses(bits, coarse, decisions, cut)[cut:]
    delta = growing - frozen
    first = min((idx for idx, _ in decisions.values() if idx >= cut), default=len(stamps))
    np.testing.assert_allclose(delta[:first-cut+1], 0, atol=1e-9, rtol=0)
    # Two equal-prior trajectories launched at the cut, evaluated in loss space.
    mix_delta = math.log(2) - np.logaddexp(0, -delta.sum())
    result = dict(sha256=hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(), warmup=cut,
                  scored=len(delta), positive=int(labels[cut:].sum()),
                  events=[(stamps[t].isoformat(), j) for t, j in sorted(decisions.values())],
                  warm_leaves=1+sum(t < cut for t, j in decisions.values()),
                  final_leaves=1+len(decisions), base=float(-coarse[cut:, 2].sum()),
                  growing=float(growing.sum()), frozen=float(frozen.sum()),
                  grow_minus_frozen=float(delta.sum()), equal_mix_minus_frozen=float(mix_delta))
    recorded = json.loads((ROUND / "evaluation/results.json").read_text())
    assert result["sha256"] == recorded["archive_sha256"]
    assert result["events"] == [(e["timestamp"], e["feature"]) for e in recorded["events"]]
    assert (cut, len(delta)) == (recorded["warmup"]["n"], recorded["evaluation"]["n"])
    totals = recorded["cumulative_log_loss"]
    np.testing.assert_allclose([result["base"], result["growing"], result["frozen"],
                                result["frozen"] + mix_delta],
                               [totals[k] for k in ("ftrl", "growing", "frozen", "mixture")],
                               rtol=0, atol=1e-7)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
