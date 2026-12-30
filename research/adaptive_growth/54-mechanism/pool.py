"""Bounds and implementable bills via binomial order statistics. Standard library."""
import csv
from functools import lru_cache
from fractions import Fraction as F
import sys

from law import (ALPHA, BASE, C, COMPUTE, D, FEE, LATE, M, PREMIUM, R, ROWS,
                 atoms, average, verify)

SIZES = [*range(1, 65), 128, 256, 512, 1024, 4096]
Q = 10**30
TOL = F(1, 10**14)


@lru_cache(maxsize=512)
def tails(n, a):
    """Bin(n,a/D) survival probabilities at 1,...,n, scaled by Q."""
    assert 0 <= a <= D
    if a == D or a == 0:
        return (Q if a else 0,)*n
    m = (n+1)*a//D
    mass = [0]*(n+1)
    mass[m] = Q
    for j in range(m, n):
        mass[j+1] = mass[j]*(n-j)*a//((j+1)*(D-a))
    for j in range(m, 0, -1):
        mass[j-1] = mass[j]*j*(D-a)//((n-j+1)*a)
    total = sum(mass)
    value = 0
    out = []
    for j in range(n, 0, -1):
        value += mass[j]
        out.append(Q*value//total)
    return tuple(reversed(out))


def capped(n, k, a):
    """Expected min(K,Bin(n,a/D)) per installation."""
    return F(sum(tails(n, a)[:k]), Q*n)


def ranks(n, dist):
    """Decompose ordered values into gaps times tail indicators."""
    levels = {}
    for value, weight in dist:
        assert 0 < value < 1
        x = round(value*Q)
        levels[x] = levels.get(x, 0)+weight
    assert sum(levels.values()) == D
    out = [0]*n
    mass = 0
    nxt = sorted(levels, reverse=True)+[0]
    for x, y in zip(nxt, nxt[1:]):
        mass += levels[x]
        for j, t in enumerate(tails(n, mass)):
            out[j] += (x-y)*t
    return out  # scaled by Q squared


def curve(n, mode):
    # Per-installation objective as K varies. Priority recovers inspection
    # charges from the selected high answers, so its intercept is BASE.
    intercept = BASE
    if mode == 'copy':
        intercept += average(lambda r: r.fee*(r.high > C))
    result = [intercept]
    net = 0
    for gain in ranks(n, atoms(mode)):
        net += Q*Q//5-gain
        result.append(intercept + F(net, Q*Q*n))
    return result


def best(curve):
    k = min(range(len(curve)), key=curve.__getitem__)
    assert all(abs(x-curve[k]) > 2*TOL for j, x in enumerate(curve) if j != k)
    return k


def acquisition(n, k, mode):
    if mode == 'copy':
        return average(lambda r: int(not r.fee or r.high > C))
    # Before its turn each optional query is independent of its own sign.
    # Count inspected items by dividing accepted highs by their hit rate.
    total = average(lambda r: int(not r.fee))
    mass = 0
    for r in sorted(ROWS, key=lambda r: -r.high):
        if r.high <= M:
            break
        after = mass + int(r.mult*r.t*2500)
        if r.fee:
            total += (capped(n, k, after)-capped(n, k, mass))/r.t
        mass = after
    return total


def budget(n, k, mode, total):
    bought = acquisition(n, k, mode)
    second = F(k, n)
    used = capped(n, k, int(ALPHA*D))
    clues = FEE*bought
    cap = C*(1+second)
    route = R*(1-second)
    mse = total-clues-cap-route-COMPUTE
    assert 1 < mse < 2 and 0 <= bought <= 1
    return dict(k=k, total=total, gap=total-LATE, mse=mse, clues=clues,
                route=route, compute=COMPUTE, capacity=cap, idle=0,
                missed=ALPHA-used, surplus=second-used)


def solve(n):
    tails.cache_clear()
    curves = {m: curve(n, m) for m in ('bound', 'priority', 'copy')}
    k = {m: best(bills) for m, bills in curves.items()}
    lo = curves['bound']
    assert all(a <= min(b, c)+TOL for a, b, c in zip(*curves.values()))
    lower = lo[k['bound']]-LATE
    upper = min(curves[m][k[m]] for m in ('priority', 'copy'))-LATE
    eligible = [j for j, v in enumerate(lo) if v <= LATE+upper+2*TOL]
    decision = ('late' if lower-TOL > PREMIUM else
                'pool' if upper+TOL < PREMIUM else 'open')
    output = dict(n=n, lower=lower, upper=upper, decision=decision,
                  min_k=min(eligible), max_k=max(eligible), bound_k=k['bound'])
    for m in ('priority', 'copy'):
        b = budget(n, k[m], m, curves[m][k[m]])
        output.update({m+'_'+name: value for name, value in b.items()})
    return output


def fmt(x):
    if isinstance(x, F):
        return f'{float(x):.15f}'
    return x


if __name__ == '__main__':
    verify()
    for n in SIZES:
        row = solve(n)
        if n == 1:
            writer = csv.DictWriter(sys.stdout, fieldnames=row.keys(), lineterminator='\n')
            writer.writeheader()
        writer.writerow({key: fmt(x) for key, x in row.items()})
