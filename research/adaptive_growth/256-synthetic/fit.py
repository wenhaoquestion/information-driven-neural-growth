"""Fit every conditional decision before joining any service outcomes."""
from functools import cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import numpy as np

PAIRS = ("++", "+-", "-+", "--")
SHAPES = ((4, 0), (0, 4), (4, 1), (4, 2), (4, 3), (4, 4), (1, 4), (2, 4), (3, 4))
COEFF = np.array([[a*u, b*u, a*v, b*v] for a, b in SHAPES
                  for u, v in product(range(5), repeat=2)], dtype=np.int64)
N, START = len(COEFF), 12
C = 25*8192
# Pack cost, writes and flips inside each first branch. Split counts stay separate.
R, P = 8192, 4096*8192
WRITE = C//256 * P + R
EARLY = (C//16 + C//64) * P
LATE = (C//32 + C//64) * P


def swap(h, s):
    return "".join("+" if x == y else "-" for x, y in zip(h, s*2))


def flips(s, t):
    return sum(x != y for x, y in zip(s, t))


@cache
def losses(k):
    """Best simultaneous mask for each pair, with the signs absorbed into k."""
    positive = {"+": 3125, "-": 875, "++": 3440, "+-": 2000, "-+": 2000, "--": 560}
    total = masks = 0
    for j in range(2):
        p = positive[k[j::2]]  # 4000 times the predictive probability
        values = []
        for bits in range(4):
            x, y = (z[:, None]*(bits & 1) + z[None, :]*(bits >> 1)
                    for z in COEFF[:, 2*j:2*j+2].T)
            values.append(125*(x*x+y*y+256) - p*x - (4000-p)*y)
        choice = np.argmin(values, axis=0)
        masks = masks + (((choice & 1) + 4*(choice >> 1)) << j)
        total = total + np.minimum.reduce(values)
    return total*P, masks


def replacement(matrix):
    """Take a skip or one row/column change. Return value and outgoing indices."""
    i, j = np.indices(matrix.shape)
    first = matrix.argmin(axis=0)[None, :]
    second = matrix.argmin(axis=1)[:, None]
    a, b = matrix[first, j] + WRITE, matrix[i, second] + WRITE
    x = np.where((a < matrix) & (a <= b), first, i)
    y = np.where((b < matrix) & (b < a), second, j)
    return matrix[x, y] + WRITE*((x != i) | (y != j)), x, y


@cache
def final_write(k, width):
    costs = losses(k)[0]
    return replacement(costs if width == 2 else costs[:, :1])


def terminal(k, previous, signs, flip, width):
    # A single flag reflects a task's entire sum, including both slots.
    for index, s in enumerate(signs):
        value, x, y = final_write(swap(k, s), width)
        price = value + flip*flips(previous, s)
        if index == 0:
            best, u, v = price, x, y
            selected = np.zeros_like(price)
        else:
            take = price < best
            best = np.minimum(best, price)
            u, v = np.where(take, x, u), np.where(take, y, v)
            selected = np.where(take, index, selected)
    return best, u, v, selected


def action(k, s, create, old, new):
    i, j = new
    mask = int(losses(swap(k, s))[1][i, j or 0])
    slot = next((a+1 for a, (x, y) in enumerate(zip(old, new)) if x != y), 0)
    z = []
    for m in range(4):
        task = m//2
        col = m ^ int(s[task] == "-")
        z.append(sum(int(COEFF[x, col]) for a, x in enumerate(new)
                     if x is not None and mask & (1 << (2*a+task))))
    return [s, create, slot, list(new), mask, z]


def end(k, table, i, j, create, signs):
    value, x, y, idx = (int(a[i, j or 0]) for a in table)
    new = (x, None if j is None else y)
    return value, action(k, signs[idx], create, (i, j), new)


def key(value, splits):
    cost, counts = divmod(int(value), P)
    return cost, splits, counts//R, counts % R


def optimize(h, signs, flip):
    """All models under a given first pair. Base storage and search are constant."""
    candidates = {m: [] for m in ("One", "Late", "Wait", "Early", "Adaptive")}
    preloads = [[] for _ in range(N)]
    words = [h+b for b in PAIRS]
    weights = [25**(2-flips(h, b))*7**flips(h, b) for b in PAIRS]
    for s in signs:
        now = losses(swap(h, s))[0] + flips("++", s)*flip
        two = [terminal(k, s, signs, flip, 2) for k in words]
        one = [terminal(k, s, signs, flip, 1) for k in words]
        both = 1024*now + sum(w*t[0] for w, t in zip(weights, two))
        # Aggregate continuation costs before the first write. A first change
        # is charged on all 1024 tickets, including its secondary write count.
        change = 1024*WRITE
        second = int(both[START].argmin())
        for j in range(N):
            first = int(both[:, j].argmin())
            value, x, y = min([(int(both[START, j]), START, j),
                               (int(both[first, j])+change, first, j),
                               (int(both[START, second])+change, START, second)],
                              key=lambda t: t[0])
            actions = {h: action(h, s, False, (START, j), (x, y))}
            for k, table in zip(words, two):
                actions[k] = end(k, table, x, y, False, signs)[1]
            preloads[j].append((key(value, 0), actions))
            if j == 0:
                early = {**actions, h: action(h, s, True, (START, 0), (x, y))}
                early_plan = (key(value+1024*EARLY, 1024), early)
                candidates["Early"].append(early_plan)

        for i in [START, *[x for x in range(N) if x != START]]:
            cost = 1024*(int(now[i, 0]) + (i != START)*WRITE)
            first_action = action(h, s, False, (START, None), (i, None))
            options = []
            for k, a, b in zip(words, one, two):
                no = end(k, a, i, None, False, signs)
                v, yes = end(k, b, i, 25*(i//25), True, signs)
                options.append((no, (v+LATE, yes)))
            for m in ("One", "Late", "Wait"):
                val, mass, actions = cost, 0, {h: first_action}
                for k, w, (no, yes) in zip(words, weights, options):
                    # On a cost tie the no-split branch uses fewer creations.
                    take = m == "Late" or (m == "Wait" and yes[0]//P < no[0]//P)
                    v, actions[k] = yes if take else no
                    val += w*v
                    mass += w*take
                plan = (key(val, mass), actions)
                candidates[m].append(plan)
                if m == "Wait":
                    candidates["Adaptive"].append(plan)
        candidates["Adaptive"].append(early_plan)

    def best(rows):
        return min(rows, key=lambda row: row[0])
    return {m: best(v) for m, v in candidates.items()}, [best(v) for v in preloads]


def solve(signs, paid):
    flip = (C//256 if paid else 0)*P + 1
    branches = [optimize(h, signs, flip) for h in PAIRS]
    # The same preload must serve all first pairs.
    def prior(j):
        return tuple(map(sum, zip(*(p[j][0] for _, p in branches))))

    preload = min(range(N), key=prior)
    result = {}
    scores = {}
    for model in (*branches[0][0], "Resident"):
        j = preload if model == "Resident" else None
        actions = {}
        scores[model] = (prior(j) if j is not None else
                         tuple(map(sum, zip(*(b[model][0] for b, _ in branches)))))
        for branch, preloads in branches:
            actions.update((branch[model] if j is None else preloads[j])[1])
        result[model] = {"preload": j, "actions": actions}
    return result, scores


def advance(scores):
    # Settle the reservation, preload contract and date before service replay.
    # The three base periods and common search cancel. Scale by 112 for r.
    contracts = {}
    for name in ("paid", "free"):
        for high in (0, 1):
            chosen = {}
            for model in ("One", "Resident", "Early", "Late", "Adaptive", "Commit"):
                dates = ("One", "Early", "Late") if model == "Commit" else (model,)
                choices = []
                for menu in ("++", name):
                    for m in dates:
                        cost, splits, writes, changes = scores[menu][m]
                        if m == "Resident":
                            cost += 4096*3*(C//32)
                        extra = 4096*3*C*high if menu == name else 0
                        choices.append(((112*cost+extra, splits, writes, changes), [menu, m]))
                chosen[model] = min(choices, key=lambda x: x[0])[1]
            contracts[name + str(high)] = chosen
    return contracts


def seal():
    # With a single prespecified sign pair, flipping the corresponding vote
    # columns transports the identity optimum. The first switch fee is constant.
    policies, menus, scores = {}, {}, {}

    def store(menu, solution):
        plans, scores[menu] = solution
        menus[menu] = {}
        for model, plan in plans.items():
            digest = sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
            policies[digest] = plan
            menus[menu][model] = digest

    for s in PAIRS:
        store(s, solve((s,), True))
    store("paid", solve(PAIRS, True))
    store("free", solve(PAIRS, False))
    inputs = {name: sha256(Path(name).read_bytes()).hexdigest()
              for name in ("PROTOCOL.md", "fit.py", "inputs.sha256")}
    return {"inputs": inputs, "menus": menus, "policies": policies, "choices": advance(scores)}


if __name__ == "__main__":
    print(json.dumps(seal(), sort_keys=True, separators=(",", ":")))
