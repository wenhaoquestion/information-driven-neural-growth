"""Seal decisions before scoring. Run with Python 3.12, no dependencies."""
import hashlib
import json
from fractions import Fraction as F
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
T = 64
SCALE = 1 << 160
FEES = (1, 5)  # units of 1/32
ARMS = ("One", "Always", "Myopic", "Plan")
START = (0, 0)
ACTIONS = "XZB"  # tie priority, B reads both signs

# (increment of exponent of 7, increment of exponent of 4, 16*P_I, 16*P_S)
KERNEL = {
    "X": ((1, -1, 14, 8), (0, -1, 2, 8)),
    "Z": ((-1, 1, 8, 14), (0, 1, 8, 2)),
    "B": ((0, 0, 8, 8), (1, 0, 7, 1), (-1, 0, 1, 7)),
}
MOVES = {(i, j) for rows in KERNEL.values() for i, j, _, _ in rows}


@cache
def odds(s):
    i, j = s
    return 7 ** max(i, 0) * 4 ** max(j, 0), 7 ** max(-i, 0) * 4 ** max(-j, 0)


def coefficients(s, act):
    """Predict (u X + v Z)/d using only visible terms."""
    a, b = odds(s)
    return (3*a if act != "Z" else 0, 3*b if act != "X" else 0, 4*(a+b))


def risks(s):
    a, b = odds(s)
    den = 16*(a+b)**2
    return (den - 9*a*a, den - 9*b*b, den - 9*(a*a+b*b)), den


def immediate(s, price):
    r, den = risks(s)
    return (F(r[0], den), F(r[1], den), F(r[2], den) + price)


def pick(q):
    return min(range(len(q)), key=q.__getitem__)


# Two requests, every nonnegative real price. Store affine intercepts and
# slopes of each candidate before minimization, so no finite grid is needed.
def branches(act):
    for i, j, x, z in KERNEL[act]:
        yield (i, j), F(x+z, 32)


def short_candidates(price, arm):
    """(intercept, slope) of each permitted first action at this price."""
    out = []
    for k, act in enumerate(ACTIONS[:2] if arm == "One" else ACTIONS):
        intercept = immediate(START, 0)[k]
        slope = int(act == "B")
        for s, prob in branches(act):
            r = immediate(s, price)
            j = 2 if arm == "Always" else pick(r[:2] if arm == "One" else r)
            intercept += prob * immediate(s, 0)[j]
            slope += prob * (j == 2)
        out.append((intercept, slope))
    return out


def short_actions(price):
    """Seal every possible last state even if a first action is declined."""
    q = [u + v*price for u, v in short_candidates(price, "Plan")]
    rules = {(0, START): "XB" + ACTIONS[pick(immediate(START, price))] + ACTIONS[pick(q)]}
    for s in sorted(MOVES):
        r = immediate(s, price)
        rules[1, s] = ACTIONS[pick(r[:2])] + "B" + ACTIONS[pick(r)]*2
    return rules


def knots():
    cuts = {F(0)}
    for s in MOVES | {START}:
        x, z, both = immediate(s, 0)
        cuts.add(min(x, z) - both)
    # On each interval between last-step kinks Plan compares two affine
    # bills (X and Z are equivalent by symmetry). Include any crossing.
    k = sorted(cuts)
    for left, right in zip(k, k[1:] + [None]):
        (u, v), (w, t), (y, z) = short_candidates(left, "Plan")
        assert (u, v) == (w, t)
        if v != z:
            c = (u-y)/(z-v)
            if left < c and (right is None or c < right):
                cuts.add(c)
    return sorted(cuts)


def samples():
    """All endpoints and a representative in each open interval."""
    k = knots()
    return sorted(set(k + [(l+r)/2 for l, r in zip(k, k[1:] + [k[-1]+2])]
                      + [F(f, 32) for f in FEES]))


def encode(h, t, s, actions):
    row = (t, *s, actions, *(coefficients(s, act) for act in actions))
    h.update((json.dumps(row, separators=(",", ":")) + "\n").encode())


def short_seal():
    h = hashlib.sha256()
    for c in samples():
        h.update(f"{c}\n".encode())
        for (t, s), acts in short_actions(c).items():
            encode(h, t, s, acts)
    return h.hexdigest()


def certified(q, symmetric, remaining):
    """Every true cost in scale units lies in [q, q + remaining)."""
    j = pick(q)
    if symmetric:
        assert q[0] == q[1]
    for k in range(len(q)):
        if j != k and not (symmetric and j < 2 and k < 2):
            if q[k] < q[j] + remaining:
                raise ArithmeticError("unresolved action ordering")
    return j


def backup(s, after, fee):
    """Lower endpoints. Round once after combining risk and continuation."""
    a, b = odds(s)
    m = a + b
    i, j = s
    risks_now, den = risks(s)
    q = []
    for risk, act in zip(risks_now, ACTIONS[:2] if fee is None else ACTIONS):
        weighted = 0
        if after:
            for di, dj, x, z in KERNEL[act]:
                weighted += (x*a + z*b) * after[i+di, j+dj]
        lower = (risk*SCALE + m*weighted) // den
        q.append(lower + (fee*(SCALE//32) if act == "B" else 0))
    return q


def plan():
    """Return a seal, policy table, root bounds and local comparison bounds."""
    layers = [{START}]
    for _ in range(1, T):
        layers.append({(i+x, j+y) for i, j in layers[-1] for x, y in MOVES})
    h = hashlib.sha256()
    policy, witnesses = {}, {}
    after = {f: {} for f in (None, *FEES)}
    for t in reversed(range(T)):
        now = {f: {} for f in after}
        for s in sorted(layers[t]):
            q = backup(s, after[None], None)
            one = certified(q, s == START, T-t)
            now[None][s] = q[one]
            actions = ACTIONS[one] + "B"
            r, den = risks(s)
            for f in FEES:
                myopic = pick((32*r[0], 32*r[1], 32*r[2] + f*den))
                q = backup(s, after[f], f)
                j = certified(q, s == START, T-t)
                now[f][s] = q[j]
                actions += ACTIONS[myopic] + ACTIONS[j]
                if j == 2 and 32*(min(r[:2])-r[2]) < f*den:
                    witnesses[f, t, s] = q
            policy[t, s] = actions  # One, Always, then Myopic and Plan per fee
            encode(h, t, s, actions)
        after = now
    seal = {"states": len(policy), "digest": h.hexdigest()}
    return seal, policy, {f: after[f][START] for f in after}, witnesses


def sources():
    return {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
            for p in ("PROTOCOL.md", "policy.py")}


if __name__ == "__main__":
    print(json.dumps({"sources": sources(), "short": short_seal(),
                      "long": plan()[0]}, sort_keys=True, indent=2))
