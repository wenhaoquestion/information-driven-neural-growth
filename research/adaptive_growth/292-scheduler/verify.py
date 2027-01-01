"""Round 022. Check the synthesis from the five reviewed Git trees, offline.

Run python3.12 -IB research/adaptive_growth/292-scheduler/verify.py in
a clone containing the five source commits. No study programs are imported.
"""
import csv
import itertools
import json
import math
import subprocess
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

if not __debug__:
    raise SystemExit("Run with assertions enabled")

PINS = {
    287: ("2b3c00818b6e35c0d0fc81a0020bd822a7419655", "284-formal"),
    288: ("e5c4bb9d1bed3444cf56eb881d13f4c1f1e1b7c2", "281-synthetic"),
    289: ("784e30a152cfa031e677eee76637ea5ead2a8f29", "283-theory"),
    290: ("a8dae2ac1746c139fa835d3dac8d0b277a972c7f", "285-mechanism"),
    291: ("1a466c25dd2fcb647f4f8b93e03bde70e229140b", "282-discovery"),
}


def blob(pr, name):
    sha, folder = PINS[pr]
    key = f"{sha}:research/adaptive_growth/{folder}/{name}"
    return subprocess.check_output(
        ["git", "cat-file", "blob", key], cwd=Path(__file__).resolve().parent
    ).decode()


def width():
    totals, choices = {}, {}
    for line in blob(288, "results.txt").splitlines()[1:]:
        fields = line.split()
        if fields[0] in ("advance", "outside", "consumes"):
            rule, group, kind, *columns = fields
            continue
        name, *row = fields
        key = rule, group, name
        if kind == "mode":
            mode, date, *numbers = row
            assert columns[0] == "date" and len(numbers) == len(columns) - 1
            v = dict(zip(columns[1:], map(F, numbers)))
            assert sum(map(F, numbers[:9])) == v["total"]
            assert key not in totals
            totals[key] = v
        else:
            assert kind == "unreserved" and len(columns) == len(row)
            v = dict(zip(columns, map(F, row)))
            assert v["chosen"] == min(v["install"], v["defer"])
            assert v["defer_minus_install"] == v["defer"] - v["install"]
            assert key not in choices
            choices[key] = v
    assert (len(totals), len(choices)) == (189, 48)
    pairs = ("++", "--", "+-", "-+")

    def cost(rule, name, group="all"):
        return totals[rule, group, name]["total"]

    def before(rule, name, option):
        # Fix the contract first. Each first pair has mass one quarter.
        return sum(choices[rule, g, name][option] for g in pairs) / 4

    for (rule, group, name), v in totals.items():
        assert v["minus_adaptive"] == v["total"] - cost(rule, "Adaptive", group)
        assert v["minus_control"] == v["total"] - cost("advance", name, group)
        if group == "all":
            assert v["total"] == sum(cost(rule, name, g) for g in pairs) / 4
    for g in pairs:
        assert cost("outside", "One", g) == cost("outside", "Adaptive", g)
        difference = cost("consumes", "One", g) - cost("consumes", "Adaptive", g)
        assert difference == (F(3, 112) if g[0] == g[1] else -F(804301, 58720256))
    seal = json.loads(blob(288, "policies.json"))

    def actions(mode, name):
        return seal["policies"][seal["menus"][mode][name][0]]["actions"]

    common = actions("reserved", "One")
    assert len(common) == 20
    assert common == actions("outside", "One") == actions("outside", "Adaptive")

    O = cost("outside", "One")
    A = cost("consumes", "Adaptive")
    R = cost("consumes", "One")
    U = before("consumes", "One", "chosen")
    assert O == F(10222311, 29360128) and A == F(5900047, 16777216)
    assert R == F(10517223, 29360128) and U == F(3006277, 8388608)
    assert O < A < R < U
    assert R - O == F(9, 896) and R - A == F(768563, 117440512)
    for rule in ("outside", "consumes"):
        for name in ("One", "Adaptive"):
            assert before(rule, name, "reserve_instead") == R
            if rule == "outside":
                assert before(rule, name, "chosen") == O
        # Even the statewise optima for the other fixed choices exceed R.
        for name in ("Resident", "Early", "Late"):
            assert cost(rule, name) > R
        assert cost(rule, "Commit") == cost(rule, "One")
    assert before("consumes", "Adaptive", "chosen") == A

    # Conditional posterior p for consuming the update. Both know the
    # actual rule after reservation, before making any pilot-based choice.
    cross = (R - O) / (U - O)
    assert cross == F(589824, 599317)
    # At equal bills the two One contracts both have zero creations.
    # Compare expected writes before flips or the default contract order.
    def writes(mode):
        total = F(0)
        for history, move in actions(mode, "One").items():
            weight = F(1, 4)
            for first, second in zip(history[:2], history[2:]):
                weight *= F(25 if first == second else 7, 32)
            total += weight * bool(move[2])
        return total

    assert writes("outside") == writes("reserved") == F(2447, 2048)
    assert writes("consumes") == F(2797, 2048)
    extra = cross * (writes("consumes") - writes("reserved"))
    assert extra > 0
    print("#288 reservation tie, extra writes without reservation", extra)
    for p in (0, F(1, 2), cross, F(99, 100), 1):
        one = min(R, O + p * (U - O))
        adaptive = O + p * (A - O)
        gap = one - adaptive
        notice = one - ((1 - p) * O + p * R)
        assert gap == min(p * (U - A), R - O - p * (A - O))
        assert gap == p * (R - A) + notice
        assert notice == min(p * (U - R), (1 - p) * (R - O))
    assert cross * (U - A) == F(1012563, 153425152)
    assert cross * (U - R) == F(85437, 536988032)
    print("#288", len(totals), "bills and", len(choices), "diagnostics")
    print("O A R U", O, A, R, U)
    print("Threshold", cross, "peak gap", cross * (U - A),
          "peak notice value", cross * (U - R))


