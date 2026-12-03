"""Stdlib scalar sanity check only; no model, target imports, data or arrays."""
import json
import math
import time
from fractions import Fraction as F


def lse(v):
    m = max(v)
    return m + math.log(sum(math.exp(x - m) for x in v))


def ce(z, y):
    return lse(z) - z[y]


start = time.perf_counter()
scales = (F(1), F(2)) + (F(3),) * 6
a = (F(1, 2), F(1, 8)) + (F(1, 24),) * 6
b = (F(1, 4), F(1, 4)) + (F(1, 24),) * 6
ca = tuple(x * v for x, v in zip(a, scales))
cb = tuple(x * v for x, v in zip(b, scales))
assert sum(ca) == sum(cb) == F(3, 2)
assert ca[0] == cb[1] == F(1, 2)
assert ca[1] == cb[0] == F(1, 4)
assert all(x != 0 for x in ca + cb)
assert all(F(0) < x < F(1) for x in a + b)

def f(s):
    return math.log1p(math.exp(-2 * s) + 4 * math.exp(-s))

full = f(1.5)
ia = [f(float(F(3, 2) - x)) - full for x in ca]
ib = [f(float(F(3, 2) - x)) - full for x in cb]
assert ia[0] > ia[1] > ia[2] > 0
assert ib[1] > ib[0] > ib[2] > 0
assert ia[0] == ib[1] and ia[1] == ib[0]

zs = [(1.5, -1.5, 0., 0., 0., 0.), (0.,) * 6,
      (2., 1., -1., .5, -2., 0.), (-3., .2, 1., 2., -.4, 0.)]
us = [(.5, -.5, 0., 0., 0., 0.), (.25, -.25, 0., 0., 0., 0.),
      (.4, -.1, -.3, .2, -.2, 0.), (0.,) * 6]
max_identity_error = max_shift_error = max_bound_excess = 0.
cases = 0
for z in zs:
    log_p = [x - lse(z) for x in z]
    for u in us:
        for y in range(6):
            direct = ce([x - v for x, v in zip(z, u)], y) - ce(z, y)
            formula = u[y] + lse([p - v for p, v in zip(log_p, u)])
            shifted_u = [v + .375 for v in u]
            shifted = shifted_u[y] + lse([p - v for p, v in zip(log_p, shifted_u)])
            max_identity_error = max(max_identity_error, abs(direct - formula))
            max_shift_error = max(max_shift_error, abs(formula - shifted))
            lower, upper = u[y] - max(u), u[y] - min(u)
            envelope = math.sqrt(2) * math.sqrt(sum(v * v for v in u))
            max_bound_excess = max(max_bound_excess, lower - direct, direct - upper,
                                   abs(direct) - (max(u) - min(u)), abs(direct) - envelope)
            cases += 1
assert max_identity_error < 1e-12
assert max_shift_error < 1e-12
assert max_bound_excess < 1e-12
atanh_residual = max(abs(math.tanh(math.atanh(float(x))) - float(x)) for x in set(a + b))
assert atanh_residual < 1e-15
print(json.dumps({'status': 'PASS', 'scope': 'stdlib scalar illustration, not network or float64 source certification',
                  'cases': cases, 'rational_full_coefficient': str(sum(ca)),
                  'A_immediate': ia, 'B_immediate': ib,
                  'max_identity_error': max_identity_error, 'max_shift_error': max_shift_error,
                  'max_bound_excess': max_bound_excess, 'atanh_roundtrip_residual': atanh_residual,
                  'elapsed_seconds': time.perf_counter() - start}, indent=2))
