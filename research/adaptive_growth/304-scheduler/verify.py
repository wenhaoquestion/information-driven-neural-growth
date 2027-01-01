"""Check the round 023 synthesis offline using the five reviewed Git commits.

Run python3.12 -IB research/adaptive_growth/304-scheduler/verify.py.
Only the standard library and Git are required. No study programs are loaded.
"""
import ast
import csv
import hashlib
import json
import math
import re
import subprocess
from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import product
from pathlib import Path

if not __debug__:
    raise SystemExit("Run with assertions enabled")

PINS = {
    299: ("11c47b96b2113698730b5109ee5c6460c333f8c3", "294-synthetic"),
    300: ("a7443a89d1009ed27af51056414955d63ef41016", "297-formal"),
    301: ("c9cbe3d019708660a54e8e7e33781b428d402f7c", "298-mechanism"),
    302: ("9064f130d14c54462daf966167c1832197947693", "296-theory"),
    303: ("ac709df81a828f825a2dcbd23fced92091d6c87c", "295-discovery"),
}


def blob(pr, name):
    sha, folder = PINS[pr]
    key = f"{sha}:research/adaptive_growth/{folder}/{name}"
    return subprocess.check_output(
        ["git", "cat-file", "blob", key], cwd=Path(__file__).resolve().parent
    ).decode()


r, c, f = F(25, 32), F(43, 50), F(1, 256)
p0 = F(1, 64)
B = F(5, 8)*(r*(1-r) + r*c*(1-c) + (1-r)/4) + F(3, 32) + F(12, 8192)
A, E = F(1303193, 4194304), F(3293661, 8388608)
p1 = F(3, 64) + f
p2 = E - A - r*r*p1


def bills():
    totals, options = {}, {}
    for line in blob(299, "results.txt").splitlines()[1:]:
        name, *row = line.split()
        if name in ("control", "substitute", "sum"):
            menu = name
            group, kind, *cols = row
            continue
        key = menu, group, name
        if kind == "mode":
            mode, date, *values = row
            assert cols[0] == "date" and len(values) == len(cols)-1
            v = dict(zip(cols[1:], map(F, values)))
            assert sum(map(F, values[:10])) == v["total"]
            assert v["evaluations"] == p0 * (v["extra1"] + v["extra2"])
            assert v["summed"] == 0 and key not in totals
            totals[key] = (mode, date, v)
        else:
            assert kind == "unreserved" and len(row) == len(cols)+1
            u = dict(zip([kind]+cols, map(F, row)))
            assert u[kind] == min(u["defer"], u["install_now"])
            assert key not in options
            options[key] = u
    assert (len(totals), len(options)) == (189, 90)

    def price(menu, group, name):
        return totals[menu, group, name][2]["total"]

    for (menu, g, n), (mode, date, v) in totals.items():
        if menu == "sum":
            assert (mode, date, v) == totals["substitute", g, n]
        assert v["minus_adaptive"] == v["total"] - price(menu, g, "Adaptive")
        assert v["minus_control"] == v["total"] - price("control", g, n)
        if g == "all":
            assert v["total"] == sum(price(menu, h, n) for h in ("++", "+-", "-+", "--"))/4
            if n == "Commit":
                assert date == "One" and v["total"] == price(menu, g, date)
            else:
                u = options[menu, g, n]
                assert v["total"] == min(u["reserved"], u["unreserved"])
    control = price("control", "all", "Adaptive")
    assert control == (A+E)/2 == F(5900047, 16777216)
    assert price("control", "all", "One")-control == F(768563, 117440512)
    for g in ("++", "--", "+-", "-+"):
        agree = g[0] == g[1]
        gap = price("control", g, "One") - price("control", g, "Adaptive")
        assert gap == (F(3, 112) if agree else -F(804301, 58720256))
        for n in ("One", "Adaptive"):
            assert price("sum", g, n) == A + (0 if agree else (1+r*r)*p0)
            assert price("sum", "all", n) == F(1355961, 4194304)
        if not agree:
            assert price("sum", g, "Early") == E
            assert options["sum", g, "Adaptive"]["install_now"] > E
            mode, _, early = totals["sum", g, "Early"]
            assert mode == "consumes" and early["evaluations"] == 0
            assert options["sum", g, "Early"]["unreserved"] == E
        else:
            assert options["sum", g, "Adaptive"]["reserved"] == A+F(3, 112)
    assert all(price("sum", "all", k) > control for k in ("Early", "Late", "Resident"))
    seal = blob(299, "policies.json")
    assert hashlib.sha256(seal.encode()).hexdigest() == (
        "77ca9cef12e80c59864214c012523e504ce16fdc8693f70fb30d5b2a443c6757")
    s = json.loads(seal)
    assert s["menus"]["substitute"] == s["menus"]["sum"]
    tables = s["menus"]["sum"]["consumes"]
    act = s["policies"][tables["One"][0]]["actions"]
    assert len(act) == 20 and act == s["policies"][tables["Adaptive"][0]]["actions"]
    for h, (sign, create, write, slots, mask, _, extra) in act.items():
        assert sign == "++" and not create and slots[1] is None
        assert mask | extra == 3 and mask & extra == 0
        assert extra.bit_count() == int(h[0] != h[1] and h[:2] == h[-2:])
        assert write == int(len(h) == 2 or h[:2] != h[-2:])
    print("#299", len(totals), "bills,", len(options), "diagnostics, paid count", (1+r*r)/2)


