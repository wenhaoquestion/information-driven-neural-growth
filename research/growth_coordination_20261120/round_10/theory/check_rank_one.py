"""Enumerate the signed cube to check the rank-one approximation certificates."""

import argparse
from itertools import combinations, product
import json
import math
from pathlib import Path
import random
import sys


EDGES = tuple(combinations(range(4), 2))
CUBE = tuple(product((-1, 1), repeat=4))


def quadratic(v, z):
    return .5 * (sum(a*b for a, b in zip(v, z))**2 - sum(a*a for a in v))


def explicit(v, z):
    return sum(v[i]*v[j]*z[i]*z[j] for i, j in EDGES)


def softplus(x):
    return max(x, 0.) + math.log1p(math.exp(-abs(x)))


def sigmoid(x):
    return 1/(1+math.exp(-x))


def excess(truth, fitted):
    return softplus(fitted)-softplus(truth)-sigmoid(truth)*(fitted-truth)


def bernoulli_kl(p, q):
    return p*math.log(p/q) + (1-p)*(math.log1p(-p)-math.log1p(-q))


def signed_edge_floor(offset):
    # The two planted underestimates and the signed cross edges cover every
    # set of factors on this cube. See the product identity in RANK_ONE.md.
    scale = .0294 if abs(offset) > 1 else .0556
    bounds = []
    for (i, j), sign in product(EDGES, (-1, 1)):
        if ((i, j), sign) in (((0, 1), 1), ((2, 3), -1)):
            continue
        costs = []
        for z in CUBE:
            truth = offset+1.2*(z[0]*z[1]-z[2]*z[3])
            q = sigmoid(truth)
            tilt = scale*sign*z[i]*z[j]
            t = q+tilt
            assert 0 < t < 1
            costs.append(bernoulli_kl(t, q))
            # Check the change-of-probability identity at an arbitrary fit.
            delta = .4-z[0]*z[3]+.2*z[1]
            fitted = sigmoid(truth+delta)
            identity = bernoulli_kl(t, fitted) + tilt*delta - costs[-1]
            assert abs(bernoulli_kl(q, fitted)-identity) < 1e-13
        bounds.append(.6*scale - math.fsum(costs)/len(CUBE))
    return min(bounds)


def coefficients(v, a, b):
    target = [a if (i, j) == (0, 1) else b if (i, j) == (2, 3) else 0. for i, j in EDGES]
    return [v[i]*v[j] - t for (i, j), t in zip(EDGES, target)]


def check_geometry():
    rng = random.Random(101223)
    for a, b in ((1.2, -1.2), (2., .65), (-.75, -1.8)):
        aa, bb = abs(a), abs(b)
        l2 = min(aa, bb)**2
        linf = aa*bb/(aa+bb)
        scale = math.sqrt(aa+bb)
        sup_fit = (aa/scale, a/scale, bb/scale, b/scale)
        mse_fit = ([math.sqrt(aa), a/math.sqrt(aa), 0., 0.] if aa >= bb
                   else [0., 0., math.sqrt(bb), b/math.sqrt(bb)])
        assert math.isclose(max(map(abs, coefficients(sup_fit, a, b))), linf)
        assert math.isclose(sum(e*e for e in coefficients(mse_fit, a, b)), l2)
        for _ in range(128):
            v = [rng.uniform(-3, 3) for _ in range(4)]
            beta = [rng.uniform(-1, 1) for _ in range(5)]
            residuals = []
            for z in CUBE:
                target = a*z[0]*z[1]+b*z[2]*z[3]
                fitted = quadratic(v, z) + beta[0] + sum(w*x for w, x in zip(beta[1:], z))
                assert abs(quadratic(v, z)-explicit(v, z)) < 1e-12
                residuals.append(fitted-target)
            mse = sum(x*x for x in residuals)/len(CUBE)
            pair_err = coefficients(v, a, b)
            assert abs(mse-sum(x*x for x in beta+pair_err)) < 1e-10
            assert mse >= l2-1e-11 and max(map(abs, pair_err)) >= linf-1e-11
    # A two-leaf star lies in the unbounded closure with spurious leaf product 2/t².
    for t in (4., 40., 400.):
        v = (t, 1/t, -2/t, 0.)
        assert (v[0]*v[1], v[0]*v[2]) == (1., -2.)
        assert math.isclose(abs(v[1]*v[2]), 2/t**2)


