"""Offline round 008. Exact comparisons and a bounded two-message calculation."""

import csv
import hashlib
import json
import math
import subprocess
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path


PINS = {
    117: ("64dd31e6ece1a6a773423e297708ac2c159798c2", "113-theory"),
    118: ("7bc1fc5a48d34e706570d1c97bfb35710b5423c5", "115-formal"),
    119: ("b59bd520f607b7458f5f9d8c74847d366c4ebef7", "116-synthetic"),
    120: ("f76c820d2425acdea78772a599d7fe569fdebbc3", "112-discovery"),
    121: ("7c8cdfdf47f059a01323dcd28fdef763fb194375", "114-mechanism"),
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


def exchange(common):
    """One marginal learner, then double its expected loss by symmetry."""
    scale = 10**22
    lower = terms = 0
    states = Counter({(9, 7): 1})
    denominator = 16
    for t in range(64):
        assert sum(count*(x+z) for (x, z), count in states.items()) == denominator
        following = Counter()
        copies = 2 if t == 0 and common else 1
        for (x, z), count in states.items():
            # Numerators x,z are joint masses of this history and each source.
            mass = x+z
            loss = 16*mass*mass - 9*max(x, z)**2
            lower += scale*count*loss // (16*mass*denominator)
            terms += 1
            if t == 63:
                continue
            outcomes = ((7, 4), (1, 4)) if x >= z else ((4, 7), (4, 1))
            for a, b in outcomes:
                if copies == 1:
                    following[x*a, z*b] += count
                else:
                    # Both first reads were X. No intervening change of action.
                    for c, d in outcomes:
                        following[x*a*c, z*b*d] += count
        states = following
        denominator *= 8**copies
        if t == 0 and common:
            assert states == {(441, 112): 1, (63, 112): 2, (9, 112): 1}
    return Q(2*lower, scale), Q(2*(lower+terms), scale)


def disclosure():
    seal = table(119, "seal.json")
    for name in ("PROTOCOL.md", "model.py", "plan.py"):
        assert hashlib.sha256(blob(119, name)).hexdigest() == seal[name]
    premiums = [Q(row.split()[-1]) for row in lines(119, "audit.txt")[3:12]]
    assert len(premiums) == 9 and min(premiums) == Q(".119653796013")
    tol = Q(4, 10**12)
    costs = {}
    for row in lines(119, "results.txt")[1:]:
        if " | " not in row:
            continue
        key, *values = row.split(" | ")
        err, orders, rents, installed, entry, rental, fee, use, bill, first = map(Q, values)
        assert max(abs(orders/2-fee), abs(9*rents/32-rental), abs(5*installed/32-use)) < tol
        assert abs(err+entry+rental+fee+use-bill) < tol
        assert first in (0, 1)
        costs[key] = bill
    assert len(costs) == 18
    for arm, win in (("Local-F", "RL"), ("Local-A", "NR"),
                     ("Pooled-F", "NR"), ("Pooled-A", "NR")):
        assert min(v for k, v in costs.items() if k.startswith(arm)) == costs[arm+"-"+win]
    fixed, adaptive, shared = (costs[k] for k in ("Local-F-RL", "Local-A-NR", "Pooled-F-NR"))
    assert Q("2.10996470") < adaptive-shared < Q("2.10996471")
    assert Q("2.11635724") < fixed-shared < Q("2.11635725")
    assert Q("0.00639254") < fixed-adaptive < Q("0.00639255")
    print("#119 all 18 displayed bills and nine order premiums")
    for common in (True, False):
        lo, hi = exchange(common)
        price = Q(1, 16)
        assert hi-lo < Q(1, 10**15)
        print("common" if common else "independent", "error interval", lo, hi)
        print("error, bill, margin vs private adaptive",
              *(f"{float(v):.12f}" for v in (hi, hi+2*price, adaptive-hi-2*price)))
        if common:
            assert Q("60.403312518018") < lo <= hi < Q("60.403312518019")
            assert adaptive-tol-hi-2*price > Q(".30994260943")
            assert Q("28.80035") < (lo+2*price-shared-tol)/price
            assert (hi+2*price-shared+tol)/price < Q("28.80036")
            print("break-even per bit vs adaptive and fixed",
                  float((adaptive-hi)/2), float((fixed-hi)/2))
            print("paid bit budget at 1/16 against this plan", float((hi+2*price-shared)/price))
        else:
            assert lo > adaptive+tol
            assert abs(hi-costs["Local-F-NN"]) < tol

    # Same observations as in the first two requests of the new rule.
    # At request two the study diagnostic holds X fixed, even below half.
    def second(pairs):
        return sum(Q(x+z, den)-Q(9*x*x, 16*den*(x+z))
                   for x, z, den in pairs)
    private = second([(63, 28, 128), (9, 28, 128)])
    pooled = second([(441, 112, 1024), (63, 112, 1024),
                     (63, 112, 1024), (9, 112, 1024)])
    assert 2*(private-pooled) == Q(3949722, 114946975)


def protection():
    values = {}
    for row in csv.DictReader(lines(117, "certificate.csv")):
        a, b, lo, hi = (Q(row[key]) for key in ("constant", "sqrt10", "lower", "upper"))
        assert 0 <= hi-lo <= Q(1, 10**15)
        if b:
            x, y = sorted(((lo-a)/b, (hi-a)/b))
            assert x > 0 and x*x <= 10 <= y*y
        else:
            assert lo <= a <= hi
        values[row["quantity"]] = a, b

    def product(u, v):
        a, b = u
        c, d = v
        return a*c+10*b*d, a*d+b*c

    assert len(values) == 21 and values["max_test_slope"] == (Q(9, 128), 0)
    assert product(values["max_test_slope"], values["tie_slope"]) == values["gain_coefficient"]
    a, b = values["contact"]
    for rate, name in ((0, "zero"), (1, "one"), (Q(1, 2), "half")):
        u = (a-rate, b)
        assert product(values["gain_coefficient"], product(u, u)) == values["gain_"+name]
    assert tuple(x-y for x, y in zip(values["baseline"], values["gain_zero"])) == values["protected"]
    print("#117 all 21 enclosures, slope, contact quadratic and protected regret")


def retry(d, h, r):
    p = Q(1, 1+7**h)
    length = h*(1-2*p)*Q(4, 3)
    a = (1-p)**(2*d)
    e = Q(sum(math.comb(r, j)*7**(r-j) for j in range(r//2+1, r+1)), 8**r)
    accept = a*((1-e)**2+e**2)+(1-a)*2*e*(1-e)
    wrong = a*e**2+(1-a)*e*(1-e)
    return (2*d*length+2*r+2**(d+1)*wrong)/accept


def feedback():
    data = lines(118, "results.txt")
    for d, top, opt, count in ((4, 33, (1, 1), 12), (8, 77, (2, 5), 36)):
        costs = {(h, r): retry(d, h, r)
                 for h in range(1, top//(2*d)+1) for r in range(1, (top-2*d*h)//2+1, 2)}
        assert len(costs) == count
        assert costs[opt] < min(min(v for k, v in costs.items() if k != opt), top+1)
        assert any("restart="+str(costs[opt])+" " in line for line in data)
        controls = [Q(line.split("worst=")[1]) for line in data if line.startswith(f"control d={d} ")]
        if d == 4:
            assert 16 < costs[opt] < 31 < min(controls)
        else:
            assert 75 < costs[opt] < 76 < min(controls) < max(controls) < 256
    print("#118 exact fresh-restart minima at depths four and eight")


def wiring():
    lower = table(120, "lower.json")
    audit = table(120, "audit.json")
    bounds = list(map(Q, lower["storage"]))
    c = {k: Q(v) for k, v in audit["comparison"].items()}
    switch = Q(lower["switch"])
    assert len(bounds) == 64 and switch == c["switch"] == Q(5199, 784)
    assert min(bounds[:-1])-switch == c["proper_gap"] == Q(46864579, 49000000000)
    assert Q(lower["orbit47_before"]) < switch
    assert bounds[-1] == c["lower"] < switch < c["upper"] == Q(audit["Early"]["bill"])
    assert c["lower"]-c["previous"] == c["improvement"]
    assert c["upper"]-c["lower"] == c["width"]
    assert Q(".4037") < c["improvement"]/(c["upper"]-c["previous"]) < Q(".4039")
    for program, bits in (("Early", 13389), ("Late", 15825)):
        t = audit[program]
        assert sum(Q(v) for pair in t["seconds"] for v in pair) == Q(bits, 1024)
        assert all(Q(v) >= 0 for pair in t["slacks"] for v in pair)
    print("#120 partial allocations excluded, six-register interval still straddles switch")


def memory():
    bills = table(121, "bills.json")
    screen = table(121, "screen.json")
    assert screen["tested"] == 161*162//2 and len(screen["retained"]) == 376
    assert min(v for k, v in screen["minimum_gap"].items() if "B" in k) > Q(".000150")
    old, new = bills["no_bit"], bills["optimal"]
    assert old["purchases"] == new["purchases"] == 0 and new["charged_bits"] == 1
    assert old["conversions"][1] < new["conversions"][0]
    assert [cell["line"] for cell in new["cells"]] == [36, 20]
    low, high = bills["fee_threshold"]
    assert old["bill"][0]-new["bill"][1] < low < high < old["bill"][1]-new["bill"][0]
    gaps = {tuple(map(int, row[:3])): Q(row[-1]) for row in
            (s.split() for s in lines(121, "gaps.txt")) if row and row[0].isdigit()}
    assert gaps[8192, 35, 21] < 0 < Q(1, 10**9) < gaps[32768, 35, 21]
    print("#121 purchase screen, fee bracket and fine-grid comparison")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    disclosure()
    protection()
    feedback()
    wiring()
    memory()
