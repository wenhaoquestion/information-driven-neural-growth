"""Warm-cut error under the IID registered cube, before any new term appears."""

from itertools import combinations, product
from math import exp, log, sqrt

import mpmath as mp
import numpy as np


BLOCK_ROWS = 64
TRIALS = 131072
MARGIN = 1.e-8
# A fixed, near-optimal tilt suffices for each clock. Bounds do not involve
# optimizing a tuning parameter on sampled outcomes.
TILT = {23: .9044, 24: .9069}
CLASSES = (("empty", 0., 1), ("true+.5", .5, 1), ("true-.5", -.5, 1),
           ("true-1", -1., 1), ("other half", .5, 130), ("other unit", 1., 130))


def independence_check():
    cube = np.asarray(list(product((-1, 1), repeat=12)), dtype=int)
    baseline, true = cube[:, 0], cube[:, 1]*cube[:, 2]
    for i, j in combinations(range(12), 2):
        if (i, j) == (1, 2):
            continue
        col = cube[:, i]*cube[:, j]
        _, counts = np.unique(np.stack([baseline, true, col], axis=1), axis=0, return_counts=True)
        assert counts.tolist() == [512]*8


def atoms(name, magnitude, real):
    """Eight deterministic strata for the true pair; an extra sign for other pairs."""
    out = []
    other = name.startswith("other")
    for base, main, true, trial in product((-1, 1), (-1, 1), (-1, 1), (-1, 1) if other else (1,)):
        h = real.mpf(".4")*base + real.mpf(".65")*main
        p = 1/(1+real.exp(-h-true))
        q = 1/(1+real.exp(-h-magnitude*(trial if other else true)))
        count = 16 if other else 8
        for p_y, q_y in ((p, q), (1-p, 1-q)):
            out.append((real.log(q_y/p_y), p_y/count))
    return out


def upper_bound(blocks, name, magnitude):
    # Outward interval evaluation of the product of overlap moments.
    iv = mp.iv
    iv.dps = 50
    t = iv.mpf(str(TILT[blocks]))
    law = atoms(name, iv.mpf(str(magnitude)), iv)
    cumulant = t*iv.mpf(str(MARGIN))
    for age in range(blocks):
        weight = iv.mpf(2)**(-iv.mpf(age)/4)
        mgf = sum(p*iv.exp(weight*t*z) for z, p in law)
        cumulant += BLOCK_ROWS*iv.log(mgf)
    bound = iv.exp(cumulant)
    assert float(bound.delta) < 1.e-38
    return np.nextafter(float(bound.b), np.inf)


def tilted_half_probability(blocks):
    """Independent tilted calendars; fixed weights bound each trial's contribution."""
    mp.mp.dps = 45
    law = atoms("true+.5", mp.mpf(".5"), mp)
    val, base_mass = np.array([(float(z), float(p)) for z, p in law]).T
    t = TILT[blocks]
    ages = np.arange(blocks)
    weights = 2.**(-ages/4)
    tilt_mass = base_mass[None, :]*np.exp(t*weights[:, None]*val[None, :])
    norms = tilt_mass.sum(axis=1)
    tilt_mass /= norms[:, None]
    multiplier = exp(BLOCK_ROWS*np.log(norms).sum())
    rng = np.random.default_rng(160900+blocks)
    # Positive and negative buffers bracket exact-score and rounded-score ties.
    estimate = np.zeros(2)
    for start in range(0, TRIALS, 2048):
        batch = min(TRIALS-start, 2048)
        score = np.zeros(batch)
        for weight, prob in zip(weights, tilt_mass):
            score += weight*(rng.multinomial(BLOCK_ROWS, prob, size=batch) @ val)
        for j, threshold in enumerate((MARGIN, -MARGIN)):
            accepted = score[score > threshold] if j == 0 else score[score >= threshold]
            estimate[j] += multiplier*np.exp(-t*accepted).sum()
    # Simultaneous 99% over two one-sided tails on each of the two clocks.
    radius = multiplier*exp(t*MARGIN)*sqrt(log(4/.01)/(2*TRIALS))
    return estimate/TRIALS, radius


def incorrect_warm_cut():
    independence_check()
    assert sum(count for _, _, count in CLASSES) == 264
    for blocks in (23, 24):
        bounds = {}
        print(f"{blocks} arrived warm blocks")
        for name, magnitude, count in CLASSES:
            bounds[name] = count*upper_bound(blocks, name, magnitude)
            print(f"  {name:10} competitors {count:3d}; error bound {bounds[name]:.12g}")
        residual = sum(v for k, v in bounds.items() if k != "true+.5")
        est, radius = tilted_half_probability(blocks)
        print("  wrong or empty physical parent bound",
              sum(bounds[k] for k in ("empty", "other half", "other unit")))
        print("  any signed-anchor error upper bound", sum(bounds.values()))
        print("  half strictly beats / possibly beats unit", est, "simultaneous radius", radius)
        print("  bracket for probability of any signed-anchor error",
              max(0., est[0]-radius), est[1]+radius+residual)
        assert residual < 2.1e-8 and sum(bounds.values()) < .01216


if __name__ == "__main__":
    incorrect_warm_cut()
