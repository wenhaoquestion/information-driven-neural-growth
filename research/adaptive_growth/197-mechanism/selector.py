"""Exact compression of the exhibited Pair decoder. All levels in fifths."""
import csv
from itertools import product
from pathlib import Path

LEVEL = (-5, -3, -1, 1, 3, 5)
# Largest |100p - 50| for accepting a contrary product sign.
CUT = {(1, 1): 5, (1, 3): 9, (1, 5): 7,
       (3, 3): 19, (3, 5): 22, (5, 5): 34}
TABLE = {s: [(a, b) for a, b in product(LEVEL, repeat=2)
             if max(abs(a), abs(b)) < 5 or abs(a*b) == 25 or a*b == 15*s]
         for s in (-1, 1)}


def select(i, a, b):
    assert i in range(1, 100) and a in LEVEL and b in LEVEL
    if abs(i-50) <= CUT[tuple(sorted((abs(a), abs(b))))]:
        return 1 if a*b > 0 else -1
    return 1 if i > 50 else -1


def decode(i, a, b, third, bits):
    assert third in LEVEL and bits in range(4)
    return TABLE[select(i, a, b)][4*LEVEL.index(third)+bits]


def test():
    with open('fixed.csv') as f:
        stored = {(int(r['score']), int(r['code'])): int(r['table'])
                  for r in csv.DictReader(f) if r['kind'] == 'Pair'}
    assert len(stored) == 600
    codes = [(a, b) for a in (1, 3, 5) for b in range(-a, a+1, 2)]
    import runpy
    original = runpy.run_path(str(Path(__file__).resolve().parent.parent/'185-mechanism'/'circuit.py'))
    checks = 0
    for i, a, b in product(range(1, 100), LEVEL, LEVEL):
        flip = -1 if i < 50 else 1
        m, n = sorted([abs(a), abs(b)])
        k = codes.index((n, m if a*b*flip > 0 else -m))
        wanted = flip*stored[max(i, 100-i), k]
        assert select(i, a, b) == wanted
        for z, bits in product(LEVEL, range(4)):
            assert decode(i, a, b, z, bits) == original['decode'](1, wanted, z, bits)
            checks += 1
    print('Pair decoder matches at', checks, 'addresses including all 24 messages')


if __name__ == '__main__':
    import linked  # Set the pinned import path for the old decoder.
    test()
