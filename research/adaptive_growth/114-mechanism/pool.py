"""Necessary optimality checks under the exact producing policy."""
import sys
import json
from ctypes import CDLL, c_int, c_double
from pathlib import Path
from collections import defaultdict
import numpy as np
from menu import E, S, T, F, FIRST, HERE, menus, certify
from search import axes, P


def first():
    totals = defaultdict(F)
    for i, row in enumerate(FIRST, 1):
        for w, r, b in row[2 if 19 <= i <= 81 else 0]:
            assert b == 1
            totals[r] += w/99
    assert sum(totals.values()) == 1
    assert all(totals[r] == totals[1-r] for r in totals)
    return totals


def diff(i, j, plans, rows):
    # Cancel shared plan charges before interval arithmetic.
    return [sum(row[a][d]-row[b][1-d] for row, a, b in zip(rows, plans[i], plans[j])
                if a != b)/99 for d in range(2)]


def cuts(partitions):
    rates, plans, _, _ = certify()
    rows = menus()
    result = []
    for i, j in partitions:
        a, b = rates[i][2], rates[j][2]
        l, h = diff(j, i, plans, rows)
        result.append([(a-b)/(a+b), 1+F(9, 4)*l/(a+b), 1+F(9, 4)*h/(a+b)])
    return np.array(result, dtype=float)


def collect(lib, n, partitions, diagnostic=False):
    call = lib.pool
    call.argtypes = [c_int, c_double]+[P]*4+[c_int, P, P]
    call.restype = None
    x, e, w, z = axes(n)
    tbl = x, e, w.T.copy(), z.T.copy()
    table = cuts(partitions)
    if diagnostic:
        table = np.vstack((table, [0., 1., 1.]))
    vals = np.zeros((len(table), 2, 6, 2))
    for r, prob in first().items():
        local = np.zeros_like(vals)
        call(n, float(r), *tbl, len(table), table, local)
        vals += float(prob)*local
    vals += np.array([-4e-8, 4e-8])
    return vals


def filter_plans(lib):
    retain = json.loads((HERE/'screen.json').read_text())['retained']
    _, plans, bounds, _ = certify()
    log = []
    for n in (2048, 8192, 32768, 65536):
        cells = collect(lib, n, retain, True)
        keep = []
        for ij, groups in zip(retain, cells):
            for idx, (line, group) in enumerate(zip(ij, groups)):
                assert group[0, 0] > 0
                l, h = group[4+idx]/group[0, ::-1]
                if l > float(bounds[line+1][1])+1e-10 or h < float(bounds[line][0])-1e-10:
                    break
            else:
                keep.append(ij)
        log.append(dict(strips=n, examined=len(retain), kept=keep))
        print(n,len(retain),len(keep),file=sys.stderr)
        retain = keep
    return dict(log=log, cells=cells.tolist())


if __name__ == '__main__':
    lib = CDLL(str(Path(sys.argv[1]).resolve()))
    print(json.dumps(filter_plans(lib),indent=2))
