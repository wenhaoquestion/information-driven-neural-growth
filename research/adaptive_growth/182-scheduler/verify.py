"""Round 013. Check the selector comparison and five released results."""

import csv
import json
import re
import subprocess
from fractions import Fraction as Q
from itertools import permutations, product
from pathlib import Path


PINS = {
    177: ("b0c7095b0eab8ff3eb6c69afc7ca07fcc3f2d012", "175-formal"),
    178: ("b17702ed46bbaf99d155e45755e99cbe757c8363", "174-theory"),
    179: ("70fad205b0859594cd3d50eef44eccac9bf6c816", "173-mechanism"),
    180: ("8e09aa16b4324bb221369821cfa3d6d2fbec9067", "172-synthetic"),
    181: ("48e521b59c2bfa968d8cdb1717a10fe282d115e9", "176-discovery"),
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



SITES = range(6)
ORDERS = ((0, 1, 2, 3, 4, 5), (0, 1, 4, 5, 2, 3))
LOGS = list(product(range(2), repeat=3))
# Each log has this numerator over 32. Equal counts have equal probability.
MASS = [(3**sum(z) + 3**(3-sum(z))) // 4 for z in LOGS]
POST = (1, 7, 21, 27)  # numerator over 28, by number of ones
UNIT = 4 * 28**2 * 16**3


def successor(order):
    return tuple(order[(order.index(i)+1) % 6] for i in SITES)


def reach(w, i):
    return {i, w[i], w[w[i]]}


def layout_bounds():
    """Forward propagation from each source. Ignore word and register widths."""
    a, b = map(successor, ORDERS)
    credit = []
    for i in SITES:
        t0, t1 = reach(a, i) - {i}, reach(b, i) - {i}
        targets = []
        for j in t0 | t1:
            coefs = [(28-k)*(j in t0) + k*(j in t1) for k in POST]
            scaled = [[(4-d)*9**d*16**(3-d)*v**2 for v in coefs] for d in range(4)]
            targets.append((1 << j, scaled))
        credit.append(targets)
    bounds, plain = {}, {}
    for w in permutations(SITES):
        # The image of a stored set after one request, including self loops.
        one = [sum(1 << j for j in reach(w, i)) for i in SITES]
        image = [0]
        for entry in one:
            image += [x | entry for x in image]
        best = [100*UNIT]*4
        for mask in range(64):
            cost = [12*UNIT + mask.bit_count()*(UNIT//8)]*4
            for i in SITES:
                reachable, seen = one[i], 0
                for d in range(4):
                    fresh = reachable & ~seen
                    if not fresh:
                        break
                    for dest, payments in credit[i]:
                        if fresh & dest:
                            for k, reduction in enumerate(payments[d]):
                                cost[k] -= reduction
                    seen |= reachable
                    reachable = image[reachable & mask]
            if mask == 0:
                plain[w] = cost
            best = list(map(min, best, cost))
        bounds[w] = best
    named = []
    others = []
    for w, stay in bounds.items():
        # Optimize by log even if the selector actually sees less.
        edit = [100*UNIT]*4
        for dst, service in bounds.items():
            if dst == w:
                continue
            price = 2*UNIT*sum(x != y for x, y in zip(w, dst))
            for k in range(4):
                edit[k] = min(edit[k], service[k] + price)
        if w in (a, b):
            order = range(4) if w == a else reversed(range(4))
            named.append([(Q(plain[w][k], UNIT), Q(edit[k], UNIT)) for k in order])
        else:
            other = sum(p*min(stay[sum(z)], edit[sum(z)]) for z, p in zip(LOGS, MASS))
            others.append(Q(3, 16) + Q(other, 32*UNIT))
    assert len(bounds) == 720 and len(others) == 718 and named[0] == named[1]
    assert min(others) == Q(607077, 114688)
    return named[0], min(others)


def selector():
    data = table(181, "floor.json")
    switch = Q(data["switch"])
    common = Q(data["results"]["common_only"]["lower"])
    lower = Q(data["results"]["parity"]["lower"])
    # Additional premise from the proper-allocation bound cited on page 10.
    assert "6.632333971" in blob(181, "plain.tex").decode()
    early = min(map(Q, data["upper"].values()))
    assert common < switch < lower < Q("6.632333971") < early
    pairs, others = layout_bounds()
    assert pairs[-1][1] == switch == pairs[0][0]+6 == Q(5199, 784)
    assert sum(MASS) == 32 and MASS[-1] == 7
    upper = [x for x, _ in pairs[:3]] + [early]
    fixed = Q(3, 16) + sum(p*upper[sum(z)] for p, z in zip(MASS, LOGS))/32
    assert fixed < others
    # A different feasible retention witness for each log. Allow even the
    # best change to depend on the log within an edit cell for this bound.
    loss = [p*(pairs[sum(z)][1] - upper[sum(z)])/32 for z, p in zip(LOGS, MASS)]
    assert min(loss[:-1]) > -loss[-1] > 0
    delta = [Q(7, 32)*(x-switch) for x in (lower, early)]
    assert delta == [Q(6193569, 358400000000),
                     Q(30060660943078956243, 9508898514627303833600)]
    print("plain and edit", *[(str(a), str(b)) for a, b in pairs])
    print("fixed witness", fixed, "other starts >=", others)
    print("minimum ordinary loss", min(loss[:-1]), "net mixed loss >=", min(loss[:-1])+loss[-1])

    # Check every nonempty set of histories on which one could choose to edit.
    def penalty(cell):
        return sum(loss[i] for i in cell)

    cells = [frozenset(i for i in range(8) if m >> i & 1) for m in range(1, 256)]
    favorable = frozenset([7])
    assert [c for c in cells if penalty(c) <= 0] == [favorable]
    majority = frozenset(i for i, z in enumerate(LOGS) if sum(z) >= 2)
    all_logs = frozenset(range(8))
    assert penalty(majority) > 0 and penalty(all_logs - majority) > 0
    assert sum(favorable in (c, all_logs - c) for c in cells + [set()]) == 2

    # Follow only the path compatible with 111. All other branches must stay.
    counts = []
    for order in permutations(range(3)):
        cell = all_logs
        count = Q(0)
        for j in order:
            assert penalty(cell) > 0
            count += Q(sum(MASS[i] for i in cell), 32)
            cell = frozenset(i for i in cell if LOGS[i][j])
        assert cell == favorable
        counts.append(count)
    assert set(counts) == {Q(29, 16)}
    print("edit gain bounds", *(float(x) for x in delta))
    print("raw reads", counts[0], "break-even price bounds", *(float(x/counts[0]) for x in delta))


def lists():
    records = lines(177, "results.txt")
    assert any("'Stagger.localBudget' depends on axioms: [propext, Quot.sound]" == s
               for s in lines(177, "axioms.txt"))
    runs = [tuple(map(int, re.findall(r"\d+", s)[:4])) for s in records if s.startswith("d=")]
    bills = [dict(item.split("=") for item in s.split()[1:])
             for s in records if s.startswith("  bills ")]
    assert len(runs) == len(bills) == 8
    for (d, m, cap, peak), b in zip(runs, bills):
        assert peak <= cap
        local, sync, prior, walk, guess = (Q(b[k]) for k in ("local", "sync", "prior", "walk", "guess"))
        assert local == sync <= prior and guess == m*2**d
        if d == 4:
            assert local == guess < walk
        else:
            assert d == 8 and walk < local < guess
    print("eight local and synchronized menu ties, walk wins all four depth-eight cases")


def warning():
    data = {(x["mode"], x["value"]): (Q(x["lower"]), Q(x["upper"]))
            for x in csv.DictReader(lines(178, "certificate.csv"))}
    assert len(data) == 78 and all(l <= h for l, h in data.values())
    for mode, slope in (("full", "0.17168234185040929"), ("frozen", "0.16320700062003079")):
        z, e, m, rho = (data[mode, key] for key in ("z", "E", "M", "rho"))
        # The same slope is z/(1-z) and E/M. Intersect outward intervals.
        lo = max(z[0]/(1-z[0]), e[0]/m[1])
        hi = min(z[1]/(1-z[1]), e[1]/m[0])
        assert Q(slope)-Q("1e-16") < lo <= hi < Q(slope)+Q("1e-16")
        if mode == "full":
            assert Q("0.33861929") < rho[0] <= rho[1] < Q("0.33861930")
        else:
            assert rho[0] <= Q(1, 3) <= rho[1]
        print(mode, "slope", float(lo), "warning ratio", float(rho[0]))


def transfer():
    prices = table(179, "prices.json")
    rows = list(csv.DictReader(lines(179, "scores.csv")))
    assert len(rows) == 198 and prices["combined"]["maximum"] < Q("82e-6")
    for buy, key in enumerate(("no_purchase", "buyer")):
        gains = {}
        for r in rows:
            if int(r["buy"]) == buy:
                force = min(Q(r["force_positive"]), Q(r["force_negative"]))
                gain = max(0, (force-Q(r["pair_upper"]))/451)
                assert abs(gain-Q(r["index_lower"])) < Q("1e-14")
                gains[int(r["score"])] = gain
        assert sorted(gains) == list(range(1, 100))
        assert sorted(i for i in gains if gains[i]) == list(range(38, 63))
        mean = sum(gains.values())/99
        assert mean > Q("1.48e-6") and abs(mean-prices[key]["shared_gain_lower"]) < Q("1e-14")
        print(key, "average lower bound in millionths", float(10**6*mean))
    control = table(179, "independent.json")
    assert Q("2.20e-6") < control["guaranteed"] < control["maximum"] < Q("2.69e-6")


def bank():
    records = lines(180, "results.txt")

    def intervals(label):
        return [tuple(map(Q, r.split("[")[1].split("]")[0].split(", ")))
                for r in records if r.startswith(label) and "[" in r]

    (low, high), = intervals("binding [")
    saves = intervals("saving vs binding")
    assert len(saves) == 3
    for n, (a, b) in enumerate(intervals("optimal bill"), 1):
        x, y = saves[n-1]
        assert n*low-b <= x <= y <= n*high-a
        print(n, "pairs, saving", float(x))
    assert n == 3 and saves[0][1] < saves[1][0] <= saves[1][1] < 0 < saves[2][0]
    assert saves[2][0]+saves[0][0] > Q("0.00108986")
    # Recompose the two-pair saving from the rounded transition rows.
    row = {r.split()[0]: r.split() for r in records if re.match(r"[12]/[012] ", r)}
    p = list(map(Q, row["2/2"][7:10]))
    contributions = [q*(low-Q(row[f"1/{i}"][6])) for i, q in enumerate(p)]
    total = low-Q(row["2/2"][6])+sum(contributions)
    assert abs(sum(p)-1) < Q("2e-12") and abs(total-saves[1][0]) < Q("5e-12")
    assert total < 0 < total-contributions[1]
    print("two pairs if partial loss omitted", float(total-contributions[1]))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python with assertions enabled")
    selector()
    lists()
    warning()
    transfer()
    bank()
