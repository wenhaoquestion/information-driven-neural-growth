"""Uniform post-promotion tail bound for the two-bit noisy AND example."""
from itertools import product
import math


def sigmoid(g):
    return 1 / (1 + math.exp(-g))


bits = list(product((0, 1), repeat=2))
grid = range(-2, 3)
truth = [sigmoid(2 if x and z else -2) for x, z in bits]

# A constant table occurs in both collections of one-bit experts. Combine
# equal tables before applying the posterior-weight Cauchy-Schwarz bound.
parent_tables = {
    tuple(pair[row[j]] for row in bits)
    for j in (0, 1)
    for pair in product(grid, repeat=2)
}
assert len(parent_tables) == 45
affinities = []
for table in sorted(parent_tables):
    expert = [sigmoid(g) for g in table]
    per_cell = [math.sqrt(p*q) + math.sqrt((1-p)*(1-q)) for p, q in zip(truth, expert)]
    affinities.append(math.fsum(per_cell) / len(bits))

# The true predictor's sufficient child-branch mass holds for either winner.
homogeneous_mass = 1 / (4 * 5)
interacting_mass = 1 / (4 * 25)
branch_mass = homogeneous_mass * interacting_mass / 4


def failure_bound(n):
    return min(1.0, math.sqrt(math.fsum(a**(2*n) for a in affinities) / branch_mass))


if __name__ == "__main__":
    deadline = next(n for n in range(1000) if failure_bound(n) <= 0.05)
    print(f"Unique one-step tables: {len(parent_tables)}")
    print(f"Largest single-row affinity: {max(affinities):.12f}")
    print(f"Guaranteed child-branch mass: {branch_mass:.9f}")
    for n in (deadline - 1, deadline):
        print(f"Future visits {n}: upper bound on P(local loss >= fixed loss) = {failure_bound(n):.10f}")
    assert deadline == 167
