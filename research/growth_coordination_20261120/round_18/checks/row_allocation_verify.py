"""Independent check using invented binary forecasts, exhaustive grids and SciPy SLSQP."""
import itertools
import json
import math
from pathlib import Path

from scipy import __version__ as scipy_version
from scipy.optimize import minimize


def value(ref, forecast, truth):
    return math.fsum(t * math.log(m / r) + (1 - t) * math.log((1 - m) / (1 - r))
                     for r, m, t in zip(ref, forecast, truth, strict=True))


def charge(ref, forecast):
    return math.fsum(max(math.log(r / m), math.log((1 - r) / (1 - m)))
                     for r, m in zip(ref, forecast, strict=True))


def multiplier_allocation(ref, proposal, budget):
    pairs = [(r, p) if p >= r else (1 - r, 1 - p)
             for r, p in zip(ref, proposal, strict=True)]
    ceiling = max((b / a - 1 for a, b in pairs), default=0)
    if budget < 0:
        raise ValueError("negative charge allowance")
    if budget == 0:
        return ref, ceiling
    if budget >= charge(ref, proposal):
        return proposal, 0.

    def predictions(theta):
        u = [max(a, b / (1 + theta)) for a, b in pairs]
        return tuple(x if p >= r else 1 - x
                     for r, p, x in zip(ref, proposal, u, strict=True))

    low, high = 0., ceiling
    for _ in range(80):
        mid = (low + high) / 2
        if charge(ref, predictions(mid)) > budget:
            low = mid
        else:
            high = mid
    return predictions(high), high


def slsqp(ref, proposal, budget):
    # Optimize the original probabilities directly, leaving unchanged coordinates fixed.
    moving = [i for i, (r, p) in enumerate(zip(ref, proposal, strict=True)) if r != p]
    if not moving:
        return ref

    def unpack(x):
        raw = list(ref)
        for i, v in zip(moving, x, strict=True):
            raw[i] = float(v)
        return tuple(raw)

    def objective(x):
        return -value(ref, unpack(x), proposal)

    def gradient(x):
        return [(m - proposal[i]) / (m * (1 - m)) for i, m in zip(moving, x, strict=True)]

    def slack_gradient(x):
        return [(-1 / (1 - m) if proposal[i] > ref[i] else 1 / m)
                for i, m in zip(moving, x, strict=True)]

    bounds = [tuple(sorted((ref[i], proposal[i]))) for i in moving]
    result = minimize(objective, [ref[i] for i in moving], jac=gradient, bounds=bounds,
                      method="SLSQP", options={"ftol": 1e-13, "maxiter": 200},
                      constraints=[{"type": "ineq", "fun": lambda x: budget - charge(ref, unpack(x)),
                                    "jac": slack_gradient}])
    if not result.success:
        raise AssertionError(result.message)
    return unpack(result.x)


def probability_grid(ref, proposal, budget, divisions):
    # Grid every probability segment independently, round any fractional exposure
    # toward its reference. Precompute each term in the original outcome space.
    options = []
    upper_error = 0.
    for r, p in zip(ref, proposal, strict=True):
        row = []
        for j in range(divisions + 1 if r != p else 1):
            m = r if j == 0 else p if j == divisions else r + (p-r) * j / divisions
            row.append((charge((r,), (m,)), value((r,), (m,), (p,))))
        options.append(row)
        upper_error += (p - r)**2 / (divisions * r * (1 - r))
    best = 0.
    feasible = 0
    for terms in itertools.product(*options):
        if math.fsum(x[0] for x in terms) <= budget + 1e-14:
            feasible += 1
            best = max(best, math.fsum(x[1] for x in terms))
    return best, upper_error, feasible


def cases():
    yield "two beneficial directions", (.5, .7), (.9, .6)
    yield "tied initial gains and unchanged row", (.25, .5, .2), (.375, .25, .2)
    yield "all unchanged", (.25, .73), (.25, .73)
    yield "mixed directions and widely different slopes", (.11, .79, .43), (.63, .20, .49)
    yield "reversed signs", (.89, .21, .57), (.37, .80, .51)


def verify():
    checks = []
    for name, r, p in cases():
        full_cost = charge(r, p)
        fractions = (0., .03, .25, .72, 1., 1.15) if full_cost else (0., 1.)
        for fraction in fractions:
            budget = fraction * (full_cost or 1)
            m, theta = multiplier_allocation(r, p, budget)
            numeric = slsqp(r, p, budget)
            best, error, feasible = probability_grid(r, p, budget, 36)
            gain = value(r, m, p)
            cost = charge(r, m)
            worst = -min(value(r, m, y) for y in itertools.product((0, 1), repeat=len(r)))
            assert abs(cost - min(full_cost, budget)) < 1e-12
            assert abs(worst - cost) < 1e-13
            assert best - 1e-12 <= gain <= best + error + 1e-12
            assert max(abs(i-j) for i, j in zip(m, numeric, strict=True)) < 2e-6
            assert abs(gain - value(r, numeric, p)) < 1e-10
            checks.append(dict(case=name, fraction=fraction, feasible_grid_points=feasible,
                               theta=theta, gain=gain, charge=cost, best_grid_gain=best,
                               grid_upper_bound=best+error, slsqp_gain_gap=gain-value(r, numeric, p),
                               slsqp_max_probability_difference=max(abs(i-j) for i, j in zip(m, numeric, strict=True))))
    return checks


def counterexample():
    r, p = (.5, .5), (.9, .6)
    budget = math.log(5/4)
    optimum, theta = multiplier_allocation(r, p, budget)
    # Smaller root of (1-.8w)(1-.2w)=.8, in a cancellation-resistant form.
    weight = .4 / (1 + math.sqrt(.872))
    uniform = tuple(a + weight * (b-a) for a, b in zip(r, p, strict=True))
    predictions = {}
    for name, m in (("optimized", optimum), ("uniform", uniform)):
        predictions[name] = dict(prediction=m, charge=charge(r, m), expected_under_proposal=value(r, m, p),
                                 expected_under_alternative=value(r, m, (.1, .9)),
                                 realized_under_01=value(r, m, (0, 1)))
        assert abs(charge(r, m) - budget) < 1e-14
    assert predictions["optimized"]["expected_under_proposal"] > predictions["uniform"]["expected_under_proposal"]
    assert predictions["optimized"]["expected_under_alternative"] < predictions["uniform"]["expected_under_alternative"]
    assert predictions["optimized"]["realized_under_01"] < predictions["uniform"]["realized_under_01"]
    assert abs(theta - .5) < 1e-14 and all(abs(i-j) < 1e-14 for i,j in zip(optimum,(.6,.5),strict=True))
    return dict(reference=r, proposal=p, allowance=budget, theta=theta, common_weight=weight, **predictions)


if __name__ == "__main__":
    data = dict(source="invented fixtures only", scipy_version=scipy_version, grid_divisions=36,
                comparisons=verify(), counterexample=counterexample())
    output = Path(__file__).with_suffix(".json")
    output.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print(f"{len(data['comparisons'])} verified cases; {output.name}")
