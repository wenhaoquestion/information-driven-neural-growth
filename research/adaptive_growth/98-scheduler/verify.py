"""Offline round 006. Read pinned Git blobs and check the decision arithmetic."""

import csv
import hashlib
import json
import subprocess
from fractions import Fraction as Q
from pathlib import Path

STUDIES = {
    93: ("f691cbe49e634885c40a86872ff49cbd99113a4f", "92-synthetic"),
    94: ("fecf07ca922a4e9c4f7aeb685f7e9fac61d15b15", "89-theory"),
    95: ("a7e74ab7c18fd072df1bf00f05b28642dd16b0ab", "91-formal"),
    96: ("921a8523e3a8b2ca4cd2fd86b3dbad21ff90bc9d", "88-discovery"),
    97: ("4ae02e0be1f067a5896c4d6134159a52885766a1", "90-mechanism"),
}


def blob(pr, name):
    head, folder = STUDIES[pr]
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{head}:research/adaptive_growth/{folder}/{name}"],
        cwd=Path(__file__).resolve().parent,
    )


def lines(pr, name):
    return blob(pr, name).decode().splitlines()


def rental():
    seal = json.loads(blob(93, "seal.json"))
    for key in ("plan.py", "PROTOCOL.md"):
        assert seal[key] == hashlib.sha256(blob(93, key)).hexdigest()
    assert seal["nodes"] == 262144
    actions = seal["actions"]
    renters = ("MemberNever", "MemberAdaptive0", "MemberAdaptive1")
    assert len({actions[x] for x in renters}) == 1
    tol = Q(4, 10**12)
    bills = {}
    for entry in lines(93, "results.txt")[1:11]:
        name, *values, ratio, test = entry.split(" | ")
        loss, p, rented, u, fee, rent, order, use, bill, copy = map(Q, values)
        assert 0 <= p <= 1 and 0 <= u <= 64*p+tol
        assert fee == Q(name.startswith("Member"), 16)
        assert max(abs(rent-rented*9/32), abs(order-p/2), abs(use-u*5/32)) < tol
        assert abs(loss+fee+rent+order+use-bill) < tol
        assert abs(Q(1, 16)-fee+(u-4*p)/8-copy) < tol
        if p == 0:
            assert u == 0 and (ratio, test) == ("NA", "P=0")
        else:
            assert u < 4*p and abs(p*Q(ratio)-u) < tol and test == "no"
        if name in renters:
            assert p == 0 and rented == Q("2.633363036658")
        bills[name] = bill
    assert len(bills) == 10 and bills.keys() == actions.keys()
    best = min(bills.values())
    assert best == Q("30.383499897039")
    assert {k for k, v in bills.items() if v == best} == set(renters)
    assert bills["PlainFirst0"]-bills["PlainAdaptive0"] == Q("0.006392546503")
    assert bills["PlainAdaptive0"]-best > Q("0.07125533")
    # Changing the sunk entry fee shifts all enrolled policies by the same amount.
    assert best+Q(1, 16) < min(v for k, v in bills.items() if k.startswith("Plain"))
    intervals = []
    for line in lines(93, "bounds.txt")[-3:]:
        _, low, high, left, right = line.split(" | ")
        assert int(high) == int(low)+1 and min(Q(left), Q(right)) > 0
        intervals.extend((Q(int(low), 2**24), Q(int(high), 2**24)))
    assert intervals == [Q(i, 2**24) for i in
                         (5186656, 5186657, 5229034, 5229035, 5262363, 5262364)]
    assert Q(9, 32) < min(intervals) < max(intervals) < Q(21, 64)
    print("#93 ten bills, three identical renter policies, three price brackets")


def hidden_retention():
    certs = list(csv.DictReader(lines(94, "certificates.csv")))
    report = lines(94, "verification.txt")
    assert len(certs) == 5
    bounds = {}
    for row in certs:
        menu, ref = row["menu"], row["reference"]
        lo, hi = Q(row["lower"]), Q(row["upper"])
        assert 0 <= hi-lo <= Q(2, 10**15)
        assert f"{menu} vs {ref} {row['lower']} {row['upper']}" in report
        if ref == "late":
            assert Q(row["slope"]) == Q(62443, 6400)
            bounds[menu] = (lo, hi)
            if menu != "mandatory":
                assert 0 < Q(row["skip_left"]) < 1
                threshold = Q(5, 2) if menu == "late" else Q(2)
                for side, sign in (("left", 1), ("right", -1)):
                    gain = 9*(1-Q(24, 25)*Q(row[side]))**2
                    assert sign*(gain-threshold) > 0
    late, optional = bounds["late"], bounds["optional"]
    assert Q("0.06345960048") < optional[0]-late[1]
    assert optional[1]-late[0] < Q("0.06345960049")
    assert optional[1] < bounds["mandatory"][0]
    print("#94 five certificates, two switches and common-reference gap")


