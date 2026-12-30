"""Numerical cross-check in squared sum and difference coordinates. No bounds."""
import csv
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

from menus import BUY, EDIT, SCORES, branches, envelope, mean_line

HERE = Path(__file__).resolve().parent


@lru_cache(None)
def nodes(n):
    return np.polynomial.legendre.leggauss(n), np.polynomial.laguerre.laggauss(n)


def scaled(z, r, n):
    """z^2 exp(12z) times the survival probability. Split at the cusp."""
    (u, w), (lag, weights) = nodes(n)
    t0 = -1.5*np.log(r/(1-r))

    def boundary(v):
        t = t0 + v/z
        a = 2*v/(3*z)
        plus = 4.5*z*(1+np.exp(-a))**2 - t
        minus = 4.5*z*(1+np.exp(a))**2 + t
        return t, plus, minus

    left, right = -6., 6.
    for _ in range(55):
        mid = (left+right)/2
        _, p, m = boundary(mid)
        left, right = np.where(p > m, mid, left), np.where(p > m, right, mid)
    value = 0.
    for a, b in [(-6, left), (right, 6)]:
        v = (a+b)/2 + (b-a)/2*u
        t, plus, minus = boundary(v)
        s0 = np.maximum(plus, minus)
        s = s0[:, :, None] + 1.5*lag
        inner = (1/np.sqrt(s**2-t[:, :, None]**2)) @ weights
        mix = r*np.exp(t/3)+(1-r)*np.exp(-t/3)
        value += (b-a)/2*((inner*mix*np.exp((-2/3)*(s0-18*z))) @ w)[:, None]
    return 1.5*z*value[:, 0]/(np.pi*np.sqrt(3))


def mixture(cut):
    masses = defaultdict(float)
    for p in SCORES:
        for a, r in branches(p, cut <= 100*p <= 100-cut):
            masses[min(r, 1-r)] += float(a)/99
    return np.array(list(map(float, masses)))[:, None], np.array(list(masses.values()))


def check():
    with (HERE/'initial.csv').open() as f:
        limits = {(row['rho'], row['policy']): row for row in csv.DictReader(f)}
    with (HERE/'resolved.csv').open() as f:
        policies = {(row['rho'], row['policy']): row for row in csv.DictReader(f)}
    hull = envelope()
    pieces = [(float(max(a, BUY)), float(b), float(line.pair))
              for (a, line), (b, _) in zip(hull, hull[1:]) if b > BUY]
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['nodes', 'rho', 'buy', 'gain', 'z', 'scaled_at_half', 'fraction_of_limit'])
    for n in (32, 64):
        for rho in (.25, .5, .75, 1.):
            key = str(rho)
            reuse, late = [(key, k) for k in ('Reuse', 'Late')]
            cut = int(policies[reuse]['inspect_from'])
            assert cut == int(policies[late]['inspect_from'])
            r, mass = mixture(cut)

            def survival(d):
                z = (d-float(EDIT))/rho
                return (mass @ scaled(z, r, n))*np.exp(-12*z)/z**2

            buy = float(mean_line(BUY).pair)*survival(float(BUY))
            u, w = nodes(n//8)[0]
            gain = sum(s*(b-a)/2*sum(weight*survival((a+b+t*(b-a))/2)
                                     for t, weight in zip(u, w)) for a, b, s in pieces)
            assert float(limits[late]['buy_low']) < buy < float(limits[late]['buy_high'])
            assert float(limits[reuse]['gap_low']) < gain < float(limits[reuse]['gap_high'])
            out.writerow([n, rho, f'{buy:.9g}', f'{gain:.9g}', '', '', ''])
        for z in (1, 10, 100, 1000):
            value, = scaled(z, np.array([[.5]]), n)
            out.writerow([n, '', '', '', z, f'{value:.9g}',
                          f'{value*48*np.pi*np.sqrt(3):.9g}'])


if __name__ == '__main__':
    check()
