"""Independent finite checks of R3-C1/C3/C4; writes only this review folder.

These random arithmetic checks support, but do not replace, the proofs. They
neither import the proposed diagnostic nor read any experimental/test data.
"""
from fractions import Fraction as F
from pathlib import Path
import json
import numpy as np


def main():
    rng = np.random.default_rng(202610113)
    counts = dict(adam_coordinates=0, secant_sequences=0, eligibility_boxes=0)
    worst_ratio = 0.0
    # Independently simulate true/surrogate trajectories; evaluate the proof
    # bound with exact realized residuals, including age zero and zero variance.
    for repeat in range(120):
        k, dim = (21 if repeat % 2 else 41), 13
        age = rng.choice([0, 1, 3, 21, 1000], dim)
        theta0 = rng.normal(size=dim)
        m0 = rng.normal(scale=.1, size=dim)
        v0 = rng.uniform(0, .2, dim)
        v0[::4] = 0.
        g = rng.normal(size=(k, dim))
        h = g + rng.normal(scale=.15, size=(k, dim))
        g *= np.minimum(1., 5 / np.linalg.norm(g, axis=1))[:, None]
        h *= np.minimum(1., 5 / np.linalg.norm(h, axis=1))[:, None]
        h[0] = g[0]
        if repeat % 12 == 0:
            h[:] = g
        rho = np.abs(g-h)
        theta, shadow = theta0.copy(), theta0.copy()
        m, vm = m0.copy(), v0.copy()
        mh, vh = m0.copy(), v0.copy()
        err = np.zeros(dim)
        for t in range(1, k+1):
            m = .9*m + .1*g[t-1]
            vm = .999*vm + .001*g[t-1]**2
            mh = .9*mh + .1*h[t-1]
            vh = .999*vh + .001*h[t-1]**2
            b1, b2 = 1-.9**(age+t), 1-.999**(age+t)
            theta -= .003*(m/b1)/(np.sqrt(vm/b2)+1e-8)
            shadow -= .003*(mh/b1)/(np.sqrt(vh/b2)+1e-8)
            # Use direct convolutions, not the implementation's recurrences.
            powers = np.arange(t-1, -1, -1)
            M = .1*np.sum(.9**powers[:,None]*rho[:t], axis=0)
            B = np.sqrt(.001*np.sum(.999**powers[:,None]*rho[:t]**2, axis=0))
            b = B / np.sqrt(b2)
            Dh = np.sqrt(vh/b2)+1e-8
            d = np.maximum(np.sqrt(.999**t*v0/b2)+1e-8, Dh-b)
            err += .003/b1*(M/d+np.abs(mh)*b/(d*Dh))
            actual = np.abs(theta-shadow)
            assert np.all(actual <= err+1e-12)
            if np.any(err > 0):
                worst_ratio = max(worst_ratio, float(np.max(actual[err>0]/err[err>0])))
            counts['adam_coordinates'] += dim
        if repeat % 12 == 0:
            assert np.all(err == 0) and np.array_equal(theta, shadow)
    # Fractions verify both the remainder inequality and exact quadratic sharpness.
    for h in range(1, 9):
        for k in range(1, 10):
            for quadratic in [False, True]:
                curvature = [F(3,7) if quadratic else F(int(rng.integers(-9,10)),7)
                             for _ in range(h+k-1)]
                values = [F(2), F(3)]
                for c in curvature:
                    values.append(2*values[-1]-values[-2]+c)
                C = max(map(abs, curvature))
                # T=h, observations d_0,d_h, endpoint d_(h+k).
                forecast = values[h]+F(k,h)*(values[h]-values[0])
                error = abs(values[h+k]-forecast)
                radius = F(k*(k+h),2)*C
                assert error <= radius
                if quadratic:
                    assert error == radius
                counts['secant_sequences'] += 1
    # Sample actual loss vectors from each proposed interval and independently
    # recompute the exact std(ddof=1) controller quantity.
    for _ in range(2000):
        n = int(rng.choice([2,3,11,101]))
        low = rng.exponential(size=n)
        high = low+rng.uniform(0, .08, n)
        center = low+rng.random(n)*(high-low)
        truth = low+rng.random(n)*(high-low)
        baseline = truth+rng.normal(scale=.04, size=n)
        r = np.maximum(center-low, high-center)
        S = np.std(baseline-center, ddof=1)/np.sqrt(n)
        kap = np.linalg.norm(r)/np.sqrt(n*(n-1))
        lower = np.mean(baseline-high)-.5*(S+kap)
        upper = np.mean(baseline-low)-.5*max(0.,S-kap)
        exact = np.mean(baseline-truth)-.5*np.std(baseline-truth,ddof=1)/np.sqrt(n)
        assert lower-1e-12 <= exact <= upper+1e-12
        if lower > .002:
            assert exact > .002
        if upper <= .002:
            assert exact <= .002
        counts['eligibility_boxes'] += 1
    result = {'status':'all passed', 'counts':counts,
              'largest_adam_error_bound_ratio':worst_ratio,
              'scope':'Synthetic arithmetic only; no candidate residual or curvature assumptions validated.'}
    Path(__file__).with_name('independent_checks.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
