"""Selected checks for offline round 007. Reads only the five named Git trees."""

import csv
import hashlib
import json
import subprocess
from fractions import Fraction as Q
from pathlib import Path

PINS = {
    105: ("92a079a1d51898100bb3a2577075c72a5fa6bddf", "104-synthetic"),
    106: ("6de9ff974964c842d135fb508f641bc18a7564fa", "103-formal"),
    107: ("1a939cbfb329c651240afa2ce0b849e4023a82aa", "101-theory"),
    108: ("adcabc7690b5d3767dbf77ca8bf8d83a94d68705", "102-mechanism"),
    109: ("d600db07af505e27df5cd4351d12beaefe13c369", "100-discovery"),
}


def blob(pr, name):
    head, folder = PINS[pr]
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{head}:research/adaptive_growth/{folder}/{name}"],
        cwd=Path(__file__).resolve().parent,
    )


def lines(pr, name):
    return blob(pr, name).decode().splitlines()


def shared_access():
    seal = json.loads(blob(105, "seal.json"))
    for name in ("PROTOCOL.md", "plan.py"):
        assert hashlib.sha256(blob(105, name)).hexdigest() == seal[name]
    assert len(seal["solo"]) == 4 and len(seal["joint"]) == 18
    costs = {}
    tol = Q(4, 10**12)
    data = lines(105, "results.txt")
    for row in data[3:29]:
        name, *values = row.split(" | ")
        loss, p, r, u, entry, rent, order, use, bill = map(Q, values)
        assert max(abs(order-p/2), abs(rent-r*9/32), abs(use-u*5/32)) < tol
        assert abs(loss+entry+rent+order+use-bill) < tol
        costs[name] = bill
    assert len(costs) == 26
    m, a, f, never = (costs[k] for k in ("Member", "Conditional", "First", "Never"))
    checks = lines(105, "checks.txt")
    d = min(map(Q, checks[1].split()[-2:]))
    assert m < a < f < d < min(never, f+Q(1, 16))
    assert d-f > Q("0.00419") and f-a == Q("0.006392546503")
    for h in range(9):
        index, fixed, adaptive, cf, ca, gap = data[30+h].split(" | ")
        assert int(index) == h
        k = 1 if h else 2
        for label, arm, plan, solo, total in (("fixed", "F", fixed, f, cf),
                                               ("adaptive", "A", adaptive, a, ca)):
            assert seal["enrollment"][f"{h}-{label}"] == k and plan == f"{arm}{k}"
            best = min(costs[arm+"0"], costs[arm+"1"], costs[f"h{h}-{arm}2"])
            assert Q(total) == best and abs(best-(k*m+(2-k)*solo)) < tol
        assert abs(Q(gap)-(2-k)*(f-a)) < tol
    rare = Q(790321, 1073741824)*Q("0.001044334414")
    assert abs(rare-(costs["h8-F2"]-costs["h8-A2"])) < tol

    # New arithmetic. Minimize the relaxed first-request bill over enrollment
    # and first use, then price extra capacity. The general proof is in README.
    assert Q("0.07125533") < a-m < Q("0.07125534")
    assert Q("0.07764787") < f-m < Q("0.07764789")
    for n in range(1, 13):
        for k in range(n+1):
            for b in (a, f):
                lower = min(r*m+(e-r)*d+(n-e)*b
                            for e in range(n+1) for r in range(min(k, e)+1))
                assert lower == k*m+(n-k)*b
                for c in (0, a-m, Q("0.075"), f-m, 1):
                    bills = [(k+x)*m+(n-k-x)*b+x*c for x in range(n-k+1)]
                    assert min(bills) == k*m+(n-k)*min(b, m+c)
    assert abs(m+Q("0.075")-a-Q("0.003744666622")) < tol
    print("#105 26 bills, nine windows, first-request and capacity arithmetic")


