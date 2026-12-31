"""Offline round 021. Use only the five reviewed Git trees and the standard library."""

import csv
import json
import subprocess
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

PINS = {
    273: ("333581f474d027fb45aae54f5c58b80006b85d61", "268-synthetic"),
    274: ("d154f39a9eedd37fdc9f9113edebc9a28d30657a", "271-formal"),
    275: ("44ab22b21320118454debdb4cac04e636ece5d03", "270-theory"),
    276: ("888f6bdf5df395503a2b6b0d209c5399bcf9d27e", "269-discovery"),
    277: ("894624c00fd58ea7f556c3e8d417b219a866ee47", "272-mechanism"),
}


def blob(pr, name):
    sha, directory = PINS[pr]
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{sha}:research/adaptive_growth/{directory}/{name}"],
        cwd=Path(__file__).resolve().parent,
    )


def lines(pr, name):
    return blob(pr, name).decode().splitlines()


def table(pr, name):
    return list(csv.DictReader(lines(pr, name + ".csv")))


def shared_update():
    records = [x.split() for x in lines(273, "results.txt")]
    fixed, selected = {}, {}
    for i, row in enumerate(records):
        if row[1:2] == ["before"]:
            menu = row[0]
        if row[:1] == ["rule"]:
            rule, r = row[1], Q(row[3])
        if row[1:2] not in (["loss"], ["menu"]):
            continue
        chosen = row[1] == "menu"
        for item in records[i+1:i+7]:
            key = row[0], item[0]
            offset = 3 if chosen else 1
            numbers = list(map(Q, item[offset:]))
            loss, storage, writes, create, search, reserve, flips, total, gap = numbers[:9]
            periods, changes, switches, early, late = numbers[9:]
            assert storage == periods/32 and create == (early + late)/64
            assert writes == changes/256 and flips == switches/256 and search == Q(3, 2048)
            assert total == sum(numbers[:7])
            if chosen:
                assert reserve == 3*r*(item[1] != "decline")
                if item[0] == "Commit":
                    assert item[2] == "One"
                selected[rule, r, *key] = total
            else:
                assert reserve == 0
                fixed[menu, *key] = total
    assert (len(fixed), len(selected)) == (72, 108)
    high = Q(1, 112)
    for rule, r in product(("shared", "fused", "independent"), (0, high)):
        for model in ("One", "Early", "Late", "Resident", "Adaptive", "Commit"):
            all_cases = selected[rule, r, "all", model]
            assert all_cases == sum(selected[rule, r, g, model] for g in ("shared", "distinct"))/2
            if model != "Commit":
                assert all_cases == min(fixed["decline", "all", model], fixed[rule, "all", model]+3*r)
        one = selected[rule, r, "all", "One"]
        assert one == selected[rule, r, "all", "Commit"]
        assert one - selected[rule, r, "all", "Adaptive"] == (
            Q(768563, 117440512) if (rule, r) == ("shared", high) else 0)
    b = fixed["shared", "all", "One"]
    assert b == fixed["shared", "all", "Adaptive"]
    a = fixed["decline", "all", "Adaptive"]
    f = fixed["decline", "all", "One"]
    assert (a-b)/3 == Q(339595, 50331648) < high < (f-b)/3 == Q(226051, 25165824)
    assert b - fixed["fused", "all", "One"] == Q(9841, 524288)
    assert selected["shared", high, "distinct", "One"] < selected["shared", high, "distinct", "Adaptive"]
    for pair in ("+-", "-+"):
        conflict = fixed["shared", pair, "One"] + 3*high - fixed["decline", pair, "Adaptive"]
        assert conflict == -Q(804301, 58720256)
        assert (conflict + 3*high)/2 == f-a-(f-b-3*high) == Q(768563, 117440512)
        assert fixed["decline", pair, "Wait"] - fixed["decline", pair, "Early"] == Q(27815, 2097152)
        assert fixed["shared", pair, "Wait"] - fixed["shared", pair, "Early"] == -Q(339595, 8388608)
    print("#273 bills", len(fixed)+len(selected), "width saving", b+3*high-a, "conflict", conflict)