# Coordinates in quarters. A product of shape and weight is in sixteenths.
tuples = [t for t in product(range(5), repeat=4) if max(t[:2]) == 4]
start = (4, 0, 2, 2)
first = (r, 1-r)
again = (c, 1-c)
last = list(product((c, F(1, 2)), (1-c, F(1, 2))))


@cache
def loss(q, x, y):
    return F(5, 32)*((F(x, 16)-q)**2 + (F(y, 16)-(1-q))**2)


@cache
def single(t, target, price):
    a, b, u, v = t
    total = 0
    for w, q in zip((u, v), target):
        x, y = a*w, b*w
        total += min(loss(q, 0, 0), loss(q, x, y), price+loss(q, y, x),
                     price+loss(q, x+y, x+y))
    return total


@cache
def best(target, price):
    return min(single(t, target, price) for t in tuples)


@cache
def clone(t):
    # Only a repeated conflict needs a clone check. Changing the old tuple
    # alone leaves a useless new slot. Enumerate both masks independently.
    a, b, u, v = t

    def task(q, x, y, j, k):
        return min(loss(q, 0, 0), loss(q, x, y), loss(q, j, k), loss(q, x+j, y+k))

    return p1 + min(task(c, a*u, b*u, i*s, j*s) + task(1-c, a*v, b*v, i*w, j*w)
                    for i, j, s, w in tuples)