def reserve():
    # A pair represents powers of d and ln d. Recover the two balances.
    power = {}
    for row in blob(287, "results.txt").splitlines():
        if row.startswith(("hidden K", "given K")):
            label, _, d, log = row.split()
            power[label] = (F(d), F(log))
    L = (F(3, 4), F(0))
    j = tuple(x - F(1, 2) for x in L)
    k = tuple((3*x - 1) / 4 for x in L)
    assert power == {"given": (2 + j[0], j[1]), "hidden": (2 + k[0], k[1])}
    assert tuple(x-y for x, y in zip(k, j)) == (F(1, 16), F(1, 4))

    hist, kept = Counter(), Counter()
    ties, reads = 1, 0
    for i, a in itertools.product(range(1, 4), range(8)):
        positions = [0, *range((i + 2*a) % 5)]
        reads += len(positions)
        xs = sorted(sum(p in word for p in positions)
                    for word in itertools.combinations(range(4), 2))
        hist.update(xs)
        kept.update(xs[2:])  # Delete the two largest weights.
        ties *= math.comb(xs.count(xs[1]), xs[:2].count(xs[1]))
    assert reads == 70 and hist == Counter({0: 35, 1: 35, 2: 47, 3: 27})
    assert kept == Counter({0: 10, 1: 20, 2: 39, 3: 27})
    remaining = sum(F(v, 7**x) for x, v in kept.items()) / 144
    assert remaining == F(785, 8232) and ties == 153055008
    print("#287 reserve ratio powers 1/16 1/4, coverage", remaining, "ties", ties)


def audit():
    rows = list(csv.DictReader(blob(289, "boxes.csv").splitlines()))
    assert len(rows) == 341
    for flag, expected in enumerate(((172, 239, 9970), (169, 225, 9966))):
        area = set()
        corners = set()
        cap = -math.inf
        count = total_area = 0
        for row in rows:
            warning, x, y, w, corner, bound = map(int, row.values())
            if warning != flag:
                continue
            assert 0 <= x < x+w <= 512 and 0 <= y < y+w <= 512
            count += 1
            total_area += w*w
            area.update(itertools.product(range(x, x+w), range(y, y+w)))
            corners.update(itertools.product((x, x+w), (y, y+w)))
            correction = 9 * F(24, 25)**2 * w**2 / 2
            # The recorded integer corner and corrected bound round up
            # separately. Use the rounded corner for a conservative check.
            assert corner - 1 + correction < bound <= math.ceil(corner + correction)
            assert math.ceil(corner + correction) < 10000
            cap = max(cap, bound)
        assert total_area == len(area) == 512**2
        assert (count, len(corners), cap) == expected
        print("#289 warning", flag, "boxes, corners, ceiling", *expected)


