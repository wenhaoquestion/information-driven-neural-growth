"""Enumerate first-customer tables and all demand paths for the protocol check."""
from fractions import Fraction as F
from itertools import product

pay = (0, 8, 9)
draws = (0, 0, 1, 2)
paths = list(product(draws, repeat=2))
# Last customer takes as many positive units as possible.
scores = {
    rule: F(sum(pay[rule[x]] + pay[min(y, 2-rule[x])] for x, y in paths), len(paths))
    for rule in product(range(1), range(2), range(3))
}
reserved = F(sum(pay[min(x, 1)] + pay[min(y, 1)] for x, y in paths), len(paths))
best = max(scores.values())
winners = [r for r in scores if scores[r] == best]
assert winners == [(0, 1, 1)] and best == F(65, 8) and reserved == 8
print("shared", best, "first allocations", winners, "separate", reserved)
