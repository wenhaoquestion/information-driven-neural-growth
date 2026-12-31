"""Enumerate the public diagnostic in thirty-seconds."""
from fractions import Fraction as F
from itertools import product


def bill(pred, changed):
    e = sum((x-y)**2 for x, y in zip(pred, (25, 7, 7, 25)))
    return F(5*e, 32**3) + F(changed, 256)


if __name__ == "__main__":
    costs = {"keep": bill((16, 0, 16, 0), 0), "flip A": bill((0, 16, 16, 0), 1),
             "flip B": bill((16, 0, 0, 16), 1)}
    costs["write"] = min(bill((2*a*u, 2*b*u, 2*a*v, 2*b*v), 1)
                         for a, b, u, v in product(range(5), repeat=4)
                         if max(a, b) == 4 and (a, b, u, v) != (4, 0, 2, 2))
    for name, cost in costs.items():
        print(name, cost)
    assert list(costs.values()) == [F(i, 8192) for i in (1045, 1797, 357, 437)]
