"""Check complete laws and form the test. Validation adapted from #275."""
import csv
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")
pairs = tuple(product((-1, 0, 1), repeat=2))
W = (107, 21)


def read():
    groups = defaultdict(dict)
    weights = {}
    with Path(__file__).with_name("tests.csv").open() as f:
        for name, r, idx, w, a, b, c, d, flag, mass, u in list(csv.reader(f))[1:]:
            key = name, int(r), int(idx)
            assert weights.setdefault(key, Q(w)) == Q(w) > 0
            t = (int(a), int(b)), (int(c), int(d)), int(flag)
            assert t not in groups[key]
            groups[key][t] = Q(mass), Q(u)
    return groups, weights


def validate(r, rows):
    source, delivered, totals, wrong = (defaultdict(Q) for _ in range(4))
    for (c, d, f), (w, u) in rows.items():
        assert c in pairs and d in pairs and f in (0, 1)
        assert w > 0 and 0 <= u <= Q(1, 4)
        source[c] += w
        for i in range(2):
            delivered[i, d[i]] += w
        totals[c != d, f] += w
        wrong[c != d] += u*w
    for i, j in pairs:
        expected = Q(16+9*r*i*j, 2) if i*j else (32 if i == j else 16)
        assert source[i, j] == expected
    for i, j in product(range(2), range(-1, 2)):
        assert delivered[i, j] == (32 if j else 64)
    assert totals == {(0, 0): 105, (0, 1): 15, (1, 0): 2, (1, 1): 6}
    assert wrong == {0: 12, 1: Q(4, 5)}


def experiment():
    groups, weights = read()
    tables = defaultdict(lambda: [defaultdict(Q), defaultdict(Q)])
    for r, count in enumerate((15, 13)):
        keys = [key for key in groups if key[:2] == ("pair", r)]
        assert len(keys) == count and sum(weights[k] for k in keys) == 1
        for key in keys:
            for sign in (-1, 1):
                law = {((a*sign, b*sign), (i*sign, j*sign), f): row
                       for ((a, b), (i, j), f), row in groups[key].items()}
                validate(r, law)
                for (c, d, f), (mass, u) in law.items():
                    bias = u if c == d else 1-u
                    tables[f, d][r][bias] += weights[key]*mass/2
    assert len(groups) == 28
    result = defaultdict(lambda: [defaultdict(Q), defaultdict(Q)])
    for f in (0, 1):
        for a, b in pairs:
            laws = tables[f, (a, b)]
            assert laws == tables[f, (-a, -b)]
            if a*b == 0:
                assert laws[0] == laws[1]
            for r, row in enumerate(laws):
                for bias, mass in row.items():
                    result[f, a*b][r][bias] += mass
        for r in (0, 1):
            assert sum(result[f, 0][r].values()) == (92, 4)[f]
            assert sum(sum(result[f, s][r].values()) for s in (-1, 0, 1)) == W[f]
    return result


if __name__ == "__main__":
    print("warning,product,endpoint,bias,mass")
    for (f, s), pair in sorted(experiment().items()):
        for r, atoms in enumerate(pair):
            for bias, mass in sorted(atoms.items()):
                print(f, s, r, bias, mass, sep=",")
