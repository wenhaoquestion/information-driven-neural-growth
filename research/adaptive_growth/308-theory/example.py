"""Exact finite check for the separate uniform-symbol example."""
from fractions import Fraction as Q
from itertools import product

if not __debug__:
    raise RuntimeError("Enable assertions")

target = (Q(5, 9), Q(1, 3), Q(1, 9))
assignments = list(product(range(3), repeat=4))


def bound(index):
    return min(Q(index.count(j), 4)/p for j, p in enumerate(target))


best = max(map(bound, assignments))
assignment = next(ix for ix in assignments if bound(ix) == best)
rates = [4*best*target[j]/assignment.count(j) for j in assignment]
assert all(0 <= x <= 1 for x in rates)
assert sum(rates) == 4*best
for j in range(3):
    mass = sum(p for i, p in zip(assignment, rates) if i == j)/4
    assert mass == target[j]*best
print("Assignments checked", len(assignments))
print("Largest purchase probability", best)
print("Choices", *("ABC"[i] for i in assignment))
print("Purchase probabilities", *rates)
