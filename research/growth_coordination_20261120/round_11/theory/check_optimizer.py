"""First singleton update, frozen-parent Walsh moments and matched explicit control."""

from itertools import combinations, product
import math
from pathlib import Path
import sys

import numpy as np


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
import birth_head as birth


RATE = .1
RIDGE = 1e-4
WIDTH = 12
LAWS = ("strong", "weak", "linear", "reversal", "stationary")
H, A, B, C, D = range(5)
WATCHED = ((A, B), (C, D), (H, C))


def shift(law, u, v, single):
    return {"strong": -1.2*v, "weak": -.6*v, "linear": 1.2*single,
            "reversal": -2.4*u, "stationary": 0.}[law]


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def interaction(v, z):
    return ((z @ v)**2 - v @ v) / 2


def scalar_moments(law):
    """Reduced independent scalar signs: base, warm anchor, AB, CD, C."""
    c = 1 / math.sqrt(WIDTH - 1)
    anchor = c - RATE*RIDGE*c / math.sqrt(1 + (RIDGE*c)**2)
    values = np.zeros((4, 3))  # raw, incident, leaf, explicit on AB, CD, H*C
    for offset, h, u, v, single in product((-1, 1), repeat=5):
        eta = .4*offset + .65*h + 1.2*u
        p = float(sigmoid(eta))
        q = float(sigmoid(eta + shift(law, u, v, single)))
        for y, mass in ((0, 1-q), (1, q)):
            r = y - p
            b = RATE*c*r / math.sqrt(1 + (c*r)**2)
            explicit = RATE*r / math.sqrt(1 + r*r)
            values += mass/32 * np.outer((r, anchor*b, b*b, explicit), (u, v, h*single))
    return values


def pointwise_check():
    """Apply native coordinate updates and compare all possible next logits."""
    native = birth.factor
    assert (native.FACTOR_RATE, native.FACTOR_RIDGE, native.GRADIENT_LIMIT) == (RATE, RIDGE, 2.)
    width = 5
    cube = np.array(list(product((-1, 1), repeat=width)))
    c = 1 / math.sqrt(width - 1)
    clipped_incumbent = False
    # Large inherited coordinates exercise its clipping and heterogeneous histories.
    old = np.array([3., -1.5, .1, .2, -.4])
    old_g = np.arange(2., 2.+width)
    beta = np.linspace(-.15, .15, width+1)

    def make_parent():
        state = native._State(beta.copy(), np.array([4.]), old.copy(), old_g.copy())
        state.explicit = state.second_factors = None
        return state

    for k in range(width):
        seeded = c - RATE*RIDGE*c / math.sqrt(1 + (RIDGE*c)**2)
        for x in cube:
            p, _, projection = native._served(make_parent(), .45, x)
            q = float(sigmoid(.3 + .6*x[1]*x[3]))
            agree = cube*x
            other = agree.sum(axis=1) - agree[:, k]
            observed = np.zeros(len(cube))
            predicted = np.zeros(len(cube))
            for y, mass in ((0, 1-q), (1, q)):
                r = y - p
                parent = make_parent()
                birth._singleton(parent, width, k)
                issued, _, s1, s2, prod = birth._quadratic_score(parent, .45, x)
                assert p == issued
                birth._learn(parent, x, issued, s1, s2, prod, y)
                explicit = make_parent()
                explicit.explicit = np.array([0., 1.])
                explicit.explicit_pair = (1, 3)
                issued, _, s1, s2, prod = birth._quadratic_score(explicit, .45, x)
                assert p == issued
                birth._learn(explicit, x, issued, s1, s2, prod, y)
                np.testing.assert_array_equal(explicit.factors, parent.factors)
                np.testing.assert_array_equal(explicit.main, parent.main)
                np.testing.assert_allclose(explicit.explicit, (RATE*r*x[1]*x[3]/math.sqrt(1+r*r), 1+r*r),
                                           atol=1e-15, rtol=0.)
                b = RATE*c*r / math.sqrt(1 + (c*r)**2)
                expected_g = np.full(width, 1 + (c*r)**2)
                expected_g[k] = 1 + (RIDGE*c)**2
                np.testing.assert_allclose(parent.second_factor_accumulator, expected_g, atol=1e-15, rtol=0.)
                incident = seeded*b*agree[:, k]*other
                leaf = b*b*(other**2 - (width-1))/2
                extra = interaction(parent.second_factors, cube)
                np.testing.assert_allclose(extra, incident+leaf, atol=2e-15, rtol=0.)
                raw = r*(projection*x-old) - RIDGE*old
                clipped_incumbent |= bool(np.any(np.abs(raw) > 2))
                g = np.clip(raw, -2, 2)
                dv = RATE*g / np.sqrt(old_g + g*g)
                dmain = .2*r / math.sqrt(4. + r*r)
                inherited = (dmain*(1 + cube @ x) + (cube @ old)*(cube @ dv)
                             - old @ dv + interaction(dv, cube))
                after = parent.main[0] + cube @ parent.main[1:] + interaction(parent.factors, cube)
                before = beta[0] + cube @ beta[1:] + interaction(old, cube)
                observed += mass*(after-before+extra)
                predicted += mass*(inherited+incident+leaf)
            np.testing.assert_allclose(observed, predicted, atol=1e-14, rtol=0.)
    assert clipped_incumbent


