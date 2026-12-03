"""Population A risks and exact expected six-of-64 hits on the R21 sign cube."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import product
from math import comb, exp, fsum, isclose, log, log1p


GRID = (-1.5, -1.0, -0.5, -0.25, -0.125, 0.0, 0.125, 0.25, 0.5, 1.0, 1.5)
FEATURES = ("H", "X", "Z", *(f"noise{j}" for j in range(1, 10)))
LAWS = ("subgroup", "uniform", "second_meter", "parity", "stationary")


def sigmoid(x):
    return 1 / (1 + exp(-x))


def logit(p):
    return log(p) - log1p(-p)


@dataclass(frozen=True)
class Row:
    h: int
    x: int
    z: int
    noise: int
    v: int

    @property
    def m(self):
        both = exp(0.8 * self.v)
        discord = 2 * exp(-0.4 * self.v)
        share = sigmoid(0.35 * self.h + 0.1 * self.v)
        return (both + discord * share) / (1 + both + discord)

    def bit(self, feature):
        return {"H": self.h, "X": self.x, "Z": self.z}.get(feature, self.noise)

    def forecast(self, offset):
        return sigmoid(logit(self.m) + offset)


ROWS = [Row(*x) for x in product((-1, 1), repeat=5)]


def truth(row, law):
    b = {
        "subgroup": row.x,
        "uniform": 1,
        "second_meter": 0,
        "parity": row.x * row.z,
        "stationary": 0,
    }[law]
    return row.forecast(b)


def candidates():
    yield from ((None, b, b) for b in GRID)
    for feat in FEATURES:
        yield from ((feat, lo, hi) for lo, hi in product(GRID, repeat=2) if lo != hi)


def forecast(c):
    feat, lo, hi = c
    return [r.forecast(lo if feat is None or r.bit(feat) < 0 else hi) for r in ROWS]


def risk(p, t):
    return -fsum(y * log(v) + (1 - y) * log1p(-v) for v, y in zip(p, t)) / len(t)


def capped(p, n, k):
    if p == 0:
        return 0.0
    if p == 1:
        return float(k)
    # E min(k, Bin(n,p)) = k - E(k-Bin(n,p))_+.
    return k - fsum((k - i) * comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k))


def hits(p, t, n=64, k=6):
    groups = defaultdict(list)
    for pred, actual in zip(p, t):
        groups[pred].append(actual)
    total, mass, previous = 0.0, 0.0, 0.0
    for pred, actual in sorted(groups.items(), reverse=True):
        mass += len(actual) / len(t)
        filled = capped(mass, n, k)
        total += (filled - previous) * fsum(actual) / len(actual)
        previous = filled
    assert isclose(previous, k)
    return total


def continuous_root(t):
    target = fsum(t) / len(t)
    lo, hi = -3.0, 3.0
    for _ in range(70):
        mid = 0.5 * (lo + hi)
        if fsum(r.forecast(mid) for r in ROWS) / len(t) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def brute_hits_fixture():
    # Stable index-based tie breaking mimics a fixed independent hour priority.
    scores = (0.7, 0.7, 0.2)
    truths = (0.4, 0.9, 0.2)
    for n, k in ((3, 1), (4, 2)):
        direct = 0.0
        for ids in product(range(3), repeat=n):
            chosen = sorted(range(n), key=lambda i: -scores[ids[i]])[:k]
            direct += sum(truths[ids[i]] for i in chosen) / 3**n
        assert isclose(direct, hits(scores, truths, n, k), abs_tol=1e-12)


def parity_hit_bound(t, n=64, k=6):
    # Highest-m stratum contains 1/8 top-truth hours, split in two by the
    # centered additive score. The upper half of low-truth hours blocks the lower half.
    midpoint = capped(2 / 16, n, k)
    missing = 2 * midpoint - capped(1 / 16, n, k) - capped(3 / 16, n, k)
    first, second = sorted(set(t), reverse=True)[:2]
    gap = (first - second) * missing
    assert missing > 0
    return missing, gap, hits(t, t, n, k) - gap


def main():
    brute_hits_fixture()
    catalog = list(candidates())
    assert len(catalog) == 1331 and len(set(catalog)) == 1331
    predictions = [forecast(c) for c in catalog]
    base = [r.m for r in ROWS]
    low, high = (forecast((None, b, b)) for b in (-1, 1))
    average = [(a + b) / 2 for a, b in zip(low, high)]
    wager = [(r.forecast(r.x) + r.forecast(r.z)) / 2 for r in ROWS]
    for law in LAWS:
        t = [truth(r, law) for r in ROWS]
        vals = [risk(p, t) for p in predictions]
        root = min(range(len(GRID)), key=vals.__getitem__)
        stump = min(range(len(catalog)), key=vals.__getitem__)
        print(
            law,
            "best root",
            catalog[root],
            "continuous root",
            f"{continuous_root(t):.7f}",
            "best single function",
            catalog[stump],
        )
        optimum = average if law == "parity" else t
        fit = (
            ("base", base),
            ("root", predictions[root]),
            ("stump", predictions[stump]),
            ("bank-oracle", optimum),
            ("tree", t),
        )
        if law == "parity":
            fit += (("X/Z wager", wager),)
        for name, p in fit:
            print(
                f"  {name:12s} loss/64 {64 * risk(p, t):.8f} excess/64 {64 * (risk(p, t) - risk(t, t)):.8f} "
                f"gain vs base/64 {64 * (risk(base, t) - risk(p, t)):.8f} top6 {hits(p, t):.8f}"
            )
        if law in ("parity", "subgroup"):
            assert (
                0 < risk(average, t) - risk(t, t)
                and min(vals[: len(GRID)]) >= risk(average, t) - 1e-12
            )
        if law == "parity":
            assert risk(wager, t) > risk(average, t) and hits(t, t) > hits(wager, t) > hits(
                average, t
            )
            groups = ("H", "X", "Z", "noise1")
            for j in groups:
                indices = [i for i, c in enumerate(catalog) if c[0] == j or c[0] is None]
                imin = min(indices, key=vals.__getitem__)
                print(
                    f"  best {j} or root",
                    catalog[imin],
                    "gain vs best root",
                    f"{64 * (vals[root] - vals[imin]):.8f}",
                )
                unequal = [vals[i] for i in indices if catalog[i][0] is not None]
                print(
                    "  cheapest genuinely unequal-leaf cost vs root",
                    f"{64 * (min(unequal) - vals[root]):.8f}",
                )
            lost, diff, bound = parity_hit_bound(t)
            print(
                f"  parity top-group deficit >= {lost:.8f}; hit gap >= {diff:.8f}; upper <= {bound:.8f}"
            )
            assert hits(wager, t) <= bound < hits(t, t)
        else:
            assert isclose(vals[stump], risk(t, t), abs_tol=1e-13)
    print("m and mixed A calibration offsets by H, V:")
    for r in ROWS:
        if (r.x, r.z, r.noise) == (1, 1, 1):
            mix = (r.forecast(1) + r.forecast(-1)) / 2
            print(r.h, r.v, f"{r.m:.8f}", f"{mix:.8f}", f"{logit(mix) - logit(r.m):.8f}")
    t = [truth(r, "stationary") for r in ROWS]
    spurious = forecast(("noise1", -1.5, 1.5))
    print(
        "spurious stationary stump penalty per 64", f"{64 * (risk(spurious, t) - risk(t, t)):.8f}"
    )
    # A-only history and a fresh panel with fixed H=V=+1 and 32 known A values
    # in each child. The rogue outcomes are all 0 on the low side, all 1 on the high.
    r = Row(1, 1, 1, 1, 1)
    wrong_gain = 32 * (log((1 - r.forecast(-1.5)) / (1 - r.m)) + log(r.forecast(1.5) / r.m))
    assert wrong_gain > log(10)
    print("stationary fresh panel gain on the spurious realized split", f"{wrong_gain:.8f}")


if __name__ == "__main__":
    main()
