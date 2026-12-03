"""Check zero-function openings, tangent overlap, and two stochastic updates."""

import argparse
from itertools import combinations, product
import math
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np


def cube(width):
    return np.array(list(product((-1., 1.), repeat=width)))


def quadratic(v, rows):
    return ((rows @ v)**2 - v @ v)/2


def jacobian(v, rows):
    return (rows @ v)[:, None] * rows - v


def check_geometry():
    rows = cube(5)
    vectors = list(product((-1., 0., 1.), repeat=5))
    for values in vectors:
        v = np.array(values)
        assert np.all(quadratic(v, rows) == 0) == (np.count_nonzero(v) <= 1)
    warm = np.array([1., -2., 0., 0., 0.])
    old = jacobian(warm, rows)
    for k in range(5):
        singleton = np.eye(5)[k]/2
        new = jacobian(singleton, rows)
        assert np.linalg.matrix_rank(new) == np.linalg.matrix_rank(old) == 4
        assert np.linalg.matrix_rank(np.column_stack((old, new))) == 7
        np.testing.assert_array_equal(old @ singleton, new @ warm)
        assert np.linalg.matrix_rank(np.column_stack((new, 2*new))) == 4
    restricted = np.array([[a, a, b, b] for a, b in product((-1., 1.), repeat=2)])
    dense = np.array([1., -1., 1., 1.])
    assert np.all(quadratic(dense, restricted) == 0)
    assert np.any(quadratic(dense, cube(4)) != 0)
    new = jacobian(np.array([1., 0., 0., 0.]), restricted)
    np.testing.assert_array_equal(new[:, 1], np.ones(4))  # An intercept on this route.
    np.testing.assert_array_equal(new[:, 2], new[:, 3])   # The same product twice.
    assert np.linalg.matrix_rank(new) == 2
    return len(vectors)


def check_curvature():
    rows = cube(5)
    c, ridge, m = .5, .0001, .25
    parity = rows[:, 2]*rows[:, 3]
    q = .5+m*parity
    initial = np.array([c, 0., 0., 0., 0.])

    def risk(v):
        eta = quadratic(v, rows)
        return np.mean(np.logaddexp(0, eta)-q*eta) + ridge*(v @ v)/2

    for sign in (-1, 1):
        direction = np.array([0., 0., 1., sign, 0.])
        coeff = c*c/4 + ridge - sign*m
        t = .001
        diff = risk(initial+t*direction)-risk(initial)
        assert abs(diff/t**2-coeff) < 2e-7
        assert diff <= coeff*t*t+t**4/8+1e-15
    return c*c/4 + ridge - m, c*c/4 + ridge + m


def dot(v, z):
    return sum(a*b for a, b in zip(v, z))


def pair_logit(v, x):
    return sum(v[i]*v[j]*x[i]*x[j] for i, j in combinations(range(len(v)), 2))


def factor_step(v, accum, r, x):
    # Differentiate the explicit off-diagonal polynomial before mutating state.
    gradients = []
    for i, vi in enumerate(v):
        jac = sum(v[j]*x[j]*x[i] for j in range(len(v)) if i != j)
        raw = r*jac - .0001*vi
        gradients.append(max(-2., min(2., raw)))
    new_accum = [s+g*g for s, g in zip(accum, gradients)]
    return [vi+.1*g/math.sqrt(s) for vi, g, s in zip(v, gradients, new_accum)], new_accum


def check_anchor_aliases():
    # The two births share whatever incumbent logit is provided on the row.
    largest = 0.
    for tau in (-1, 1):
        c = 1/math.sqrt(3)
        left, right = [c, 0., 0., 0.], [0., c, 0., 0.]
        left_accum, right_accum = [1.]*4, [1.]*4
        for t in range(128):
            a, b, d = (1 if t & (1 << k) else -1 for k in range(3))
            x, label = [a, tau*a, b, d], int(a*b > 0)
            left_logit, right_logit = pair_logit(left, x), pair_logit(right, x)
            largest = max(largest, abs(left_logit - right_logit))
            # A common time-varying incumbent lets the served residual vary.
            incumbent = math.sin(t/10.)/2
            residuals = [label-1/(1+math.exp(-incumbent-h)) for h in (left_logit, right_logit)]
            left, left_accum = factor_step(left, left_accum, residuals[0], x)
            right, right_accum = factor_step(right, right_accum, residuals[1], x)
        outside = [1, -tau, 1, 1]
        assert abs(pair_logit(left, outside)-pair_logit(right, outside)) > .1
    assert largest < 2e-14
    return largest


def stochastic_escape(m, native_update=None):
    # A nonzero incumbent singleton supplies a fair pre-birth predictor. Its
    # coordinates and the main head keep learning from the common served logit.
    width = 4
    signs = tuple(product((-1., 1.), repeat=width))
    old = [0., .3, 0., 0.]
    born = [1/math.sqrt(width-1), 0., 0., 0.]
    ones = [1.]*width
    first_mean, second_mean, first_sq = [], [], []
    for x, y in product(signs, (0, 1)):
        q = .5 + m*x[2]*x[3]
        mass = (q if y else 1-q)/len(signs)
        r = y-.5
        u, _ = factor_step(old, ones, r, x)
        v, s = factor_step(born, ones, r, x)
        first_mean.append(mass*v[2]*v[3])
        first_sq.append(mass*(v[2]*v[3])**2)
        main_step = .2*r/math.sqrt(1+r*r)
        for z, label in product(signs, (0, 1)):
            eta = main_step*(1+dot(x, z)) + pair_logit(u, z) + pair_logit(v, z)
            p = 1/(1+math.exp(-eta))
            q_next = .5 + m*z[2]*z[3]
            wt = mass*(q_next if label else 1-q_next)/len(signs)
            trained, _ = factor_step(v, s, label-p, z)
            second_mean.append(wt*trained[2]*trained[3])
            if native_update is not None:
                state = SimpleNamespace(factors=np.array(v), factor_accumulator=np.array(s),
                                        main=np.zeros(width+1), accumulator=np.ones(1))
                native_update(state, np.array(z), p, dot(v, z), label)
                np.testing.assert_allclose(state.factors, trained, rtol=0., atol=3e-16)
    return math.fsum(first_mean), math.fsum(second_mean), math.sqrt(math.fsum(first_sq))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prototype", action="store_true",
                        help="also verify each second factor update against the inherited native optimizer")
    args = parser.parse_args()
    print("Full-cube initialization vectors checked:", check_geometry())
    print("Downhill and uphill quadratic loss coefficients:", check_curvature())
    print("Largest signed-duplicate anchor discrepancy:", check_anchor_aliases())
    native_update = None
    if args.prototype:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"round_10/prototype"))
        from factor_head import _learn as native_update
    for strength in (.25, 0., -.25):
        first, second, rms = stochastic_escape(strength, native_update)
        assert abs(first) < 1e-15 and rms > 0
        if strength:
            assert second*strength > 1e-7
        else:
            assert abs(second) < 1e-15
        print(f"m={strength:+.2f}  mean target coefficient after one={first:.9g}, "
              f"after two={second:.12g}, RMS after one={rms:.9g}")
