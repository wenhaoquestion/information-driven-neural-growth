"""Inspect two-term forecast evidence against the entire one-entry dictionary."""

import argparse
from itertools import combinations, product
import math

import numpy as np


def risk(probability, logit):
    return np.mean(np.logaddexp(0., logit) - probability*logit)


def ablation_counterexample():
    """Both ablations lose and no single reproduces the fit, yet another single wins."""
    u, v, tie_sign = np.array(list(product((-1, 1), repeat=3))).T
    third_pair = np.where(u == v, u, tie_sign)
    p = 1/(1+np.exp(-third_pair))
    fit = (u+v)/2
    assert np.linalg.matrix_rank([u, v]) == 2 and set(fit) == {-1., 0., 1.}
    costs = [risk(p, logits) for logits in (third_pair, fit, u/2, v/2, 0.)]
    assert costs[0] < costs[1] < min(costs[2:]) and abs(costs[2]-costs[3]) < 1e-15
    print("Third single, joint fit, A alone, B alone, empty risks:",
          " ".join(f"{loss:.9f}" for loss in costs))


def affinity_certificate():
    """Interval arithmetic for the union bound against all single-entry likelihoods."""
    from mpmath import iv

    iv.dps = 35
    one = iv.mpf(1)
    affinities = []
    for edge, multiplicity in (("empty", 1), ("AB", 1), ("CD", 1), ("other", 64)):
        for offset in ((0.,) if edge == "empty" else (-1., -.5, .5, 1.)):
            affinity = iv.mpf(0)
            for z, anchor, u, v, w in product((-1, 1), repeat=5):
                h = iv.mpf(".4")*z + iv.mpf(".65")*anchor
                p = one/(one+iv.exp(-(h+u-v)))
                sign = {"empty": 0, "AB": u, "CD": v, "other": w}[edge]
                q = one/(one+iv.exp(-(h+offset*sign)))
                affinity += iv.sqrt(p*q)+iv.sqrt((one-p)*(one-q))
            affinities.append((multiplicity, affinity/32))
    assert sum(m for m, _ in affinities) == 265
    for n, lower in ((64, 0.), (128, 0.), (192, .85376), (256, .97213), (320, .99394)):
        miss_bound = iv.sqrt(10)*sum(m*r**n for m, r in affinities)
        if lower:
            assert one-miss_bound > lower
        print(f"{n:3d} IID rows, power bound {max(0.,float((one-miss_bound).a)):.9f}")


def small_joint_law():
    """Enumerate a finite panel to check domination and composite-null control."""
    h = np.array([-.65, .25, .65, -.25, .65, .25, -.65, -.25])
    u = np.array([1,-1,1,-1,-1,1,-1,1])
    v = np.array([-1,1,1,1,1,-1,-1,-1])
    one = np.stack([h, h+u, h-v, h+.5*u, h-.5*v])
    fit = h+u-v
    y = np.array(list(product((0, 1), repeat=len(h))))
    scores = y@one.T-np.logaddexp(0.,one).sum(axis=1)
    numerator = y@fit-np.logaddexp(0.,fit).sum()
    ratio = np.exp(numerator-scores.max(axis=1))
    for null in np.exp(scores).T:
        assert abs(null.sum()-1.) < 1e-14
        assert null@ratio <= 1+1e-14
        assert null[ratio >= 10].sum() <= .1+1e-14
    print("Enumerated all 256 label assignments under each single-entry null in a small panel.")


def simulate(trials=16384):
    """Independent diagnostic on fresh 64-row IID windows, separate from study seeds."""
    from scipy.stats import beta

    pairs = list(combinations(range(12), 2))
    left, right = np.asarray(pairs).T
    index_u, index_v = pairs.index((1, 2)), pairs.index((3, 4))
    rng = np.random.default_rng(130061)
    pass_counts = np.zeros(3, dtype=int)
    for start in range(0, trials, 64):
        n = min(64, trials-start)
        z = 2*rng.integers(2, size=(n, 64, 12), dtype=np.int8)-1
        h = .4*(2*rng.integers(2, size=(n, 64))-1)+.65*z[:, :, 0]
        parity = z[:, :, left]*z[:, :, right]
        u, v = parity[:, :, index_u], parity[:, :, index_v]
        eta = h+u-v
        y = rng.random(h.shape) < 1/(1+np.exp(-eta))

        def loglik(logit):
            return (y*logit-np.logaddexp(0.,logit)).sum(axis=1)

        numerator = loglik(eta)
        anchor = loglik(h+u)
        both_ablations = np.maximum(anchor, loglik(h-v))
        best_single = loglik(h)
        for d in (-1., -.5, .5, 1.):
            # Split the softplus normalizer into its sign-even and sign-odd parts.
            plus, minus = np.logaddexp(0., h+d), np.logaddexp(0., h-d)
            common = (y*h-(plus+minus)/2).sum(axis=1)
            slope = d*y-(plus-minus)/2
            entries = common[:, None]+np.einsum("bn,bnp->bp", slope, parity)
            if start == 0:
                for j in (0,index_u,index_v):
                    np.testing.assert_allclose(entries[:,j], loglik(h+d*parity[:,:,j]), atol=2e-13, rtol=0.)
            best_single = np.maximum(best_single, entries.max(axis=1))
        for j, comparison in enumerate((anchor, both_ablations, best_single)):
            pass_counts[j] += np.count_nonzero(numerator-comparison >= math.log(10))

    assert 0 < pass_counts[2] <= pass_counts[1] <= pass_counts[0] < trials
    for label, k in zip(("Anchor only", "Both ablations", "Every single entry"), pass_counts):
        lo = beta.ppf(.025, k, trials-k+1)
        hi = beta.ppf(.975, k+1, trials-k)
        print(f"{label}: {k}/{trials} = {k/trials:.6f}, exact binomial 95% interval [{lo:.6f}, {hi:.6f}]")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simulate", action="store_true", help="also replay 16,384 independent fresh windows")
    args = parser.parse_args()
    ablation_counterexample()
    affinity_certificate()
    small_joint_law()
    if args.simulate:
        simulate()
