"""Round 014. Price wider ports and check five reviewed results."""

import csv
import hashlib
import json
import re
import subprocess
from fractions import Fraction as Q
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path


PINS = {
    189: ("f73bbd04a460328c3902f62ddc76cf987a81aa93", "187-formal"),
    190: ("9b7c07cb0cf9e956f922715ceb7f95c8f8da04b0", "186-theory"),
    191: ("cb32d2078ad614fbc234dda19fd40213a42d3295", "185-mechanism"),
    192: ("8c3c36405eeaf8243d1a26c09a57d2bcf15dc906", "184-synthetic"),
    193: ("597b1993da8ea7359208e229d69c07ffbd9075dc", "188-discovery"),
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



def ports():
    r = table(193, "bounds.json")
    rows = r["rows"]
    price = Q(1, 40)
    switch = Q(5199, 784)
    mass = Q(7, 32)
    reports = table(193, "replay.json")
    trials = table(193, "search.json")["cases"]
    bills = {}
    assert set(reports) == {"none", "1", "2", "13"}
    for k, record in reports.items():
        errors = [(Q(a)+27*Q(b))/28 for step in record["panel"] for a, b in step]
        bits = [Q(t) for step in record["extras"] for hop in step for t in hop]
        assert len(errors) == 24 and len(bits) == 48
        bill = sum(errors) + Q(3, 4) + price*sum(bits)
        assert bill == Q(record["bill"]) == switch+Q(record["minus_edit"])
        costs = [Q(v[0]) for v in trials[k]["rows"].values()]
        assert len(costs) == 27 and min(costs) == bill and costs.count(bill) == 1
        bills[k] = bill

    # Read only the prior control pinned by the port study, at its exact head.
    name = "88-discovery/bills.json"
    data = subprocess.check_output(
        ["git", "cat-file", "blob", PINS[193][0]+":research/adaptive_growth/"+name],
        cwd=Path(__file__).resolve().parent,
    )
    assert hashlib.sha256(data).hexdigest()+"  "+name in lines(193, "PROTOCOL.md")
    control = json.loads(data)["tail"]
    cost = control["k3"]
    bits = sum(Q(x) for step in cost["bits_by_round"] for x in step)
    assert sum(map(Q, cost["losses"]))+Q(3, 4)+price*bits == Q(cost["bill"])
    tail = switch-Q(cost["bill"])
    assert tail == Q(control["margin"]) == Q(10173, 125440)
    q = Q(9, 32)
    common = Q(3, 16) + mass*Q(495, 784) + q*Q(63, 16)
    floor = common + q*Q(7221, 1024) + mass*Q(6357, 1024)
    assert floor == Q(r["unlimited"])
    assert common + q*Q(135, 16) + mass*switch == Q(r["plain_edit"]) < Q(r["other"])
    assert Q(r["count_two_needed"]) == mass*(switch-bills["2"])/q
    assert bills["2"] < switch < bills["1"]
    assert switch-tail < bills["none"]-Q(6, 128)
    assert [row["k"] for row in rows] == list(range(7))
    for k, row in enumerate(rows):
        witnesses = []
        for subset in combinations(range(6), k):
            cost = bills["none"]-Q(k, 128)
            if any(i % 2 == 0 for i in subset):
                cost = min(cost, bills["2"])
            odd = sum(i % 2 for i in subset)
            if odd:
                cost = min(cost, bills["1"])
            if odd >= 2:
                cost = min(cost, bills["13"])
            if k == 6:
                cost = min(cost, switch-tail)
            witnesses.append(cost)
        assert len(witnesses) == row["placements"]
        assert sum(v <= switch for v in witnesses) == row["covered"]
        assert mass*max(0, max(witnesses)-switch) == Q(row["saving"][1])
        full_bits = 36-Q(51*k, 16)
        assert Q(row["full"]) == Q(6357, 1024)+price*full_bits
        if k < 6:
            assert common+q*(Q(7221, 1024)+price*full_bits)+mass*min(witnesses) == Q(row["fixed_upper"])
    assert [row["covered"] for row in rows] == [0, 3, 15, 20, 15, 6, 1]

    # A mixed edit event must include at least one ordinary log.
    masses = [Q(3**sum(z)+3**(3-sum(z)), 128) for z in product(range(2), repeat=3)]
    excess = (Q(943, 112)-Q(495, 784), Q(169-63, 16), Q(159-135, 16))
    penalties = [p*excess[i.bit_count()] for i, p in enumerate(masses[:-1])]
    assert min(penalties) == Q(9, 64) > mass*(bills["none"]-switch)
    reads = sum(sum(masses[-j:]) for j in (8, 4, 2))
    assert reads == Q(29, 16)

    lo, hi = map(Q, rows[0]["saving"])
    assert lo == Q(6193569, 358400000000)
    one = Q(rows[1]["saving"][1])
    assert 0 < lo < one < hi
    # Fixed can upgrade all six and imitate any editing plan on ordinary logs.
    credit = mass*tail
    # Feasible editable zero-port bill, full delivery at count two.
    edit = common + q*(Q(7221, 1024)+36*price) + mass*switch
    fixed = Q(rows[0]["fixed_upper"])
    assert edit+hi == fixed
    print("placement coverage", [row["covered"] for row in rows])
    print("even port credit", mass*(switch-bills["2"]), float(mass*(switch-bills["2"])))
    print("six-port credit", credit, "threshold lower", credit/6, float(credit/6))
    print("zero-port edit upper", edit, "threshold upper", edit-floor, float(edit-floor))
    print("zero-port fixed upper", fixed, "both choose zero above", float(fixed-floor))
    print("inspection bounds", *(float(v/reads) for v in (lo, one, hi)))
    assert credit/6 == Q(3391, 1146880) and edit-floor == Q(396519, 1146880)
    assert Q("0.00295") < credit/6 and fixed-floor < Q("0.35")
    assert Q("0.00000953") < lo/reads and hi/reads < Q("0.00171")


def linkage():
    b = table(191, "bills.json")
    for mode in ("shared", "independent"):
        d = b[mode]
        for first, second in (("Score", "Sign"), ("Sign", "Pair")):
            a, z = d[first], d[second]
            lo, hi = d[first+"_minus_"+second]
            assert abs(a[0]-z[1]-lo) < Q("1e-14") and abs(a[1]-z[0]-hi) < Q("1e-14")
        assert min(map(min, d["Sign_family_lower"])) == d["Sign"][0]
        assert d["other_Sign_contents_lower"] > d["Sign"][1]
    shared, control = b["shared"], b["independent"]
    assert shared["Pair"][1] < shared["Sign"][0] < shared["Sign"][1] < shared["Score"][0]
    assert control["Pair"] == control["Score"]
    penalty = control["Sign"][0]-control["Score"][1]
    assert penalty > Q("40.30e-6")
    print("independence penalty lower bound in millionths", float(penalty*10**6))


def warnings():
    laws = defaultdict(list)
    for row in list(csv.reader(lines(190, "laws.csv")))[1:]:
        name, rate, x, y, u, v, flag, p = row
        laws[name, int(rate)].append(((int(x), int(y)), (int(u), int(v)), int(flag), Q(p)))
    assert len(laws) == 12
    sizes = {"least": Q(9, 256), "changed_limit": Q(7, 128), "priced": Q(35, 1024),
             "changed": Q(1, 16), "unchanged": Q(1, 16), "shared": Q(1, 16)}
    for name, a in sizes.items():
        dist = defaultdict(Q)
        for rate in (0, 1):
            rows = laws[name, rate]
            assert sum(p for _, _, _, p in rows) == 1 and min(r[-1] for r in rows) > 0
            for move, mass, freq in ((True, a, Q(3, 4)), (False, 1-a, Q(1, 8))):
                entries = [(f, p) for c, s, f, p in rows if (c != s) == move]
                assert sum(p for _, p in entries) == mass
                assert sum(f*p for f, p in entries) == mass*freq
            for j, t in product(range(2), range(-1, 2)):
                assert sum(p for c, _, _, p in rows if c[j] == t) == sum(
                    p for _, s, _, p in rows if s[j] == t)
            for c, s, f, p in rows:
                dist[s, f] += (1-2*rate)*p
        tv = sum(map(abs, dist.values()))/2
        assert tv == (Q(1, 512) if name == "priced" else 0)
    data = list(csv.reader(lines(190, "frontier.csv")))[1:]
    assert len(data) == 348
    for row in data:
        a, v, u, high, shift = map(Q, row)
        spread = Q(5, 8)*(Q(9, 128)-a)
        assert shift == min(v, (2*a-Q(9, 128))/8, spread/2)
        assert high == min(spread/2-shift, Q(7, 1024)) and u+high+2*shift == spread
    print("five indistinguishable report pairs, priced TV 1/512, 348 frontier rows")


def bank():
    costs = lines(192, "results.txt")
    bounds = lines(192, "bounds.txt")

    def interval(rows, key):
        s, = [v for v in rows if v.startswith(key+" [")]
        return tuple(map(Q, s.split("[")[1][:-1].split(", ")))

    x, y = interval(bounds, "private optimum")
    b, h = interval(costs, "binding")
    p, q = interval(costs, "public")
    assert p < q < x < y < b < h
    assert y == interval(costs, "feasible private")[1]
    lower = min(Q(row.split()[-1]) for row in bounds if row.startswith("balance "))
    assert abs(lower-(x-p)) <= Q("2e-15")
    assert (b-y)/(h-p) > Q("0.9973")
    assert Q("0.0000092829") < x-q <= y-p < Q("0.0000093010")
    row = costs[costs.index("grants denials unused error ordinary spot fees total")+1]
    grants, denials, unused, error, ordinary, spot, fees, total = map(Q, row.split())
    assert abs(grants+unused-3) < Q("2e-12") and abs(spot-grants/3) < Q("1e-12")
    assert abs(error+ordinary+spot+fees-total) < Q("3e-12") and abs(total-y) < Q("1e-12")
    print("private fraction at least", float((b-y)/(h-p)), "denials", float(denials))


def width():
    text = lines(189, "results.txt")
    rows = [dict(item.split("=") for item in s.split()[1:]) for s in text if s.startswith("  bills ")]
    reports = [list(map(int, s.split()[1:9])) for s in text if s.startswith("  millionths ")]
    assert len(rows) == len(reports) == 8
    for i, (row, report) in enumerate(zip(rows, reports)):
        assert list(row) == "guess walk v1 d1 v2 d2 v4 d4".split()
        costs = [Q(v) for v in row.values()]
        assert all(abs(n-10**6*c) <= Q(1, 2) for n, c in zip(report, costs))
        if i < 4:
            assert costs[1] > costs[0] and set(costs[2:]) == {costs[0]}
        else:
            assert costs[1] < min(costs[2:]) and costs[6] < costs[4] < costs[2]
    print("64 menu entries, immediate guessing ties at four, walk wins at eight")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python with assertions enabled")
    ports()
    linkage()
    warnings()
    bank()
    width()
