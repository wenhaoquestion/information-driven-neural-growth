"""Small independent numerical/exact checks of R3-C1--C4.

These checks support the handwritten arguments; they are not proofs, empirical
learning validation, or certification of future-gradient/curvature assumptions.
Run from project root using .venv/bin/python and this script's path.
"""
from fractions import Fraction
import json
from pathlib import Path

import numpy as np


def clip(g):
    return g * min(1., 5. / max(float(np.linalg.norm(g)), 1e-300))


def ce(logits, y):
    shift = logits - logits[np.arange(len(y)), y, None]
    maximum = shift.max(axis=1)
    return maximum + np.log(np.exp(shift - maximum[:, None]).sum(axis=1))


def main():
    rng = np.random.default_rng(2026101103)
    maximum_error_ratio = 0.
    adam_steps = 0
    for trial in range(100):
        p, horizon = 7, 17
        ages = rng.integers(0, 1001, p)
        v0 = rng.uniform(.01, 2., p)
        v0[0] = 0.
        mt = rng.normal(size=p)
        mt[0] = 0.
        ms = mt.copy()
        vt, vs = v0.copy(), v0.copy()
        theta_t = np.zeros(p)
        theta_s = np.zeros(p)
        radius = np.zeros(p)
        first_error = np.zeros(p)
        squared_norm_error = np.zeros(p)
        for t in range(1, horizon + 1):
            gt, gs = clip(rng.normal(size=p)), clip(rng.normal(size=p))
            if t == 1 or trial == 0:
                gs = gt.copy()
            rho = 1.1 * np.abs(gt - gs)
            mt, ms = .9 * mt + .1 * gt, .9 * ms + .1 * gs
            vt, vs = .999 * vt + .001 * gt ** 2, .999 * vs + .001 * gs ** 2
            first_error = .9 * first_error + .1 * rho
            squared_norm_error = .999 * squared_norm_error + .001 * rho ** 2
            bias1, bias2 = 1 - .9 ** (ages + t), 1 - .999 ** (ages + t)
            Dt, Ds = np.sqrt(vt / bias2) + 1e-8, np.sqrt(vs / bias2) + 1e-8
            bt = np.sqrt(squared_norm_error / bias2)
            dt = np.maximum(np.sqrt(.999 ** t * v0 / bias2) + 1e-8, Ds - bt)
            radius += .003 / bias1 * (first_error / dt + np.abs(ms) * bt / (dt * Ds))
            theta_t -= .003 * mt / (bias1 * Dt)
            theta_s -= .003 * ms / (bias1 * Ds)
            assert np.all(np.abs(mt - ms) <= first_error + 1e-13)
            assert np.all(np.abs(np.sqrt(vt) - np.sqrt(vs)) <= np.sqrt(squared_norm_error) + 1e-13)
            assert np.all(Dt >= dt - 1e-13)
            error = np.abs(theta_t - theta_s)
            assert np.all(error <= radius + 1e-12)
            if np.any(radius > 0):
                maximum_error_ratio = max(maximum_error_ratio, float(np.max(error / np.maximum(radius, 1e-300))))
            adam_steps += 1
        if trial == 0:
            assert np.all(radius == 0.) and np.all(theta_t == theta_s)

    ce_cases = 0
    se_cases = 0
    for _ in range(100):
        n, d, h, c = 11, 4, 3, 4
        x = rng.normal(size=(n, d))
        y = rng.integers(0, c, n)
        w, b, v, bias = rng.normal(size=(d, h)), rng.normal(size=h), rng.normal(size=(h, c)), rng.normal(size=c)
        dw, db, dv, dc = .05 * rng.normal(size=w.shape), .05 * rng.normal(size=b.shape), .05 * rng.normal(size=v.shape), .05 * rng.normal(size=bias.shape)
        ew, eb, ev, ec = 1.1 * np.abs(dw), 1.1 * np.abs(db), 1.1 * np.abs(dv), 1.1 * np.abs(dc)
        hidden = np.tanh(x @ w + b)
        logits = hidden @ v + bias
        actual = ce(np.tanh(x @ (w + dw) + b + db) @ (v + dv) + bias + dc, y)
        eh = np.minimum(np.abs(x) @ ew + eb, 2.)
        uh = np.minimum(1., np.abs(hidden) + eh)
        R = np.empty((n, c))
        for i in range(n):
            R[i] = eh[i] @ np.abs(v - v[:, y[i], None]) + uh[i] @ (ev + ev[:, y[i], None]) + ec + ec[y[i]]
            R[i, y[i]] = 0.
        # ce accepts already target-centered contrasts and re-centers by zero.
        shift = logits - logits[np.arange(n), y, None]
        low, high = ce(shift - R, y), ce(shift + R, y)
        assert np.all(low <= actual + 1e-13) and np.all(actual <= high + 1e-13)
        ce_cases += n
        center = ce(logits, y)
        radius = np.maximum(center - low, high - center)
        continuation = rng.uniform(0., 2., n)
        gain, gainhat = continuation - actual, continuation - center
        se = lambda a: float(np.linalg.norm(a - a.mean()) / np.sqrt(n * (n - 1)))
        kappa = np.linalg.norm(radius) / np.sqrt(n * (n - 1))
        f = gain.mean() - .5 * se(gain)
        flow = (continuation - high).mean() - .5 * (se(gainhat) + kappa)
        fhigh = (continuation - low).mean() - .5 * max(0., se(gainhat) - kappa)
        assert flow <= f + 1e-13 and f <= fhigh + 1e-13
        se_cases += 1

    sharp_curvature_cases = 0
    for h in range(1, 9):
        for k in range(1, 9):
            target = lambda t: Fraction(t * t, 2)
            secant = (target(h) - target(0)) / h
            error = target(h + k) - target(h) - k * secant
            assert error == Fraction(k * (k + h), 2)
            sharp_curvature_cases += 1
    result = {'status': 'all_checks_passed', 'seed': 2026101103,
              'coupled_adam_steps_checked': adam_steps,
              'maximum_actual_parameter_error_to_bound_ratio': maximum_error_ratio,
              'per_example_nonlinear_ce_checks': ce_cases,
              'paired_se_eligibility_checks': se_cases,
              'exact_fraction_sharp_curvature_checks': sharp_curvature_cases,
              'scope': 'Mathematical formula checks only; no assertion that unknown future residual or curvature envelopes hold.'}
    Path(__file__).with_name('coupled_lemma_checks.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