def messages():
    costs = json.loads(blob(96, "bills.json"))
    graph = json.loads(blob(96, "layouts.json"))
    bound = json.loads(blob(96, "bounds.json"))
    changes = list(map(Q, graph["require_edit"]))
    assert Q(costs["switch_111"]["bill"]) == changes[3] == Q(5199, 784)
    weights = (Q(7, 32), Q(9, 32), Q(9, 32), Q(7, 32))
    for key in ("full", "tail"):
        keep = list(map(Q, costs["plain"][:2]))
        for count in (2, 3):
            row = costs[key][f"k{count}"]
            bits = sum(Q(x) for pair in row["bits_by_round"] for x in pair)
            assert bits == Q(row["extras"]) == Q(row["fee"])*40
            assert sum(map(Q, row["losses"])) == Q(row["loss"])
            keep.append(Q(row["loss"])+Q(row["store"])+bits/40)
            assert keep[-1] == Q(row["bill"])
        assert all(k < e for k, e in zip(keep, changes, strict=True))
        mean = Q(3, 16)+sum(w*k for w, k in zip(weights, keep, strict=True))
        assert mean == Q(costs[key]["mean_bill"]) < Q(graph["other_editable"])
        if key == "tail":
            assert mean == Q(bound["upper"]) == Q(355707, 71680)
            assert Q(bound["lower"]) == Q(4251022673, 871628800) < mean
            margin = changes[3]-keep[3]
            assert margin == Q(10173, 125440)
            assert Q(1, 40)+margin/Q(873, 64) == Q(1765, 57036)
    print("#96 fixed witnesses on four counts, edit margin, aggregate and price")


def recycling():
    cells = list(csv.DictReader(lines(97, "cells.csv")))
    bills = json.loads(blob(97, "bills.json"))
    assert len(cells) == 294
    for levels, cap in [(3, Q(".160")), (4, Q(".145"))]:
        rows = [row for row in cells if int(row["levels"]) == levels]
        assert len({row["prior"] for row in rows}) == len(rows) == 147
        for row in rows:
            groups = [("pos", "neg")] if levels == 3 else [("pos",), ("neg",)]
            for signs in groups:
                mass = sum(Q(row[s+"_p_lo"]) for s in signs)
                assert mass > 0
                for direction in ("i", "j"):
                    assert sum(Q(row[s+"_"+direction+"_lo"]) for s in signs) > 0
                damage = Q(2, levels-1)*sum(Q(row[s+"_d_hi"]) for s in signs)/mass
                assert damage < cap
        assert cap+Q(".002") < Q(".201")
        table = bills[str(levels)]
        assert Q(table["hi"]["Reuse"]["bill"])+Q(".001") < Q(table["lo"]["Four"]["bill"])
    print("#97 conditional damage and replacement direction on 294 rows")


def measurements():
    results = lines(95, "results.txt")
    worst = [Q(s.split("max=")[1]) for s in results if s.startswith("  b=1")]
    p = Q(3271, 524288)
    assert worst[0] == 49+16*((1-p)-(1-2*p)*(1-p)**6)
    assert 8 < 49+16*p < worst[1] < worst[0]
    assert worst[0]-worst[1] == Q(next(s.split("=")[1] for s in results
                                      if s.startswith("worst plain minus coded=")))
    # Check the new fee bound, including exhaustion of all n blocks.
    # For each k the expression is piecewise linear in a. Check the corners.
    for d in (11, 21, 41, 101):
        n, D = 2**d, ((d-1)//10)**2
        assert D*(1+D*7**(2*((d-1)//10))) <= n
        for reach in (1, n//d, n//3, n-1, n):
            floor = min(D, Q(n, reach))
            for k in range(D+1):  # Larger k already cover the lower bound in fees.
                for a in (0, 1, D, max(0, n-reach*k)):
                    untouched = max(0, n-reach*k-a)
                    assert k+a+Q(D*untouched, n) >= floor
    d = 2000
    fixed_floor = min(((d-1)//10)**2, 2**d)
    late_ceiling = 18*d+8
    assert fixed_floor == 39601 and late_ceiling == 36008
    assert fixed_floor-late_ceiling == 3593
    print("#95 depth-three bills and new placement arithmetic, gap at least 3593")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    rental()
    hidden_retention()
    messages()
    recycling()
    measurements()
