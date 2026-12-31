"""Check the ten-percent obstruction from the CSV alone."""
import csv
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")
signs = (-1, 0, 1)
pairs = list(product(signs, repeat=2))
report = [defaultdict(Q), defaultdict(Q)]
clean = [defaultdict(Q), defaultdict(Q)]
marg = defaultdict(Q)
status = defaultdict(Q)
seen = set()
with Path(__file__).with_name("witness.csv").open() as f:
    rows = csv.reader(f)
    assert next(rows) == "r clean1 clean2 delivered1 delivered2 warning audit probability".split()
    for *args, mass in rows:
        key = tuple(map(int, args))
        assert key not in seen
        seen.add(key)
        r, x, y, i, j, warning, audit = key
        assert (x, y) in pairs and (i, j) in pairs
        assert all(k in (0, 1) for k in (r, warning, audit))
        p = Q(mass)
        assert p > 0
        s = int((x, y) != (i, j))
        clean[r][x, y] += p
        report[r][i, j, warning, audit] += p
        marg[r, 0, i] += p
        marg[r, 1, j] += p
        status[r, s, "total"] += p
        status[r, s, "warning"] += p*warning
        status[r, s, "error"] += p*(s != audit)


def vote(v, source):
    return Q(8 if not v else (7 if v == source else 1), 16)


for r in (0, 1):
    for x, y in pairs:
        # Independent fair sources at 0. One common fair source at 1.
        prob = sum(vote(x, a)*vote(y, b)*Q(1+r*a*b, 4)
                   for a, b in product((-1, 1), repeat=2))
        assert clean[r][x, y] == prob
    assert sum(report[r].values()) == 1
    for k, v in product((0, 1), signs):
        assert marg[r, k, v] == Q(1, 4 if v else 2)
    for s, count, warning in ((0, Q(15, 16), Q(1, 8)), (1, Q(1, 16), Q(3, 4))):
        assert status[r, s, "total"] == count
        assert status[r, s, "warning"] == count*warning
        assert status[r, s, "error"] == count/10
assert len(report[0]) == 36 and report[0] == report[1]
print("Exact 10% witness passes. All 36 paid report probabilities agree.")
