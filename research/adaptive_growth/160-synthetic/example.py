"""Two-request value of information by raw visible records."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product


def trial(read):
    by_record = defaultdict(lambda: [0, 0])
    for x, z, y in product((-1, 1), repeat=3):
        visible = (x, z if read == "both" else 0, y)
        for h, sign in enumerate((x, z)):
            by_record[visible][h] += 7 if y == sign else 1
    now = later = F(0)
    for (x, z, y), (a, b) in by_record.items():
        m = F(a+b, 64)
        now += m*(y-F(3, 8)*(x+z))**2
        # The last second read can save at most 9/64 < 5/32.
        later += m*(1-F(9, 16)*F(max(a, b), a+b)**2)
    return now, later


if __name__ == "__main__":
    x, y = trial("one")
    u, v = trial("both")
    print("one", x, y, "both before price", u, v)
    print("current gain", x-u, "future gain", y-v, "break-even", x-u+y-v)
