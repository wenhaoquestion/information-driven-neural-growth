"""Independent action enumeration on an integer grid. No files except public pins."""
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path
import re

LEVELS = (-100, -60, -20, 20, 60, 100)
PAIRS = list(product(LEVELS, repeat=2))


def table(orientation):
    # List in slot-value order, then bit pattern 00 through 11.
    keep = [(a, b) for a, b in PAIRS if (abs(a) == 100) == (abs(b) == 100)
            or a*b == 6000*orientation]
    assert len(keep) == 24
    return keep


def message(T, a, b):
    return T[4*LEVELS.index(a)+b]


def sq(u, v, pair):
    x, y = pair
    return (x-u)**2+(y-v)**2


def nearest(x):
    return min(LEVELS, key=lambda z: (abs(x-z), abs(z), -z))


def exact(u, v, T):
    pair = nearest(u), nearest(v)
    i = min(range(len(T)), key=lambda j: (sq(u, v, T[j]), T[j] != pair, T[j], j))
    stored = message(T, LEVELS[i//4], i % 4)
    assert T[i] == stored
    return sq(u, v, stored)-sq(u, v, pair), stored


def earlier():
    signed = {(a, b) for a, b in PAIRS if abs(a) == abs(b) or 60 in (abs(a), abs(b))}
    def risk(choices):
        return Q(min(sq(200, 0, z) for z in choices), 20000)
    route, fresh = risk(signed), risk(PAIRS)
    assert (route, fresh) == (Q(68, 100), Q(52, 100))
    assert route+Q(1, 1000)-fresh == Q(161, 1000)
    assert route+Q(1, 1000) < fresh+Q(201, 1000)


def main():
    pins = re.findall(r'\]\((\.\./[^)]+)\) \| ([a-f0-9]{64})', Path('PROTOCOL.md').read_text())
    assert len(pins) == 4
    for name, digest in pins:
        assert sha256(Path(name).read_bytes()).hexdigest() == digest
    earlier()
    assert [nearest(t) for t in [-80, -40, 0, 40, 80]] == [-60, -20, 20, 20, 60]
    grid = sorted(set(range(-200, 201, 5)) |
                  {s*(t+i) for t in (0, 5, 20, 35, 40, 60, 80, 130)
                   for i in (-1, 1) for s in (-1, 1)})
    ties, buys = 0, 0
    for side in (-1, 1):
        T = table(side)
        for x, y in product(grid, repeat=2):
            diff, pair = exact(x, y, T)
            assert sq(x, y, pair) == min(sq(x, y, z) for z in T)
            b, f = max(abs(x), abs(y)), min(abs(x), abs(y))
            if side*x*y < 0:
                f = -f
            excess = min(80*(b-130), 160*(f+35), 160*(-5-f))
            assert max(0, diff-4000) == max(0, excess)
            assert (diff == 4000) == (excess == 0)
            if diff == 0 and (nearest(x), nearest(y)) in T:
                assert pair == (nearest(x), nearest(y))
            ties += diff == 4000
            buys += diff > 4000
    print('Pins and earlier 0.161 pass. Cases, ties, purchases:', 2*len(grid)**2, ties, buys)


if __name__ == '__main__':
    main()
