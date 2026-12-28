"""Author's second calculation. No import from the study or learner."""
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations, product
import json
import math
from pathlib import Path
import statistics
import sys

import numpy as np


X = np.array(list(product((-1, 1), repeat=3)))


def verify_geometry():
    # Fix vertex zero outside the event to quotient by complementation.
    maxima = {k: Fraction(0) for k in (1, 2, 3)}
    for mask in range(1, 128):
        active = (mask >> np.arange(8)) & 1
        m = int(active.sum())
        k = sum(int(any(active != active[np.arange(8) ^ j])) for j in (1, 2, 4))
        s = active @ X
        level = Fraction(int(s @ s), m * (8 - m))
        maxima[k] = max(maxima[k], level)
    assert list(maxima.values()) == [1, Fraction(2, 3), Fraction(3, 4)]
    sets = [{i for i in range(3) if bits & (1 << i)} for bits in range(1, 8)]
    for a, b in product(sets, repeat=2):
        changes = 0
        for order in permutations(range(3)):
            changes += int(min(a, key=order.index) != min(b, key=order.index))
        assert Fraction(changes, 6) == Fraction(len(a ^ b), len(a | b))
        assert 2 * changes <= 6 * len(a ^ b)
    print("127 events modulo complement, maxima 1, 2/3, 3/4. All 49 transitions and 6 orders.")


def events():
    # Evaluate logical predicates instead of threshold weights.
    rows = list(X.T > 0)
    signs = (1, -1)
    for i, j in combinations(range(3), 2):
        for u in signs:
            rows.append((X[:, i] > 0) & (X[:, j] == u))
    for i in range(3):
        j, k = sorted(set(range(3)) - {i})
        for u, v in product(signs, repeat=2):
            rows.append((X[:, i] > 0) & ((X[:, j] == u) | (X[:, k] == v)))
    for u, v in product(signs, repeat=2):
        rows.append(((X == (1, u, v)).sum(1) >= 2))
    rows = np.array(rows)
    bits = np.stack([(rows != rows[:, np.arange(8) ^ j]).any(1) for j in (4, 2, 1)], 1)
    return (rows - rows.mean(1)[:, None]) / rows.std(1)[:, None], bits


def close(x, y):
    assert np.allclose(x, y, atol=2e-12, rtol=0), np.max(np.abs(x - y))


