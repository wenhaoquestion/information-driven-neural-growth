"""Check the published arithmetic diagnostic in units of 10^-15."""
from fractions import Fraction as F

a, b = 7926756432, 3964339508
unit = 10**15
tie = F(a-b, (189-93)*unit)
assert F(a, unit)-189*tie == F(b, unit)-93*tie
print("tie", tie)
net = [F(g-42*10**6*n, unit) for g, n in ((a, 189), (b, 93))]
assert net[0] < 0 < net[1]
print("net", *net)
