"""Population residuals, finite weighted ranking bounds, and a score/gate inversion."""

from itertools import combinations, product
import math

import numpy as np


ALPHA = 2**(-1/256)
RHO = 1-ALPHA
QUIET = 2048
PAIRS = 66
RANK_UNIT = 1e-12


def sigmoid(x):
    return 1/(1+math.exp(-x))


def parent_and_label_law(base, anchor, u, v, g, h):
    eta = base+.65*anchor
    return sigmoid(eta), sigmoid(eta+g*u+h*v)


def target(g, h):
    values = []
    for base, anchor, u, v in product((-.4,.4),(-1,1),(-1,1),(-1,1)):
        p, q = parent_and_label_law(base,anchor,u,v,g,h)
        values.append(((q-p)*u, (q-p)*v))
    return np.mean(values,axis=0)


def check_cube():
    signs = np.array(list(product((-1,1),repeat=12)),dtype=float)
    ids = list(combinations(range(12),2))
    columns = signs[:, [i for i,j in ids]] * signs[:, [j for i,j in ids]]
    anchor = signs[:,0]
    u, v = columns[:,ids.index((1,2))],columns[:,ids.index((3,4))]
    for g,h,linear in ((1.8,0,0),(.75,0,0),(1.2,-1.2,0),(0,0,1.8),(0,0,0)):
        scores = np.zeros(PAIRS)
        for base in (-.4,.4):
            eta = base+.65*anchor
            p = 1/(1+np.exp(-eta))
            q = 1/(1+np.exp(-eta-g*u-h*v-linear*signs[:,1]))
            scores += (q-p) @ columns/(2*len(signs))
        expected = np.zeros(PAIRS)
        expected[[ids.index((1,2)),ids.index((3,4))]] = target(g,h)
        np.testing.assert_allclose(scores,expected,atol=2e-14,rtol=0.)


def gap_law(g):
    # D=(Y-p)(u-w); for each wrong pair, w is a fresh sign independent of
    # (base,anchor,u,Y). Replacing -w by +w gives the same distribution.
    gaps, masses = [0.], [.5]
    for base, anchor, u in product((-.4,.4),(-1,1),(-1,1)):
        p, q = parent_and_label_law(base,anchor,u,0,g,0)
        gaps.extend((-2*u*p, 2*u*(1-p)))
        masses.extend(((1-q)/16, q/16))
    assert math.isclose(sum(masses),1.)
    return np.array(gaps), np.array(masses)


def finite_ranking(g, n):
    # A common positive EWMA scale cancels in ranking. Retain the full
    # pre-onset noise history. Each row and each competitor is accounted for.
    ages = np.arange(QUIET+n-1,-1,-1)
    weights = ALPHA**ages
    blocks = []
    for w, strength in ((weights[:QUIET], 0.), (weights[QUIET:], g)):
        gaps, mass = gap_law(strength)
        blocks.append((w[:,None]*gaps[None,:],mass))

    def log_single_bound(c):
        # Demand a full unit of margin before the 12-decimal rank rounding.
        return c*RANK_UNIT/RHO + sum(
            np.log(np.exp(-c*x) @ mass).sum() for x,mass in blocks
        )

    lo, hi = 0., 3.
    for _ in range(40):
        a, b = (2*lo+hi)/3, (lo+2*hi)/3
        if log_single_bound(a) <= log_single_bound(b):
            hi = b
        else:
            lo = a
    c = (lo+hi)/2  # rounding c would only loosen the certificate
    risk = min(1., 2*(PAIRS-1)*math.exp(log_single_bound(c)))
    return c, risk


def inversion():
    pairs = list(combinations(range(4),2))
    score = dict.fromkeys(pairs,0.)
    gains = {e:{d:0. for d in (-2,-1,0,1,2)} for e in pairs}
    probs = []
    for z in product((-1,1),repeat=4):
        p = sigmoid(1+z[0]+z[1])
        u, v = z[0]*z[1], z[2]*z[3]
        q = p-.13+.085*u+.081*v
        assert 0 < q < 1
        probs.append(q)
        for e in pairs:
            w = z[e[0]]*z[e[1]]
            score[e] += (q-p)*w/16
            for d in gains[e]:
                gains[e][d] += (q*d*w - math.log1p(p*math.expm1(d*w)))/16
    assert max(pairs,key=lambda e:abs(score[e])) == (0,1)
    assert all(gain<0 for d,gain in gains[0,1].items() if d)
    assert gains[2,3][1] > 0
    return min(probs),max(probs),score,gains


if __name__ == "__main__":
    check_cube()
    print("Verified all 66 population moments for five laws over 8,192 baseline/sign cells.")
    print("Frozen-parent target (first true edge, second edge)")
    for g,h in ((1.8,0),(.75,0),(1.2,-1.2),(0,0)):
        print((g,h),target(g,h).tolist())
    print("EWMA limiting effective sample size:",(1+ALPHA)/RHO)
    print("Rows since onset; Chernoff parameter; upper bound on failure of exact top rank")
    for g in (1.8,.75):
        for n in (64,128,256,512):
            c, risk = finite_ranking(g,n)
            print(g,n,f"{c:.8f}",f"{risk:.9g}")
    lo,hi,score,gains = inversion()
    print("Rank inversion: range of true probabilities",lo,hi)
    for e in ((0,1),(2,3)):
        print(e,"score",score[e],"held-parent gains",gains[e])
