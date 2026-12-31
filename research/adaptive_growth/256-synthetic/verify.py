"""Integer verification by unconditional pilot masses and taskwise final signs."""
from fractions import Fraction as F
from itertools import product
from math import prod

from replay import read, evaluate, G, HIGH, SIGNS, MODELS

# Pack cost, creation count, writes and flips in that order. Python integers.
D, B = 2**24, 2**17
M = 4*8**4
START = 12
UNITS = [(a, b, u, v) for a, b in [(4, 0), (0, 4), (4, 1), (4, 2), (4, 3),
                                      (4, 4), (1, 4), (2, 4), (3, 4)]
         for u in range(5) for v in range(5)]
I = range(len(UNITS))
SLOT = D//32 * B**3
CREATION = D//64 * B**3 + B**2
WRITE = D//256 * B**3 + B


def unpack(x, m=M):
    v, changes = divmod(x, B)
    v, writes = divmod(v, B)
    cost, splits = divmod(v, B)
    return F(cost, D*m), F(splits, m), F(writes, m), F(changes, m)


def mass(k):
    return {d: 8**(4-len(k))*prod(7 if x == y else 1 for x, y in zip(k, d*2)) for d in SIGNS}


def ticket(a, b, truth):
    # Prediction and label are in thirty-seconds. Four inputs, eight reversal tickets.
    return sum(w*(abs(x)*(a if x > 0 else b) - 16*max(0, truth*f*x))**2
               for x in (-3, -1, 1, 3) for f, w in [(1, 7), (-1, 1)])


TICKETS = {(a, b): (ticket(a, b, 1), ticket(a, b, -1))
           for a in range(33) for b in range(33)}


