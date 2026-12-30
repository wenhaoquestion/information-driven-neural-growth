"""Directed Bellman bounds for closed prior intervals. No policy replay."""
from fractions import Fraction
from functools import cache
from pathlib import Path

import numpy as np

G = 1 << 16
Q = G*G
SCALE = G*Q
A = np.arange(G+1, dtype=np.int64)
B = G-A
ZERO = np.zeros_like(A)
X = ((14, 8), (2, 8))
Z = ((8, 14), (8, 2))
PAIR = ((8, 8), (7, 1), (1, 7))


@cache
def transition(l, r):
    """Posterior floor, ceiling and nearest index, and interpolation weights."""
    m = l*A+r*B
    j, rem = np.divmod(G*l*A, m)
    return j, j+(rem > 0), j+(2*rem > m), m-rem, rem


@cache
def stage(side, audit):
    # A choice is one live input with a match/miss audit rule, or a live pair.
    u = ZERO if side == "Z" else A
    v = ZERO if side == "X" else B
    if side == "pair":
        events, cost_i, cost_s = PAIR, 16, 16
    else:
        match = ((7, 7), (7, 1)) if audit & 1 else X[:1]
        miss = ((1, 1), (1, 7)) if audit & 2 else X[1:]
        events = match+miss
        cost_i = 14*bool(audit & 1)+2*bool(audit & 2)
        cost_s = 8*bool(audit & 1)+8*bool(audit & 2)
        if side == "Z":
            events = tuple((r, l) for l, r in events)
            cost_i, cost_s = cost_s, cost_i
    assert tuple(map(sum, zip(*events))) == (16, 16)
    fi, fs = (cost*5*Q//512 for cost in (cost_i, cost_s))
    energy = u*u+v*v
    low = Q-(9*energy+15)//16+(A*fi+B*fs)//G
    high_i = Q+(9*(energy-2*u*G)+15)//16+fi
    high_s = Q+(9*(energy-2*v*G)+15)//16+fs
    return events, low, high_i, high_s


def action(previous, side, audit=0):
    low, cost_i, cost_s = previous
    events, err, err_i, err_s = stage(side, audit)
    lower, upper_i, upper_s = ZERO.copy(), ZERO.copy(), ZERO.copy()
    for l, r in events:
        j, k, near, left, right = transition(l, r)
        lower += low[j]*left+low[k]*right
        upper_i += l*cost_i[near]
        upper_s += r*cost_s[near]
    return (err+lower//(16*G), err_i+(upper_i+15)//16, err_s+(upper_s+15)//16)


def upper(v):
    return A*v[1]+B*v[2]


def best(*choices):
    v = choices[0]
    for w in choices[1:]:
        take = upper(w) < upper(v)
        v = (np.minimum(v[0], w[0]), np.where(take, w[1], v[1]), np.where(take, w[2], v[2]))
    assert np.all(v[0]*G <= upper(v))
    return v


def single(v):
    return best(action(v, "X"), action(v, "Z"))


def pay(v):
    return tuple(x+Q//2 for x in v)


def difference(v, w):
    """Upper bound on v-w throughout each cell, in units 1/(G*Q)."""
    gap = upper(v)-G*w[0]
    slope = v[1]-v[2]
    delta = G*np.diff(w[0])
    from_left = np.maximum(gap[:-1], gap[:-1]+slope[:-1]-delta)
    return np.minimum(from_left, np.maximum(gap[1:], gap[1:]-slope[1:]+delta))


def inherits(strict, events):
    # At least one event maps the entire cell into certified strict cells.
    holes = np.r_[0, np.cumsum(~strict)]
    result = np.zeros(G, dtype=bool)
    for l, r in events:
        floor, ceil, *_ = transition(l, r)
        result |= holes[floor[:-1]] == holes[ceil[1:]]
    return result


def runs(label, mask, bound=None):
    region = mask[G//2:]
    changes = np.flatnonzero(np.diff(np.r_[False, region, False]))+G//2
    for left, right in changes.reshape(-1, 2):
        extra = "" if bound is None else f", gap <= {max(0, int(max(bound[left:right])))}"
        print(f"{label} [{left}, {right}]{extra}")


def crossing(label, buy, other, left, right, h=256):
    """Strict signs off the bracket, strict secant ordering inside it."""
    assert difference(buy, other)[G//2:left].max() < 0
    assert difference(other, buy)[right:].max() < 0
    # For concave functions bound every inner slope by outer secants.
    f = G*buy[0][right+h]-upper(buy)[right]
    g = upper(other)[left]-G*other[0][left-h]
    assert f > g
    print(f"{label} unique crossing in ({left}, {right}), "
          f"inner slope difference >= {f-g}/{Q*h}")


def check_samples(values):
    rows = (Path(__file__).resolve().parent/"results.txt").read_text().splitlines()
    checked = 0
    for line in rows[1:]:
        if "|" not in line:
            continue
        p, name, *_, bill = line.split(" | ")
        j = Fraction(p)*G
        assert j.denominator == 1
        v = values[name]
        i = int(j)
        lo = Fraction(int(v[0][i]), Q)
        hi = Fraction(int(upper(v)[i]), SCALE)
        assert lo-Fraction(1, 10**11) <= Fraction(bill) <= hi+Fraction(1, 10**11)
        checked += 1
    assert checked == 66
    print("Replayed bills inside bounds allowing for display rounding", checked)


def main():
    if not __debug__:
        raise RuntimeError("enable assertions")
    never = live = adaptive = select = (ZERO, ZERO, ZERO)
    strict = np.zeros(G, dtype=bool)
    delay_margin = SCALE
    for n in range(1, 65):
        nx, nz = action(never, "X"), action(never, "Z")
        never = best(nx, nz)
        pending = single(live)
        live = best(pending, action(live, "pair"))
        buy, delayed = pay(live), pay(pending)
        # Tests for the high-odds argument in PROOF.md.
        if n <= 25:
            assert difference(never, buy).max() < 0
        if n == 26:
            buy26, never26 = buy, never
        if n >= 27:
            assert difference(never, buy)[2*G//3:].max() < 0
            assert difference(nx, nz)[2*G//3:].max() < 0
        # If D1 is never worth ordering, induction gives Adaptive1 = Never.
        margin = -int(difference(never, delayed).max())
        assert margin > 0
        delay_margin = min(delay_margin, margin)
        wait = single(adaptive)
        adaptive = best(wait, buy)
        select = best(*(action(select, side, mask) for side in ("X", "Z") for mask in range(4)))
        # Adaptive0 <= Never. Strict if every possibly optimal first choice
        # for Never has positive probability of a strictly cheaper child.
        can_x = inherits(strict, X) | (difference(nz, nx) < 0)
        can_z = inherits(strict, Z) | (difference(nx, nz) < 0)
        strict = (difference(adaptive, never) < 0) | (can_x & can_z)

        if n >= 44:
            assert strict[1:G-1].all()

    select = pay(select)
    print("Index denominator", G, "and bill unit denominator", SCALE)
    print("D1 order premium over Never, n=1..64, all p, at least", delay_margin)
    print("D1 timing saving exactly zero")
    audit_margin = -int(difference(never, select).max())
    assert audit_margin > 0
    print("Select premium over Never, n=64, all p, at least", audit_margin)
    check_samples(dict(Never=never, Live=buy, Order1=delayed, Adaptive0=adaptive,
                       Adaptive1=never, Select=select))

    immediate = difference(buy, never)
    skip = difference(never, buy)
    runs("D0 fixed immediate strictly cheaper", immediate < 0)
    runs("D0 fixed never strictly cheaper", skip < 0)
    runs("D0 fixed unresolved", (immediate >= 0) & (skip >= 0), np.maximum(immediate, skip))
    crossing("D0 fixed", buy, never, 37195, 37205)
    crossing("D0 buy versus wait", buy, wait, 36463, 36474)
    assert difference(wait, never)[36463:36474].max() < 0
    equal = difference(buy, wait) < 0
    gain = strict & (difference(wait, buy) < 0)
    assert not (gain & equal).any()
    high = np.minimum(difference(never, adaptive), difference(buy, adaptive))
    low = G*np.minimum(never[0], buy[0])-upper(adaptive)
    assert high.min() >= 0
    j = G//2 + int(np.argmax(low[G//2:]))
    runs("D0 timing tie by immediate", equal)
    runs("D0 strict timing gain", gain)
    assert gain[36474:G-1].all()
    print("D0 timing bracket gap at most", high[36463:36474].max())
    print("D0 maximum timing saving at least", low[j], "at index", j,
          "and at most", high[G//2:].max())

    print("High-odds checks")
    print("N beats immediate for n <= 25 globally, and for n >= 27 at odds >= 2")
    print("Never strictly prefers X first at odds >= 2 for n >= 27")
    print("Adaptive0 beats N for n >= 44 on [1, 65535] in grid units")
    crossing("D0 immediate versus N at n=26", buy26, never26, 32941, 32942, 64)
    print("n=26 fair immediate advantage at least", -difference(buy26, never26)[G//2])
    limit = (G-1)*4**20
    print("D0 strict extension through odds", limit)
    print("D0 unclassified tail odds between", limit, "and", 4**38//2,
          "with saving at most", Fraction(72, 1+limit))
    print("D0 last possible purchase band centered at odds", 4**38)


if __name__ == "__main__":
    main()
