"""Enumerate every coin and priority order in the public diagnostic."""
from fractions import Fraction as F
from itertools import product, permutations

orders = list(permutations("ABC"))
cases = own = joint = 0
for b, c, first, second in product(range(2), range(2), orders, orders):
    applying = {"A": 1, "B": b, "C": c}
    balance = 3-sum(applying[i] for i in first)
    served = [i for i in second if i != "C"][:balance]
    cases += 1
    own += "A" in served
    joint += "A" in served and "B" in served
assert F(own, cases) == F(joint, own) == F(1, 2)
print(cases, "cases, A granted", F(own, cases), "B given A", F(joint, own))
