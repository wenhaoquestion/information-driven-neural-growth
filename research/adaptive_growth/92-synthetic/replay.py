"""Reconstruct the sealed panel by enumeration of masked sign histories."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import json

import plan

M = 32**64
DEN = 16*M
UNIT = 1 << 232
MOVES = {F(7)**i*F(4)**j: (i, j) for i, j in product(range(-1, 2), repeat=2)}


@cache
def outcomes(action):
    """Each triple has a weight out of 32 in each world."""
    rows = []
    groups = defaultdict(lambda: [0, 0])
    for x, z, y in product((-1, 1), repeat=3):
        u, v = (0 if action == 1 else x), (0 if action == 0 else z)
        l, r = (7 if x == y else 1), (7 if z == y else 1)
        rows.append((u, v, y, l, r))
        obs = groups[u, v, y]
        obs[0] += l
        obs[1] += r
    moves = defaultdict(lambda: [0, 0])
    for l, r in groups.values():
        branch = moves[MOVES[F(l, r)]]
        branch[0] += l
        branch[1] += r
    assert tuple(map(sum, zip(*moves.values()))) == (32, 32)
    return rows, [(di, dj, l, r) for (di, dj), (l, r) in moves.items()]


@cache
def risk(a, b, action):
    m = a+b
    residual = sum((l*a+r*b)*(4*m*y-3*(a*u+b*v))**2
                   for u, v, y, l, r in outcomes(action)[0])
    return residual*UNIT//(32*m*(4*m)**2)


def evaluate(name, tables, lookup, states):
    enrolled = name.startswith("Member")
    delay = int(name.endswith("1"))
    # Conditional world weights, recording access at start of each request.
    current = {(0, False): [M, M]}
    orders, rentals, uses = ([0]*64 for _ in range(3))
    loss = installed = 0
    for t, layer in enumerate(tables):
        nxt = defaultdict(lambda: [0, 0])
        for (k, active), (left, right) in current.items():
            i, j = states[k]
            x = 7**max(0, i)*4**max(0, j)
            z = 7**max(0, -i)*4**max(0, -j)
            assert left*z == right*x and left % 32 == right % 32 == 0
            mass = 9*left+7*right
            if active:
                # First0 encodes the active read in its two low bits.
                action = layer[plan.ARMS.index("PlainFirst0")][k] % 4
                buy = 0
            else:
                buy, action = divmod(layer[plan.ARMS.index(name)][k], 4)
            assert action in (0, 1, 2) and buy in (0, 1)
            if "First" in name:
                assert buy == (t == 0)
            if "Never" in name:
                assert not buy
            orders[t] += buy*mass
            if action == 2:
                if active or (buy and not delay):
                    uses[t] += mass
                else:
                    assert enrolled
                    rentals[t] += mass
            loss += mass*risk(9*x, 7*z, action)
            for di, dj, l, r in outcomes(action)[1]:
                dest = nxt[lookup[i+di, j+dj], active or bool(buy)]
                dest[0] += left//32*l
                dest[1] += right//32*r
        assert tuple(map(sum, zip(*nxt.values()))) == (M, M)
        installed += orders[t]
        assert sum(9*l+7*r for (_, on), (l, r) in nxt.items() if on) == installed
        available = installed-delay*orders[t]
        assert uses[t] <= available and rentals[t] <= enrolled*(DEN-available)
        current = nxt
    p, r, u = (F(sum(a), DEN) for a in (orders, rentals, uses))
    err = F(loss, UNIT*DEN)
    entry, hire, fee, use = F(enrolled, 16), 9*r/32, p/2, 5*u/32
    total = err+entry+hire+fee+use
    # Fixed renter with a virtual port follows the same maps after activation.
    copy = err+F(1, 16)+9*(r+u)/32
    assert copy-total == (u-4*p)/8+F(not enrolled, 16)
    assert 0 <= p <= 1 and u <= 64*p
    return (err, p, r, u, entry, hire, fee, use, total, copy-total), (orders, rentals, uses)


def fmt(x):
    return f"{float(x):.12f}"


def main():
    (states, _, lookup, _), tables, roots = plan.verify()
    old = ("30.466172203587", "30.461147776920", "30.638869081384",
           "30.454755230417", "30.466172203587")
    print("Plan | Error | P | Rental | U | Entry | Rental fee | Order fee | Use fee | "
          "Bill | Copy excess | U/P | U/P > 4")
    ledger = {}
    costs = {}
    for idx, name in enumerate(plan.ARMS):
        row, ledger[name] = evaluate(name, tables, lookup, states)
        costs[name] = row[-2]
        assert abs(costs[name]-F(roots[name], plan.Q)) < F(1, 10**65)
        if idx < 5:
            assert abs(costs[name]-F(old[idx])) < F(1, 10**12)
        p, u = row[1], row[3]
        print(name, *map(fmt, row), fmt(u/p) if p else "NA",
              ("yes" if u > 4*p else "no") if p else "P=0", sep=" | ")
    print("Per-date masses SHA-256", sha256(json.dumps(ledger, separators=(",", ":")).encode()).hexdigest())
    for name, (orders, _, _) in ledger.items():
        dates = [i+1 for i, value in enumerate(orders) if value]
        if dates:
            print(name, "possible order dates", *dates)
    for d in ("0", "1"):
        fixed = [prefix+choice for prefix in ("Plain", "Member")
                 for choice in ("Never", "First"+d)]
        adaptive = [prefix+"Adaptive"+d for prefix in ("Plain", "Member")]
        for menu in (fixed, adaptive):
            first, second, *_ = sorted(menu, key=costs.get)
            assert costs[second]-costs[first] > F(1, 10**64)
        f, a = min(fixed, key=costs.get), min(adaptive, key=costs.get)
        assert f == "MemberNever" and a == "MemberAdaptive"+d
        assert all(layer[plan.ARMS.index(a)] == layer[plan.ARMS.index(f)] for layer in tables)
        assert ledger[f] == ledger[a] and costs[f] == costs[a]
        print("D"+d, "fixed", f, "adaptive", a, "exact timing tie")


if __name__ == "__main__":
    main()