def check_learning():
    v, z = (.7, -.35, .22, 1.), (-1, -1, 1, -1)
    dot = sum(x*y for x, y in zip(v, z))
    for i in range(4):
        step = 1e-6
        hi, lo = list(v), list(v)
        hi[i] += step
        lo[i] -= step
        finite = (explicit(hi, z)-explicit(lo, z))/(2*step)
        assert abs(finite-(z[i]*dot-v[i])) < 1e-9
    assert all(zi*0.-vi == 0. for zi, vi in zip(z, [0.]*4))


def registered_risk():
    curvature_bounds, edge_bounds = [], []
    oracle_loss = one_edge_loss = 0.
    for base, anchor in product((-.4, .4), (-.65, .65)):
        m = abs(base+anchor)+2.4
        curvature_bounds.append(excess(m, m+.6))
        edge_bounds.append(signed_edge_floor(base+anchor))
        for z in CUBE:
            truth = base+anchor+1.2*(z[0]*z[1]-z[2]*z[3])
            fit = base+anchor+1.2*z[0]*z[1]
            oracle_loss += (softplus(truth)-sigmoid(truth)*truth)/64
            one_edge_loss += (softplus(fit)-sigmoid(truth)*fit)/64
    curvature_floor = math.fsum(curvature_bounds)/len(curvature_bounds)
    floor = math.fsum(edge_bounds)/len(edge_bounds)
    assert .0069245 < curvature_floor < .01490194 < floor < one_edge_loss-oracle_loss
    return {"cells": 64, "sharp_minimum_logit_mse": 1.44, "sharp_minimum_max_pair_error": .6,
            "population_oracle_loss": oracle_loss, "one_edge_feasible_loss": one_edge_loss,
            "curvature_lower_bound": curvature_floor, "signed_edge_stratum_lower_bounds": edge_bounds,
            "excess_loss_lower_bound": floor, "excess_loss_feasible_upper_bound": one_edge_loss-oracle_loss,
            "lower_bound_over_10240_shifted_visits": 10240*floor}


def check_optimizer():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
    from factor_head import commission_factor

    j = 12
    head = commission_factor(j, [0], [])
    init = random.Random(913271)
    v = [init.uniform(-.05, .05) for _ in range(j)]
    w, h, acc = [0.]*(j+1), [1.]*j, 1.
    draws = random.Random(31005)
    worst = 0.
    for _ in range(256):
        bits = [draws.getrandbits(1) for _ in range(j)]
        z = [2*x-1 for x in bits]
        base = sigmoid(draws.choice((-.4, .4)))
        label = draws.getrandbits(1)
        eta = math.log(base/(1-base)) + w[0] + sum(b*x for b, x in zip(w[1:], z))
        eta += sum(v[i]*v[k]*z[i]*z[k] for i, k in combinations(range(j), 2))
        p, ticket = head.forecast(0, base, bits)
        worst = max(worst, abs(p-sigmoid(eta)))
        r = label-sigmoid(eta)
        g = [r*sum(v[k]*z[i]*z[k] for k in range(j) if k != i)-1e-4*v[i] for i in range(j)]
        g = [max(-2., min(2., x)) for x in g]
        acc += r*r
        w = [b+.2*r*x/math.sqrt(acc) for b, x in zip(w, [1, *z])]
        h = [a+x*x for a, x in zip(h, g)]
        v = [b+.1*x/math.sqrt(a) for b, x, a in zip(v, g, h)]
        head.update(0, base, bits, label, ticket)
    state = head.states[0]
    for got, reference in ((state.factors, v), (state.factor_accumulator, h),
                           (state.main, w), (state.accumulator, [acc])):
        assert max(abs(a-b) for a, b in zip(got, reference)) < 1e-11
    work = head.accounting()
    assert worst < 1e-12 and work["state_array_bytes"] == 304
    assert work["factor_gradient_coordinates"] == 256*j
    return {"rows": 256, "width": j, "largest_forecast_error": worst,
            "state_array_bytes": work["state_array_bytes"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prototype", action="store_true")
    args = parser.parse_args()
    check_geometry()
    check_learning()
    out = registered_risk()
    if args.prototype:
        out["optimizer_check"] = check_optimizer()
    print(json.dumps(out, indent=2))
