"""Fixed, after-order and spot envelopes on the released belief lattice."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
COMMON = HERE.parent/"128-synthetic"


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


if not __debug__:
    raise RuntimeError("enable assertions")
for line in (HERE/"inputs.sha256").read_text().splitlines():
    expected, name = line.split()
    assert digest(HERE.parent/name) == expected, name
sys.path.insert(0, str(COMMON))
import continuation as c
import plan

Q = c.Q
FEE = F(1, 125)
USE, RENT = F(5, 32), F(9, 32)
WIDTH = 512  # units of 1/Q for a pair, also used for comparisons
MODES = ("N", "R", "L", "HN", "HR")


def access(side, arm, contract, price):
    if side or contract == "binding":
        return arm, {"N": None, "R": RENT, "L": USE}[arm]
    if contract == "lottery":
        return "H"+arm, RENT if arm == "R" else None
    assert contract == "spot"
    if arm == "R" and price > RENT:
        return "R", RENT
    return "S", price


def scripts(contract):
    for d in plan.DIRECTIONS:
        for a, b in product(plan.scripts(d in ("AB", "both")), plan.scripts(d in ("BA", "both"))):
            if contract != "binding" and a[0] == "L":
                continue
            if a[:2] == "RB" and b[:2] == "RB":
                continue
            yield a, b
            # A nonmember may use spot on request 1. It still consumes capacity.
            if contract == "spot" and a[:2] == "RB":
                yield "N"+a[1:], b


def menu(contract, ids, price=None):
    # Lottery rows defer the order on request 1. Ordering then is bounded
    # below by binding: reveal speed before service, install immediately
    # in both branches, and copy reads at weakly lower prices.
    for pair in scripts(contract):
        cost, weights = 0, Counter()
        for side, (arm, read, code) in enumerate(pair):
            mode, second = access(side, arm, contract, price)
            x = "XZB".index(read)
            cost += Q-9*(81, 49, 130)[x]*Q//4096
            cost += (code != "-")*c.BIT+(arm == "R")*c.ENTRY+(arm == "L")*c.BUY
            if read == "B":
                cost += int(second*Q)
            for l, r, i, j in c.ROWS[x]:
                for u, v, shift, di, dj in plan.messages(pair[1-side], "common"):
                    weights[shift, mode, ids[i+di, j+dj]] += 9*l*u+7*r*v
        assert sum(weights.values()) == 8192
        yield pair, cost, tuple(sorted(weights.items()))


def tie(pair):
    a, b = pair
    return (sum(p[0] == "R" for p in pair), sum(p[2] != "-" for p in pair),
            sum(p[0] == "L" for p in pair), sum(p[1] == "B" for p in pair),
            a[2] == "-", pair)


def optimize(contract, ids, values, price=None, high_tie=False):
    rows = []
    for pair, first, weights in menu(contract, ids, price):
        bill = first+sum(w*values[s, mode][k] for (s, mode, k), w in weights)//4096
        rows.append((bill, pair, first, weights))
    rows.sort(key=lambda r: (r[0], tie(r[1])))
    cost, winner, first, weights = rows[0]
    near = [r for r in rows if r[0]-cost < WIDTH]
    if high_tie:
        # The caller separately checks every reachable action of the S column.
        assert price == F(3, 8) and len(near) == 2
        assert {p for v, p, _, _ in near if v == cost} == {("NXM", "RBZ"), ("RBZ", "NXM")}
    else:
        assert all(r[2:] == (first, weights) for r in near)
    return cost, winner, len(rows), len(near), rows[len(near)][0]-cost


def solve(graph, offset, price=None):
    # With a price solve only S. Otherwise build all rival columns.
    modes = ("S",) if price is not None else MODES
    nodes = c.model(graph, offset)
    after = {m: [0]*graph[1][-1] for m in modes}
    tables = {}
    second = int(price*Q) if price is not None else None
    for day in range(64, 1, -1):
        now = {m: [] for m in modes}
        codes = {m: bytearray() for m in modes}
        for node in nodes[:graph[1][day]]:
            if second is not None:
                x, z, both = c.costs(node, after["S"])
                best, other, _ = sorted(((x, 0), (z, 1), (both+second, 2)))
                assert other[0]-best[0] >= 256
                val, read = best
                now["S"].append(val)
                codes["S"].append(read)
                continue
            active = c.costs(node, after["L"])
            live, fast = c.read(active, c.USE)
            now["L"].append(live)
            codes["L"].append(fast)
            for arm, fee in (("N", None), ("R", c.RENT)):
                for m in (arm, "H"+arm):
                    wait = c.read(c.costs(node, after[m], fee is not None), fee)
                    best = wait
                    if m != arm:
                        slow, r = c.read(active, fee)
                        # Commit first. Encode the two contingent reads in a byte.
                        order = c.BUY+(9*live+slow)//10, 4+3*fast+r
                        best = c.better(wait, order)
                        if day == 64:
                            assert best == wait
                    now[m].append(best[0])
                    codes[m].append(best[1])
        after = now
        tables[day] = {m: bytes(code) for m, code in codes.items()}
    return {(offset, m): v for m, v in after.items()}, tables


def build(graph, price=None):
    values, tables = {}, {}
    for s in c.OFFSETS:
        v, tables[s] = solve(graph, s, price)
        values.update(v)
    return values, tables


if __name__ == "__main__":
    g = c.lattice()
    values, _ = build(g)
    for name in ("binding", "lottery"):
        cost, pair, n, ties, _ = optimize(name, g[2], values)
        print(name, pair, n, ties, cost/Q)