def boundaries():
    assert len(tuples) == 225 and B == F(12083, 40960)
    assert p0 < p1 == F(13, 256) < p2 == F(427275, 8388608)
    naive = (E-A)/(1+r*r)
    assert p1 < naive == F(687275, 13508608) < p2
    assert (naive-p1)*r*r/2 == F(806875, 27665629184)
    # The bound uses substitution only. Construct a legal one-slot response
    # by orienting all non-neutral targets alike, with at most one reflection.
    for q in product((c, F(1, 2), 1-c), repeat=2):
        pos = tuple(max(x, 1-x) for x in q)
        neg = min(sum(x < F(1, 2) for x in q), sum(x > F(1, 2) for x in q))
        raw = min(sum(loss(y, i*w, j*w) for y, w in zip(pos, (u, v)))
                  for i, j, u, v in tuples)
        assert raw + f + neg*p0 < F(3, 64)
    assert A-B+(1+r*r)*p0 < F(5, 64) < F(3, 32)

    for price in (p1, p2):
        # Reserved conflict. At first a skip, flip, rewrite or creation
        # costs at least the indicated amount above the common floor.
        flip = min(single(start, (x, x), price) for x in (r, 1-r)) + f
        first_floor = min(single(start, first, price), flip, best(first, price)+f,
                          F(5, 64))
        assert first_floor == F(357, 8192)
        final_floor = min(best(q, price) for q in product(again, repeat=2))
        assert final_floor == F(2297, 512000) < F(3, 64)
        reserved = F(3, 112) + (A + B + first_floor + r*r*final_floor)/2
        assert reserved == F(51790481, 146800640) > (A+E)/2
        # A first clone already costs more than the two floors together.
        assert first_floor+r*r*final_floor < F(5, 64)
        assert f+best(again, price) < F(3, 64)+price
        assert all(f+best(q, price) < F(3, 64) for q in last if q != again)

        def keep(t, q):
            return min(single(t, q, price), f+best(q, price))

        rows = []
        for t in tuples:
            charge = B + single(t, first, price) + f*(t != start)
            for q in last:
                mass = (r if q[0] == c else 1-r)*(r if q[1] == 1-c else 1-r)
                charge += mass*keep(t, q)
            delayed = charge + r*r*min(0, clone(t)-keep(t, again))
            rows.append((charge, delayed, t))
        one = min(row[0] for row in rows)
        wait = min(row[1] for row in rows)
        assert one == A+(1+r*r)*price
        assert wait == A+price+r*r*p1
        openings = [t for _, z, t in rows if z == wait]
        assert set(openings) == {(4, 1, 3, 3), (1, 4, 3, 3)}
        for t in openings:
            # Even the best ordinary mask on this opening loses to substitution.
            a, b, u, v = t
            ordinary = sum(min(loss(q, 0, 0), loss(q, a*w, b*w))
                           for q, w in zip(first, (u, v)))
            assert single(t, first, price) < ordinary
            assert clone(t) == final_floor+p1
            assert keep(t, again) == final_floor+price
        if price == p1:
            assert one == wait < E
        else:
            assert one > wait == E
        print("Conflict fee", price, "one without signs", one, "wait", wait, "early", E)
    print("Window", p2-p1, "two-policy crossing", naive)


def advice():
    failures = [Counter(), Counter()]
    for loads in product(range(4), repeat=6):
        total = sum(loads)
        prefix = any(4 <= sum(loads[:k]) <= total-4 for k in range(1, 6))
        sums = {0}
        for n in loads:
            sums |= {s+n for s in sums}
        possible = any(4 <= s <= total-4 for s in sums)
        assert possible or not prefix
        for counts, ok in zip(failures, (prefix, possible)):
            if not ok:
                counts[total] += 1
    log = blob(300, "results.txt")
    lines = re.findall(r"failures by total (.*)", log)
    assert len(lines) == 2
    for counts, line in zip(failures, lines):
        assert dict(counts) == dict(ast.literal_eval(line)) and max(counts) == 9
    loss_count = sum((failures[0]-failures[1]).values())
    assert loss_count == 328
    # Exponents of d and ln d, in eighths. M^2 L = d ln d.
    assert tuple(2*v+w for v, w in zip((1, 4), (6, 0))) == (8, 8)
    assert "labels (1, 4) largest class (15, -12)" in log
    print("#300 packing threshold 10, additional prefix failures", loss_count)


