"""Verify the seal, then propagate private histories and price each decision."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256

import plan
from observations import START, first, weights, posterior_map, increments, error_fraction

D = START*32**63
UNIT = 1 << 232
WIDTH = F(126, UNIT)
MODES = ("N", "R", "L", "AN", "AR", "G")


def start(script, timing, seen, lookup):
    arm, read, _ = script
    mode = arm
    if timing == "match":
        mode = "G"
    elif timing == "adaptive" and arm != "L":
        mode = "A"+arm
    assert read != "B" or arm in ("R", "L")
    daily = (D*(arm == "L"), D*(script[:2] == "RB"), D*(script[:2] == "LB"))
    hist = defaultdict(lambda: [0, 0])
    for left, right in seen.values():
        key = lookup[F(left, right)]
        hist[key][0] += left*(D//START)
        hist[key][1] += right*(D//START)
    return daily, (mode, tuple(sorted((*k, *v) for k, v in hist.items())))


def private(ids, grids):
    @cache
    def run(initial, masses):
        hist = {(s, i, j, initial): (x, z) for s, i, j, x, z in masses}
        active = D*(initial == "L")
        error, ledger = 0, []
        for t in range(63):
            nxt = defaultdict(lambda: [0, 0])
            orders = rented = used = installed = 0
            for (s, i, j, mode), (x, z) in hist.items():
                a, b = weights(s, i, j)
                assert b*x == a*z and x%32 == z%32 == 0
                code = grids[s][t][MODES.index(mode)][ids[i, j]]
                assert code in (0, 1, 2, 4, 5, 6)
                if code >= 4:
                    assert mode in ("AN", "AR")
                    orders += x+z
                    mode = "L"
                read = "XZB"[code%4]
                if mode == "G":
                    assert read == ("X" if x >= z else "Z")
                if mode == "L":
                    installed += x+z
                    if read == "B":
                        used += x+z
                elif read == "B":
                    assert mode in ("R", "AR")
                    rented += x+z
                num, den = error_fraction(s, i, j, read)
                error += (x+z)*(num*UNIT//den)
                for u, v, l, r in increments(read):
                    pair = nxt[s, i+u, j+v, mode]
                    pair[0] += x//32*l
                    pair[1] += z//32*r
            assert tuple(map(sum, zip(*nxt.values()))) == (9*D//16, 7*D//16)
            active += orders
            assert used <= installed == active <= D-rented
            ledger.append((orders, rented, used))
            hist = nxt
        return ledger, F(error, D*UNIT)
    return run


def price(key, row, lookup, run):
    law, timing, direction = key
    policy, optimum, n, ties = row
    joint, seen, loss = first(law, policy)
    paid = tuple(p[2] != "-" for p in policy)
    assert paid == (direction in ("AB", "both"), direction in ("BA", "both"))
    members = sum(p[0] == "R" for p in policy)
    ledger = []
    for p, local in zip(policy, seen):
        day, args = start(p, timing, local, lookup)
        later, err = run(*args)
        ledger.append([day, *later])
        loss += err
    assert ledger[0][0][1]+ledger[1][0][1] <= D
    if key == ("common", "adaptive", "both"):
        assert joint["10"]*2048 == 1197*START
        assert F(ledger[0][2][0], D) == F(1953, 16384)
        assert all(r == 0 for _, r, _ in ledger[0])
        assert all(x == u == 0 for x, _, u in ledger[1])
    orders, rent, use = [F(sum(col), D) for col in zip(*(ledger[0]+ledger[1]))]
    fees = [F(members, 16), rent*F(9, 32), orders/2, use*F(5, 32), F(sum(paid), 16)]
    bill = loss+sum(fees)
    assert bill <= F(optimum, 2**240)+F(260, 2**240)
    assert F(optimum, 2**240) <= bill+WIDTH
    probs = " ".join(f"{k}={F(v, START)}" for k, v in sorted(joint.items()))
    dates = ",".join("/".join(str(t) for t, (x, _, _) in enumerate(side, 1) if x) or "-"
                     for side in ledger)
    digest = sha256("".join(f"{x} {r} {u}\n" for side in ledger
                            for x, r, u in side).encode()).hexdigest()
    print("-".join(key), *policy, f"{ties}/{n}", *(display(v) for v in
          [loss, orders, rent, use, *fees, sum(fees), bill]))
    print("  bits", probs, "order dates", dates, "ledger", digest)
    return bill, loss, sum(fees), orders, rent, use


def display(x):
    d, r = divmod(round(x*10**12), 10**12)
    return f"{d}.{r:012d}"


def bound(x):
    scale = 10**14
    lo, hi = (x-WIDTH)*scale//1, -((WIDTH-x)*scale//1)
    assert lo > 0 and hi-lo <= 2
    return f"[{lo//scale}.{lo%scale:014d}, {hi//scale}.{hi%scale:014d}]"


def checks(rows):
    assert F("60.403312518018") < rows["common", "match", "both"][1]
    assert rows["common", "match", "both"][1]+WIDTH < F("60.403312518019")
    for law, control in zip(("common", "independent"), ("60.528313", "61.057344")):
        match = rows[law, "match", "both"]
        assert abs(match[0]-F(control))+WIDTH < F(1, 2*10**6)
        for t, ref in zip(("fixed", "adaptive"), ("60.844647673959", "60.838255127456")):
            p = rows[law, t, "none"]
            assert abs(p[0]-F(ref))+WIDTH < F(2, 10**12)
            assert p == rows["common", t, "none"]
            assert rows[law, t, "AB"] == rows[law, t, "BA"]
            for d, bits in zip(("AB", "BA", "both"), (1, 1, 2)):
                v = rows[law, t, d]
                if law == "independent":
                    assert v[0]-p[0] == v[2]-p[2] == F(bits, 16)
                    assert v[1] == p[1] and v[3:] == p[3:]
                else:
                    assert v[0]+WIDTH < p[0]
        for d in ("none", "AB", "BA", "both"):
            f, a = (rows[law, t, d] for t in ("fixed", "adaptive"))
            print(law, d, "fixed minus adaptive", bound(f[0]-a[0]))
    win = rows["common", "adaptive", "both"][0]
    for t, d in (("fixed", "none"), ("adaptive", "none"), ("adaptive", "AB"), ("match", "both")):
        print("common", t, d, "minus best", bound(rows["common", t, d][0]-win))


def witness(grids, ids):
    # A sees a match and receives zero. Check both branches of request two.
    for odds, t, action in ((F(15, 4), 0, 0), (F(105, 16), 1, 0), (F(15, 16), 1, 6)):
        for (i, j), k in ids.items():
            if F(*weights(-1, i, j)) == odds:
                assert grids[-1][t][MODES.index("AN")][k] == action
                break
        else:
            raise AssertionError("missing belief")
    assert F(1197, 2048)*(F(15, 19)*F(1, 8)+F(4, 19)*F(1, 2)) == F(1953, 16384)
    print("common adaptive both, request 3 order probability 1953/16384")


if __name__ == "__main__":
    graph, grids, plans = plan.verify()
    states, sizes, ids, _ = graph
    lookup = posterior_map(states[:sizes[2]])
    run = private(ids, grids)
    print("law-class-direction A B ties/menu error orders rentals installed_reads",
          "entry rental_cost order_cost use_cost bit_cost charges bill")
    checks({k: price(k, row, lookup, run) for k, row in plans.items()})
    witness(grids, ids)
