"""Exact-enumeration population witness on the three feasible threshold regions."""

from itertools import product
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRID = (-1.5, -1.0, -0.5, -0.25, -0.125, 0.0, 0.125, 0.25, 0.5, 1.0, 1.5)
PREF = sorted(GRID, key=lambda d: (abs(d), d))
MASS = (0.25, 0.5, 0.25)
REGIONS = ((0, 0), (1, 0), (1, 1))


def sigmoid(logit):
    return 1 / (1 + math.exp(-logit))


def corrected(p, d):
    return p if d == 0 else p * math.exp(d) / (1 - p + p * math.exp(d))


def entropy(p, q):
    return -p * math.log(q) - (1 - p) * math.log1p(-q)


def risk(truth, pred):
    return math.fsum(
        w * entropy(p, q) for w, p, q in zip(MASS, truth, pred, strict=True)
    )


def variation(p):
    return abs(p[1] - p[0]) + abs(p[2] - p[1])


def best_grid(truth, bank, route):
    k = 1 + max(route)
    best = math.inf
    winners = []
    for ds in product(PREF, repeat=k):
        p = tuple(corrected(b, ds[i]) for b, i in zip(bank, route, strict=True))
        r = risk(truth, p)
        if r < best:
            best = r
            winners = []
        if r == best:
            winners.append(dict(offsets=ds, probabilities=p))
    return dict(loss=best, winners=winners, tuples=len(GRID) ** k)


def optimal_bare(a, h):
    # By symmetry minimize risk on the lower endpoint bound e=(m+a)/2.
    low, high = a, h
    for _ in range(80):
        m = (low + high) / 2
        e = (m + a) / 2
        derivative = 0.25 * (e - a) / (e * (1 - e)) + 0.5 * (m - h) / (m * (1 - m))
        if derivative < 0:
            low = m
        else:
            high = m
    m = (low + high) / 2
    e = (m + a) / 2
    lam = (m - a) / (h - a)
    return dict(
        probabilities=[e, m, e],
        loss=risk((a, h, a), (e, m, e)),
        equal_stump_mixture_mass=lam,
        constant_low_mass=1 - lam,
    )


def main():
    a = sigmoid(-1.5)
    h = sigmoid(1.5)
    gap = h - a
    truth = (a, h, a)
    rise = (a, h, h)
    fall = (h, h, a)
    bank = tuple((r + s) / 2 for r, s in zip(rise, fall, strict=True))
    assert (
        abs(bank[0] - 0.5) < 2e-16
        and abs(bank[1] - h) < 2e-16
        and abs(bank[2] - 0.5) < 2e-16
    )
    fits = {
        k: best_grid(truth, bank, route)
        for k, route in [
            ("global", (0, 0, 0)),
            ("X", (0, 1, 1)),
            ("Z", (0, 0, 1)),
            ("three", (0, 1, 2)),
        ]
    }
    minimum = risk(truth, truth)
    baseline = risk(truth, bank)
    assert abs(fits["three"]["loss"] - minimum) < 1e-15 and fits["three"]["winners"][0][
        "offsets"
    ] == (-1.5, 0, -1.5)
    assert abs(fits["X"]["loss"] - fits["Z"]["loss"]) < 1e-14
    # Check both bounds on every two-offset expert, including a fair distractor
    # marginalized over its independent bit. Convexity/linearity extend to any mixture.
    max_tv = 0.0
    lower = math.inf
    upper = -math.inf
    checked = 0
    for d0, d1 in product(GRID, repeat=2):
        p0, p1 = sigmoid(d0), sigmoid(d1)
        for vec in ((p0, p1, p1), (p0, p0, p1), ((p0 + p1) / 2,) * 3):
            max_tv = max(max_tv, variation(vec))
            expression = vec[0] + vec[2] - vec[1]
            lower = min(lower, expression)
            upper = max(upper, expression)
            checked += 1
    assert (
        abs(max_tv - gap) < 1e-15 and abs(lower - a) < 1e-15 and abs(upper - h) < 1e-15
    )
    opt = optimal_bare(a, h)
    lam = opt["equal_stump_mixture_mass"]
    assert all(
        abs(p - ((1 - lam) * a + lam * b)) < 1e-15
        for b, p in zip(bank, opt["probabilities"])
    )
    source = Path(__file__).read_bytes()
    report = dict(
        source_sha256=hashlib.sha256(source).hexdigest(),
        grid=GRID,
        regions=REGIONS,
        probability_mass=MASS,
        truth=truth,
        rising=rise,
        falling=fall,
        equal_mixture=bank,
        equal_mixture_loss=baseline,
        bayes_loss=minimum,
        residual_grid_optima=fits,
        optimal_bare_fixed_weight_mixture=opt,
        gains_over_three={k: v["loss"] - minimum for k, v in fits.items()}
        | {
            "fixed_equal_bare": baseline - minimum,
            "optimal_bare": opt["loss"] - minimum,
        },
        probability_variation=dict(
            bare_bound=gap,
            equal_mixture=variation(bank),
            target=variation(truth),
            all_experts_max=max_tv,
            expert_vectors_checked=checked,
            endpoint_sum_minus_middle_bounds=(lower, upper),
        ),
    )
    (HERE / "band_capacity.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    for k, v in fits.items():
        print(k, v["loss"], v["winners"])
    print("bare", baseline, opt, "excess", report["gains_over_three"])


if __name__ == "__main__":
    main()
