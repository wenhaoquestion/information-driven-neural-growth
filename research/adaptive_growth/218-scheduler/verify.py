"""Round 016. Check reply prices, finite channels and five reviewed results."""

import csv
import json
import subprocess
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import combinations_with_replacement
from math import comb, prod
from pathlib import Path


PINS = {
    213: ("60dc32903331f5a4120bbd631a6e31590a601124", "211-formal"),
    214: ("21e15ce62c326d2cf5f61986630ba9b2d4ecf2e0", "209-mechanism"),
    215: ("3b2eedee79c0542e880e0608cf8cc069e7012d91", "210-theory"),
    216: ("1ad998ce663492c4639187846cf6e8c798e017ca", "212-discovery"),
    217: ("231e91b75d3d3d5e65fad5fd9e9f460f57caa8c1", "208-synthetic"),
}


def blob(pr, name):
    head, folder = PINS[pr]
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{head}:research/adaptive_growth/{folder}/{name}"],
        cwd=Path(__file__).resolve().parent,
    )


def table(pr, name):
    return json.loads(blob(pr, name), parse_float=Q)


def lines(pr, name):
    return blob(pr, name).decode().splitlines()



def partitions(n):
    """Unlabeled partitions as tuples of bit masks on the n observations."""
    if n == 0:
        yield ()
        return
    bit = 1 << (n-1)
    for cells in partitions(n-1):
        yield cells + (bit,)
        for i, cell in enumerate(cells):
            yield cells[:i] + (cell+bit,) + cells[i+1:]


SCALE = 10**23


def near(x):
    assert 1 <= x <= 2
    z = (x-1)/(x+1)
    lo = 2*sum(z**j/j for j in range(1, 53, 2))
    return lo, lo + 2*z**53/(53*(1-z*z))


@cache
def logarithm(x):
    """Outward integer bounds for SCALE times the natural logarithm."""
    if x < 1:
        a, b = logarithm(1/x)
        return -b, -a
    j = 0
    while x > 2:
        j += 1
        x /= 2
    a, b = near(x)
    c, d = near(Q(2))
    return (a+j*c)*SCALE//1, -((-(b+j*d)*SCALE)//1)


@cache
def cell(mask):
    size = [i.bit_count() for i in range(8) if mask >> i & 1]
    p = sum(7**(3-k) for k in size)
    q = sum(7**k for k in size)
    lo, hi = logarithm(Q(p, q))
    return p, q, p*lo, p*hi


@cache
def lengths(k):
    return [v for v in combinations_with_replacement(range(1, 4), k)
            if sum(2**(3-j) for j in v) <= 8]


def exact_tie(a, b):
    # Each score is log(rational) divided by the scaled fee.
    def argument(cells):
        return prod(Q(p, q)**p for p, q, _, _ in cells)
    _, _, left, v = a
    _, _, right, w = b
    power = w/v
    return argument(left)**power.numerator == argument(right)**power.denominator


def codes():
    candidates = []
    for masks in partitions(8):
        cells = tuple(sorted(map(cell, masks), reverse=True))
        assert sum(r[0] for r in cells) == sum(r[1] for r in cells) == 512
        lo, hi = (sum(r[i] for r in cells) for i in (2, 3))
        # For each length multiset the shortest words go to the heaviest cells.
        variable = min(sum(row[0]*j for row, j in zip(cells, v, strict=True))
                       for v in lengths(len(cells)))
        fixed = 512*max(1, (len(cells)-1).bit_length())
        assert 512 <= variable <= fixed <= 3*512
        candidates.append((cells, lo, hi, variable, fixed))
    assert len(candidates) == 4140
    print("Three noisy inputs, 4140 partitions")
    for toll in (Q(0), Q(1, 4), Q(1, 2), Q(1)):
        for index in (3, 4):
            scores = []
            for row in candidates:
                fee = 512+toll*(row[index]-512)
                scores.append((row[1]/fee, row[2]/fee, row[0], fee))
            best = max(scores, key=lambda a: a[0])
            tied = [a for a in scores if a[1] >= best[0]]
            assert all(exact_tie(a, best) for a in tied)
            assert len(tied) == (25 if toll == 0 else 1)
            if toll > 0:
                three = index == 3 and toll < 1
                expected = [(343, 1), (147, 21), (22, 490)] if three else [(343, 1), (169, 511)]
                assert [(r[0], r[1]) for r in best[2]] == expected
            lo, hi = best[:2]
            assert hi-lo < Q(SCALE, 10**18)
            print(toll, "variable" if index == 3 else "fixed", "maximizers", len(tied),
                  "nats per fee times 10^9 (floor)", lo*10**9//SCALE,
                  "cells", [(r[0], r[1]) for r in best[2]], "fee", best[3]/512)
            assert lo*10**9//SCALE == hi*10**9//SCALE


