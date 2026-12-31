"""Forward verification from raw sign weights, including the constrained joint law."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import product
import json

import plan

UNIT = 1 << 232
M = 32**128
DEN = 256*M
MOVES = {F(7)**i*F(4)**j: (i, j) for i, j in product(range(-1, 2), repeat=2)}
ONE, ACTIVE, RENT, LATE = range(4)


@cache
def raw(action):
    assert action in (0, 1, 2)
    rows, seen = [], defaultdict(lambda: [0, 0])
    for x, z, y in product((-1, 1), repeat=3):
        l, r = (7 if x == y else 1), (7 if z == y else 1)
        u, v = (0 if action == 1 else x), (0 if action == 0 else z)
        rows.append((u, v, y, l, r))
        seen[u, v, y][0] += l
        seen[u, v, y][1] += r
    events = defaultdict(lambda: [0, 0])
    for l, r in seen.values():
        inc = MOVES[F(l, r)]
        events[inc][0] += l
        events[inc][1] += r
    assert tuple(map(sum, zip(*events.values()))) == (32, 32)
    return rows, events


@cache
def odds(state):
    i, j = state
    return 9*7**max(0, i)*4**max(0, j), 7*7**max(0, -i)*4**max(0, -j)


@cache
def step(state, action):
    i, j = state
    a, b = odds(state)
    m = a+b
    rows, events = raw(action)
    err = sum((l*a+r*b)*(4*m*y-3*(a*u+b*v))**2 for u, v, y, l, r in rows)
    risk = err*UNIT//(32*m*(4*m)**2)
    return risk, [((i+di, j+dj), l, r) for (di, dj), (l, r) in events.items()]


class Account:
    def __init__(self, enrolled):
        self.entry = int(enrolled)
        self.error = 0
        self.orders, self.rentals, self.uses = ([0]*64 for _ in range(3))

    def charge(self, t, mass, mode, action, order=False):
        if order:
            assert mode == ACTIVE
            self.orders[t] += mass
        if action == 2:
            if mode == RENT:
                assert self.entry
                self.rentals[t] += mass
            else:
                assert mode == ACTIVE
                self.uses[t] += mass

    def totals(self):
        paid = 0
        for o, r, u in zip(self.orders, self.rentals, self.uses):
            paid += o
            assert u <= paid <= DEN and r <= (DEN-paid)*self.entry
        p, r, u = (F(sum(row), DEN) for row in (self.orders, self.rentals, self.uses))
        err = F(self.error, DEN*UNIT)
        entry, rental, install, use = F(self.entry, 16), r*9/32, p/2, u*5/32
        return err, p, r, u, entry, rental, install, use, err+entry+rental+install+use


def joint_prefix(h, actions, graph, maps, accounts):
    """World order XX, XZ, ZX, ZZ. Each choice uses only the current joint node."""
    _, sizes, ids, _ = graph
    initial = [81*M, 63*M, 63*M, 49*M]
    root = (0, 0)
    current = {(root, root, RENT, RENT): initial}
    for t in range(h):
        nxt = defaultdict(lambda: [0]*4)
        for (s, v, left, right), weights in current.items():
            xx, xz, zx, zz = weights
            a, b = odds(s)
            c, d = odds(v)
            assert xx*b == zx*a and xz*b == zz*a
            assert xx*d == xz*c and zx*d == zz*c
            assert all(w % 1024 == 0 for w in weights)
            mass = sum(weights)
            i, j = ids[s], ids[v]
            buy = None
            if left == right == RENT:
                code = actions[t][i*sizes[t]+j]
                if code in (8, 9):
                    buy = code-8
                    left, right = ((ACTIVE, RENT) if buy == 0 else (RENT, ACTIVE))
                else:
                    x, z = divmod(code, 3)
            if ACTIVE in (left, right):
                x, z = maps[t][left][i], maps[t][right][j]
            assert int(left == RENT and x == 2)+int(right == RENT and z == 2) <= 1
            paths = []
            for who, (state, mode, action) in enumerate(((s, left, x), (v, right, z))):
                acct = accounts[who]
                acct.charge(t, mass, mode, action, buy == who)
                risk, moves = step(state, action)
                acct.error += mass*risk
                paths.append(moves)
            for (u, l, r), (w, g, f) in product(*paths):
                bucket = nxt[u, w, left, right]
                for k, prob in enumerate((l*g, l*f, r*g, r*f)):
                    bucket[k] += weights[k]//1024*prob
        assert list(map(sum, zip(*nxt.values()))) == initial
        for side, acct in enumerate(accounts):
            active = sum(sum(ws) for key, ws in nxt.items() if key[side+2] == ACTIVE)
            assert active == sum(acct.orders)
        current = nxt

    # Sum out the other learner only after the final constrained request.
    tails = [defaultdict(lambda: [0, 0]) for _ in range(2)]
    for (s, v, left, right), (xx, xz, zx, zz) in current.items():
        assert xx*zz == xz*zx
        for target, l, r in ((tails[0][s, left], xx+xz, zx+zz),
                             (tails[1][v, right], xx+zx, xz+zz)):
            target[0] += l
            target[1] += r
    return tails


def suffix(h, current, acct, ids, maps, boundary):
    """Check each marginal continuation with the actual belief and access state."""
    expected = sum(sum(ws)*boundary[h][mode][ids[s]] for (s, mode), ws in current.items())
    before = acct.totals()[-1]
    for t in range(h, 64):
        nxt = defaultdict(lambda: [0, 0])
        for (state, mode), (left, right) in current.items():
            a, b = odds(state)
            assert left*b == right*a and left % 32 == right % 32 == 0
            order, action = divmod(maps[t][mode][ids[state]], 4)
            if order:
                assert mode == LATE and order == 1
                mode = ACTIVE
            acct.charge(t, left+right, mode, action, order)
            risk, moves = step(state, action)
            acct.error += (left+right)*risk
            for dest, l, r in moves:
                pair = nxt[dest, mode]
                pair[0] += left//32*l
                pair[1] += right//32*r
        assert tuple(map(sum, zip(*nxt.values()))) == (9*DEN//16, 7*DEN//16)
        assert sum(sum(w) for (_, m), w in nxt.items() if m == ACTIVE) == sum(acct.orders)
        current = nxt
    check(acct.totals()[-1]-before, F(expected, DEN*plan.Q))


def check(bill, reference):
    assert abs(bill-reference) < F(1, 10**65), (float(bill), float(reference))


def add(x, y):
    return tuple(a+b for a, b in zip(x, y))


def fmt(x):
    return f"{float(x):.12f}"


def main():
    graph, maps, windows, boundary, premium = plan.verify()
    _, sizes, ids, _ = graph
    assert plan.T == 64 and plan.LIMIT == 8
    print("Solo decision nodes", sum(sizes[:-1]))
    print("Unconstrained member order premium >", (premium-256)*10**12//plan.Q, "/ 10^12")
    print("Plan | Error | Orders | Rentals | Installed reads | Entry | Rental fees | "
          "Installation fees | Installed fees | Bill")
    ledger = {}

    def record(label, accounts):
        ledger[label] = [[a.orders, a.rentals, a.uses] for a in accounts]
        total = tuple(map(sum, zip(*(a.totals() for a in accounts))))
        print(label, *map(fmt, total), sep=" | ")
        return total

    singles = []
    for mode, label in enumerate(("Never", "First", "Member", "Conditional")):
        acct = Account(mode == RENT)
        if mode == ACTIVE:
            acct.orders[0] = DEN
        suffix(0, {((0, 0), mode): (9*DEN//16, 7*DEN//16)}, acct, ids, maps, boundary)
        singles.append(record(label, [acct]))
    n, f, m, a = singles
    assert m[-1] < a[-1] < f[-1] < n[-1]
    for name, first, second in (("F0", f, f), ("F1", m, f), ("A0", a, a), ("A1", m, a)):
        print(name, *map(fmt, add(first, second)), sep=" | ")

    rows = {}
    for (h, flex), (actions, values, chosen) in windows.items():
        accounts = [Account(True), Account(True)]
        tails = joint_prefix(h, actions, graph, maps, accounts)
        for tail, acct in zip(tails, accounts):
            suffix(h, tail, acct, ids, maps, boundary)
        paired = record(f"h{h}-{'A' if flex else 'F'}2", accounts)
        if not flex:
            assert paired[1] == 0
        base = a if flex else f
        candidates = (add(base, base), add(m, base), paired)
        for option, val in zip(candidates, values):
            check(option[-1], F(val, plan.Q))
        assert chosen == min(range(3), key=lambda i: candidates[i][-1])
        assert all(i == chosen or row[-1]-candidates[chosen][-1] > F(1, 10**64)
                   for i, row in enumerate(candidates))
        rows[h, flex] = (chosen, candidates[chosen][-1])
    print("h | Fixed | Adaptive | Fixed bill | Adaptive bill | Saving")
    for h in range(9):
        fi, fixed = rows[h, 0]
        ai, adaptive = rows[h, 1]
        if h == 0:
            assert fi == ai == 2 and fixed == adaptive == 2*m[-1]
            assert abs(fixed-2*F("30.383499897039")) < F(2, 10**12)
        else:
            assert fixed-adaptive > F(1, 10**64)
        print(h, "F"+str(fi), "A"+str(ai), fmt(fixed), fmt(adaptive), fmt(fixed-adaptive), sep=" | ")
    print("Per-date numerators SHA-256", sha256(json.dumps(ledger, separators=(",", ":")).encode()).hexdigest())
    for label, accounts in ledger.items():
        for i, (orders, _, _) in enumerate(accounts):
            if any(orders):
                print(label, "AB"[i], "possible order dates", *(t+1 for t, w in enumerate(orders) if w))


if __name__ == "__main__":
    main()
