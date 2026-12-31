"""Two executable example decoders. Scores in hundredths, levels in fifths."""
from itertools import product

LEVELS = (-5, -3, -1, 1, 3, 5)
CORE = {(a, b) for a, b in product(LEVELS, repeat=2)
        if max(abs(a), abs(b)) < 5 or abs(a*b) == 25}
TABLE = {s: sorted(CORE | {(a, b) for a, b in product(LEVELS, repeat=2)
                         if a*b == 15*s}) for s in (-1, 1)}


def signals(a, b):
    assert a in LEVELS and b in LEVELS
    return (1 if a*b > 0 else -1), (abs(a) >= 3 and abs(b) >= 3)


def table(i, product_sign, limit):
    assert 1 <= i <= 99 and product_sign in (-1, 1)
    if abs(i-50) <= limit:
        return product_sign
    return 1 if i > 50 else -1


def entry(s, third, bits):
    assert third in LEVELS and bits in range(4)
    return TABLE[s][4*LEVELS.index(third)+bits]


def gate(i, product_sign, third, bits):
    return entry(table(i, product_sign, 13), third, bits)


def flag(i, product_sign, strong, third, bits):
    return entry(table(i, product_sign, 19 if strong else 9), third, bits)