def protection():
    # Costs in millionths per three visits. Compare whole program draws.
    assert "Minimum code mass 0.00045412" in blob(301, "check.txt")
    lower = 4*F("0.00045412")*F("0.04")/F("0.89188")
    assert lower > F("0.00008146")
    support = F(blob(301, "support.txt").split("Support maximum in millionths ")[1]
                .splitlines()[0])
    assert support < F("0.817080")
    assert (F("0.04")-F("0.817080"))/F("0.1046") > F("-7.43")
    caps = {}
    for row in csv.DictReader(blob(301, "caps.csv").splitlines()):
        x = tuple(map(int, row["common"]))
        w = F(row["weight"])
        assert 0 < w < 1 and x not in caps
        caps[x] = 4*w*int(row["query_numerator"])/(512*10**8)
        assert caps[x] == F(row["excess_upper"])
    codes = [(a, b) for a in (1, 3, 5) for b in range(-a, a+1, 2)]

    def reflected(x):
        y = tuple(x[codes.index((a, -b))] for a, b in codes)
        if y[2] == 2:
            return y
        return tuple((2 if abs(b) == a else 4)-i for (a, b), i in zip(codes, y))

    assert len(caps) == 750 and all(reflected(reflected(x)) == x for x in caps)
    assert max(caps.values()) < F("0.52730")
    assert max(min(v, caps[reflected(x)]) for x, v in caps.items()) < F("0.19337")
    print("#301 offers", len(caps), "0.86 excess lower calculation", lower)


def labels():
    rows = list(csv.DictReader(blob(302, "plans.csv").splitlines()))
    leaves = 0
    weights = Counter()
    for row in rows:
        weights[int(row["flag"])] += int(row["weight"])
        assert row["zero"] in ("0", "1", "2")
        for sign in ("negative", "positive"):
            parts = row[sign].split("/")
            k = len(parts)-1
            for i, part in enumerate(parts):
                assert part and set(part) <= set("012")
                j = len(part)-1
                assert k+j <= 16
                leaves += math.comb(k, i)*2**j
    assert len(rows) == 24 and weights == {0: 974176653, 1: 1131576101}
    assert leaves == 617496
    margins = [34772, 34792]
    for name in ("certificate.txt", "verification.txt"):
        data = blob(302, name)
        assert all(str(k) in data for k in margins)
        residuals = {tuple(int(i) for i in row[:4]): int(row[-1])
                     for line in data.splitlines() if (row := line.split())
                     and row[0] in ("0", "1")}
        assert len(residuals) == 16 and min(residuals.values()) > 0
    assert F(25, 128)*F("0.01")*F("0.000030") == F(3, 51200000)
    print("#302 rows", len(rows), "ordered leaves", leaves, "endpoint floors", *margins)


def relay():
    data = json.loads(blob(303, "decision.json"))
    allocation = json.loads(blob(303, "allocation.json"))
    threshold = F(data["threshold"])
    possible, gaps, needed = [], {}, []
    for key, row in data["cases"].items():
        mask, moves = ast.literal_eval(key)
        source = allocation[str(mask)]
        if moves < 0:
            costs = [F(source["decline"])]
        elif moves == 0:
            costs = list(map(F, source["stationary"]))
            if mask == 63:
                costs = [max(costs[(i+j) % 6] for j in (0, 2, 4)) for i in range(6)]
        else:
            costs = [F(source["moving"]) + F(moves-1, 40)]
        assert costs == list(map(F, row["service"]))
        intervals = list(map(F, row["signed"]))
        assert len(intervals) == len(costs)
        assert all(z >= (v-threshold)/2 for z, v in zip(intervals, costs))
        gaps[mask, moves] = min(intervals)
        if min(intervals) <= 0:
            assert max(intervals) <= 0
            possible.append((mask, moves))
        t = (16*min(costs)-7*F(5199, 784)-32*F(729, 14336))/9
        assert t == F(row["needed_t"])
        needed.append(t)
    assert len(gaps) == 19 and sorted(possible) == [(31, -1), (31, 0), (63, -1), (63, 0)]
    assert min(v for v in gaps.values() if v > 0) == gaps[23, -1] > F("0.00179103")
    assert min(needed) == F(data["needed_t"]) > F("7.45316980")
    low, high = map(F, data["signed"])
    assert F("-0.01621983") < low == min(gaps.values()) < 0 < high < F("0.08275354")
    assert (F(data["tested"])-threshold)/2 > F("0.01859")
    print("#303 surviving classes", possible, "signed interval crosses zero")


if __name__ == "__main__":
    bills()
    boundaries()
    advice()
    protection()
    labels()
    relay()
