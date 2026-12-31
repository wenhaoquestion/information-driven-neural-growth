"""Independent signs at one common public score."""
import numpy as np
from bound import C, COST, axes
from certify import S, ask, clue

DELTA = .001
ROUND = 1.e-7


def mass(r, n=2048):
    # Lower P(f>DELTA) by summing strips. Test the bottom x and
    # highest included y. f increases in x and decreases in y.
    tab = axes(n)
    x = np.arange(n)*8/n
    left = np.zeros(n, int)
    right = np.full(n, n+1, int)
    for _ in range(n.bit_length()):
        j = (left+right)//2
        a = r*tab[:-1, 3]/(r*tab[:-1, 3]+(1-r)*tab[j, 3])
        ok = (2/3)*(a*x-(1-a)*j*(8/n)) > DELTA+1.e-11
        left, right = np.where(ok, j, left), np.where(ok, right, j)
    return r*np.diff(tab[:, 0]) @ tab[left, 2]+(1-r)*np.diff(tab[:, 2]) @ tab[left, 0]


def control():
    g = np.array([C.interp(row)(S) for row in COST])
    diff = g[:4, None]-g[None, :4]
    assert np.max(abs(diff)) < .8*DELTA
    small = np.minimum(g[:4, None], g[None, :4])
    pos = C.upper(C.pair[1])(S)
    neg = C.upper(C.pair[0])(S)
    base = C.interp(C.base)
    full = C.upper(C.full)

    def price(r):
        pp = np.array([mass(p) for p in r])
        nn = np.array([mass(1-p) for p in r])
        assert (pp+nn <= 1).all()
        low = 2*base(r)+small+np.where(diff > 0, pp, nn)*abs(diff)
        high = 2*full(r)+np.maximum(pos, neg)-np.where(pos < neg, pp, nn)*abs(pos-neg)
        return low, high

    w, h, l = clue(S)
    a, b = price(S)
    c, d = price(h)
    e, f = price(l)
    sign = 6.605+np.minimum(a, .02+w*c+(1-w)*e).mean(axis=2)-ROUND
    sign_hi = 6.605+np.minimum(b, .02+w*d+(1-w)*f).mean()+ROUND
    lo = 6.605+np.mean(np.minimum(2*base(S), ask(lambda r: 2*base(r)))+g[4])-ROUND
    hi = 6.605+np.mean(np.minimum(2*full(S), ask(lambda r: 2*full(r)))+np.minimum(pos, neg))+ROUND
    return sign, sign_hi, [lo, hi], np.max(abs(diff))


if __name__ == '__main__':
    print(control())
