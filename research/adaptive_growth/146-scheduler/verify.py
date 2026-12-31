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
    # On a six-level grid, unequal target magnitudes can both miss the old pair.
    old = (Q(1), Q(1))
    target = Q(1, 5), Q(3, 5)
    assert abs(target[0]) != abs(target[1]) and set(map(abs, old)).isdisjoint(map(abs, target))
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

def cap():
    def fields(row):
        return {k: Q(v) for k, v in re.findall(r"(\w+)=([0-9/]+)", row)}

    rows = lines(142, "results.txt")
    for line in lines(142, "SHA256SUMS"):
        digest, name = line.split()
        assert hashlib.sha256(blob(142, name)).hexdigest() == digest
    count = 0
    for j, row in enumerate(rows):
        if row.startswith("d="):
            d = int(fields(row)["d"])
        if not row.startswith("  six "):
            continue
        a, b = fields(row), fields(rows[j+1])
        paid = 2*d*a["h"]+2*a["r"]
        limit = a["K"]
        assert limit == paid+(2*d*a["t"]+{4: 9, 8: 17}[d] if a["t"] else 0)
        assert b["fees"] == paid+a["reject"]*(limit-paid)
        penalty = 2**(d+1)
        assert b["bill"] == b["fees"]+penalty*max(b["error0"], b["error1"])
        totals = {"guess": Q(2**d), "six": b["bill"]}
        for k in (j+2, j+4):
            label = rows[k].split()[0]
            path, walk = fields(rows[k]), fields(rows[k+1])
            assert 0 <= path["forced"]+path["agreement_at_cap"] <= 1
            assert walk["error"] >= path["forced"]/2 and walk["fees"] <= limit
            assert walk["bill"] == walk["fees"]+penalty*walk["error"]
            totals[label] = walk["bill"]
        winner = min(totals, key=totals.get)
        assert winner == ("guess" if d == 4 else "walk(2,5)")
        assert list(totals.values()).count(totals[winner]) == 1
        assert rows[j+6].strip() == "winners "+str([winner])
        count += 1
    assert count == 12
    print("#142 manifest, 36 capped bills and twelve rankings")


def calendar():
    seal = table(143, "seal.json")
    for name, digest in seal["files"].items():
        assert hashlib.sha256(blob(143, name)).hexdigest() == digest
    assert seal["candidate_dates"] == list(range(3, 40))
    audit = "\n".join(lines(143, "check.txt"))
    for k, dates in [("1", [3]), ("2", [3, 7])]:
        choice = seal["date_decisions"][k]
        assert choice["dates"] == dates and choice["actions"] in audit
    tol = Q(4, 10**12)
    data, bounds = {}, {}
    for row in lines(143, "results.txt"):
        if " [" in row:
            name, interval = row.split(" [")
            bounds[name] = tuple(map(Q, interval[:-1].split(", ")))
        cells = row.split()
        if len(cells) != 14 or cells[0] not in ("fixed", "3", "3+7", "full"):
            continue
        loss, orders, rentals, uses, entry, bits, rent, buy, use, fees, gross, price, total = map(Q, cells[1:])
        assert entry == Q(1, 16) and bits == Q(1, 8)
        assert max(abs(rent-9*rentals/32), abs(buy-orders/2), abs(use-5*uses/32)) < tol
        assert abs(fees-entry-bits-rent-buy-use) < tol and abs(loss+fees-gross) < tol
        assert price == (0 if cells[0] == "fixed" else Q(1, 125))
        assert abs(gross+price-total) < tol
        data[cells[0]] = gross, total, orders
    assert set(data) == {"fixed", "3", "3+7", "full"}
    mass = Q(1953, 16384)+Q(7, 256)
    assert abs(data["3"][2]-mass) < tol
    assert abs(data["3+7"][2]-mass-Q(2812001, 67108864)) < tol
    fixed = data["fixed"][0]
    for name, item in [("one", "3"), ("two", "3+7"), ("full", "full")]:
        low, high = bounds[name+" gross saving"]
        assert low-tol < fixed-data[item][0] < high+tol
        if name == "full":
            assert low > Q(".008") and data[item][1] < fixed
        else:
            assert high < Q(".008") and data[item][1] > fixed
    print("#143 seal, actions, purchase masses and four priced calendars")


def record():
    for line in lines(144, "SHA256SUMS"):
        digest, name = line.split()
        assert hashlib.sha256(blob(144, name)).hexdigest() == digest
    c = {r["quantity"]: (Q(r["lower"]), Q(r["upper"]))
         for r in csv.DictReader(lines(144, "certificate.csv"))}
    assert len(c) == 26 and all(0 < hi-lo <= Q(1, 10**14) for lo, hi in c.values())
    for i, j, k, h in product((0, 1), repeat=4):
        g, n = c["linear"][i], c["quadratic"][j]
        v, shift = c["full_root"][k], (Q(1, 2)-c["contact"][h])**2
        budget = Q(".01")+g*shift+n*v*(v+2*shift)
        gain = (g+2*n*v)/4-budget
        assert abs(g*v+n*v*v-Q(".01")) < Q(1, 10**13)
        for name, x in [("full_budget", budget), ("full_gain", gain),
                        ("full_cap", 25*budget/128), ("full_slope", gain/budget)]:
            assert abs(c[name][0]-x) < Q(1, 10**10)
        assert Q(".4968") < Q(".001")*128/(25*budget) < Q(".4969")
        assert Q(".09703") < Q(".001")/budget < Q(".09704")
    assert c["blind_slope"][1] < c["fixed_slope"][0] < c["full_slope"][0]
    assert c["neutral_at_max"][0] > 1 > c["full_neutral"][1]
    print("#144 manifest, 26 widths, root, protection threshold and take-up")


def wiring():
    d, controls = table(145, "bound.json"), table(145, "controls.json")
    avg = lambda a: Q(sum(a), len(a))
    scale = d["scale"]
    cells = d["middle"]
    assert len(cells) == 8
    for row in cells:
        assert row["both"]-avg(row["ordinary"]) >= Q(".025")*scale
        assert avg(row["partial"])-avg(row["ordinary"]) >= Q(".016")*scale
    per = sum(avg(d[k]) for k in ("opening", "even3", "odd3"))
    per += avg([avg(x["ordinary"]) for x in cells])
    lo, hi = map(Q, controls["interval"])
    assert lo == Q(d["lower"]) == Q(6357, 1024)+3*per/scale
    assert lo-Q(controls["previous"]) == Q(controls["gain"]) > 0
    assert Q(d["shortfall"]) == Q(5199, 784)-lo > 0
    bills = [Q(bill) for key in ("Early", "Late") for bill in controls[key]["bills"].values()]
    assert len(bills) == 6 and min(bills) == hi > Q(5199, 784)
    print("#145 local margins, global floor, six controls and unresolved interval")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    routing()
    pricing()
    cap()
    calendar()
    record()
    wiring()
