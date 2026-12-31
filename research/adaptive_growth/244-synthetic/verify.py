"""A second optimizer using unconditional mass and unordered slot pairs."""
import json
from pathlib import Path
from itertools import product
from math import prod

from replay import F, H, Q, MODELS, decode, read, replay, select

D = 2**24
R = 65536
MASS = 4*8**4
START = 12
PAIRS = ["".join(w) for w in product("+-", repeat=2)]


def weights(k):
    return {d: 8**(4-len(k))*prod(7 if x == y else 1 for x, y in zip(k, d*2))
            for d in PAIRS}


def ticket_loss(a, b, truth):
    # Sum literal squared errors over 32 equiprobable input and flip tickets.
    return sum((abs(x)*(a if x > 0 else b) - 16*max(0, x*truth*f))**2 * count
               for x in (-3, -1, 1, 3)
               for f, count in ((1, 7), (-1, 1)))


def unit(i, task):
    a, b, u, v = decode(i)
    w = (u, v)[task]
    return a*w, b*w


def risk(k, n):
    # Construct all possible visible phase pairs, including masked terms.
    w = weights(k)
    losses = []
    for j in (0, 1):
        lookup = {(a, b): sum(m*ticket_loss(a, b, 1 if d[j] == "+" else -1)
                               for d, m in w.items()) * (D//(4*32*32**2)) * R**2
                  for a, b in product(range(33), repeat=2)}
        uv = [unit(i, j) for i in range(n)]
        losses.append([[min(lookup[0, 0], lookup[a, b], lookup[c, e], lookup[a+c, b+e])
                        for c, e in uv] for a, b in uv])
    return [[x+y for x, y in zip(left, right)] for left, right in zip(*losses)]


def replace(matrix, change):
    # Slots are interchangeable for the value. Either surviving tuple
    # may be paired with any other tuple, or the learner can skip.
    paid = [min(row)+change for row in matrix]
    return [[min(v, paid[i], paid[j]) for j, v in enumerate(row)]
            for i, row in enumerate(matrix)]


def prices(k, h):
    mass = sum(weights(k).values())
    change = mass*((D//256)*R**2 + 1)
    storage = mass*(D//32 + int(h*D))*R**2
    fee = mass*((D//64)*R**2 + R)
    assert int(h*D) == h*D
    return change, storage, fee


def unpack(v, mass=MASS):
    cost, remainder = divmod(v, R**2)
    splits, writes = divmod(remainder, R)
    return F(cost, D*mass), F(splits, mass), F(writes, mass)


def check(data, count):
    n = 25*count
    points = list(map(F, data["cuts"]))
    totals = {x: dict.fromkeys((*MODELS, "Wait"), 0) for x in points}
    preloads = [0]*n
    for first in PAIRS:
        keys = [first+b for b in PAIRS]
        now = risk(first, n)
        single = [[row[0] for row in now]]
        final = []
        for k in keys:
            costs = risk(k, n)
            change, _, _ = prices(k, F(0))
            single_cost = [row[0] for row in costs]
            paid = min(single_cost) + change
            single.append([min(v, paid) for v in single_cost])
            final.append(replace(costs, change))
        change, _, _ = prices(first, F(0))
        continuation = [[now[i][j] + sum(t[i][j] for t in final) for j in range(n)]
                        for i in range(n)]
        initial = replace(continuation, change)[START]
        for j in range(n):
            preloads[j] += initial[j]
        for h in points:
            _, storage, fee = prices(first, h)
            early = initial[0] + fee + 2*storage
            later = [prices(k, h)[1] + prices(k, h)[2] for k in keys]
            options = {m: [] for m in ("One", "Late", "Wait")}
            for i in range(n):
                start = single[0][i] + (change if i != START else 0)
                # A zero-output clone is equivalent to any empty tuple
                # until written. Paid self-writes are dominated by skip.
                no = [t[i] for t in single[1:]]
                yes = [t[i][0]+charge for t, charge in zip(final, later)]
                options["One"].append(start + sum(no))
                options["Late"].append(start + sum(yes))
                options["Wait"].append(start + sum(map(min, no, yes)))
            branch = {m: min(v) for m, v in options.items()}
            branch.update(Early=early, Split=min(early, branch["Wait"]))
            for m, cost in branch.items():
                totals[h][m] += cost

            if not h and first[0] != first[1]:
                _, g = replay(data, count, prefix=first)
                # Packed subtraction may borrow from cost, so subtract after unpacking.
                gap = unpack(branch["Wait"], MASS//4)[0] - unpack(early, MASS//4)[0]
                assert gap == g["Wait"].total(count) - g["Early"].total(count)
                print(first, "wait minus early", gap)
            if not h and first[0] == first[1]:
                k = first + ("--" if first == "++" else "++")
                i = data["policies"][select(data, h)]["actions"][first][2][0]
                l = keys.index(k)
                mass = sum(weights(k).values())
                gap = unpack(final[l][i][0]+later[l], mass)[0] - unpack(single[l+1][i], mass)[0]
                _, g = replay(data, count, prefix=k)
                assert gap == g["Create"].total(count) - g["Keep"].total(count)
                print(k, "create minus keep", gap)

    winner = preloads.index(min(preloads))
    assert data["policies"][data["models"]["Resident"]]["preload"] == winner
    print("optimal resident preload in quarters", decode(winner))
    for h in points:
        row = totals[h]
        row["Resident"] = preloads[winner]
        _, g = replay(data, count, h)
        for m, v in row.items():
            if m == "Wait" and h:
                continue
            periods = 6 if m == "Resident" else 3
            cost, splits, writes = unpack(v)
            total = cost + periods*(F(1, 32)+h) + 12*Q
            assert (total, splits, writes) == (g[m].total(count, h), g[m].early+g[m].late,
                                                g[m].changes)
        print("h", h, "optima and counts match, One minus Split",
              g["One"].total(count, h)-g["Split"].total(count, h))


def frontier(data):
    original = replay(data["original"], 2)[1]
    expanded = data["expanded"]
    g = replay(expanded, 9)[1]
    c = g["One"].total(9) - g["Split"].total(9)
    assert g["Split"].periods == 4 and g["One"].periods == 3
    assert list(map(F, expanded["cuts"])) == [0, c, F(1, 16)]
    assert select(expanded, c) == expanded["models"]["One"]
    for x, k in expanded["split"].items():
        assert k == (select(expanded, F(0)) if F(x) < c else expanded["models"]["One"])
    print("shape surcharge tie", c, "One chosen")
    old = original["Split"].total(2)
    delta = old - g["Split"].total(9)
    assert 0 < delta/4 < c
    margin = c - delta/4
    assert all(original[m].total(2) - old > margin for m in MODELS if m != "Split")
    tied = delta/4
    assert g["Split"].total(9, tied) == old
    assert g["One"].total(9, tied) - old == margin
    print("encoding crossover, h at q=0", tied, "q at h=0", delta/42)
    print("minimum advantage with prior dictionary choice", margin)
    for m in MODELS:
        print(m, "intercept", g[m].total(9), "slope", g[m].periods)
    for m in ("One", "Resident", "Early", "Late"):
        assert g[m].total(9) >= g["One"].total(9) and g[m].periods >= 3
    assert original["Resident"].total(2) < original["One"].total(2)
    for old in ("Resident", "Split"):
        for new in ("One", "Split"):
            delta = original[old].total(2) - g[new].total(9)
            print("original", old, "minus expanded", new, "at zero", delta)
    for h, q in product((F(0), H), (F(0), Q)):
        _, group = replay(expanded, 9, h)
        print("h q", h, q, "One Resident Split", *(group[m].total(9, h, q)
                                                     for m in ("One", "Resident", "Split")))


def prior_actions(data):
    """Compare the five original menus with the released seal in its own units."""
    base = json.loads(Path("../232-synthetic/policies.json").read_text())
    for model in MODELS:
        old = {"Early": "1", "Late": "2"}.get(model, model)
        key = select(data, F(0)) if model == "Split" else data["models"][model]
        plan = data["policies"][key]
        prev = base["policies"][base["panels"]["main"]["policies"][old]]

        def indices(units):
            return [25*(s == -1) + 5*a + b for s, a, b in units]

        assert indices(prev["initial"]) == [x for x in [START, plan["preload"]] if x is not None]
        for word, act in plan["actions"].items():
            flag, slot, state, mask, z = prev["actions"][word]
            assert [act[0], act[1], act[3], act[4]] == [flag, slot, mask, [4*x for x in z]]
            assert [x for x in act[2] if x is not None] == indices(state)
    print("100 original actions, masks and predictions match the released seal")


if __name__ == "__main__":
    panel = read()
    prior_actions(panel["original"])
    for name, size in (("original", 2), ("expanded", 9)):
        print(name)
        check(panel[name], size)
    frontier(panel)
