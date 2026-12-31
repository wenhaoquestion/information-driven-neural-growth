"""Published path and conditional fee hurdle, from independent raw draws."""
from fractions import Fraction
from itertools import product
from math import prod


def diagnostic():
    count = [0, 0]
    for h, prior in enumerate((9, 7)):
        for a, b, c, u, v, w, f, g, k in product((-1, 1), repeat=9):
            first = a, b
            other = c, u
            second = v, w
            if a != first[h]*f or (c != u and u == other[h]*g):
                continue
            count[v != second[h]*k] += prior*prod(7 if x == 1 else 1 for x in (f, g, k))
    prob = Fraction(count[1], 16*2**6*8**3)
    assert Fraction(sum(count), 16*2**6*8**3) == Fraction(1197, 2048)
    assert prob == Fraction(1953, 16384)
    print("event probability", prob, "conditional break-even saving", Fraction(1, 125)/prob)


if __name__ == "__main__":
    diagnostic()
