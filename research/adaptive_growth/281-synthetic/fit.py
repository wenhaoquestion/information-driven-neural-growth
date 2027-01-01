"""Fit all prefix actions and advance contracts before replaying any examples."""
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path

import numpy as np


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


SOURCE = "../268-synthetic/fit.py"
assert digest(SOURCE) == "fe7ebed551ae8546ea102fb6fc8c4e6b079f4e54821b98f5c3dbadbe6fd6e2a2"
prior = run_path(SOURCE)
C, P, N, START, PAIRS = (prior[k] for k in ("C", "P", "N", "START", "PAIRS"))
key, action, swap, flips = (prior[k] for k in ("key", "action", "swap", "flips"))
SCALE = 7*C  # 1/112 and all prior charges are integral on this scale
PERIOD = SCALE//112
INSTALL = SCALE//64
RULES = ("advance", "outside", "consumes")


def scale(v):
    """Rescale costs without changing the two packed operation counts."""
    return (v//P)*(7*P) + v % P


WRITE, EARLY, LATE = (scale(prior[k]) for k in ("WRITE", "EARLY", "LATE"))


def last(k, s, mode, width):
    # Occupancy for all remaining periods is charged at acquisition.
    def table(rule):
        costs, *rest = prior["terminal"](k, s, rule, width)
        return scale(costs), *rest

    if mode == "reserved":
        return *table("shared"), None
    off = table("decline")
    # Installation consuming the last change leaves identity and unchanged
    # tuples. Skipping with no installation strictly dominates that action.
    if mode != "outside":
        return *off, None
    cost, *rest = table("shared")
    on = (cost + (INSTALL+PERIOD)*P, *rest)
    take = on[0] < off[0]
    return *(np.where(take, a, b) for a, b in zip(on, off)), take


def branch(h, mode, install):
    """One first pair. Keep all resident preloads until after averaging."""
    outputs = {m: [] for m in ("One", "Wait", "Late", "Early", "Adaptive")}
    preloads = [[] for _ in range(N)]
    words = [h+b for b in PAIRS]
    weights = [25**(2-flips(h, b))*7**flips(h, b) for b in PAIRS]
    assert sum(weights) == 1024
    active = install or mode == "reserved"
    blocked = install and mode == "consumes"
    fee = (INSTALL+2*PERIOD)*P if install else 0
    state = "reserved" if active else mode
    rule = "shared" if active and not blocked else "decline"

    def record(k, table, i, j, create):
        value, row = prior["end"](k, table[:4], i, j, create, PAIRS)
        enabled = table[4] is not None and bool(table[4][i, j or 0])
        return value, row, enabled

    for s, charge, can_write in prior["changes"](rule, "++"):
        writable = can_write and not blocked
        now = scale(prior["losses"](swap(h, s))[0] + charge) + fee
        one = [last(k, s, state, 1) for k in words]
        two = [last(k, s, state, 2) for k in words]

        # Optimize the first tuple before the next votes. Wait can create
        # selectively at the next pair, even if it also installs then.
        for i in [START] + [x for x in range(N) if writable and x != START]:
            first = 1024*(int(now[i, 0]) + WRITE*(i != START))
            a = action(h, s, False, (START, None), (i, None))
            ends = []
            for k, t1, t2 in zip(words, one, two):
                no = record(k, t1, i, None, False)
                val, row, enable = record(k, t2, i, 25*(i//25), True)
                ends.append((no, (val+LATE, row, enable)))
            for model in ("One", "Wait", "Late"):
                total, creates, actions = first, 0, {h: a}
                installed = [h] if install else []
                for k, w, (no, yes) in zip(words, weights, ends):
                    make = model == "Late" or (model == "Wait" and yes[0]//P < no[0]//P)
                    v, actions[k], enable = yes if make else no
                    total += w*v
                    creates += w*make
                    if enable:
                        installed.append(k)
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
                _, actions[k], enable = record(k, t, x, y, False)
                if enable:
                    installed.append(k)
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
    options = (False, True) if mode in ("outside", "consumes") else (False,)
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
    menus, values, policies, contracts = {}, {}, {}, {}
    for mode in (*RULES, "reserved"):
        menus[mode], values[mode] = solve(mode, policies)
    for rule in RULES:
        contracts[rule] = {}
        for m in (*menus[rule], "Commit"):
            candidates = []
            for mode in (rule, "reserved"):
                for date in (("One", "Early", "Late") if m == "Commit" else (m,)):
                    cost, *counts = values[mode][date]
                    # Three common slot periods and search cancel.
                    extra = (3*PERIOD if mode == "reserved" else 0)
                    if date == "Resident":
                        extra += 3*(SCALE//32)
                    candidates.append(((cost+4096*extra, *counts), [mode, date]))
            contracts[rule][m] = best(candidates)[1]
    files = ["PROTOCOL.md", "inputs.sha256", "fit.py", SOURCE, "../256-synthetic/fit.py"]
    return {"inputs": {name: digest(name) for name in files},
            "menus": menus, "policies": policies, "choices": contracts}


if __name__ == "__main__":
    print(json.dumps(seal(), sort_keys=True, separators=(",", ":")))
