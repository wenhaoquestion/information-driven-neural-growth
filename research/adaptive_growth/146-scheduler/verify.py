"""Offline round 010. Check the route construction and arithmetic on reviewed Git blobs."""

import csv
import hashlib
import json
import re
import subprocess
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path


PINS = {
    141: ("3196750c6d16a781d12cade3a5cf78540faf1e55", "138-mechanism"),
    142: ("aa7bacf0176650f4c2fcdd461d80c289ac9b0d50", "139-formal"),
    143: ("b51c087f6886361e13e977ac3ac4d342739760eb", "140-synthetic"),
    144: ("f25b0c313f1b62d3c8586aef3a5bc6edc929d071", "137-theory"),
    145: ("42b1ee38bed224f3222d71667874cf8d689725d8", "136-discovery"),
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


LEVELS = (-Q(1), -Q(1, 3), Q(1, 3), Q(1))
PAIRS = set(product(LEVELS, repeat=2))


def nearest(x):
    return min(LEVELS, key=lambda z: (abs(x-z), abs(z), -z))


def serve(old, x, y):
    a, b = nearest(x), nearest(y)
    if abs(a) == abs(b):
        sign = b/a
        z = nearest((x+sign*y)/2)
        return z, sign*z
    index = 0 if abs(a) == abs(old[0]) else 1
    sign = (a, b)[index]/old[0]
    assert sign in (-1, 1)
    if index == 0:
        return sign*old[0], nearest(y)
    return nearest(x), sign*old[0]


def routes(old):
    # Enumerate the code sets of two signed singles and all eight copy routes.
    menus = [{(z, s*z) for z in LEVELS} for s in (-1, 1)]
    for src, dst, sign in product(range(2), range(2), (-1, 1)):
        menus.append({v for v in PAIRS if v[dst] == sign*old[src]})
    assert all(len(menu) == 4 for menu in menus)
    return next(k for k in range(4, 11)
                if any(set.union(*subset) == PAIRS for subset in combinations(menus, k)))


def routing():
    e = Q(1, 10**30)
    grid = set(LEVELS) | {-Q(5), Q(5)}
    grid.update(x+z for x in (-Q(2, 3), Q(0), Q(2, 3)) for z in (-e, 0, e))
    assert len(grid) == 15
    counts = {4: 0, 6: 0}
    for old in PAIRS:
        k = routes(old)
        assert k == (6 if abs(old[0]) == abs(old[1]) else 4)
        counts[k] += 1
        for x, y in product(grid, repeat=2):
            assert serve(old, x, y) == (nearest(x), nearest(y))
    assert counts == {4: 8, 6: 8}
    print("#141 routing: all 256 code pairs within", len(grid)**2*16,
          "fits, minimum route counts by old code", counts)


def pricing():
    b = table(141, "bills.json")
    lo, hi = lambda x: Q(x[0]), lambda x: Q(x[1])
    for name in ("Single", "Share", "Late"):
        policy = b[name]
        charges = sum(map(Q, policy["charges"].values()))
        losses = list(policy["losses"].values())
        for end in (lo, hi):
            assert abs(charges+sum(map(end, losses))-end(policy["bill"])) < Q(2, 10**10)
        assert policy["losses"]["initial"] == policy["losses"]["returning"]
        assert policy["losses"]["initial"] == b["Single"]["losses"]["initial"]
    assert b["Single"] == b["Share"]
    late = b["Late"]
    purchase = sum((Q(28, 100)+Q(44*i, 10000))*2 for i in range(26, 37))/99
    assert purchase == Q(347, 3750) == Q(late["rates"]["purchase"])
    assert Q(late["charges"]["purchase"]) == purchase*Q(".201")
    assert Q(late["charges"]["signed"]) == (1-purchase)*Q(".001")
    assert Q(b["branch_checks"]["copy_threshold_squared"][1]) < Q(1, 9)
    L = late["losses"]["initial"]
    c = Q(late["charges"]["clue_one"])
    assert c == Q(7, 11)*Q(".020")
    fixed = Q(".600")+Q(".004")+Q(".001")
    # Use the first clue rule twice. The old task is served twice, the new once.
    feasible = [3*end(L)+2*c+fixed for end in (lo, hi)]
    floor = 3*lo(L)+3*c/2+fixed
    assert Q("5.10207879") < floor < feasible[0] < feasible[1] < Q("5.10844319")
    assert Q("5.10844243") < feasible[0]
    assert lo(late["bill"])-feasible[1] > Q(".08213162")
    assert lo(b["Recycle_with_allowance"])-feasible[1] > Q(".00160942")
    print("Deferred optimum floor and feasible upper", float(floor), float(feasible[1]))
    print("Repeat first clue rule", *map(float, feasible))
    for key, bill in [("Late", late["bill"]), ("Recycle", b["Recycle_with_allowance"])]:
        margin = lo(bill)-feasible[1], hi(bill)-feasible[0]
        assert margin[0] > 0
        print(key, "minus feasible", *map(float, margin))

    # Separate numerical cross-check. No interval claim about the quadrature.
    for order in ("48", "96"):
        risks = {Q(r["prior"]): Q(r["pair_"+order])
                 for r in csv.DictReader(lines(141, "risks.csv"))}
        assert len(risks) == 293
        selected, costs = [], []
        for visits in (1, 2):
            ask, value = [], Q(0)
            for i in range(1, 100):
                p = Q(i, 100)
                q = Q(".28")+Q(".44")*p
                answered = q*risks[Q(".72")*p/q]+(1-q)*risks[Q(".28")*p/(1-q)]
                if visits*answered+Q(".020") < visits*risks[p]:
                    ask.append(i)
                value += min(visits*risks[p], visits*answered+Q(".020"))
            selected.append(ask)
            costs.append(value/99)
        assert selected[1] == list(range(19, 82))
        assert not selected[0] and floor <= sum(costs)+fixed <= feasible[1]
        assert Q("5.10522730") < sum(costs)+fixed < Q("5.10522732")
        print(order, "nodes, second-task clue scores", selected[0],
              "estimated total", float(sum(costs)+fixed))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    routing()
    pricing()
