"""Rebuild the certificate from raw signs, without importing values.py."""
import csv
from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIGNS = (1, -1)  # sources X, Z
HALF = Q(1, 2)
HIST = tuple(product(SIGNS, repeat=3))
MENUS = ("one", "mandatory", "optional", "late")
DESIGNS = [(s, t, k) for s in range(9) for t in range(3) for k in range(3)
           if s+4*t+4*k <= 8]


def records(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def triple(c, h):
    x, z, y = h
    return Q(7 if y == (x if c == 1 else z) else 1, 32)


def source(q, c):
    return q if c == 1 else 1-q


def fresh(q, h):
    return sum(source(q, c)*triple(c, h) for c in SIGNS)


@cache
def repeat(k):
    raw = {o: tuple(prod((triple(c, h) for h in o), start=Q(1)) for c in SIGNS)
           for o in product(HIST, repeat=k)}
    assert len(raw) == 8**k and all(sum(col) == 1 for col in zip(*raw.values()))
    return raw


@cache
def joint(k, q, r):
    # Each history receives two masses indexed by the actual service source.
    ans = {}
    for o, probs in repeat(k).items():
        ans[o] = tuple(sum(p*source(q, c)*(r*int(c == s)+(1-r)*source(q, s))
                           for p, c in zip(probs, SIGNS)) for s in SIGNS)
    assert tuple(sum(col) for col in zip(*ans.values())) == (q, 1-q)
    return ans


def public_example():
    pairs = [o for o in repeat(2) if all(x != z and x == y for x, z, y in o)]
    mass = sum(sum(joint(2, HALF, HALF)[o]) for o in pairs)
    service = sum(joint(2, HALF, HALF)[o][0] for o in pairs)/mass
    calibration = sum(repeat(2)[o][0]*HALF for o in pairs)/mass
    independent = sum(fresh(HALF, a)*fresh(HALF, b) for a, b in pairs)
    assert (mass, calibration, service, independent) == (
        Q(25, 256), Q(49, 50), Q(37, 50), Q(1, 16))
    assert sum(sum(joint(2, HALF, Q(0))[o]) for o in pairs) == mass
    print("Shared ++, calibration X, service X, independent ++",
          mass, calibration, service, independent)


def average(values, u):
    return u*values[0]+(1-u)*values[1]


@cache
def service(u, reads):
    # Fit the conditional mean separately for each possible observed sign tuple.
    fit = {}
    for obs in product(SIGNS, repeat=len(reads)):
        sub = [h for h in HIST if tuple(h[i] for i in reads) == obs]
        probs = [fresh(u, h) for h in sub]
        fit[obs] = sum(h[2]*p for h, p in zip(sub, probs))/sum(probs)
    losses = tuple(64*sum(triple(s, h)*(fit[tuple(h[i] for i in reads)]-h[2])**2
                          for h in HIST) for s in SIGNS)
    # Optional second reads after either first sign. The expected error at
    # the fair-design posterior is the same conditional on either realization.
    for first in reads:
        for bit in SIGNS:
            subset = [h for h in HIST if h[first] == bit]
            cond = 128*sum(fresh(u, h)*(fit[tuple(h[i] for i in reads)]-h[2])**2
                           for h in subset)
            assert cond == average(losses, u)
    return losses


def fee(losses, charge):
    return tuple(v+charge for v in losses)


@cache
def policy(u, menu):
    x, z = service(u, (0,)), service(u, (1,))
    one = tuple((a+b)/2 for a, b in zip(x, z)) if u == HALF else (
        min((x, z), key=lambda v: average(v, u)))
    both = fee(service(u, (0, 1)), HALF+64*Q(1, 32))
    skip = fee(one, HALF)
    options = {"one": [one], "mandatory": [both], "optional": [skip, both],
               "late": [one, both]}
    def choose(items):
        return min(items, key=lambda v: average(v, u))
    assert choose([one, skip, both]) == choose(options["late"])
    return choose(options[menu])


@cache
def rule(k, r, menu):
    return {o: policy(a/(a+b), menu) for o, (a, b) in joint(k, HALF, r).items()}


def direct(k, q, r, menu):
    bill = rule(k, r, menu)
    return sum(p*loss for o, weights in joint(k, q, r).items()
               for p, loss in zip(weights, bill[o])) - 28


def switches():
    records_in = records("switches.csv")
    assert len(records_in) == 4
    cuts = []
    for i, row in enumerate(records_in, 1):
        a, b, m = map(Q, (row["lower"], row["upper"], row["magnitude"]))
        assert int(row["index"]) == i and b-a == Q(1, 10**12)
        assert (cuts[-1][1] if cuts else 0) < a < b < 1
        mode = row["timing"]
        assert mode in ("late", "optional")
        for r, expected in ((a, "both"), (b, "one")):
            u = (1+m*r)/2
            both = policy(u, "mandatory")
            one = fee(policy(u, "one"), HALF if mode == "optional" else 0)
            assert (average(both, u) < average(one, u)) == (expected == "both")
            assert average(one, u) != average(both, u)
        cuts.append((a, b, mode, m))
    assert {(mode, m) for _, _, mode, m in cuts} == set(
        product(["late", "optional"], [Q(24, 25), Q(3, 4)]))
    return cuts


def load_table():
    data = records("profiles.csv")
    coeffs = {(int(row["phase"]), int(row["probes"]), row["menu"]):
              tuple(Q(row[field]) for field in ("c0", "c1", "c2", "d0", "d1"))
              for row in data}
    assert len(data) == 60 and set(coeffs) == set(product(range(5), range(3), MENUS))
    return coeffs


def audit(cuts, table):
    states = {(p, q) for p in [Q(5, 8), Q(7, 8)]
              for l, h in [(p-Q(1, 4), min(Q(1), p+Q(1, 4)))]
              for q in (l, (l+h)/2, h)}
    states.add((Q(5, 8), HALF))
    assert len(states) == 7 and len(DESIGNS) == 22
    for p, q in states:
        # Each shifted or fresh audit contributes an independent factor.
        # Sum them out by products, including every count triple.
        for s, t, k in DESIGNS:
            assert sum(fresh(p, h) for h in HIST)**s*sum(fresh(q, h) for h in HIST)**t == 1
    for c in SIGNS:
        assert policy(Q(c == 1), "late")[SIGNS.index(c)] == 28
    for k in range(3):
        hist = defaultdict(Q)
        for a, b in repeat(k).values():
            hist[abs(a-b)/(a+b)] += (a+b)/2
        print(k, "probe magnitude law", " ".join(f"{v}={hist[v]}" for v in sorted(hist)))
        if k == 2:
            assert hist == {0: Q(39, 128), Q(3, 4): HALF, Q(24, 25): Q(25, 128)}

    grid = {Q(i, 4) for i in range(5)}
    for l, h in zip([Q(0)]+[b for _, b, _, _ in cuts], [a for a, *_ in cuts]+[Q(1)]):
        grid.update([l, (2*l+h)/3, (l+2*h)/3, h])
    checks = 0
    for r in sorted(grid):
        phase = sum(r >= b for a, b, _, _ in cuts)
        assert all(r <= a or r >= b for a, b, _, _ in cuts)
        center = {}
        for k, mode in product(range(3), MENUS):
            c0, c1, c2, d0, d1 = table[phase, k, mode]
            value = c0+c1*r+c2*r*r
            center[k, mode] = value
            for p, q in sorted(states):
                correction = (1-r)*(2*q-1)**2*(d0+d1*r) if r else Q(0)
                assert direct(k, q, r, mode) == value-correction <= value
                checks += 1
        for mode in MENUS:
            a, b, c = [center[k, mode] for k in range(3)]
            if r:
                assert a > b > c
            else:
                assert a == b == c
            best = min(center[k, mode] for s, t, k in DESIGNS)
            optimal = [(s, t, k) for s, t, k in DESIGNS if center[k, mode] == best]
            assert optimal == ([(0, 0, 2)] if r else DESIGNS)
        for k in range(3):
            assert center[k, "late"] <= center[k, "optional"] <= center[k, "mandatory"]
            assert center[k, "mandatory"] < center[k, "one"]
        assert center[0, "late"] == Q(41, 2)
        assert center[2, "one"]-center[2, "late"] >= Q(507, 256)
        if (4*r).denominator == 1:
            print("rho", r, "late, one, mandatory, optional",
                  *(center[2, mode] for mode in ("late", "one", "mandatory", "optional")))
    print(len(DESIGNS), "designs,", len(grid), "retentions,", len(states), "states,",
          checks, "direct risk comparisons")
    print("All 60 coefficient rows and 4 strict switch brackets verified.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    public_example()
    audit(switches(), load_table())
