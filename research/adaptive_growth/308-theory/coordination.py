"""Check all deterministic pattern assignments for the proposed menus."""
import csv
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

root = Path(__file__).resolve().parent
old = root.parent/"296-theory"/"plans.csv"
assert sha256(old.read_bytes()).hexdigest() == (
    "23c79101b5ff5bd0b9bf7a854d82c033067e04088576783ea636a781922ebbfa")
previous = [Counter(), Counter()]
with old.open() as fp:
    for row in list(csv.reader(fp))[1:]:
        previous[int(row[0])][tuple(row[2:5])] += int(row[1])

mass = Counter()
with (root/"trees.csv").open() as fp:
    for row in list(csv.reader(fp))[1:]:
        mass[row[0]] += Q(int(row[1]), 10**9)
eta = Q("-.935366214")
numbers = []
for flag, names in enumerate(("ABC", "DE")):
    table = previous[flag]
    kept = sum(v for k, v in table.most_common(4))
    print("Previous warning", flag, "menus", len(table),
          "top four mass", kept, "of", sum(table.values()))
    assert len(table) > 4 and kept < sum(table.values())
    total = sum(mass[k] for k in names)
    count = 0
    fixed = 0
    peak = Q(0)
    for mapping in product(names, repeat=4):
        if set(mapping) != set(names):
            continue
        count += 1
        # For each offered menu accept at the rate needed for its mass.
        rho = [4*mass[k]/mapping.count(k) for k in mapping]
        peak = max(peak, max(rho))
        fixed += int(len(set(rho)) == 1)
        assert sum(rho)/4 == total
        for k in names:
            assert sum(r for r, h in zip(rho, mapping) if h == k)/4 == mass[k]
        for tau, w in product((Q(0), Q(".01")), (Q(".886"), Q(".887"))):
            single, dual = 0, 0
            for rate in rho:
                buy = tau*rate
                assert 0 <= buy < 1
                p = (w+tau*eta)/(1-buy)
                assert 0 <= p <= 1
                single += (1-buy)*p/4
                dual += (1-buy)*(1-p)/4
            assert single == w+tau*eta
            assert dual == 1-tau*total-single
    print("New warning", flag, "onto", count, "constant rate", fixed,
          "maximum rate in billionths", int(peak*10**9))
    numbers.append((count, fixed))
print("Pairs", numbers[0][0]*numbers[1][0],
      "constant within both warnings", numbers[0][1]*numbers[1][1])
