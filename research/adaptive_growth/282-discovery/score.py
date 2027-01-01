"""Check the seal, replay messages and evaluate every prediction against both cycles."""
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0, 'prior/212-discovery')
import replay as code

PRIORS = (Q(3, 4), Q(27, 32), Q(45, 52), Q(9, 10), Q(27, 28))
original = code.old.original


def read(name):
    return json.loads(Path(name+'.json').read_text())


def trial(plan, count, tables):
    old = code.old
    # Gather the reached labels via sign addition. Recompute target distributions
    # from actual signs and all final flips with the prior cycle loss evaluator.
    seen = [set() for _ in tables]
    by_p = {p: [[Q(0), Q(0)] for _ in tables] for p in PRIORS}
    curvature = Q(0)

    def evaluate(t, i, ids, estimates, fx=None):
        nonlocal curvature
        slot = 6*t+i
        z = old.Z[min(t, 2)]
        if t == 3 and i % 2:
            assert fx in (0, 1)
            labels, keys = ids, [str(v)+'|-' for v in estimates]
        else:
            assert fx is None
            a = (old.sign(z[(i+4) % 6])+old.sign(z[(i+5) % 6]))//2
            labels, keys = old.tabulate(4*ids+a+1, lambda r: str(estimates[r//4])+'|'+str(r % 4))
        seen[slot].update(keys)
        pairs = [tuple(map(Q, tables[slot][k])) for k in keys]
        mass = np.bincount(labels, weights=old.MASS, minlength=len(keys))
        mult = Q(1) if fx is None else Q(1 if fx else 7, 8)
        curvature += mult*sum(int(w)*(b-a)**2 for w, (a, b) in zip(mass, pairs))/old.TOTAL
        for p, cells in by_p.items():
            refit = [(1-p)*a+p*b for a, b in pairs]
            losses = original(t, i, labels, refit, fx)
            if t == 3:
                losses = losses[0]
            for j, x in enumerate(losses):
                cells[slot][j] += mult*x
        return original(t, i, ids, estimates, fx)

    old.original = evaluate
    actual = code.run(plan, count)
    assert json.loads(json.dumps(actual, default=str)) == read('prior/212-discovery/replay')[count]['------']
    assert all(k == set(row) for k, row in zip(seen, tables))
    assert plan['eight'] == '--------' and actual['moves'] == 0
    charge = Q(6, 8)+actual['extras']/40
    result = {}
    for p, rows in by_p.items():
        costs = [sum(col)+charge for col in zip(*rows)]
        fit = costs[0]+p*(costs[1]-costs[0])
        x, y = actual['errors']
        prior = Q(3, 4) if count == '2' else Q(27, 28)
        carry = charge+(1-p)*x+p*y
        assert fit <= carry
        assert fit == carry-curvature*(p-prior)**2
        result[str(p)] = dict(orders=costs, bill=fit, previous=carry)
        print(count, p, float(fit), 'saved', float(carry-fit), flush=True)
    assert Q(9, 4) < curvature <= Q(819, 64)
    print('curvature', float(curvature))
    return dict(extras=actual['extras'], charge=charge, curvature=curvature, costs=result)


if __name__ == '__main__':
    for line in Path('seal.sha256').read_text().splitlines():
        digest, name = line.split()
        assert sha256(Path(name).read_bytes()).hexdigest() == digest
    data = read('prior/212-discovery/policies')
    out = {n: trial(data[n]['------'], n, rows) for n, rows in read('tables').items()}
    Path('score.json').write_text(json.dumps(out, default=str, indent=2)+'\n')
