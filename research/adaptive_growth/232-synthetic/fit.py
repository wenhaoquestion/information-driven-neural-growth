"""Freeze a contingent policy for every pilot history. No test draws here."""
from functools import cache
from hashlib import sha256
from itertools import product
import json
from math import prod
from pathlib import Path

SIGNS = "+-"
PAIRS = tuple(map("".join, product(SIGNS, repeat=2)))
UNITS = tuple(product((1, -1), range(5), range(5)))
START = ((1, 2, 2),)
TICK, WRITE = 8192, 32  # price denominator, cost in ticks per change
PRICES = {"main": (256, 128), "free": (0, 0), "fee": (0, 128), "high": (256, 1024)}


@cache
def posterior(h):
    """Mass and predictive positive vote numerators, on a common measure."""
    weights = [8 ** (4 - len(h)) * prod(7 if a == b else 1 for a, b in zip(h, d * 2))
               for d in PAIRS]
    return (sum(weights), *(sum(w * (7 if d[j] == "+" else 1)
                                for w, d in zip(weights, PAIRS)) for j in range(2)))


@cache
def outputs(state):
    # z = (A+, A-, B+, B-) gives all predictions in quarters per unit |x|.
    choices = []
    for mask in range(4 ** len(state)):
        z = [0] * 4
        for i, (sign, a, b) in enumerate(state):
            for j, weight in enumerate((a, b)):
                if mask & (1 << (2 * i + j)):
                    z[2 * j + (sign < 0)] += weight
        choices.append((tuple(z), mask))
    return choices


@cache
def masked(h, state):
    w, p, q = posterior(h)
    # E[x^2] = 5/4, two input signs, weight denominator 4 and four predictions.
    return min((80 * (w * (a*a + b*b + c*c + d*d + 32)
                      - a*p - b*(8*w-p) - c*q - d*(8*w-q)), mask, (a, b, c, d))
               for (a, b, c, d), mask in outputs(state))


def writes(state, first):
    yield 0, state
    for i in range(first, len(state)):
        for unit in UNITS:
            if unit != state[i]:
                yield i + 1, state[:i] + (unit,) + state[i+1:]


def actions(h, initial, split, first=0):
    state = initial + ((initial[0][0], 0, 0),) if split else initial
    w = posterior(h)[0]
    for slot, new in writes(state, first):
        risk, mask, z = masked(h, new)
        count = w if slot else 0
        # Value excludes storage, split fee and the common search charge.
        yield (risk + WRITE * count, w * split, count), (split, slot, new, mask, z)


@cache
def terminal(h, state, split, first):
    # All choices inside this minimum have the same storage and split costs.
    return min(actions(h, state, split, first), key=lambda item: item[0])


def charge(value, width, s, f):
    cost, splits, changes = value
    return cost + s * width + f * splits, splits, changes


def add(values):
    return tuple(map(sum, zip(*values)))


def solve_branch(h, initial, mode, s, f):
    """First decision and four optimal continuations, using only the prefix h."""
    def permitted(t, width):
        if width == 2:
            return (False,)
        return (False, True) if mode == "Split" else (mode == str(t),)

    def continuations(k, state, first):
        for split in permitted(2, len(state)):
            v, a = terminal(k, state, split, first)
            yield charge(v, posterior(k)[0] * len(a[2]), s, f), a

    def plans():
        for now in permitted(1, len(initial)):
            for v, a in actions(h, initial, now):
                _, slot, state, _, _ = a
                first = 1 if mode == "Ordered" and slot == 2 else 0
                decisions = {h: a}
                costs = [charge(v, posterior(h)[0] * (len(initial) + len(state)), s, f)]
                for pair in PAIRS:
                    k = h + pair
                    val, decisions[k] = min(continuations(k, state, first), key=lambda x: x[0])
                    costs.append(val)
                yield add(costs), decisions

    return min(plans(), key=lambda x: x[0])


def solve(mode, s, f):
    def candidates():
        starts = [START + (u,) for u in UNITS] if mode in ("Resident", "Ordered") else [START]
        for initial in starts:
            values = []
            decisions = {}
            for h in PAIRS:
                v, table = solve_branch(h, initial, mode, s, f)
                values.append(v)
                decisions.update(table)
            yield add(values), {"initial": initial, "actions": decisions}
    return min(candidates(), key=lambda x: x[0])


def copy_policy(policy):
    initial = START + ((1, 0, 0),)
    table = {}
    for h, (_, slot, units, mask, z) in policy["actions"].items():
        prev = initial if len(h) == 2 else table[h[:2]][2]
        state = list(prev)
        if slot:
            state[slot-1] = units[slot-1]
        # A still empty spare may have a different sign from the new clone.
        state = tuple(state)
        if len(units) == 1 or state[1] != units[1]:
            mask &= 3
        assert (z, mask) in outputs(state)
        table[h] = (False, slot if state != prev else 0, state, mask, z)
    return {"initial": initial, "actions": table}


def freeze():
    policies, panels = {}, {}

    def key(policy):
        digest = sha256(json.dumps(policy, sort_keys=True).encode()).hexdigest()
        policies[digest] = policy
        return digest

    # Constant-width and fixed-date decisions are invariant to s and f.
    fixed = {mode: solve(mode, 0, 0)[1] for mode in ("One", "Resident", "Ordered", "1", "2")}
    for name, (s, f) in PRICES.items():
        split = solve("Split", s, f)[1]
        table = dict(fixed, Split=split, Copy=copy_policy(split))
        panels[name] = {"prices": (s, f), "policies": {m: key(p) for m, p in table.items()}}
    files = ["PROTOCOL.md", "inputs.sha256", "fit.py"]
    return {"inputs": {f: sha256(Path(f).read_bytes()).hexdigest() for f in files},
            "panels": panels, "policies": policies}


if __name__ == "__main__":
    print(json.dumps(freeze(), sort_keys=True, separators=(",", ":")))
