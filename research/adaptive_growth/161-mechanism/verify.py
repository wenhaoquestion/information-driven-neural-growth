"""Quick certificate replay. Run with a newly compiled cells library."""
from pathlib import Path
import ctypes
import sys
import json
import numpy as np
from certify import S, Curves, demand, control
from check import main as actions


def verify(lib):
    assert __debug__, 'Use Python with assertions enabled'
    actions()
    c, buyer = [Curves('knots.txt', b) for b in (0, 1)]
    raw = json.loads(Path('bills.json').read_text())
    audit = json.loads(Path('audit.json').read_text())
    cert = demand(ctypes.CDLL(str(Path(lib).resolve())), c, buyer)
    for key, v in cert.items():
        assert abs(raw['transfers'][key]-v) < 1.e-12
    assert cert['purchase_lower'] > 3.3e-9
    print('Demand lower and combined upper', cert['purchase_lower'], cert['combined_upper'])
    for cur in (c, buyer):
        # A reflection must swap the table orientation as well as the
        # hidden signs. Identifying the two tables would erase this test.
        neg, pos = map(cur.upper, cur.pair)
        assert np.max(abs(neg(S)-pos(1-S))) < 1e-10
        assert neg(np.array(.75))-pos(np.array(.75)) > .00025
        result = control(cur)
        j = str(cur.buy)
        u = 6.605+result['old']+result['new']
        assert np.max(abs(raw['00'+j]['optimum']-u)) < 1e-12
        i = raw['01'+j]['optimum']
        assert u[0]-i[1] > .00004 and u[1]-i[0] < .0001
        print('Control buyer flag', j, 'indexing lower', u[0]-i[1])
        assert raw['10'+j]['feasible'][0]-raw['11'+j]['feasible'][1] > .00007
        assert raw['10'+j]['optimum'][0] < raw['11'+j]['optimum'][1]
    for row in audit.values():
        for j, key in enumerate(('mass', 'savings_fixed_upstream')):
            lo, hi = row[key]
            assert lo > 0 and all(lo <= v[j] <= hi for v in row['quadrature'])
    print('Shared programs separate. Shared optimum bounds overlap.')


if __name__ == '__main__':
    verify(*sys.argv[1:])
