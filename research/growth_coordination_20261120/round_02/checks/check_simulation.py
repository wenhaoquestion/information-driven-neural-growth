"""Independent count-based replay of the Round 2 two-route deployment protocol.

Run with .venv/bin/python -B from the project root. No model code is imported.
The calculation uses one Bernoulli count per gate side and log marginal ratios
over the periods before and after the split. It needs no sequential gate state.
"""
import json
import math
from pathlib import Path
import random
import statistics

import numpy as np


HERE = Path(__file__).resolve().parent
WARM = 288
N = 4800
EARLY = 1024
SEEDS = range(64800, 64840)
COARSE = np.arange(-2, 3)
FINE = np.linspace(-2, 2, 33)
LOG2 = math.log(2)
PLUS = 1 / (1 + math.exp(-1))
CONDITIONS = ("mixed", "persistent", "transient")


def likelihood(n, s, offsets):
    """Bernoulli log likelihood for base logit zero and n trials, s successes."""
    return np.asarray(s)[..., None] * offsets - np.asarray(n)[..., None] * np.logaddexp(0, offsets)


def marginal(n, s):
    return np.logaddexp.reduce(likelihood(n, s, COARSE), axis=-1) - math.log(5)


def crossing(bit, y, depth):
    """First threshold crossing, counted in visits on this node since birth."""
    n = np.arange(1, len(y) + 1)
    s = y.cumsum()
    n1 = bit.cumsum()
    s1 = (y * bit).cumsum()
    null = likelihood(n, s, FINE).max(axis=1) + n / 2048
    score = marginal(n1, s1) + marginal(n - n1, s - s1) - null
    threshold = math.log(2 * 2**depth * (depth + 1) * (depth + 2) / 0.05)
    hits = np.flatnonzero((np.minimum(n1, n - n1) >= 16) & (score >= threshold))
    return 1 + int(hits[0]) if len(hits) else None


def stream(seed, condition):
    r = random.Random(seed)
    a, b, ys = [], [], []
    for k in range(WARM):
        a.append(k % 2)
        b.append((k // 2) % 2)
        ys.append(a[-1] if k < 32 else (k // 4) % 2)
    for t in range(N):
        a.append(r.getrandbits(1))
        b.append(r.getrandbits(1))
        u = r.random()
        signal = t < EARLY or condition == "persistent" or (condition == "mixed" and a[-1] == seed % 2)
        prob = (PLUS if b[-1] else 1 - PLUS) if signal else 0.5
        ys.append(int(u < prob))
    return np.asarray(a), np.asarray(b), np.asarray(ys)


def endpoint(y, start, end):
    """Loss from start inclusive to end exclusive using every previous row."""
    return float(marginal(start, y[:start].sum()) - marginal(end, y[:end].sum()))


def equal_mixture_delta(d):
    """Mixture excess loss over the reference when its rival has excess d."""
    return LOG2 - float(np.logaddexp(0, -d))


def reconstruct(seed, condition):
    a, b, y = stream(seed, condition)
    root_split = crossing(a[:WARM], y[:WARM], 0)
    b_event = crossing(b[:WARM], y[:WARM], 0)
    assert root_split == 32 and (b_event is None or root_split < b_event)
    visits = {}
    times = {}
    for side in (0, 1):
        idx = np.flatnonzero(a == side)
        birth = int(np.searchsorted(idx, root_split))
        # A is constant in this leaf. B is the sole eligible downstream gate.
        hit = crossing(b[idx[birth:]], y[idx[birth:]], 1)
        split = None if hit is None else birth + hit
        if split is not None:
            assert idx[split - 1] >= WARM
        visits[side] = idx, birth, split
        times[side] = None if split is None else int(idx[split - 1] + 1)

    periods = {}
    for horizon in (EARLY, N):
        fixed = []
        excess = []
        for side in (0, 1):
            idx, birth, split = visits[side]
            end = int(np.searchsorted(idx, WARM + horizon))
            cut = int(np.searchsorted(idx, WARM))
            labels, bits = y[idx], b[idx]
            fixed.append(endpoint(labels, cut, end))
            delta = 0.0
            if split is not None and split < end:
                # Children inherit this leaf's shadows accumulated since birth.
                # Its served parent also retains its earlier root-shadow rows.
                child_loss = 0.0
                for bit in (0, 1):
                    route = bits[birth:end] == bit
                    initial = int(route[:split - birth].sum())
                    child_y = labels[birth:end][route]
                    child_loss += endpoint(child_y, initial, len(child_y))
                delta = child_loss - endpoint(labels, split, end)
            excess.append(delta)

        fixed_total = sum(fixed)
        global_loss = fixed_total + equal_mixture_delta(sum(excess))
        local_loss = fixed_total + sum(equal_mixture_delta(d) for d in excess)
        periods[horizon] = dict(hard=fixed_total + sum(excess), frozen=fixed_total,
                                local=local_loss, global_mix=global_loss,
                                route_excess=excess, local_minus_global=local_loss-global_loss)
    return dict(seed=seed, events=times, periods=periods)


def run():
    results = {condition: [reconstruct(seed, condition) for seed in SEEDS]
               for condition in CONDITIONS}
    for condition, paths in results.items():
        deltas = [p["periods"][N]["local_minus_global"] for p in paths]
        avg = statistics.mean(deltas)
        radius = 1.96 * statistics.stdev(deltas) / math.sqrt(len(paths))
        opposite = sum(math.prod(p["periods"][N]["route_excess"]) < 0 for p in paths)
        print(f"{condition}: delta {avg:.9f}, 95% [{avg-radius:.9f}, {avg+radius:.9f}], "
              f"opposite route preferences {opposite}/{len(paths)}")
    return results


def check_recorded(independent):
    path = HERE.parent / "reversible" / "results.json"
    recorded = json.loads(path.read_text())["conditions"]
    assert set(recorded) == set(independent)
    max_arm_error = max_route_error = 0.0
    for condition, paths in independent.items():
        rows = recorded[condition]["seeds"]
        assert len(rows) == len(SEEDS)
        for calc, row in zip(paths, rows, strict=True):
            assert row["seed"] == calc["seed"]
            expected_events = [(32, "", 0)] + sorted(
                (at, str(side), 1) for side, at in calc["events"].items() if at is not None
            )
            observed_events = [(e["sample"], e["address"], e["feature"]) for e in row["events"]]
            assert observed_events == expected_events, (condition, calc["seed"])
            first, full = calc["periods"][EARLY], calc["periods"][N]
            for arm in ("hard", "frozen", "local", "global"):
                key = "global_mix" if arm == "global" else arm
                for period, expected in (("first_1024", first[key]), ("all", full[key]),
                                         ("remaining_3776", full[key] - first[key])):
                    error = abs(expected - row["loss_sum"][period][arm])
                    max_arm_error = max(max_arm_error, error)
            for side in (0, 1):
                delta = row["routes"][str(side)]["hard_minus_frozen_nats"]
                max_route_error = max(max_route_error, abs(delta - full["route_excess"][side]))
    assert max(max_arm_error, max_route_error) < 1e-7
    print(f"Verified {len(SEEDS) * len(CONDITIONS)} event histories. Maximum arm/period "
          f"discrepancy {max_arm_error:.3g} nats, maximum route discrepancy {max_route_error:.3g}.")


if __name__ == "__main__":
    check_recorded(run())
