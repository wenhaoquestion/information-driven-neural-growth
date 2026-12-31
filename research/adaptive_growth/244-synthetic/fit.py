"""Build the prediction seal by conditional risk minimization, without service draws."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from typing import NamedTuple

import numpy as np

PAIRS = ("++", "+-", "-+", "--")
SHAPES = ((4, 0), (0, 4), (4, 1), (4, 2), (4, 3), (4, 4), (1, 4), (2, 4), (3, 4))
START = 12  # code 0, weights 2 and 2
C = 8192 * 25
WRITE, SLOT, FEE = C // 256, C // 32, C // 64
MAX_H = F(1, 16)


def weight(h, b):
    return (25 if h[0] == b[0] else 7) * (25 if h[1] == b[1] else 7)


def probability(votes):
    """4000 times the probability of another positive vote given one or two."""
    return {"+": 3125, "-": 875, "++": 3440, "--": 560, "+-": 2000, "-+": 2000}[votes]


def risk(h, coeff):
    # Minimize each task's loss over the four masks. Invisible slot 2 is
    # equivalent to tuple index zero. In a mask tie keep its low bits first.
    cost, mask = 0, 0
    for j in range(2):
        p = probability(h[j::2])
        best = None
        for bits in (0, 1, 4, 5):
            a, b = (v[:, None] * bool(bits & 1) + v[None, :] * bool(bits & 4)
                    for v in coeff[:, 2*j:2*j+2].T)
            v = 125*(a*a + b*b + 256) - p*a - (4000-p)*b
            if best is None:
                best = v
            else:
                mask = np.where(v < best, mask + (bits << j) - (mask & (5 << j)), mask)
                best = np.minimum(best, v)
        cost = cost + best
    return cost, mask


def final(cost):
    # Last-round state after a skip or a write. A paid self-write loses to skip.
    i, j = np.indices(cost.shape)
    first = cost.argmin(axis=0)[None, :]
    second = cost.argmin(axis=1)[:, None]
    x, y = cost[first, j] + WRITE, cost[i, second] + WRITE
    write1 = (x < cost) & (x <= y)
    write2 = (y < cost) & (y < x)
    return (np.minimum(cost, np.minimum(x, y)), (write1 | write2).astype(np.int64),
            np.where(write1, first, i), np.where(write2, second, j))


class Plan(NamedTuple):
    # Weighted over the 1024 conditional continuation tickets per first pair.
    cost: int       # excludes common search and the three base periods
    splits: int
    writes: int
    periods: int    # additional periods
    order: tuple
    actions: dict

    def key(self, h):
        return self.cost + h*C*self.periods, self.splits, self.writes, self.order


def combine(parts, preload=None):
    actions = {}
    for p in parts:
        actions.update(p.actions)
    return {"preload": preload, "actions": actions}


def first_moves(i, j, n):
    yield i, j
    for x in range(n):
        if x != i:
            yield x, j
    if j is not None:
        for y in range(n):
            if y != j:
                yield i, y


def fit(n):
    coeff = np.array([[w*s for w in (u, v) for s in shape]
                      for shape in SHAPES[:n//25] for u, v in product(range(5), repeat=2)],
                     dtype=np.int64)
    one, early, late, branches = [], [], [], []
    forced = [{}, {}]
    resident = [[] for _ in range(n)]

    for h in PAIRS:
        histories = [h + b for b in PAIRS]
        weights = [weight(h, b) for b in PAIRS]
        data = {k: risk(k, coeff) for k in [h, *histories]}
        single = [final(data[k][0][:, :1]) for k in histories]
        double = [final(data[k][0]) for k in histories]

        def action(k, create, before, after):
            slot = next((j+1 for j, (x, y) in enumerate(zip(before, after)) if x != y), 0)
            mask = int(data[k][1][after[0], after[1] or 0])
            z = [sum(int(coeff[i, m]) for j, i in enumerate(after)
                     if i is not None and mask & (1 << (2*j + m//2))) for m in range(4)]
            return [create, slot, list(after), mask, z]

        def last_move(l, i, j, create):
            table = single[l] if j is None else double[l]
            cost, count, x, y = (int(v[i, j or 0]) for v in table)
            state = x, (None if j is None else y)
            return cost, count, action(histories[l], create, (i, j), state)

        # Optimize all possible two-slot preloads and the forced first split.
        both = 1024 * data[h][0] + sum(w*t[0] for w, t in zip(weights, double))
        counts = sum(w*t[1] for w, t in zip(weights, double))

        def two(j, create):
            def choices():
                for order, (x, y) in enumerate(first_moves(START, j, n)):
                    changed = 1024 * (order != 0)
                    yield (int(both[x, y]) + changed*WRITE, int(counts[x, y]) + changed,
                           order, x, y)
            cost, count, order, x, y = min(choices())
            actions = {h: action(h, create, (START, j), (x, y))}
            for l, k in enumerate(histories):
                actions[k] = last_move(l, x, y, False)[2]
            return Plan(cost + create*1024*(2*SLOT + FEE), create*1024, count,
                        2*1024 if create else 0, (create, order), actions)

        for j in range(n):
            resident[j].append(two(j, False))
        early.append(two(0, True))

        # If the first action keeps one slot, enumerate every subset of
        # continuations on which to split. Only one intercept per mass survives.
        keep = {}
        for order, (i, _) in enumerate(first_moves(START, None, n)):
            now = action(h, False, (START, None), (i, None))
            clone = (i//25)*25
            options = [[last_move(l, i, None, False), last_move(l, i, clone, True)]
                       for l in range(4)]
            for flags in product((0, 1), repeat=4):
                cost = 1024*(int(data[h][0][i, 0]) + WRITE*(order != 0))
                count, mass = 1024*(order != 0), 0
                actions = {h: now}
                for l, (w, flag) in enumerate(zip(weights, flags)):
                    v, change, a = options[l][flag]
                    cost += w*(v + flag*(SLOT + FEE))
                    count += w*change
                    mass += w*flag
                    actions[histories[l]] = a
                p = Plan(cost, mass, count, mass, (False, order, flags), actions)
                if mass not in keep or p.key(0) < keep[mass].key(0):
                    keep[mass] = p
        # For the diagnostic, condition both last decisions on the same
        # primary prefix whenever it still has just one unit.
        primary = min([*keep.values(), early[-1]], key=lambda p: p.key(0))
        if not primary.actions[h][0]:
            i = primary.actions[h][2][0]
            for create, j in enumerate((None, (i//25)*25)):
                forced[create][h] = primary.actions[h]
                for l, k in enumerate(histories):
                    forced[create][k] = last_move(l, i, j, bool(create))[2]
        one.append(keep[0])
        late.append(keep[1024])
        branches.append([*keep.values(), early[-1]])

    preload = min(range(n), key=lambda j: (sum(p.cost for p in resident[j]),
                                           sum(p.writes for p in resident[j])))
    fixed = {"One": combine(one), "Resident": combine(resident[preload], preload),
             "Early": combine(early), "Late": combine(late)}
    return fixed, branches, forced


def cuts(branches):
    # Test pairwise crossings, retaining only intersections on a lower envelope.
    boundaries = {F(0), MAX_H}
    for choices in branches:
        for x, y in product(choices, repeat=2):
            if x.periods <= y.periods:
                continue
            h = F(y.cost-x.cost, C*(x.periods-y.periods))
            if 0 < h < MAX_H and x.key(h)[0] == min(a.key(h)[0] for a in choices):
                boundaries.add(h)
    return sorted(boundaries)


def seal(n):
    fixed, branches, forced = fit(n)
    bounds = cuts(branches) if n == 225 else [F(0)]
    probes = sorted(bounds + [(x+y)/2 for x, y in zip(bounds, bounds[1:])])
    policies = {}

    def register(policy):
        digest = sha256(json.dumps(policy, sort_keys=True).encode()).hexdigest()
        policies[digest] = policy
        return digest

    models = {m: register(p) for m, p in fixed.items()}
    split = {str(h): register(combine([min(a, key=lambda x: x.key(h)) for a in branches]))
             for h in probes}
    # Seal a forced wait for the first-round diagnostic, with free choice later.
    models["Wait"] = register(combine([min(a[:-1], key=lambda x: x.key(0)) for a in branches]))
    return {"forced": forced, "models": models, "policies": policies, "cuts": list(map(str, bounds)), "split": split}


if __name__ == "__main__":
    files = ["fit.py", "PROTOCOL.md", "inputs.sha256"]
    inputs = {p: sha256(Path(p).read_bytes()).hexdigest() for p in files}
    print(json.dumps({"inputs": inputs, "original": seal(50), "expanded": seal(225)},
                     sort_keys=True, separators=(",", ":")))
