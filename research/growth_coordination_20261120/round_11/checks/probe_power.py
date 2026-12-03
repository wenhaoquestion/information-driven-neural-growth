"""One-slot confirmation with a known, partly learned warm interaction."""

from collections import defaultdict
from itertools import product
import json
import math
from pathlib import Path

import numpy as np

N = 64
REPS = 262144
GRID = np.arange(-2, 3)
H = (-1.05, -.25, .25, 1.05)


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def states(k, g, nominee):
    """Marginal law of signed incumbent logit T*eta and alignment I(T=2Y-1)."""
    mass = defaultdict(float)
    for h, u, v, w in product(H, (-1, 1), (-1, 1), (-1, 1)):
        eta = h + k * u
        q = sigmoid(h + 1.2*u - g*v)
        t = (u, v, w)[nominee]
        for y in (0, 1):
            m = int(t == 2*y - 1)
            x = round(t * eta, 12)
            mass[x, m] += (q if y else 1-q) / 32
            direct = (np.logaddexp(0, (1-2*y)*eta)
                      - np.logaddexp(0, (1-2*y)*(eta + t*GRID)))
            reduced = GRID*m - (np.logaddexp(0, x+GRID) - np.logaddexp(0, x))
            assert np.max(np.abs(direct - reduced)) < 2e-15
    cells = sorted(mass)
    probabilities = np.array([mass[c] for c in cells])
    assert abs(sum(probabilities) - 1) < 2e-15
    x, m = np.asarray(cells).T
    log_lrs = (m[:, None]*GRID - np.logaddexp(0, x[:, None]+GRID)
               + np.logaddexp(0, x[:, None]))
    return probabilities, log_lrs


def estimate(k, g, nominee):
    prob, logs = states(k, g, nominee)
    seed = [20261130, round(k*10), round(g*10), nominee]
    rng = np.random.default_rng(np.random.SeedSequence(seed))
    passed = 0
    for start in range(0, REPS, 16384):
        counts = rng.multinomial(N, prob, size=min(16384, REPS-start))
        passed += int((np.exp(counts @ logs).sum(axis=1) >= 50).sum())
    rate = passed / REPS
    z = 1.959963984540054
    scale = 1 + z*z / REPS
    center = (rate + z*z/(2*REPS)) / scale
    half = z * math.sqrt(rate*(1-rate)/REPS + z*z/(4*REPS**2)) / scale
    return dict(seed=seed, passed=passed, reps=REPS, probability=rate, wilson95=[center-half, center+half])


def binomial(n, p):
    return np.array([math.comb(n, i)*p**i*(1-p)**(n-i) for i in range(n+1)])


def exact_old(k, gs):
    """Integrate all C(67,3) histograms of the four equally likely offsets."""
    x = np.array(H) + k
    penalties = np.logaddexp(0, x[:, None]+GRID) - np.logaddexp(0, x[:, None])
    indexed = {}
    for g in gs:
        match = (sigmoid(np.array(H)+1.2-g) + sigmoid(np.array(H)+1.2+g)) / 2
        indexed[g] = [[binomial(n, p) for n in range(N+1)] for p in match]
    fair = [binomial(n, .5) for n in range(N+1)]
    lit = np.exp(GRID[:, None] * np.arange(N+1)[None, :])
    totals = {g: 0.0 for g in gs}
    mass = 0.
    for n in range(N+1):
        a, b = np.arange(n+1), np.arange(N-n+1)
        low = np.outer(a, penalties[0]) + np.outer(n-a, penalties[1])
        high = np.outer(b, penalties[2]) + np.outer(N-n-b, penalties[3])
        pass_table = np.exp(-low[:, None, :] - high[None, :, :]) @ lit >= 50
        weights = fair[N][n] * np.outer(fair[n], fair[N-n])
        mass += weights.sum()
        weighted = weights[:, :, None] * pass_table
        for g, bins in indexed.items():
            left = [np.convolve(bins[0][i], bins[1][n-i]) for i in a]
            right = [np.convolve(bins[2][j], bins[3][N-n-j]) for j in b]
            for i, pmf in enumerate(left):
                totals[g] += sum(np.convolve(pmf, other) @ weighted[i,j] for j, other in enumerate(right))
    assert abs(mass-1) < 1e-13
    return totals


def main():
    ks = gs = (0., .6, 1.2)
    rows = []
    races = []
    for k in ks:
        old = exact_old(k, gs)
        for g in gs:
            group = [estimate(k, g, idx) for idx in range(2 if g == 0 else 3)]
            a = old[g]
            c = group[1]["probability"]
            assert abs(group[0]["probability"]-a) < 5*math.sqrt(a*(1-a)/REPS)
            for idx, row in enumerate(group):
                rows.append(dict(parent_ab=k, change_cd=-g, nominee=("AB","CD","EF")[idx],
                                 exact_probability=a if idx == 0 else None, **row))
            survive = (1-a)*(1-c)
            series = math.fsum(survive**i for i in range(16))
            old_first, cd_first, neither = a*series, (1-a)*c*series, survive**16
            assert abs(old_first+cd_first+neither-1) < 1e-13
            races.append(dict(parent_ab=k, change_cd=-g, AB_first=old_first, CD_first=cd_first,
                              neither=neither, CD_given_any=cd_first/(cd_first+old_first)))
    result = dict(n=N, distinct_cells=len(rows), seed_prefix=20261130, probabilities=rows, alternate_32_probes=races)
    Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
    for k in ks:
        for g in gs:
            line = [(q["nominee"], round(q["probability"], 5)) for q in rows if q["parent_ab"]==k and q["change_cd"]==-g]
            race = next(r for r in races if r["parent_ab"]==k and r["change_cd"]==-g)
            print(k, g, line, "AB first, CD first, neither", *(round(race[n], 5) for n in ("AB_first","CD_first","neither")))


if __name__ == "__main__":
    main()
