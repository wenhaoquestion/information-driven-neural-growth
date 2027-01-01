"""Build rational decoder tables on the exact source law without scoring estimates."""
from collections import defaultdict
from fractions import Fraction as Q
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, 'prior/212-discovery')
import replay as code


def fit(plan, count):
    old = code.old
    accum = defaultdict(lambda: defaultdict(lambda: [0, 0, 0]))

    def collect(t, i, ids, estimates, d=None):
        z = old.Z[min(t, 2)]
        labels = accum[t, i]
        if d is None:
            add = z[i-1]+z[i-2]
            keys = ids*3+add
        else:
            assert t == 3 and i % 2
            keys = ids
        weight = 1 if d is None or d else 7
        # Unnormalized signed means in eighths. Average over unobserved final flips.
        targets = []
        for order in old.ORDERS:
            s = order.index(i)
            j, k = order[s-1], order[s-2]
            a, b = old.sign(z[j]), old.sign(z[k])
            if t < 3:
                targets.append(4*(a+b))
            elif d is None:
                targets.append(3*(a+b))
            else:
                assert j == i-1
                targets.append(4*(-a if d else a)+3*b)
        cols = [np.bincount(keys, weights=old.MASS*x).astype(np.int64)
                for x in (1, *targets)]
        for k in np.flatnonzero(cols[0]):
            ix, suffix = divmod(int(k), 3) if d is None else (int(k), '-')
            totals = labels[str(estimates[ix])+'|'+str(suffix)]
            for n, col in enumerate(cols):
                totals[n] += weight*int(col[k])
        blank = [Q(0), Q(0)]
        return (blank, None) if t == 3 else blank

    old.original = collect
    code.run(plan, count)
    assert len(accum) == 24
    cells = []
    for (t, i), labels in sorted(accum.items()):
        assert sum(r[0] for r in labels.values()) == old.TOTAL*(8 if t == 3 and i % 2 else 1)
        cells.append({k: [str(Q(a, 8*w)), str(Q(b, 8*w))]
                      for k, (w, a, b) in sorted(labels.items())})
    return cells


if __name__ == '__main__':
    plans = json.loads(Path('prior/212-discovery/policies.json').read_text())
    tables = {n: fit(plans[n]['------'], n) for n in ('2', '3')}
    Path('tables.json').write_text(json.dumps(tables, indent=2)+'\n')
    print('Labels', [sum(map(len, rows)) for rows in tables.values()])
