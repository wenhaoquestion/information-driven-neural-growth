"""Value-only cross-check with unrestricted orders and raw observation weights.

This does not import the planner or read any policy maps. At every joint node,
first optimize with purchases forbidden, then bound every immediate order
against that baseline. Strict premiums close the induction.
"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from history import UNIT, risk, transitions, weights

LABELS = ("NN", "NR", "NL", "RR", "RL", "LL")
BUY, ENTRY = UNIT//2, UNIT//16


def reads(label, limited):
    # Enumerate all ordered read sets. Collapse only identical likelihood laws
    # and losses, keeping the least usage charge for those experiments.
    choices = {}
    for actions in product(range(3), repeat=len(label)):
        uses = [s for s, u in zip(label, actions) if u == 2]
        if "N" in uses or (limited and uses.count("R") > 1):
            continue
        price = (5*uses.count("L")+9*uses.count("R"))*UNIT//32
        key = tuple(sorted(actions))
        assert sorted(transitions(*actions)) == sorted(transitions(*key))
        choices[key] = min(choices.get(key, price), price)
    return choices


def orders(label):
    """All nonempty subsets of slots without a permanent port."""
    post = set()
    for mask in product((0, 1), repeat=len(label)):
        if not any(mask) or any(b and s == "L" for b, s in zip(mask, label)):
            continue
        new = ["L" if b else s for s, b in zip(label, mask)]
        name = "".join(sorted(new, key="NRL".index))
        post.add((name, sum(mask)*BUY))
    return sorted(post)


def grid(experiments):
    moves = {k: transitions(*k) for k in experiments}
    incs = sorted({(x, y) for row in moves.values() for x, y, _, _ in row})
    keys, ids, sizes = [(0, 0)], {(0, 0): 0}, [1]
    for t in range(64):
        for i, j in keys[sizes[t-1] if t else 0:sizes[t]]:
            for x, y in incs:
                dest = i+x, j+y
                if dest not in ids:
                    ids[dest] = len(keys)
                    keys.append(dest)
        sizes.append(len(keys))
    data = []
    for i, j in keys[:sizes[-2]]:
        a, b = weights(i, j)
        loss = []
        for u in range(3):
            ex, ez = risk(i, j, u)
            loss.append((a*ex+b*ez)//(a+b))
        rows = []
        for actions in experiments:
            current = sum(loss[u] for u in actions)
            events = [(ids[i+x, j+y], a*l+b*r) for x, y, l, r in moves[actions]]
            rows.append((current, events))
        data.append(((a+b)*32**len(experiments[0]), rows))
    return sizes, data


def step(previous, menus, data, count):
    now = [[] for _ in menus]
    for out, future, menu in zip(now, previous, menus):
        for k in range(count):
            den, rows = data[k]
            best = 200*UNIT
            for u, fee in menu:
                loss, events = rows[u]
                cost = loss+fee+sum(w*future[j] for j, w in events)//den
                if cost < best:
                    best = cost
            out.append(best)
    return now


def verify_joint():
    experiments = tuple(reads("LL", False))
    sizes, data = grid(experiments)
    menus = [[[(experiments.index(k), c) for k, c in reads(s, limit).items()]
              for s in LABELS] for limit in (False, True)]
    post = [(i, LABELS.index(name), fee) for i, s in enumerate(LABELS)
            for name, fee in orders(s)]
    future = [[0]*sizes[-1] for _ in LABELS]
    premiums = [10*UNIT for _ in post]
    for t in reversed(range(64)):
        now = step(future, menus[t == 0], data, sizes[t])
        for k, (i, j, fee) in enumerate(post):
            # Same-request activation permits every read of the post-order mode.
            gap = min(y-x for x, y in zip(now[i], now[j]))+fee
            premiums[k] = min(premiums[k], gap)
        future = now
    print("Joint nodes", sum(sizes[:-1]), "including off-policy states")
    print("Lower bounds on cost of ordering now versus no further purchase")
    for (i, j, _), gap in zip(post, premiums):
        # < 5 units per request, including two raw risk expectations.
        lower = (gap-320)*10**12//UNIT
        assert lower > 0
        print(LABELS[i], "to", LABELS[j], f"{lower//10**12}.{lower%10**12:012d}")
    return {s: future[i][0]+s.count("R")*ENTRY+s.count("L")*BUY
            for i, s in enumerate(LABELS)}


def verify_private():
    experiments = ((0,), (1,), (2,))
    sizes, data = grid(experiments)
    menus = [[(experiments.index(k), c) for k, c in reads(s, False).items()]
             for s in "NRL"]
    future = [[0]*sizes[-1] for _ in range(6)]
    for t in reversed(range(64)):
        now = step(future, menus*2, data, sizes[t])
        if t == 0:
            # First opportunity goes to the other member when both enroll.
            denied = step([future[1], future[4]], [menus[0]]*2, data, 1)
        for i in (3, 4):
            now[i] = [min(v, BUY+post) for v, post in zip(now[i], now[5])]
        future = now
    skip = [denied[0][0], min(denied[1][0], BUY+future[5][0])]
    totals = {}
    for flex in (0, 1):
        for s in LABELS:
            if flex and "L" in s:
                continue
            x, y = ["NRL".index(c)+flex*3 for c in s]
            right = skip[flex] if s == "RR" else future[y][0]
            totals["Local-"+"FA"[flex]+"-"+s] = (future[x][0]+right
                                                  +s.count("R")*ENTRY+s.count("L")*BUY)
    print("Local nodes", sum(sizes[:-1]))
    return totals


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    results = verify_private()
    for name, value in verify_joint().items():
        results["Pooled-F-"+name] = value
        if "L" not in name:
            results["Pooled-A-"+name] = value
    lines = Path(__file__).with_name("results.txt").read_text().splitlines()
    reported = {line.split(" | ")[0]: F(line.split(" | ")[9]) for line in lines
                if " | " in line and line.startswith(("Local-", "Pooled-"))}
    assert len(reported) == 18 and results.keys() == reported.keys()
    for key, cost in results.items():
        assert abs(F(cost, UNIT)-reported[key]) < F(1, 10**12), key
    print("Bills verified to display precision", len(results))
