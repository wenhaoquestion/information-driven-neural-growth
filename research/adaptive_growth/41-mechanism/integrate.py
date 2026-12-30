"""Enclose the directional explained variance V(r) using Arb. No samples."""
from fractions import Fraction as F

from flint import arb, ctx

ctx.prec = 144
ctx.threads = 1
SCALE = 10**20
N = 48
CUT = 22


def kernel():
    # Theorem 1 of the note. Bound infinite-sum and truncation errors separately.
    pi = arb.pi()
    error = 32 / ((pi * (N / 2)).exp() - 1)
    error += 4 * (-pi * CUT).exp() / (N * ((pi / N).exp() - 1))
    assert error < arb('1e-28')
    for k in range(1, N * CUT + 1):
        t = arb(k) / N
        d = 1 + t*t
        yield t, 2 / ((pi*t).cosh() * d * d.sqrt())


def enclose(r, terms):
    assert F(1, 257) < r < F(256, 257)
    p = arb(r.numerator) / r.denominator
    ell = (p / (1-p)).log()
    total = arb(1)
    for t, factor in terms:
        sn, cs = (ell * t).sin_cos()
        total += factor * (cs - t * sn)
    integral = total / N + arb(0, '1e-28')
    v = 2*p/3 - (3*p*(1-p)).sqrt() * integral / 12
    k = int((v * SCALE).floor().unique_fmpz())
    assert k < v * SCALE < k + 1
    return k


def posteriors():
    points = set()
    for i in range(1, 100):
        p = F(i, 100)
        points.add(p)
        for a in (F(18, 25), F(7, 25)):
            points.add(p*a / (p*a + (1-p)*(1-a)))
    return sorted(points)


if __name__ == '__main__':
    coeff = tuple(kernel())
    print("numerator,denominator,floor_V_times_1e20")
    for r in posteriors():
        print(r.numerator, r.denominator, enclose(r, coeff), sep=',')
