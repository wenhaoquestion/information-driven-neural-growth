"""Path enumeration for the separate inventory diagnostic."""
from collections import Counter
from fractions import Fraction as F

left = Counter()
failures = paid = 0
for stock in (0, 1, 1, 2, 2, 2, 3, 3):
    for attempt in range(3):
        if not stock:
            failures += 1
            break
        stock -= 1
        paid += 1
        if attempt == 1:
            left[stock] += 1

posterior = [F(left[k], left.total()) for k in (0, 1)]
assert posterior == [F(3, 5), F(2, 5)]
assert F(failures, 8) == F(3, 4) and F(paid, 24) == F(7, 12)
print("remaining 0 or 1", *posterior, "denied", F(failures, 8), "charge", F(paid, 24))
