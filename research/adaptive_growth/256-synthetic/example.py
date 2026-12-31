"""Enumerate 225 tuples and all four sign settings on the public example."""
from fractions import Fraction as F
from itertools import product

if __name__ == "__main__":
    results = []
    for a, b, u, v in product(range(5), repeat=4):
        if max(a, b) != 4:
            continue
        for i, j in product((0, 1), repeat=2):
            c, d = (a, b) if not i else (b, a)
            x, y = (a, b) if not j else (b, a)
            e = (2*c*u-25)**2 + (2*d*u-7)**2 + (2*x*v-7)**2 + (2*y*v-25)**2
            results.append((F(5*e, 32**3) + F(i+j, 256), (a, b, u, v, i, j)))
    best = min(results)[0]
    winners = [t for cost, t in results if cost == best]
    print(len(results), best, "quarter tuples and reflection bits", winners)
    assert len(results) == 900 and best == F(37, 8192) and (4, 1, 3, 3, 0, 1) in winners