def inspect(out, seal, result, accounts, law, r):
    def load(key):
        path = out / f"{law}-{key}.npy"
        assert sha256(path.read_bytes()).hexdigest() == seal[law][key]
        return np.load(path, allow_pickle=False)

    h, active = events()
    current, extra, ids, panel, costs = map(load, ("current", "extra", "ids", "pred", "counts"))
    # Recover the signal from channel 1, then check supplement noise and channel 3.
    def noise(channel, shape):
        return np.stack([np.random.Generator(np.random.PCG64([20261228, 22, int(r == 1),
                                                             i, channel])).normal(size=shape)
                         for i in range(48)])

    signal = current - noise(1, (100, 8))
    beta = signal @ X / 8
    close(beta @ X.T, signal)
    close(np.linalg.norm(beta, axis=2), 1)
    close(extra - noise(2, (99, 4, 8)), np.broadcast_to(signal[:, :-1, None], extra.shape))
    service = signal[:, 4:, None] + noise(3, (96, 32, 8))
    # Subtraction above can change the low bits. Regenerate the latent stream for the hash.
    original = np.empty_like(signal)
    for i in range(48):
        gen = np.random.default_rng([20261228, 22, int(r == 1), i, 0])
        for t in range(100):
            if t == 0 or gen.uniform() < r:
                d = gen.normal(size=3)
                if gen.uniform() < .5:
                    d[gen.choice(3, 2, replace=False)] *= .12
                d = d / np.linalg.norm(d)
            original[i, t] = gen.choice([-1, 1]) * (X.astype(float) @ d)
    close(signal, original)
    exact = original[:, 4:, None] + noise(3, (96, 32, 8))
    assert sha256(exact.tobytes()).hexdigest() == result["service_float64_sha256"][law]

    widths = active.sum(1)
    v = h @ X / 8
    u = .96 * ((1 - r) * (beta[:, 3:99] @ v.T) ** 2 + r / 3 * (v ** 2).sum(1)) - .025 * widths
    opportunity = (u.max(2) - u[:, :, :3].max(2)).mean(1)
    for j, name in enumerate(seal["arms"]):
        method, b = name[0], int(name[1])
        k = 3 if method in "AG" else 25
        # Sum separate projections instead of projecting averaged labels.
        z = current[:, :-1] @ h[:k].T
        z += (extra[:, :, :b] @ h[:k].T).sum(2)
        z /= 8 * (b + 1)
        if method != "M":
            z = z ** 2
        past = z[:, 0]
        last = None
        for t in range(99):
            if t:
                past = .67 * past + .33 * z[:, t]
            if t < 3:
                continue
            score = .96 * (past ** 2 if method == "M" else past) - .025 * widths[:k]
            if last is not None and method != "G":
                score -= .04 * (active[last, None] != active[:k]).sum(2)
            last = score.argmax(1)
            assert np.array_equal(last, ids[j, :, t - 3]), (name, t)
        f = h[ids[j]]
        recomputed = .1 * np.einsum("ijk,ijk->ij", current[:, 4:], f)[:, :, None] * f
        close(recomputed, panel[j])
        mse = ((service - recomputed[:, :, None]) ** 2).reshape(48, -1).mean(1)
        usage = active[ids[j]]
        reads = 256 * usage.sum((1, 2))
        edits = np.count_nonzero(usage[:, 1:] != usage[:, :-1], axis=(1, 2))
        if method == "F":
            reads.fill(73728)
            edits.fill(0)
        fits = 99 * k + (96 if b else 1)
        gap = (u[:, :, :k].max(2) - np.take_along_axis(u, ids[j, :, :, None], 2)[:, :, 0]).mean(1)
        for i in range(48):
            row = accounts[law, i, name]
            count = (reads[i], edits[i], fits, 792 * b, 792 * b, 792 * int(b > 0))
            assert tuple(costs[j, i]) == count
            assert tuple(int(row[key]) for key in seal["costs"]) == count
            assert int(row["wide"]) == (widths[ids[j, i]] > 1).sum()
            free = mse[i] + (reads[i] * .025 / 256 + .04 * edits[i] + .0001 * fits) / 96
            close(np.array([float(row[x]) for x in ("mse", "free", "bill", "opportunity", "gap")]),
                  np.array([mse[i], free, free + .000825 * b, opportunity[i], gap[i]]))
    print(law, "all histories, actions, predictions, bills and conditional scores matched")


def audit(out):
    verify_geometry()
    seal = json.loads(Path("seal.json").read_text())
    result = json.loads(Path("result.json").read_text())
    with open("accounts.csv") as source:
        rows = list(csv.DictReader(source))
    accounts = {(row["law"], int(row["seed"]), row["arm"]): row for row in rows}
    assert len(accounts) == len(rows) == 1440
    for law, reset in (("drift", 1 / 16), ("rapid", 1.)):
        inspect(out, seal, result, accounts, law, reset)
    with open("contrasts.csv") as source:
        tests = list(csv.DictReader(source))
    assert len({(t["law"], t["contrast"], t["metric"]) for t in tests}) == len(tests) == 120
    failed = []
    for row in tests:
        key = row["contrast"]
        differences = []
        for seed in range(48):
            def value(name):
                return float(accounts[row["law"], seed, name][row["metric"]])

            if key.startswith("gain"):
                b = key[-1]
                diff = (value("A" + b) - value("W" + b)) - (value("A0") - value("W0"))
            else:
                left, right = key.split("-")
                diff = value(left) - value(right)
            differences.append(diff)
        mean = statistics.mean(differences)
        se = statistics.stdev(differences) / math.sqrt(48)
        stats = [mean, se, mean - 3 * se, mean + 3 * se,
                 sum(x > 1e-12 for x in differences), sum(abs(x) <= 1e-12 for x in differences),
                 sum(x < -1e-12 for x in differences)]
        close(np.array(stats), np.array([float(row[k]) for k in
              ("mean", "se", "low", "high", "wins", "ties", "losses")]))
        if row["break_even"]:
            close(mean, float(row["break_even"]) * 8.25 * int(key[-1]))
        if row["law"] == "drift" and row["metric"] == "bill" and key in ("A1-W1", "A0-W1", "W0-W1"):
            primary, = [d for d in result["primary"] if d["contrast"] == key]
            assert all(str(v) == row[k] for k, v in primary.items())
            if mean + 3 * se < -1e-12:
                failed.append(key)
    assert failed == ["A1-W1"] and result["decision"] == "defeated"
    print("1,440 accounts, 120 contrasts. Only A1-W1 defeated the joint purchase criterion.")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
