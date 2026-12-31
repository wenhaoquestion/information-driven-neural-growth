"""Backward induction for a shared change, a fused change and independent changes."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path

import numpy as np

# Reuse only the unchanged dictionary, single-state risk, write and encoding
# routines from the pinned experiment. All multi-action choices are made here.
SOURCE = Path("../256-synthetic/fit.py")
assert sha256(SOURCE.read_bytes()).hexdigest() == (
    "3f79ad9546dfcfdc7bb1fad6ea2eb63d45a7e54534e26026203666aacc512709")
old = run_path(str(SOURCE))
PAIRS, START, N, C, P = (old[k] for k in ("PAIRS", "START", "N", "C", "P"))
EARLY, LATE, WRITE = (old[k] for k in ("EARLY", "LATE", "WRITE"))
losses, swap, flips = (old[k] for k in ("losses", "swap", "flips"))
action, end, key = (old[k] for k in ("action", "end", "key"))
FLIP = C//256 * P + 1
RULES = ("shared", "fused", "independent")


def changes(rule, prior):
    """Enumerate legal sign pairs, and whether a write is still available."""
    limit = {"decline": 0, "shared": 1, "fused": 1, "independent": 2}[rule]
    for s in PAIRS:
        n = flips(prior, s)
        if n <= limit:
            yield s, n*FLIP, not (rule == "shared" and n)


def terminal(k, prior, rule, width):
    best = None
    for s, charge, writable in changes(rule, prior):
        h = swap(k, s)
        if writable:
            cost, i, j = old["final_write"](h, width)
        else:
            cost = losses(h)[0]
            if width == 1:
                cost = cost[:, :1]
            i, j = np.indices(cost.shape)
        cost = cost + charge
        if best is None:
            best, x, y = cost, i, j
            settings = np.full_like(cost, PAIRS.index(s))
        else:
            take = cost < best
            x, y = np.where(take, i, x), np.where(take, j, y)
            settings = np.where(take, PAIRS.index(s), settings)
            best = np.minimum(cost, best)
    return best, x, y, settings


def branch(rule, h):
    plans = {m: [] for m in ("One", "Late", "Wait", "Early", "Adaptive")}
    preloads = [[] for _ in range(N)]
    words = [h+b for b in PAIRS]
    w = [25**(2-flips(h, b))*7**flips(h, b) for b in PAIRS]
    assert sum(w) == 1024

    for s, charge, writable in changes(rule, "++"):
        now = losses(swap(h, s))[0] + charge
        one = [terminal(k, s, rule, 1) for k in words]
        two = [terminal(k, s, rule, 2) for k in words]
        # Wait has a genuine choice on each second pair. First optimize its
        # continuations, then pick ONE first-round tuple across all four.
        for i in ([START] + [x for x in range(N) if writable and x != START]):
            current = 1024*(int(now[i, 0]) + WRITE*(i != START))
            a = action(h, s, False, (START, None), (i, None))
            options = []
            for k, t1, t2 in zip(words, one, two):
                no = end(k, t1, i, None, False, PAIRS)
                v, yes = end(k, t2, i, 25*(i//25), True, PAIRS)
                options.append((no, (v+LATE, yes)))
            for m in ("One", "Late", "Wait"):
                cost, mass, actions = current, 0, {h: a}
                for k, weight, (no, yes) in zip(words, w, options):
                    take = m == "Late" or (m == "Wait" and yes[0]//P < no[0]//P)
                    c, actions[k] = yes if take else no
                    mass += weight*take
                    cost += weight*c
                candidate = key(cost, mass), actions
                plans[m].append(candidate)
                if m == "Wait":
                    plans["Adaptive"].append(candidate)

        # The resident has a free preload, even on a flip-only path. Early
        # enters the same table with a zero-output clone and pays for it.
        both = 1024*now + sum(weight*t[0] for weight, t in zip(w, two))
        second = int(both[START].argmin())
        for j in range(N):
            choices = [(int(both[START, j]), START, j)]
            if writable:
                first = int(both[:, j].argmin())
                choices.extend([(int(both[first, j])+1024*WRITE, first, j),
                                (int(both[START, second])+1024*WRITE, START, second)])
            cost, x, y = min(choices, key=lambda t: t[0])
            actions = {h: action(h, s, False, (START, j), (x, y))}
            for k, table in zip(words, two):
                actions[k] = end(k, table, x, y, False, PAIRS)[1]
            preloads[j].append((key(cost, 0), actions))
            if j == 0:
                create = {**actions, h: action(h, s, True, (START, 0), (x, y))}
                candidate = key(cost+1024*EARLY, 1024), create
                plans["Early"].append(candidate)
                plans["Adaptive"].append(candidate)

    def best(items):
        return min(items, key=lambda t: t[0])
    return {m: best(v) for m, v in plans.items()}, [best(v) for v in preloads]


def solve(rule):
    rows = [branch(rule, h) for h in PAIRS]

    def prior(j):
        return tuple(map(sum, zip(*(p[j][0] for _, p in rows))))

    preload = min(range(N), key=prior)
    policies, values = {}, {}
    for m in (*rows[0][0], "Resident"):
        j = preload if m == "Resident" else None
        parts = [r[m] if j is None else p[j] for r, p in rows]
        values[m] = tuple(map(sum, zip(*(v for v, _ in parts))))
        policies[m] = {"preload": j, "actions": {k: a for _, t in parts for k, a in t.items()}}
    return policies, values


def contracts(values):
    chosen = {}
    for rule in RULES:
        for high in (0, 1):
            panel = {}
            for m in ("One", "Resident", "Early", "Late", "Adaptive", "Commit"):
                options = []
                for menu in ("decline", rule):
                    for date in (("One", "Early", "Late") if m == "Commit" else (m,)):
                        cost, splits, writes, changes_count = values[menu][date]
                        # Search and three slot periods are common.
                        if date == "Resident":
                            cost += 4096*3*(C//32)
                        fee = 4096*3*C*high if menu == rule else 0
                        score = 112*cost+fee, splits, writes, changes_count
                        options.append((score, [menu, date]))
                panel[m] = min(options, key=lambda t: t[0])[1]
            chosen[rule+str(high)] = panel
    return chosen


def seal():
    policies, menus, values = {}, {}, {}
    for rule in ("decline", *RULES):
        plans, values[rule] = solve(rule)
        menus[rule] = {}
        for model, p in plans.items():
            digest = sha256(json.dumps(p, sort_keys=True).encode()).hexdigest()
            menus[rule][model] = digest
            policies[digest] = p
    files = ["fit.py", "PROTOCOL.md", "inputs.sha256", str(SOURCE)]
    return {"inputs": {k: sha256(Path(k).read_bytes()).hexdigest() for k in files},
            "menus": menus, "policies": policies, "choices": contracts(values)}


if __name__ == "__main__":
    print(json.dumps(seal(), sort_keys=True, separators=(",", ":")))
