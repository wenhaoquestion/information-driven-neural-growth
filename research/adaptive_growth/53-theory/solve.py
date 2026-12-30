"""Exact four-row game with a generated column for each fitted audit rule."""
import json
from fractions import Fraction as F
from functools import cache
from math import comb

RADII = tuple(map(F, "0 1/2 1 3/2 5/3 17/10 2 47/16 3 4 5".split()))
COUNTS = (0, 1, 2, 8, 32, 64)
GRID = 2**20
MASS = 2**50
ROWS = range(4)


def rounded(weights):
    """Nonnegative integer weights summing to MASS. Round cumulative sums."""
    total = sum(weights)
    assert total > 0 and min(weights) >= 0
    last = running = 0
    out = []
    for x in weights:
        running += x
        right = round(MASS*running/total)
        out.append(right-last)
        last = right
    assert last == MASS
    return tuple(out)


@cache
def counts(n):
    cells = []
    for m in range(n+1):
        for j in range(m+1):
            w = comb(n, m)*comb(m, j)*32**(n-m)
            cells.append((w * 19**j * 13**(m-j), w * 25**j * 7**(m-j)))
    assert tuple(map(sum, zip(*cells))) == (64**n, 64**n)
    return cells


class Game:
    def __init__(self, r, n):
        self.e = r.denominator
        self.x = [int(self.e*max(-4, min(4, p+t))) for p in (1, 3) for t in (-r, r)]
        self.cells = counts(n)
        self.scale = 16*(self.e*GRID)**2 * 64**n
        self.oracle = [max(9*(4*self.e+abs(x))**2, 248*self.e**2+18*x*x)
                       * GRID**2 for x in self.x]
        self.columns = {}

    def response(self, prior):
        """Regrets in integer units 1/scale, with posterior fit rounded to GRID."""
        if prior in self.columns:
            return self.columns[prior]
        e, x = self.e, self.x
        p, q = sum(prior[:2]), sum(prior[2:])
        u, v = (prior[0]*x[0]+prior[1]*x[1], prior[2]*x[2]+prior[3]*x[3])
        col = [0]*4
        for a, b in self.cells:
            num, den = a*u + b*v, e*(a*p + b*q)
            if not den:  # unreachable under this prior
                num, den = 0, 1
            fit = (2*GRID*num + den)//(2*den)
            # Select the architecture at the exact mean, then round only its fit.
            if 9*(4*den-abs(num))**2 > 40*den**2:
                intercept = 248*GRID**2 - 18*fit**2
                slope = 36*fit*GRID
            else:
                sign = 1 if num >= 0 else -1
                intercept = 9*(16*GRID**2 - fit**2)
                slope = 18*(sign*4*GRID + fit)*GRID
            for i in ROWS:
                cost = self.oracle[i] - e*(e*intercept+x[i]*slope)
                assert cost >= 0
                col[i] += (a if i < 2 else b)*cost
        self.columns[prior] = tuple(col)
        return self.columns[prior]


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def certify(game, basis, sizes, prior):
    # The dual prior and the primal rule mix are stored at finite precision.
    # Re-evaluate both rounded objects. No assumption of LP convergence.
    active = [(b, size) for b, size in zip(basis, sizes) if b is not None and size]
    weights = rounded([s for _, s in active])
    mix = [(w, b) for w, (b, _) in zip(weights, active) if w]
    upper = max(F(sum(w*game.response(b)[i] for w, b in mix), game.scale*MASS)
                for i in ROWS)
    lower = F(dot(prior, game.response(prior)), game.scale*MASS) - F(9, 32*GRID**2)
    assert lower <= upper
    return upper-lower, dict(prior=prior, mix=mix)


def solve(r, n):
    # Maximize total column mass with row budgets 1 and columns 1 + regret.
    # The four slacks have objective coefficient 0. Use a lexicographic ratio test.
    game = Game(r, n)
    inv = [[F(i == j) for j in ROWS] for i in ROWS]
    basis = [None]*4
    best_gap = 100
    for step in range(1, 161):
        sizes = [sum(row) for row in inv]
        dual = [sum((inv[i][j] for i in ROWS if basis[i] is not None), F(0))
                for j in ROWS]
        j = min(ROWS, key=dual.__getitem__)
        if dual[j] < 0:
            new = None
            vec = [F(i == j) for i in ROWS]
        else:
            new = rounded(dual) if sum(dual) else (MASS//4,)*4
            if sum(dual):
                gap, rec = certify(game, basis, sizes, new)
                if gap < best_gap:
                    best_gap, best = gap, rec
                if gap <= F(1, 10**8):
                    break
            vec = [1+F(c, game.scale) for c in game.response(new)]
            if dot(dual, vec) >= 1:
                break
        direction = [dot(row, vec) for row in inv]
        out = min((i for i in ROWS if direction[i] > 0),
                  key=lambda i: [(v/direction[i]) for v in [sizes[i], *inv[i]]])
        pivot = [v/direction[out] for v in inv[out]]
        for i in ROWS:
            if i != out:
                inv[i] = [a-direction[i]*b for a, b in zip(inv[i], pivot)]
        inv[out], basis[out] = pivot, new
    return dict(r=str(r), n=n, steps=step, **best)


if __name__ == "__main__":
    for radius in RADII:
        for count in COUNTS:
            print(json.dumps(solve(radius, count), separators=(",", ":")), flush=True)