def wiring():
    p = json.loads(blob(276, "prefix.json"))
    a = json.loads(blob(276, "decision.json"))
    # Ordered log i has prefix i//2. S skips, P buys after binding, H buys and holds.
    weights = (7, 3, 3, 3, 3, 3, 3, 7)
    counts = Counter()
    holds = Counter()
    for roots in product((0, 1), repeat=4):
        path = [roots[i//2] for i in range(8)]
        for action in product("SPH", repeat=2):
            choices = [range(1 if action[b] == "S" else 2) for b in path]
            for reply in product(*choices):
                leaf = list(zip(path, reply))
                if {leaf[i] for i in (0, 1, 2, 4)} & {leaf[i] for i in (3, 5, 6, 7)}:
                    counts["cross"] += 1
                elif action[path[7]] == "H" and leaf.count(leaf[7]) == 1:
                    counts["can_isolate"] += 1
                    assert roots[0] == roots[1] == roots[2] != roots[3] and "S" not in action
                    holds[sum(w for w, b in zip(weights, path) if action[b] == "H")] += 1
                else:
                    counts["stay"] += 1
    assert counts == p["cases"] and sum(counts.values()) == p["total"] == 18900
    assert holds == {10: 8, 32: 8}
    g = list(map(Q, a["gain_full"]))
    assert 0 < g[0] < g[1] < Q(".003089")
    assert list(map(Q, a["conditional_cutoff"])) == [16*x/5 for x in g]
    assert Q(a["prefix_cutoff_cap"]) == 16*g[1]/5 < Q(".009884")
    assert [Q(t["c"]) for t in a["tests"]] == [0, Q(1, 40)]
    for t in a["tests"]:
        assert Q(t["reply_saving_floor"])+Q(t["c"]) > Q(".62538")
        assert Q(t["prefix_premium_lower"]) == Q(729, 57344)
    # These are hypothetical curves, never substituted for measured costs.
    def gap(row):
        x = list(map(Q, row["fixed_excesses"]))
        full = Q(7, 32)*(Q(row["values"]["27/28"]) - Q(5199, 784))
        j = full - (x[2] - min(x))
        assert j == Q(row["J"]) and max(j, 0) == Q(row["gain"])
        return j
    neg, pos = map(gap, a["interval_stress_only"])
    assert neg < 0 < pos
    print("#276 ordered trees", dict(counts), "held mass in 32nds", dict(holds), "stress J", neg, pos)


def overrun():
    data = [x.split() for x in lines(274, "results.txt")]
    limits = {"poly": (Q(1, 512),)*2, "inverse": (Q(1, 256),)*2,
              "hard": (Q(0),)*2, "root": tuple(map(Q, data[6][2:]))}
    assert Q(".05910") < limits["root"][0] < limits["root"][1] < Q(".05911")
    results = {}
    for i, row in enumerate(data):
        if row[:1] != ["row"]:
            continue
        _, disclosure, ceiling, key, k, _, _, ties = row
        assert int(ties) == 1
        peak = int(data[i+1][-1])
        price, reads, errors = map(Q, data[i+2][1::2])
        before, after, excess = (Q(data[i+3][j]) for j in (1, 2, 4))
        assert price == reads + 512*errors and price <= int(ceiling)
        lo, hi = limits[key]
        assert before > hi >= lo >= after >= 0
        assert after <= excess <= (peak-int(k))*after
        charges = price, reads, before, after, excess, 1024*after, price + 1024*after
        assert [round(v*10**6) for v in charges] == list(map(int, data[i+4][1:]))
        results[disclosure, int(ceiling), key] = int(k), peak, price
    assert len(results) == 24
    for info, ceiling in product(("hidden", "revealed"), (480, 500, 525)):
        k = {tail: results[info, ceiling, tail][0] for tail in limits}
        assert k["root"] < k["poly"] == k["inverse"] == k["hard"]
    a, b = [results["hidden", 500, k] for k in ("poly", "hard")]
    assert a[:2] == (530, 580) and b[:2] == (530, 530) and a[2] < b[2]
    print("#274 budgets", len(results), "at K = 530, bills in millionths", round(a[2]*10**6), round(b[2]*10**6))


def batches():
    prices = table(275, "prices")
    fixed = {(int(x["cap"]), int(x["warning"])): int(x["upper_millionths"])
             for x in prices if x["batches"] == "2" and x["fits"] == "fixed"}
    assert len(prices) == 12 and max(fixed.values()) < 10000
    assert fixed == {(16, 0): 9921, (16, 1): 9911, (21, 0): 9926, (21, 1): 9911}
    # Inspect the actual branch lengths before looking at any fitted values.
    rates = {16: (982314482, 1090111927), 14: (967770400, 1164217484),
             13: (972239961, 1141444010)}
    first = defaultdict(Counter)
    stop = set()
    decisions = set()
    buy = table(275, "buy")
    for row in buy:
        cap, warn, sign, n, j, more, mass = map(int, row.values())
        key = cap, warn, sign
        assert 0 <= j <= n <= n+more <= cap and mass > 0
        assert n > 0 or more == 0
        if cap == 14:
            assert n <= 3 and more in (0, 11) and (key, n, j) not in decisions
            decisions.add((key, n, j))
        first[key][n, j] += mass
        for u in range(more+1):
            stop.add((*key, n+more, j+u))
    assert len(buy) == 104 and set(first) == set(product(rates, (0, 1), (-1, 1)))
    for (cap, warn, sign), entries in first.items():
        lengths = {n for n, j in entries}
        assert all(entries[n, j] == entries[n, 0] > 0 for n in lengths for j in range(n+1))
        assert sum(entries[n, 0] for n in lengths) == rates[cap][warn]
    fits = table(275, "fits")
    assert len(stop) == len(fits) == 410
    for row in fits:
        cap, warn, sign, n, j, both, _, _ = map(int, row.values())
        assert 0 <= both <= 10**9
        stop.remove((cap, warn, sign, n, j))
    cert = [x.split() for x in lines(275, "certificate.txt")]
    floors = {(int(x[1]), int(x[3])): int(x[6]) for x in cert if x[2:3] == ["endpoint"]}
    assert floors == {(16, 0): 24, (16, 1): 24, (14, 0): 27,
                      (14, 1): 27, (13, 0): 13, (13, 1): 12}
    curvature = [Q(x[-1]) for x in cert if x[2:3] == ["curvature"]]
    assert len(curvature) == 3 and all(0 < q < Q(".72") for q in curvature)
    print("#275 fixed ceiling", max(fixed.values()), "length and fit rows", len(buy), len(fits))


def queries():
    scale = 990000000000
    bounds = {int(t["cents"]): (Q(int(t["lower_active"]), scale), Q(int(t["upper_active"]), scale))
              for t in table(277, "bounds")}
    # Each of 15 prices supplies a lower and an upper calculation.
    assert len(bounds) == 15 and all(a <= b for a, b in bounds.values())
    assert Q(".06941") < bounds[400][0] and bounds[400][1] < Q(".89188")
    assert bounds[0][1] - 4 < Q("-2.08937")
    assert bounds[428][0] > 0 and bounds[800][0] < 0 < bounds[800][1]
    paper = "\n".join(lines(277, "paper.tex"))
    assert "5498272841/9900000000" in paper
    beta = Q(5498272841, 9900000000)
    assert beta < Q(".55539") and 1 - beta > Q(".44461")
    joint = {(int(t["price"]), int(t["count"])): int(t["joint"]) for t in table(277, "joint")}
    assert len(joint) == 42
    assert [joint[57, i] for i in range(1, 7)] == [0, 0, 0, 10365292, 0, 0]
    assert all(joint[58, i] == 0 for i in range(1, 7))
    examples = table(277, "examples")
    assert len(examples) == 10
    zero = {t["fit"]: Q(t["bill"]) for t in examples if t["price"] == "0"}
    assert set(zero) == {"fixed", "response"}
    for t in examples:
        fit, price, redraw, copy, query, negative, override, bill, compulsory = t.values()
        x, q, u, v = map(Q, (price, query, negative, override))
        raw = (Q(redraw) + Q(copy))/2
        assert abs(q-u-v) < Q(1, 10**14)
        assert abs(raw + (q*x+v)/10**6 - Q(bill)) < Q(1, 10**14)
        # A compulsory fee leaves the zero-price fit intact.
        assert abs(zero[fit] + x/10**6 - Q(compulsory)) < Q(1, 10**14)
    assert bounds[400][0] - (bounds[0][1] - 4) > Q("2.15878")
    print("#277 selective vs compulsory at four, strict margin above 2.15878 millionths")


if __name__ == "__main__":
    shared_update()
    overrun()
    batches()
    wiring()
    queries()