def full_cube_check():
    """Apply the unexpanded coordinate optimizer and average actual outer products."""
    pairs = list(combinations(range(WIDTH), 2))
    i, j = np.array(pairs).T
    signs = np.array(list(product((-1., 1.), repeat=WIDTH)))
    products = signs[:, i]*signs[:, j]
    u = signs[:, A]*signs[:, B]
    v = signs[:, C]*signs[:, D]
    models = np.eye(WIDTH)/math.sqrt(WIDTH-1)
    moments = {law: scalar_moments(law) for law in LAWS}
    outer = {law: np.zeros((WIDTH, WIDTH, WIDTH)) for law in LAWS}
    explicit = {law: np.zeros(len(pairs)) for law in LAWS}
    residual = {law: np.zeros(len(pairs)) for law in LAWS}
    for offset in (-.4, .4):
        eta = offset + .65*signs[:, H] + 1.2*u
        p = sigmoid(eta)
        for y in (0, 1):
            r = y-p
            mass = {}
            for law in LAWS:
                q = sigmoid(eta + shift(law, u, v, signs[:, C]))
                mass[law] = (q if y else 1-q)/(2*len(signs))
                residual[law] += (mass[law]*r) @ products
                explicit[law] += (mass[law]*RATE*r/np.sqrt(1+r*r)) @ products
            for k, seed in enumerate(models):
                projected = signs @ seed
                grad = r[:, None]*(projected[:, None]*signs - seed) - RIDGE*seed
                grad = np.clip(grad, -2, 2)
                updated = seed + RATE*grad/np.sqrt(1 + grad*grad)
                for law in LAWS:
                    outer[law][k] += updated.T @ (mass[law][:, None]*updated)
    for law in LAWS:
        m = moments[law]
        wanted = np.zeros((4, len(pairs)))
        for col, pair in enumerate(WATCHED):
            wanted[:, pairs.index(pair)] = m[:, col]
        np.testing.assert_allclose(residual[law], wanted[0], atol=2e-14, rtol=0.)
        np.testing.assert_allclose(explicit[law], wanted[3], atol=2e-14, rtol=0.)
        for k in range(WIDTH):
            expected = np.where((i == k) | (j == k), wanted[1], wanted[2])
            np.testing.assert_allclose(outer[law][k, i, j], expected, atol=2e-14, rtol=0.)
        print(law)
        for idx, label in enumerate(("raw score", "incident coefficient", "leaf coefficient", "explicit coefficient")):
            print(f"  {label:22s}" + " ".join(f"{val:+.10f}" for val in m[idx]))


def fair_risks(width, m):
    """Exact finite binomial average on a fresh independent fair cube."""
    d = width-1
    c = 1 / math.sqrt(d)
    a = c - RATE*RIDGE*c / math.sqrt(1 + (RIDGE*c)**2)
    b = RATE*c/2 / math.sqrt(1 + c*c/4)
    e = RATE/2 / math.sqrt(1.25)

    def log_cosh(value):
        return math.log1p(2 * math.sinh(value/2)**2)

    terms = []
    for positive in range(d+1):
        t = 2*positive-d
        for s in (-1, 1):
            logit = a*b*s*t + b*b*(t*t-d)/2
            terms.append(math.comb(d, positive)*log_cosh(logit/2)/2**(d+1))
    cost = math.fsum(terms)
    return {"disjoint": cost, "incident": cost-2*m*m*a*b, "uniform": cost-4*m*m*a*b/width,
            "explicit": log_cosh(e/2)-2*m*m*e}


def check_fair_risks():
    width = 5
    cube = np.array(list(product((-1, 1), repeat=width)))
    target = cube[:, 1]*cube[:, 2]

    def fresh_parent():
        return birth.factor._State(np.zeros(width+1), np.ones(1), np.zeros(width), np.ones(width))

    for m in (0., .25, -.4):
        formula = fair_risks(width, m)
        q = .5+m*target
        # Every training input, both labels and every fresh query. Only the
        # addition is served on the query: the incumbent remains at p=1/2.
        by_seed = []
        for k in range(width):
            total = explicit_total = 0.
            for x, train_q in zip(cube, q):
                for y, py in ((0, 1-train_q), (1, train_q)):
                    state = fresh_parent()
                    birth._singleton(state, width, k)
                    state.explicit = None
                    birth._learn(state, x, .5, 0., state.second_factors @ x, None, y)
                    logits = interaction(state.second_factors, cube)
                    fresh = np.mean(np.logaddexp(0., logits) - q*logits) - math.log(2)
                    total += py/len(cube)*fresh

                    state = fresh_parent()
                    state.explicit = np.array([0., 1.])
                    state.second_factors = None
                    birth._learn(state, x, .5, 0., None, x[1]*x[2], y)
                    logits = state.explicit[0]*target
                    fresh = np.mean(np.logaddexp(0., logits) - q*logits) - math.log(2)
                    explicit_total += py/len(cube)*fresh
            np.testing.assert_allclose(total, formula["incident" if k in (1, 2) else "disjoint"],
                                       atol=2e-15, rtol=0.)
            np.testing.assert_allclose(explicit_total, formula["explicit"], atol=2e-15, rtol=0.)
            by_seed.append(total)
        np.testing.assert_allclose(np.mean(by_seed), formula["uniform"], atol=2e-15, rtol=0.)
    for width in (12, 45):
        risks = fair_risks(width, .25)
        assert risks["disjoint"] > 0 and risks["incident"] < 0 and risks["explicit"] < 0
        assert (risks["uniform"] > 0) == (width == 45)
        print("Frozen fair-parent excess risk at m=.25", width,
              {name: round(value, 10) for name, value in risks.items()})


if __name__ == "__main__":
    pointwise_check()
    print("Native first update and conditional next logit verified on five signs.")
    print("Population columns: AB, CD, warm-anchor * C")
    full_cube_check()
    print("Verified all 66 coefficients for all twelve seed coordinates, five laws and 8,192 cells.")
    check_fair_risks()