def conditional(k, task, prev, change, last):
    w = mass(k)
    positive = sum(m for d, m in w.items() if d[task] == "+")
    size = sum(w.values())
    lookup = {pair: (p*positive + q*(size-positive))*(D//(4*4*8*32**2))*B**3
              for pair, (p, q) in TICKETS.items()}
    price = change*size
    table = {}
    for a, b in lookup:
        same, other = (lookup[a, b], lookup[b, a]) if prev == "+" else (lookup[b, a], lookup[a, b])
        table[a, b] = min(same, other+price) if last else same
    return table


def loss(k, signs, change, last=False):
    # At the final decision, take the best sign for the whole task sum,
    # independently for A and B. Each mask gives one such sum.
    def task_matrix(j):
        table = conditional(k, j, signs[j], change, last)
        uv = [(a*t[j], b*t[j]) for a, b, *t in UNITS]
        single = [table[u] for u in uv]
        return [[min(table[0, 0], left, right, table[a+c, b+d])
                 for (c, d), right in zip(uv, single)]
                for (a, b), left in zip(uv, single)]
    return [[x+y for x, y in zip(r, s)] for r, s in zip(task_matrix(0), task_matrix(1))]


def terminal(k, previous, change, enabled):
    size = sum(mass(k).values())
    costs = loss(k, previous, change, enabled)
    write = WRITE*size
    one = [r[0] for r in costs]
    paid = min(one) + write
    one = [min(x, paid) for x in one]
    # Slot order is immaterial to costs. Either survivor can get a new partner.
    partners = [min(row) + write for row in costs]
    two = [[min(x, partners[i], partners[j]) for j, x in enumerate(row)]
           for i, row in enumerate(costs)]
    return one, two, size


def branch(h, s, change, enabled):
    size = sum(mass(h).values())
    writes, signs = size*WRITE, size*change*s.count("-")
    now = loss(h, s, change)
    later = [terminal(h+b, s, change, enabled) for b in SIGNS]
    both = [[now[i][j] + sum(t[i][j] for _, t, _ in later) for j in I] for i in I]
    # Start state has slot 1 fixed at START, slot 2 can be any common preload.
    keep_first = min(both[START]) + writes
    resident = [signs + min(both[START][j], keep_first, min(both[j])+writes) for j in I]
    early = resident[0] + size*(CREATION+2*SLOT)
    options = {m: [] for m in ("One", "Late", "Wait")}
    for i in I:
        first = signs + now[i][0] + (i != START)*writes
        no = [a[i] for a, _, _ in later]
        # Any zero-output clone gives the same attainable functions and costs.
        yes = [t[i][0] + m*(CREATION+SLOT) for _, t, m in later]
        options["One"].append(first + sum(no))
        options["Late"].append(first + sum(yes))
        options["Wait"].append(first + sum(map(min, no, yes)))
    row = {m: min(v) for m, v in options.items()}
    row.update(Early=early, Adaptive=min(early, row["Wait"]))
    return row, resident


def verify(panel, means, menu):
    enabled = menu != "++"
    g = G if menu != "free" else F(0)
    change = int(D*g)*B**3 + 1
    totals = dict.fromkeys(("One", "Early", "Late", "Wait", "Adaptive"), 0)
    preload = [0 for _ in I]
    keys = panel["menus"][menu]
    for h in SIGNS:
        plans = [branch(h, s, change, enabled) for s in (SIGNS if enabled else ("++",))]
        values = {m: min(row[m] for row, _ in plans) for m in totals}
        for m in values:
            totals[m] += values[m]
        for j in I:
            preload[j] += min(c[j] for _, c in plans)
        if h[0] != h[1]:
            a, b = (unpack(values[m], M//4)[0] for m in ("Wait", "Early"))
            cost = lambda m: means[h][keys[m]].total(0, g)
            assert a-b == cost("Wait") - cost("Early")
            print(menu, h, "wait minus early", a-b)
    totals["Resident"] = min(preload)
    j = preload.index(min(preload))
    assert panel["policies"][keys["Resident"]]["preload"] == j
    for m, v in totals.items():
        cost, creates, writes, flips = unpack(v)
        full = cost + F(6 if m == "Resident" else 3, 32) + F(12, 8192)
        assert (full, creates, writes, flips) == means["all"][keys[m]].key(0, g)
    print(menu, "six optima and counts verified, preload", UNITS[j])


def thresholds(panel, means):
    identity = panel["menus"]["++"]
    for menu in ("paid", "free"):
        g = G if menu == "paid" else 0
        reserve = panel["menus"][menu]
        assert reserve["One"] == reserve["Adaptive"] == reserve["Wait"]
        print(menu, "per-period thresholds and choices on equality")
        for m in (*MODELS, "Commit"):
            date = "One" if m == "Commit" else m
            decline, take = means[identity[date]], means[reserve[date]]
            if m == "Commit":
                for k in (identity, reserve):
                    assert means[k["One"]].total(0, g) < min(means[k[t]].total(0, g)
                                                          for t in ("Early", "Late"))
            r = (decline.total() - take.total(0, g))/3
            assert decline.total() == take.total(r, g)
            pick = "reserve" if take.key(r, g) < decline.key() else "decline"
            print(m, r, pick)
            for idx, price in enumerate((0, HIGH)):
                chosen = menu if take.key(price, g) < decline.key() else "++"
                assert panel["choices"][menu+str(idx)][m] == [chosen, date]
        for h, a in panel["policies"][reserve["One"]]["actions"].items():
            assert a[0] == ("++" if h[0] == h[1] else "+-")
            assert not a[1] and a[2] == int(len(h) == 2 or h[:2] != h[2:])
        print("chosen one-slot rule keeps the first settings on every continuation")


def bound():
    """Verify the feasible refit certificate above the conditional-mean floor."""
    first = F(25, 32)
    confirm = F(43, 50)
    unsure = F(1, 2)
    cases = [(first, first, 68), (confirm, confirm, 68),
             (confirm, unsure, 92), (unsure, unsure, 137)]
    for p, q, i in cases:
        a, b, u, v = UNITS[i]
        actual = [F(a*u, 16), F(b*u, 16), F(a*v, 16), F(b*v, 16)]
        excess = F(5, 32)*sum((x-y)**2 for x, y in zip(actual, (p, 1-p, q, 1-q)))
        print("refit", p, q, UNITS[i], "excess", excess)
        assert excess < F(1, 48)
    ceiling = F(1, 48) + 3*G
    assert ceiling < F(3, 64) and 2*ceiling < F(5, 64)
    print("strict upper bound per remaining round", ceiling)


if __name__ == "__main__":
    bound()
    panel = read()
    means, _ = evaluate(panel)
    for menu in ("++", "paid", "free"):
        verify(panel, means, menu)
    thresholds(panel, means["all"])
