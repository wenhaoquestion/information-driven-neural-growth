"""Enumerate every pair of responses for the public protocol example."""
from fractions import Fraction as F
from itertools import product

# Coefficients in hundredths.
responses = ("off", "ordinary", "substitute", "sum")


def bill(a, b):
    errors = 0
    for option, weight, target in ((a, 75, 14), (b, 50, 50)):
        x = weight if option & 1 else 0
        y = weight if option & 2 else 0
        errors += (x-target)**2 + (y-100+target)**2
    return F(5*errors, 32*100**2) + F((a >> 1)+(b >> 1), 64)


if __name__ == "__main__":
    for n in (2, 3, 4):
        table = {(a, b): bill(a, b) for a, b in product(range(n), repeat=2)}
        value = min(table.values())
        print(n, value, [(responses[a], responses[b]) for (a, b), v in table.items() if v == value])
