"""Reconstruct observable events and prediction errors from the raw triples."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import product

import policy as p


@cache
def events(act):
    # Weights are conditional on each world, in units of 1/32.
    seen = defaultdict(lambda: [0, 0])
    for x, z, y in product((-1, 1), repeat=3):
        key = (x if act != "Z" else 0, z if act != "X" else 0, y)
        seen[key][0] += 7 if x == y else 1
        seen[key][1] += 7 if z == y else 1
    result = []
    mass = defaultdict(lambda: [0, 0])
    for (x, z, y), (n, m) in seen.items():
        moves = [(i, j) for i, j in product(range(-1, 2), repeat=2)
                 if F(7)**i * F(4)**j == F(n, m)]
        (move,) = moves
        result.append((move, x, z, y, n, m))
        mass[move][0] += n
        mass[move][1] += m
    assert sum(v[0] for v in mass.values()) == sum(v[1] for v in mass.values()) == 32
    assert dict(mass) == {(i, j): [2*n, 2*m] for i, j, n, m in p.KERNEL[act]}
    return result


@cache
def raw_loss(s, act):
    """World-specific sums of squared residuals and their common denominator."""
    a, b = p.odds(s)
    u, v, d = p.coefficients(s, act)
    assert act != "X" or v == 0
    assert act != "Z" or u == 0
    i_loss = s_loss = 0
    for _, x, z, y, n, m in events(act):
        e = (d*y - u*x - v*z)**2
        i_loss += n*e
        s_loss += m*e
    den = 32*d*d
    risk, divisor = p.risks(s)
    assert (a*i_loss + b*s_loss)*divisor == risk[p.ACTIONS.index(act)]*(a+b)*den
    return i_loss, s_loss, den


def short(c):
    """Enumerate every observed first event and every possible next action."""
    policy = p.short_actions(c)
    result = {}
    for k, arm in enumerate(p.ARMS):
        q = {}
        for first in p.ACTIONS[:2] if arm == "One" else p.ACTIONS:
            u, v, d = p.coefficients(p.START, first)
            error = extra = F(0)
            for s, x, z, y, a, b in events(first):
                mass = F(a+b, 64)
                error += mass * F((d*y-u*x-v*z)**2, d*d)
                extra += mass * (first == "B")
                last = {}
                for act in p.ACTIONS:
                    i_loss, s_loss, den = raw_loss(s, act)
                    last[act] = F(a*i_loss + b*s_loss, den*(a+b))
                allowed = {"One": "XZ", "Always": "B"}.get(arm, p.ACTIONS)
                best = min(allowed, key=lambda j: last[j] + c*(j == "B"))
                assert policy[1, s][k] == best
                error += mass * last[best]
                extra += mass * (best == "B")
            q[first] = error, extra
        if arm == "Plan":
            assert list(q.values()) == p.short_candidates(c, arm)
        if arm == "Always":
            choice = "B"
        elif arm == "Myopic":
            choice = "B" if c < F(9, 64) else "X"
        else:
            choice = min(q, key=lambda j: q[j][0] + c*q[j][1])
        assert policy[0, p.START][k] == choice
        result[arm] = q[choice]
    return result


def verify(short_only=True):
    import json

    if not __debug__:
        raise RuntimeError("enable assertions")
    receipt = json.loads((p.ROOT/"seal.json").read_text())
    assert receipt["sources"] == p.sources()
    assert receipt["short"] == p.short_seal()
    if not short_only:
        seal, policy, roots, witnesses = p.plan()
        assert receipt["long"] == seal
        return policy, roots, witnesses


def check_two():
    verify()
    immediate = F(9, 64)
    boundary = F(17703, 112640)
    assert p.knots() == [0, F(9, 1024), F(9, 400), F(9, 121), immediate, boundary]
    for c in p.samples():
        rows = short(c)
        one, always, myopic, plan = [e+c*n for e, n in rows.values()]
        expected = F(2935, 2048) + c
        expected -= max(F(0), immediate-c)/2 + max(F(0), F(9, 1024)-c)/2
        assert one == F(22391, 14080) and always == F(1391, 1024) + 2*c
        assert plan == min(one, expected)
        assert myopic == (expected if c < immediate else one)
        assert (plan < always) == (c > F(9, 1024))
        assert (plan < myopic) == (immediate <= c < boundary)
        assert one-plan < F(1, 2)
        if c in (F(1, 32), immediate, F(5, 32), boundary):
            print(f"c={c} One={one} Always={always} Myopic={myopic} Plan={plan}"
                  f" max_fee={one-plan} first={p.short_actions(c)[0, p.START]}")
    assert boundary - F(5, 32) == F(103, 112640)
    print(f"Strict first loss recovered for {immediate} < c < {boundary}")


if __name__ == "__main__":
    check_two()