def gate():
    rows = list(csv.DictReader(blob(290, "offers.csv").splitlines()))
    codes = [(a, b) for a in (1, 3, 5) for b in range(-a, a+1, 2)]
    sizes = tuple(2 if a == abs(b) else 4 for a, b in codes)
    net = {}
    for r in rows:
        x = tuple(map(int, r["common"]))
        assert x not in net and len(x) == len(codes) and x[2] == 2
        changes = sum(map(int, r["remove"] + r["add"]))
        assert 4 <= changes <= 6
        net[x] = sum(int(r[str(i)]) for i in range(60, 70)) - 4*int(r["outside_rate"])
        assert net[x] == int(r["net"])
    assert len(net) == 750

    def reflect(x):
        y = tuple(x[codes.index((a, -b))] for a, b in codes)
        return y if y[2] == 2 else tuple(n-i for n, i in zip(sizes, y))

    assert all(reflect(reflect(x)) == x and reflect(x) in net for x in net)
    worst = min(net.values())
    better = min(max(v, net[reflect(x)]) for x, v in net.items())
    assert (worst, better) == (396364422, 1381719949)
    assert F(worst, 9900000000) > F("0.04003")
    assert F("0.89188") - F(better, 9900000000) < F("0.75232")

    # Arithmetic consistency of the illustrative rows, not quadrature.
    example = list(csv.DictReader(blob(290, "scores.csv").splitlines()))
    assert len(example) == 297
    visits = {}
    for r in example:
        i = int(r["score"])
        v = {k: F(w) for k, w in r.items() if k not in ("mode", "score")}
        old = (v["first_clue"], v["old_per_visit"])
        assert visits.setdefault(i, old) == old
        answers = v["negative"] + v["unchanged_yes"] + v["override"]
        assert abs(answers - v["query"]) < F(1, 10**12)
        total = 2*v["old_per_visit"] + (v["new_redraw"] + v["new_copy"])/2 + v["fees"]
        assert abs(total - v["half"]) < F(1, 10**12)
    assert set(visits) == set(range(1, 100))
    print("#290 ordered offers", len(net), "minima over 9900000000", worst, better)


def wiring():
    data = json.loads(blob(291, "bills.json"))
    (t0, t1), (_, u1), (v0, v1), (h0, h1) = (
        map(F, data["bounds"][k]) for k in ("t", "u", "v", "h"))
    x, q, y = F(3, 4), F(27, 32), F(9, 10)
    C, L1, L3 = F(5199, 784), F(243, 8960), F(729, 14336)
    agree = [(10*v - 3*t - 7*C)/32 + L1 - L3 for t, v in [(t1, v0), (t0, v1)]]
    retain = [7*(h-C)/32 for h in (h0, h1)]
    pooled = (3*t1 + 5*v0)/8 + F(9, 4)*(q-x)*(y-q)
    prefix = [(16*u - 9*t - 7*C)/32 - L3 for t, u in [(t1, pooled), (t0, u1)]]
    for key, pair in [("agreement", agree), ("retain11", retain), ("prefix00", prefix)]:
        assert pair == list(map(F, data["differences"][key]))
    assert agree[0] > F("0.00209097") and retain[0] > F("0.00001728")
    assert F("-0.01909694") < prefix[0] < 0 < prefix[1] < F("0.08275354")
    assert min(agree[1], retain[1], prefix[1]) < F("0.003089")
    assert (9*t1 + 7*C + 32*L3)/16 < F("7.227778")
    for key, bill in data["bills"]["0"].items():
        assert [F(a)+F(1, 40) for a in bill] == list(map(F, data["bills"]["1/40"][key]))
    print("#291 agreement and retain 11 excluded, prefix 00 straddles zero")


if __name__ == "__main__":
    width()
    reserve()
    audit()
    gate()
    wiring()