def measurements():
    rows = lines(106, "results.txt")
    def read(line):
        return dict(x.split("=") for x in line.split() if "=" in x)
    for start, stop, depth in ((0, 6, 4), (6, 9, 8)):
        head = read(rows[start])
        assert int(head["d"]) == depth
        err = Q(head["final_error"])
        worst = {}
        for line in rows[start+1:stop]:
            v = read(line)
            fees = Q(v["fees"])
            n = 2**depth
            success = Q(v["address"])**2 if depth == 4 else Q(v["group"])**(16//int(v["s"]))
            assert Q(v["b0"]) == fees+2*n*err
            assert Q(v["b1"]) == fees+2*n*(1-err-(1-2*err)*success)
            worst[line.split()[0]] = max(Q(v["b0"]), Q(v["b1"]))
        if depth == 4:
            assert 16 < min(worst.values())
            assert worst["overlap"] < worst["single"] < worst["paired"]
        else:
            assert 177 < worst["paired"] < 178 < 229 < worst["single"] < 230 < 256
    print("#106 exact finite policy costs at depths four and eight")


def history():
    # Test l <= a+b sqrt(10) <= u by squaring rational endpoints.
    exact = {}
    for row in csv.DictReader(lines(107, "certificate.csv")):
        a, b, lo, hi = (Q(row[k]) for k in ("constant", "sqrt10", "lower", "upper"))
        exact[row["quantity"]] = a, b
        assert 0 <= hi-lo <= Q(1, 10**15)
        if b:
            x, y = sorted(((lo-a)/b, (hi-a)/b))
            assert 0 < x <= y and x*x <= 10 <= y*y
        else:
            assert lo <= a <= hi
    assert len(exact) == 18 and exact["unrelated_fee"] == (0, 0)
    assert exact["no_history"] == exact["unrelated"]
    assert tuple(x-y for x, y in zip(exact["no_history"], exact["linked"])) == exact["linked_fee"]
    assert Q(25, 128)/(Q(1, 8)+Q(25, 128)) == Q(25, 41)
    assert 2*Q("0.455600345478250") < Q(3321, 400)
    print("#107 18 coefficient enclosures and exact fee identities")


def bases():
    opt = json.loads(blob(108, "optima.json"))
    schedules = json.loads(blob(108, "policy.json"))
    intervals = {}
    for name, row in opt.items():
        lo, hi = [Q(row[k]["bill"]) for k in ("lo", "hi")]
        assert lo <= hi and row["lo"]["first"] == row["hi"]["first"] == schedules[name]["first"]
        intervals[name] = (lo, hi)
    assert len(intervals) == 6 and intervals["fixed O"] == intervals["adaptive 0.000"]
    assert intervals["fixed O"][1] < intervals["fixed H"][0]
    last = 3
    for price in ("0.000", "0.001", "0.010", "0.100"):
        name = "adaptive "+price
        lower, upper = map(Q, schedules[name]["flags"])
        assert 0 < lower <= upper < last
        last = lower
        if Q(price):
            assert intervals[name][0] > intervals["fixed O"][1]
    rows = csv.DictReader(lines(108, "quadrature.csv"))
    hl = [r for r in rows if r["class"] == "fixed H" and r["code"] == "hl"]
    assert len(hl) == 2
    for r in hl:
        assert Q(r["convert"])-Q(r["keep"])+Q(".002") < Q("-.089")
    assert Q(14, 9)**2 > 2  # Decoded shortcut has the opposite sign.
    print("#108 six basis contracts and conversion diagnostic")


def wires():
    table = json.loads(blob(109, "comparison.json"))
    early = json.loads(blob(109, "bills.json"))["Early"]
    relay = json.loads(blob(109, "relay.json"))
    switch = Q(table["conditional_edit"])
    lo, hi = map(Q, table["conditional_stay"])
    assert lo < switch == Q(5199, 784) < hi == Q(early["bill"])
    second = sum(map(Q, early["seconds_by_request"]))
    assert second == Q(13389, 1024)
    base = Q(early["loss"])+Q(early["storage"])
    assert base+second/40 == hi
    assert (switch-base)/second == Q(table["tie_through"]) < Q(1, 40) < Q(table["strict_by"])
    saving = Q(7, 32)*(hi-switch)
    assert list(map(Q, table["cap_two_saving"])) == [0, saving]
    assert Q(table["uncapped_saving"]) == 0
    assert Q(table["cap_one_saving_lower"])-saving == Q(table["saving_reduction_lower"]) > 0
    assert Q(table["early_uniform_saving_lower"]) > 0
    assert min(map(Q, relay["storage"])) == Q(relay["conditional"])
    assert Q(7, 32)*(Q(relay["conditional"])-switch) == Q(relay["minimum_saving"]) > 0
    print("#109 two-bit interval straddles the switch, both restricted gains positive")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    shared_access()
    measurements()
    history()
    bases()
    wires()
