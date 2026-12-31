"""Rebuild the released common-source bounds and prune only by strict separation."""
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "128-synthetic"


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


if not __debug__:
    raise RuntimeError("enable assertions")
for line in (HERE/"inputs.sha256").read_text().splitlines():
    expected, path = line.split()
    if digest(OLD/path) != expected:
        raise ValueError("released input changed: "+path)
sys.path.insert(0, str(OLD))
import continuation as c
import plan

Q = c.Q
PAIR = 260
OPEN = ("NXM", "RBZ")


def released():
    seal = json.loads((OLD/"seal.json").read_text())
    graph = c.lattice()
    states, sizes, ids, edges = graph
    assert seal["graph"] == c.digest([states, sizes, edges, c.ROWS, c.BASE, c.MODES])
    assert seal["initial_fit"] == [27, 21, 64]
    grids, values = {}, {}
    for s in c.OFFSETS:
        grids[s], values[s], receipt = c.solve(graph, s)
        assert receipt == seal["grids"][str(s)]

    rows, comparison = {}, {}
    for timing, reference in (("fixed", "60.438924888703"), ("adaptive", "60.429198609152")):
        bills = {}
        for d in plan.DIRECTIONS:
            key = "common-"+timing+"-"+d
            win, cost, n, ties = plan.optimize("common", timing, d, ids, values)
            assert list(win) == seal["starts"][key]
            bills[d] = cost
            comparison[timing, d] = cost, n, ties
        assert all(v > bills["both"]+PAIR for d, v in bills.items() if d != "both")
        p = plan.evaluate(OPEN, "common", timing, ids, values)
        assert bills["both"] == p[0]
        assert abs(F(p[0], Q)-F(reference))+F(PAIR, Q) < F(2, 10**12)
        rows[timing] = p

    # Full timing for both learners relaxes every predeclared contract.
    rejected = []
    for d in plan.DIRECTIONS:
        for policy in plan.candidates(d):
            cost, _ = plan.evaluate(policy, "common", "adaptive", ids, values)
            if policy not in (OPEN, OPEN[::-1]):
                rejected.append(cost)
    fixed, (first, masses) = rows["fixed"]
    full = rows["adaptive"][0]
    assert len(rejected) == 63+2*156+384-2
    assert min(rejected) > fixed+PAIR
    assert sum(w for (_, m, _), w in masses if m == 0) == 4096
    assert sum(w for (_, m, _), w in masses if m == 1) == 4096

    # On all paths followed by the renter, unlimited discretion gives exactly
    # the same decisions as never buying. A different designation cannot help.
    for (s, m, k), _ in masses:
        if m != 1:
            continue
        here = {k}
        for table in grids[s]:
            assert all(table[4][u] == table[1][u] for u in here)
            here = {v for u in here for v in children(edges[u], table[1][u])}
    return graph, grids, values, first, masses, fixed, full, min(rejected), comparison


def children(edges, action):
    return edges[(0, 2, 4)[action]:(2, 4, 7)[action]]


if __name__ == "__main__":
    *_, fixed, full, other, _ = released()
    print("757 excluded, next adaptive lower bound exceeds fixed by at least",
          (other-fixed-PAIR)*10**12//Q, "units of 1e-12")
