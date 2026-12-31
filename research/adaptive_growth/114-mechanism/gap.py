"""Pairwise lower bounds with common service terms canceled."""
from pool import first, axes, diff
from menu import HERE, certify, menus
from search import P
from ctypes import c_int, c_double, CDLL
from pathlib import Path
import json
import sys
import numpy as np


def forms(i, j, lines, plans, rows):
    # Use intercept differences with shared second choices canceled.
    def slope(idx, larger):
        return float(lines[idx][2])*np.array([-4/9, 2/3, 2/3] if larger else [4/9, -2/3, 2/3])
    def contrast(a, b, x, y, side=0):
        raw = slope(a, x)-slope(b, y)
        raw[0] += float(diff(a, b, plans, rows)[side])
        return raw
    return np.array([contrast(36, 20, True, False, side) for side in (0, 1)]
                    +[contrast(i, 36, True, True), contrast(j, 20, False, False)])


def run(lib):
    func = lib.gap
    func.argtypes = [c_int, c_double]+[P]*6
    func.restype = c_int
    lines, plans, _, _ = certify()
    rows = menus()
    tests = json.loads((HERE/'pool.json').read_text())['log'][-1]['kept']
    tests.remove([36, 20])
    for n in (8192, 32768):
        x, e, w, z = axes(n)
        tbl = x, e, w.T.copy(), z.T.copy()
        for i, j in tests.copy():
            coeff = forms(i, j, lines, plans, rows)
            value, size = 0., 0
            result = np.zeros(1)
            for r, prob in first().items():
                size = max(size, func(n, float(r), *tbl, coeff, result))
                value += float(prob)*result[0]
            print(n, i, j, size, f'{value:.14f}', flush=True)
            assert size < 400000
            if value > 1e-9:
                tests.remove([i, j])
        if not tests:
            break
    assert not tests


if __name__ == '__main__':
    run(CDLL(str(Path(sys.argv[1]).resolve())))