def layered():
    # Rebuild the one-read test from the degree-three shifts at depth eight.
    d = 8
    words = range(1 << d)
    shifts = [s for s in words if s.bit_count() == 3]
    base = [7**(d-i.bit_count()) for i in words]
    alt = [sum(base[i ^ s] for s in shifts) for i in words]
    z = sum(alt)
    assert z == len(shifts)*sum(base)
    difference = [q-len(shifts)*p for p, q in zip(base, alt, strict=True)]
    boolean = Q(1, 2)+Q(sum(max(0, x) for x in difference), 2*z)
    parities = {s: Q(1, 2)+Q(abs(sum(difference[i] for i in words
                                         if (s & i).bit_count() % 2)), 2*z)
                for s in range(1, 1 << d)}
    parity = max(parities.values())
    assert {s.bit_count() for s, v in parities.items() if v == parity} == {2}
    rows = lines(213, "results.txt")
    i, = [i for i, s in enumerate(rows) if s.startswith("d 8 alternatives")]
    assert Q(rows[i+2].split()[2]) == boolean == Q(14658305, 16777216)
    assert Q(rows[i+3].split()[4]) == parity == Q(583, 896)
    print("One-read success at depth 8", boolean, parity)


def failure_costs():
    # Raw groups have fixed prices, including every last short group.
    def error(r):
        return Q(sum(comb(r, j)*7**(r-j) for j in range(r//2+1, r+1)), 8**r)

    cases = 0
    for d in (3, 4, 8, 12, 16, 32, 64, 128, 256):
        # ceil(d/ln d), checked against rational log bounds.
        low, high = logarithm(Q(d))
        m = (d*SCALE+low-1)//low
        assert (m-1)*high < d*SCALE <= m*low
        r, h = 2*d+1, 4*(d-1).bit_length()+1
        e, eh = error(r), error(h)
        n = 2**d
        assert e < Q(1, n) and eh <= Q(1, d*d)
        ok, one = (1-eh)**(2*d), 2*e*(1-e)
        reject = ok*one+(1-ok)*(1-one)
        wrong = ok*e*e+(1-ok)*e*(1-e)
        assert 0 < reject <= Q(2, d)+2*e and wrong <= e
        for b in range(1, d+1):
            groups = (d+b-1)//b
            for t in (Q(0), Q(1, m), Q(1, 2), Q(1)):
                rate = t+(1-t)/b
                total = r*(2*(groups*(1-t)+t*d)+1)
                assert total <= 15*d*d*rate
                initial = 2*d*h+2*r if d*rate >= (d-1).bit_length() else 0
                cap = m*(initial+total)
                assert cap <= 36*rate*m*d*d
                billed = initial+total*reject+2*n*wrong if initial else total
                assert billed+2*n*(2*d+1)*e <= 80*d*(d-1).bit_length()
                cases += 1
    print("All-rejection cap and expected upper bound", cases, "settings")


def scores():
    raw = blob(214, "results.json")
    assert sha256(raw).hexdigest() == (
        "f8b319c0bc51db9a1ea4be89d635895bace42dd73802805e60f64680effd5e67")
    data = table(214, "results.json")
    amounts = data["refined"]["millionths"]
    assert data["released"]["millionths"]["Signs-Flag"][0] < 0
    assert amounts["Gate-Signs"] == [0, Q("2.0134177126980135")]
    assert amounts["Signs-Flag"][0] == Q("0.5555212627462394")
    rows = list(csv.DictReader(lines(214, "scores.csv")))
    assert [int(r["score"]) for r in rows] == list(range(1, 100))
    for name, pair in amounts.items():
        for key, bound in zip(("lo", "hi"), pair, strict=True):
            parts = [Q(row[f"{name}_{key}_millionths"]) for row in rows]
            assert abs(sum(parts)/99-bound) < Q(1, 10**8)
            if key == "lo" and name in ("Signs-Flag", "Signs-Pair"):
                assert sum(x > 0 for x in parts) == (20 if name == "Signs-Flag" else 38)
    assert amounts["Score-Gate"][0] > 9
    assert amounts["Signs-Pair"][0] > Q("2.39")
    assert amounts["Flag-Pair"][0] == 0
    print("Repaired ledger, seven contrasts across 99 rounded rows")


def audits():
    cert = {(mode, key): (Q(a), Q(b)) for mode, key, a, b
            in list(csv.reader(lines(215, "certificate.csv")))[1:]}
    rights = ("single", "fixed", "hidden", "advance")
    prices = [cert[r, "price"] for r in rights]
    assert all(0 < a <= b <= a+Q(1, 10**16) for a, b in prices)
    assert all(p[1] < q[0] for p, q in zip(prices, prices[1:]))
    assert prices[0][1] < Q(1, 100) < prices[1][0]
    assert prices[2][1] < Q("0.018") < prices[3][0]
    assert 0 < cert["advance", "audit0"][1] < cert["advance", "audit1"][0] < 1
    print("Audit cutoffs at 0.01 and 0.018 verified")


def relocation():
    data = table(216, "price.json")
    x = Q(1, 40)
    limits = list(map(Q, data["move_on_111"]))
    assert len(limits) == 5 and limits[0] > x > max(limits[1:])
    for option in ("fixed", "edit"):
        c = data["classes"][option]
        assert len(c["move_limits"]) == 35
        assert Q(c["moves_only_upper"]) == max(map(Q, c["move_limits"].values()))
    for option in ("post", "mobile_free"):
        assert data["classes"]["fixed"][option] == data["classes"]["edit"][option]
    test = data["tests"]["1/40"]
    assert Q(test["purchase_cutoff"][0]) < x < Q(test["purchase_cutoff"][1])
    assert Q("0.05559261") < Q(test["T_saving_needed"]) < Q(test["sufficient"]) < Q("0.08809557")
    assert len(data["bought"]) == 8 and data["bought"][-1]["ties"] == ["00", "10"]
    print("Two sets of 35 movement bounds, 111 and two-positive requirements")


def turns():
    def interval(line):
        return tuple(map(Q, line.split("[")[1].split("]")[0].split(", ")))

    base = "172-synthetic/results.txt"
    head = PINS[217][0]
    raw = subprocess.check_output(
        ["git", "cat-file", "blob", f"{head}:research/adaptive_growth/{base}"],
        cwd=Path(__file__).resolve().parent)
    assert sha256(raw).hexdigest() == dict(row.split()[::-1] for row in
                                          lines(217, "inputs.sha256"))[base]
    public, = [interval(s) for s in raw.decode().split("bank 3 service,")[1].splitlines()
               if s.startswith("optimal bill ")]
    price = Q(42, 10**9)
    pub_lo, pub_hi = public
    for name in ("unchanged.txt", "positioned.txt"):
        costs = {}
        rows = lines(217, name)
        for i, line in enumerate(rows):
            if not line.startswith("b "):
                continue
            b, count = map(int, line.split()[1:4:2])
            assert count == 192//b-3
            cost = interval(rows[i+2])
            costs[b] = cost
            # All three columns were rounded separately from the internal bills.
            # Require one common informed cost compatible with every column.
            l, h = interval(rows[i+3])
            if count:
                a, z = interval(rows[i+3].split("per change ")[1])
                l, h = max(l, a*count), min(h, z*count)
            else:
                assert rows[i+3].endswith("undefined")
            assert l <= h and cost[0] <= cost[1]
            pub_lo = max(pub_lo, cost[0]+l)
            pub_hi = min(pub_hi, cost[1]+h)
            assert pub_lo <= pub_hi
            lo, hi = public[0]-cost[1], public[1]-cost[0]
            assert (lo > 0 if b <= 2 else hi < 0)
            if b == 2 and name == "positioned.txt":
                assert lo > price*count
            else:
                assert hi < price*count
        assert sorted(costs) == [2**k for k in range(7)]
    # Crossover of the two profitable position-specific rules.
    low = (costs[2][0]-costs[1][1])/96
    high = (costs[2][1]-costs[1][0])/96
    assert Q("41.275") < low*10**9 <= high*10**9 < Q("41.276")
    limits = lines(217, "limits.txt")
    gains = [interval(s) for s in limits if "global saving" in s]
    assert len(gains) == 7 and gains[-1][1] < 0
    assert all(a < 0 < b for a, b in gains[2:-1])
    print("Fourteen bills and crossover in billionths", low*10**9, high*10**9)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    codes()
    layered()
    failure_costs()
    scores()
    audits()
    relocation()
    turns()
