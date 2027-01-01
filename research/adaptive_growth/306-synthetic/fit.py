"""Seal decisions only. Extends the tuple-pair recursion of #299."""
from fractions import Fraction as F
from functools import cache, lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import numpy as np

REGIMES = ("none", "fixed", "selective")
MODES = ("unreserved", "reserved")
MODELS = ("One", "Wait", "Late", "Early", "Adaptive", "Resident", "Commit")
QUERIES = ("0", "A", "B")
PAIRS = ("++", "+-", "-+", "--")
SHAPES = [(4, 0), (0, 4), (4, 1), (4, 2), (4, 3), (4, 4), (1, 4), (2, 4), (3, 4)]
COEFF = np.array([[a*u, b*u, a*v, b*v] for a, b in SHAPES
                  for u, v in product(range(5), repeat=2)], dtype=np.int64)
N, START = len(COEFF), 12
SCALE = 101652275200
EVAL = 687275*(SCALE//13508608)
MASS = 25600
R, P = 65536, 65536**2
PERIOD, INSTALL = SCALE//112, SCALE//64
FLIP, WRITE = SCALE//256*P + 1, SCALE//256*P + R
EARLY, LATE = (SCALE//16+INSTALL)*P, (SCALE//32+INSTALL)*P


def answers(pair, q):
    if q == "0":
        return [(pair+"0.", 32)]
    return [(pair+q+a, 25 if a == pair["AB".index(q)] else 7) for a in "+-"]


def swap(h, s):
    # Absorb the persistent signs into the predictive probabilities.
    cols = [h[j]+(h[3] if h[2] == name else "")+h[4+j:5+j]
            for j, name in enumerate("AB")]
    return tuple(chance(c if z == "+" else c.translate(str.maketrans("+-", "-+")))
                 for c, z in zip(cols, s))


@cache
def chance(col):
    a, b = 7**col.count("+"), 7**col.count("-")
    return F(7*a+b, 8*(a+b))


def next_weights(h):
    p, q = swap(h, "++")
    weights = [MASS*u*v for u, v in product((p, 1-p), (q, 1-q))]
    assert sum(weights) == MASS and all(x.denominator == 1 for x in weights)
    return list(map(int, weights))


def flips(s, t):
    return sum(x != y for x, y in zip(s, t))


def key(total, mass):
    cost, ops = divmod(int(total), P)
    return cost, mass, ops//R, ops % R


@cache
def task(j, p):
    # Unpacked entries are small enough for int64. Pack in Python integers.
    d = p.denominator
    assert 5*SCALE % (256*d) == 0
    a, b = COEFF[:, 2*j:2*j+2].T

    def combine(v, bits):
        return v[:, None]*(bits & 1) + v[None, :]*(bits >> 1)

    best = normal = extra = None
    for e in range(4):
        for m in range(4):
            if m & e:
                continue
            x = combine(a, m) + combine(b, e)
            y = combine(b, m) + combine(a, e)
            loss = (5*SCALE//8192)*(x*x+y*y+256) - (5*SCALE//(256*d))*(
                p.numerator*x + (d-p.numerator)*y)
            cost = loss + e.bit_count()*EVAL
            if best is None:
                best = cost
                normal = np.zeros_like(cost)
                extra = np.zeros_like(cost)
            else:
                take = cost < best
                normal[take], extra[take] = m, e
                best = np.minimum(cost, best)
    return best, normal, extra


@lru_cache(maxsize=16)
def losses(k):
    total = ordinary = extra = 0
    for j in range(2):
        cost, m, e = task(j, k[j])
        total = total + cost
        ordinary = ordinary + (((m & 1)+4*(m >> 1)) << j)
        extra = extra + (((e & 1)+4*(e >> 1)) << j)
    return total.astype(object)*P, ordinary, extra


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


@lru_cache(maxsize=10)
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
    """One post-sensing prefix. Keep all resident preloads until after averaging."""
    outputs = {m: [] for m in ("One", "Wait", "Late", "Early", "Adaptive")}
    preloads = [[] for _ in range(N)]
    words = [h+b for b in PAIRS]
    weights = next_weights(h)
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
            first = MASS*(int(now[i, 0]) + WRITE*(i != START))
            a = action(h, s, False, (START, None), (i, None))
            ends = []
            for k, t1, t2 in zip(words, one, two):
                no = record(k, t1, i, None, False)
                val, row = record(k, t2, i, 25*(i//25), True)
                ends.append((no, (val+LATE, row)))
            for model in ("One", "Wait", "Late"):
                total, creates, actions = first, 0, {h: a}
                for k, w, (no, yes) in zip(words, weights, ends):
                    make = model == "Late" or (model == "Wait" and yes[0]//P < no[0]//P)
                    v, actions[k] = yes if make else no
                    if model == "Wait":
                        actions[k] = actions[k] + [(no if make else yes)[1]]
                    total += w*v
                    creates += w*make

                item = key(total, creates), actions, install
                outputs[model].append(item)
                if model == "Wait":
                    outputs["Adaptive"].append(item)

        # A cloned slot is the zero-weight version of the inherited shape.
        # For each resident preload compare skipping and both possible writes.
        both = MASS*now + sum(w*t[0] for w, t in zip(weights, two))
        second = int(both[START].argmin())
        for j in range(N):
            options = [(int(both[START, j]), START, j)]
            if writable:
                x = int(both[:, j].argmin())
                options.extend([(int(both[x, j])+MASS*WRITE, x, j),
                                (int(both[START, second])+MASS*WRITE, START, second)])
            total, x, y = min(options, key=lambda a: a[0])
            actions = {h: action(h, s, False, (START, j), (x, y))}
            for k, t in zip(words, two):
                _, actions[k] = record(k, t, x, y, False)

            preloads[j].append((key(total, 0), actions, install))
            if j == 0:
                create = {**actions, h: action(h, s, True, (START, 0), (x, y))}
                item = key(total+MASS*EARLY, MASS), create, install
                outputs["Early"].append(item)
                outputs["Adaptive"].append(item)

    return {m: best(rows) for m, rows in outputs.items()} | {
        j: best(rows) for j, rows in enumerate(preloads)}


def best(rows):
    return min(rows, key=lambda r: r[0])


def add(keys):
    return tuple(map(sum, zip(*keys)))


def contract(rows, regime, mode, name):
    # Condition on the regular pair, averaging the answer before choosing q.
    def sensing(pair, q):
        keys = [tuple(w*x for x in rows[mode][h][name][0])
                for h, w in answers(pair, q)]
        fee = INSTALL if q != "0" else 0
        return add(keys+[(32*MASS*fee, 0, 0, 0)])

    def select(table):
        q = min(table, key=table.get)
        return q, [t for t in table if table[t][0] == table[q][0]]

    allowed = ("0",) if regime == "none" else QUERIES
    costs = {a: {q: sensing(a, q) for q in allowed} for a in PAIRS}
    if regime == "selective":
        query, ties = {}, {}
        for a in PAIRS:
            query[a], ties[a] = select(costs[a])
    else:
        fixed, tied = select({q: add(costs[a][q] for a in PAIRS) for q in allowed})
        query, ties = dict.fromkeys(PAIRS, fixed), {"advance": tied}

    preload = name if isinstance(name, int) else None
    extra = (3*PERIOD if mode == "reserved" else 0)
    if preload is not None:
        extra += 3*(SCALE//32)
    total = add([costs[a][query[a]] for a in PAIRS]+[(128*MASS*extra, 0, 0, 0)])
    return total, dict(mode=mode, name=str(name), preload=preload, query=query, ties=ties)


def seal():
    rows = {}
    for mode in MODES:
        rows[mode] = {}
        for a, q in product(PAIRS, QUERIES):
            for h, _ in answers(a, q):
                arms = [branch(h, mode, False)]
                if mode == "unreserved":
                    arms.append(branch(h, mode, True))
                rows[mode][h] = {m: best(r[m] for r in arms) for m in arms[0]}

    contracts, keep = {}, {mode: list(MODELS[:5]) for mode in MODES}
    for regime in REGIMES:
        contracts[regime] = {}
        for m in MODELS:
            names = {"Commit": ("One", "Early", "Late"), "Resident": range(N)}.get(m, (m,))
            _, pick = best(contract(rows, regime, mode, name)
                           for mode in MODES for name in names)
            contracts[regime][m] = pick
            if m == "Resident" and pick["preload"] not in keep[pick["mode"]]:
                keep[pick["mode"]].append(pick["preload"])

    plans = {}
    for mode in MODES:
        plans[mode] = {}
        for name in keep[mode]:
            plans[mode][str(name)] = {
                h: {"enable": r[name][2], "actions": r[name][1]}
                for h, r in rows[mode].items()}
    files = ["PROTOCOL.md", "inputs.sha256", "fit.py"]
    return {"inputs": {name: sha256(Path(name).read_bytes()).hexdigest() for name in files},
            "plans": plans, "contracts": contracts}


if __name__ == "__main__":
    print(json.dumps(seal(), sort_keys=True, separators=(",", ":")))
