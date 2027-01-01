"""Exact policy fit. The control follows the two-round search from #288."""
from functools import cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import numpy as np

RULES = ("control", "substitute", "sum")
PAIRS = ("++", "+-", "-+", "--")
SHAPES = [(4, 0), (0, 4), (4, 1), (4, 2), (4, 3), (4, 4), (1, 4), (2, 4), (3, 4)]
COEFF = np.array([[a*u, b*u, a*v, b*v] for a, b in SHAPES
                  for u, v in product(range(5), repeat=2)], dtype=np.int64)
N, START = len(COEFF), 12
SCALE = 7*25*8192
R, P = 8192, 4096*8192
PERIOD, INSTALL = SCALE//112, SCALE//64
FLIP, WRITE = SCALE//256*P + 1, SCALE//256*P + R
EARLY, LATE = (SCALE//16+INSTALL)*P, (SCALE//32+INSTALL)*P


def swap(h, s):
    return "".join("+" if x == y else "-" for x, y in zip(h, s*2))


def flips(s, t):
    return sum(x != y for x, y in zip(s, t))


def key(total, mass):
    cost, ops = divmod(int(total), P)
    return cost, mass, ops//R, ops % R


@cache
def task(j, votes):
    # Absorb the persistent sign into the vote column. In these coordinates
    # the reversed evaluation always exchanges the two phase coefficients.
    positive = {"+": 3125, "-": 875, "++": 3440, "--": 560, "+-": 2000, "-+": 2000}
    p = positive[votes]
    a, b = COEFF[:, 2*j:2*j+2].T

    def combine(v, bits):
        return v[:, None]*(bits & 1) + v[None, :]*(bits >> 1)

    best = normal = extra = None
    for e in ([0] if menu == "control" else [0, 1, 2, 3]):
        for m in range(4):
            if menu == "substitute" and m & e:
                continue
            x = combine(a, m) + combine(b, e)
            y = combine(b, m) + combine(a, e)
            loss = 7*(125*(x*x+y*y+256) - p*x - (4000-p)*y)
            cost = loss + e.bit_count()*(SCALE//64)
            if best is None:
                best = cost
                normal = np.zeros_like(cost)
                extra = np.zeros_like(cost)
            else:
                take = cost < best
                normal[take], extra[take] = m, e
                best = np.minimum(cost, best)
    return best, normal, extra


@cache
def losses(k):
    total = ordinary = extra = 0
    for j in range(2):
        cost, m, e = task(j, k[j::2])
        total = total + cost
        ordinary = ordinary + (((m & 1)+4*(m >> 1)) << j)
        extra = extra + (((e & 1)+4*(e >> 1)) << j)
    return total*P, ordinary, extra


def action(h, s, create, before, after):
    i, j = after
    _, m, e = (int(a[i, j or 0]) for a in losses(swap(h, s)))
    slot = next((k+1 for k in range(2) if before[k] != after[k]), 0)
    z = [0]*4
    for k, index in enumerate(after):
        if index is None:
            continue
        for col in range(4):
            bit = 1 << (2*k+col//2)
            signed = col ^ int(s[col//2] == "-")
            if m & bit:
                z[col] += int(COEFF[index, signed])
            if e & bit:
                z[col] += int(COEFF[index, signed ^ 1])
    return [s, create, slot, list(after), m, z, e]


@cache
def replacement(k, width):
    cost = losses(k)[0][:, :1 if width == 1 else N]
    i, j = np.indices(cost.shape)
    u, v = cost.argmin(axis=0)[None, :], cost.argmin(axis=1)[:, None]
    a, b = cost[u, j]+WRITE, cost[i, v]+WRITE
    x = np.where((a < cost) & (a <= b), u, i)
    y = np.where((b < cost) & (b < a), v, j)
    return np.minimum(cost, np.minimum(a, b)), x, y


def last(k, s, state, width):
    # Final installation leaves the same choices of responses as a skip
    # and adds strictly positive fees. The checker includes it explicitly.
    best = None
    for t in PAIRS:
        if t == s:
            cost, i, j = replacement(swap(k, t), width)
        elif state == "reserved" and flips(s, t) == 1:
            cost = losses(swap(k, t))[0][:, :1 if width == 1 else N] + FLIP
            i, j = np.indices(cost.shape)
        else:
            continue
        if best is None:
            best, x, y = cost, i, j
            sign = np.full_like(cost, PAIRS.index(t))
        else:
            take = cost < best
            sign = np.where(take, PAIRS.index(t), sign)
            x, y = np.where(take, i, x), np.where(take, j, y)
            best = np.minimum(best, cost)
    return best, x, y, sign


def branch(h, mode, install):
    """One first pair. Keep all resident preloads until after averaging."""
    outputs = {m: [] for m in ("One", "Wait", "Late", "Early", "Adaptive")}
    preloads = [[] for _ in range(N)]
    words = [h+b for b in PAIRS]
    weights = [25**(2-flips(h, b))*7**flips(h, b) for b in PAIRS]
    assert sum(weights) == 1024
    active = install or mode == "reserved"
    blocked = install
    fee = (INSTALL+2*PERIOD)*P if install else 0
    state = "reserved" if active else mode

    def record(k, table, i, j, create):
        val, x, y, sig = (int(a[i, j or 0]) for a in table)
        new = x, (None if j is None else y)
        return val, action(k, PAIRS[sig], create, (i, j), new)

    for s in PAIRS[:3] if mode == "reserved" else ("++",):
        writable = s == "++" and not blocked
        now = losses(swap(h, s))[0] + FLIP*(s != "++") + fee
        one = [last(k, s, state, 1) for k in words]
        two = [last(k, s, state, 2) for k in words]

        # Optimize the first tuple before the next votes. Wait can create
        # selectively at the next pair, paying the full last-period fees.
        for i in [START] + [x for x in range(N) if writable and x != START]:
            first = 1024*(int(now[i, 0]) + WRITE*(i != START))
            a = action(h, s, False, (START, None), (i, None))
            ends = []
            for k, t1, t2 in zip(words, one, two):
                no = record(k, t1, i, None, False)
                val, row = record(k, t2, i, 25*(i//25), True)
                ends.append((no, (val+LATE, row)))
            for model in ("One", "Wait", "Late"):
                total, creates, actions = first, 0, {h: a}
                installed = [h] if install else []
                for k, w, (no, yes) in zip(words, weights, ends):
                    make = model == "Late" or (model == "Wait" and yes[0]//P < no[0]//P)
                    v, actions[k] = yes if make else no
                    total += w*v
                    creates += w*make

                item = key(total, creates), actions, installed
                outputs[model].append(item)
                if model == "Wait":
                    outputs["Adaptive"].append(item)

        # A cloned slot is the zero-weight version of the inherited shape.
        # For each resident preload compare skipping and both possible writes.
        both = 1024*now + sum(w*t[0] for w, t in zip(weights, two))
        second = int(both[START].argmin())
        for j in range(N):
            options = [(int(both[START, j]), START, j)]
            if writable:
                x = int(both[:, j].argmin())
                options.extend([(int(both[x, j])+1024*WRITE, x, j),
                                (int(both[START, second])+1024*WRITE, START, second)])
            total, x, y = min(options, key=lambda a: a[0])
            actions = {h: action(h, s, False, (START, j), (x, y))}
            installed = [h] if install else []
            for k, t in zip(words, two):
                _, actions[k] = record(k, t, x, y, False)

            preloads[j].append((key(total, 0), actions, installed))
            if j == 0:
                create = {**actions, h: action(h, s, True, (START, 0), (x, y))}
                item = key(total+1024*EARLY, 1024), create, installed
                outputs["Early"].append(item)
                outputs["Adaptive"].append(item)

    return {m: best(rows) for m, rows in outputs.items()} | {
        j: best(rows) for j, rows in enumerate(preloads)}


def best(rows):
    return min(rows, key=lambda r: r[0])


def aggregate(rows):
    return tuple(map(sum, zip(*(r[0] for r in rows))))


def solve(mode, policies):
    options = (False, True) if mode == "consumes" else (False,)
    arms = [[branch(h, mode, i) for h in PAIRS] for i in options]
    rows = [{m: best(a[m] for a in part) for m in part[0]} for part in zip(*arms)]
    j = min(range(N), key=lambda t: aggregate([row[t] for row in rows]))
    values = {}

    def encode(branches):
        p = {"preload": preload, "enable": [k for _, _, inst in branches for k in inst],
             "actions": {k: a for _, act, _ in branches for k, a in act.items()}}
        d = sha256(json.dumps(p, sort_keys=True).encode()).hexdigest()
        policies[d] = p
        return d

    menus = {}
    for m in ("One", "Wait", "Late", "Early", "Adaptive", "Resident"):
        preload = j if m == "Resident" else None
        name = j if m == "Resident" else m
        parts = [row[name] for row in rows]
        values[m] = aggregate(parts)
        # Diagnostics hold the optional contract's resident preload fixed.
        menus[m] = [encode(parts)]
        if len(options) > 1:
            menus[m].extend(encode([b[name] for b in arm]) for arm in arms)
    return menus, values


def seal():
    global menu
    menus, policies, contracts = {}, {}, {}
    for menu in RULES:
        for fun in (replacement, losses, task):
            fun.cache_clear()
        values, menus[menu], contracts[menu] = {}, {}, {}
        for mode in ("consumes", "reserved"):
            menus[menu][mode], values[mode] = solve(mode, policies)
        for m in (*values["reserved"], "Commit"):
            candidates = []
            for mode in ("consumes", "reserved"):
                for date in (("One", "Early", "Late") if m == "Commit" else (m,)):
                    cost, *counts = values[mode][date]
                    extra = 3*PERIOD if mode == "reserved" else 0
                    if date == "Resident":
                        extra += 3*(SCALE//32)
                    candidates.append(((cost+4096*extra, *counts), [mode, date]))
            contracts[menu][m] = best(candidates)[1]
    files = ["PROTOCOL.md", "inputs.sha256", "fit.py"]
    return {"inputs": {name: sha256(Path(name).read_bytes()).hexdigest() for name in files},
            "menus": menus, "policies": policies, "choices": contracts}


if __name__ == "__main__":
    print(json.dumps(seal(), sort_keys=True, separators=(",", ":")))
