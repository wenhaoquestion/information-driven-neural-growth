"""Direct integer grid check for the public conflicting-vote example."""
from fractions import Fraction
from itertools import product


def objective(a, b, u, v):
    predictions = (2*a*u, 2*b*u, 2*a*v, 2*b*v)
    return sum((x-y)**2 for x, y in zip(predictions, (25, 7, 7, 25)))


if __name__ == "__main__":
    rows = [(objective(*t), t) for t in product(range(5), repeat=4) if max(t[:2]) == 4]
    value = min(rows)[0]
    solutions = [t for cost, t in rows if cost == value]
    print(len(rows), Fraction(value, 1024), "minimizers in quarters", solutions)
    assert len(rows) == 225 and value == 324 and solutions == [(4, 4, 2, 2)]
