"""A separate likelihood calculation from raw signs, masking before encoding."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import product

START = 256*32**2
RAW = tuple(product((-1, 1), repeat=3))


@cache
def records(read):
    masses = defaultdict(lambda: [0, 0])
    for x, z, y in RAW:
        visible = (0 if read == "Z" else x, 0 if read == "X" else z, y)
        for h, sign in enumerate((x, z)):
            masses[visible][h] += 7 if y == sign else 1
    assert [sum(col) for col in zip(*masses.values())] == [32, 32]
    return dict(masses)


def symbol(code, record):
    x, z, y = record
    if code == "-":
        return "-"
    if code == "0":
        return "0"
    if code == "M":
        assert bool(x) != bool(z)
        return str(int(x+z == y))
    assert x and z
    return str(int({"E": x == z, "X": x != z and x == y,
                    "Z": x != z and z == y}[code]))


def first(law, policy):
    # Sum over BOTH hidden indices even when only a single bit arrives.
    seen = [defaultdict(lambda: [0, 0]) for _ in policy]
    joint, error = Counter(), 0
    raw = [records(p[1]) for p in policy]
    for i, j in product(range(2), repeat=2):
        weight = (9, 7)[i]*((9, 7)[j] if law == "independent" else 16*(i == j))
        if not weight:
            continue
        for a, b in product(*raw):
            mass = weight*raw[0][a][i]*raw[1][b][j]
            fa, fb = symbol(policy[0][2], a), symbol(policy[1][2], b)
            joint[fa+fb] += mass
            seen[0][a, fb][i] += mass
            seen[1][b, fa][j] += mass
            for x, z, y in (a, b):
                error += mass*(64*y-27*x-21*z)**2
    assert joint.total() == START
    for side in range(2):
        other = 1-side
        for (r, incoming), (left, right) in seen[side].items():
            odds = F(9, 7)*F(*raw[side][r])
            if law == "common":
                channel = [v for u, v in raw[other].items()
                           if symbol(policy[other][2], u) == incoming]
                odds *= F(*map(sum, zip(*channel)))
            assert F(left, right) == odds
    return joint, seen, F(error, 64**2*START)


@cache
def weights(s, i, j):
    odds = F(9, 7)*F(3, 5)**s*F(7)**i*F(4)**j
    return odds.numerator, odds.denominator


def posterior_map(states):
    lookup = {F(*weights(s, i, j)): (s, i, j) for s in (-1, 0, 1) for i, j in states}
    assert len(lookup) == 3*len(states)
    return lookup


@cache
def increments(read):
    moves = {F(7)**i*F(4)**j: (i, j) for i, j in product(range(-1, 2), repeat=2)}
    groups = defaultdict(lambda: [0, 0])
    for x, z in records(read).values():
        pair = groups[moves[F(x, z)]]
        pair[0] += x
        pair[1] += z
    return tuple((i, j, x, z) for (i, j), (x, z) in groups.items())


@cache
def error_fraction(s, i, j, read):
    a, b = weights(s, i, j)
    m = a+b
    num = sum((a*l+b*r)*(4*m*y-3*(a*x+b*z))**2
              for (x, z, y), (l, r) in records(read).items())
    return num, 32*m*(4*m)**2
