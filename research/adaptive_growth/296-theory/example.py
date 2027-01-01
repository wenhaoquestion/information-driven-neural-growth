"""Enumerate the five-score public example in PROTOCOL.md."""
from fractions import Fraction as Q
from itertools import product

if not __debug__:
    raise RuntimeError("Enable assertions")

data = list(zip(range(-2, 3), (1, 4, 6, 4, 1)))


def fit(group):
    weight = sum(w for x, w in group)
    if weight == 0:
        return 0, "unused", 0
    mean = Q(sum(x*w for x, w in group), weight)
    return max((weight*(mean+mean**2), "A", mean),
               (weight*2*mean**2, "B", mean))


def evaluate(labels, k):
    plans = [fit([d for d, j in zip(data, labels) if j == i]) for i in range(k)]
    return sum(plan[0] for plan in plans)/16, plans


for k in (2, 3):
    assignments = list(product(range(k), repeat=len(data)))
    optimum = max(evaluate(x, k)[0] for x in assignments)
    best = min(x for x in assignments if evaluate(x, k)[0] == optimum)
    plans = evaluate(best, k)[1]
    print("Labels", k, "assignments", len(assignments), "return", optimum)
    for j, (_, action, mean) in enumerate(plans):
        print(" ", tuple(d[0] for d, i in zip(data, best) if i == j), action, mean)
