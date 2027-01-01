"""Exact cell bounds for arbitrary receivers retaining the two fresh signs."""
from fractions import Fraction as F
from functools import cache
from itertools import product
from pathlib import Path
import json

S = (-1, 1)
R = tuple(product(S, repeat=2))


@cache
def parts(n):
    if not n:
        return ((),)
    return tuple(t+(i,) for t in parts(n-1) for i in range(min(4, max(t, default=-1)+2)))


def norm(seq):
    seen = {}
    return tuple(seen.setdefault(i, len(seen)) for i in seq)


@cache
def refinements(p):
    return [a for a in parts(4) if norm(zip(a, p)) == a]


def separates(t):
    return len({(x, j) for (x, _), j in zip(R, t)}) == len(set(t))


def weights(x, u):
    return tuple((7 if a == x else 1)*(7 if b == u else 1) for a, b in R)


def stats(w, z):
    mass, loss = [0], [0]
    for m in range(1, 1 << len(w)):
        inds = [i for i in range(len(w)) if m >> i & 1]
        n = sum(w[i] for i in inds)
        d = sum(w[i]*w[j]*(z[i]-z[j])**2 for i in inds for j in inds if i < j)
        mass.append(n)
        loss.append(F(d, 1024*n))
    return mass, loss


@cache
def blocks(t):
    return tuple(sum(1 << i for i, k in enumerate(t) if k == j) for j in set(t))


def bits(m):
    if len(m) < 3:
        return 0
    return sum(m) - (max(m) if len(m) == 3 else 0)


def price(t, table, n):
    cells = blocks(t)
    return (F(bits([table[0][c] for c in cells]), 40) + sum(table[1][c] for c in cells))/n


def rate(t, w):
    return F(bits([sum(v for v, a in zip(w, t) if a == c) for c in set(t)]), 40*sum(w))


def collision(f, w):
    return F(sum(w[i]+w[i+2] for i in (0, 1) if f[i] == f[i+2]), sum(w))


def update(row, k, v):
    if k not in row or v < row[k]:
        row[k] = v


@cache
def relay(u, w, off, debit):
    # J must separate X within each H class, at common (Y,W) or common Y.
    # off = -1 or 1 discloses W. Zero varies both values.
    rows = [(x, a, b) for b in S if not off or b == off for x, a in R]
    wt = [k*(7 if w == b else 1) for b in S if not off or b == off for k in weights(1, u)]
    table = stats(wt, [4*x+9*(a+b) for x, a, b in rows])
    costs = {}
    for j in parts(len(rows)):
        if len({(x, v) for (x, a, b), v in zip(rows, j)}) > len(set(j)):
            continue
        price_j = price(j, table, sum(wt))
        if debit and not off:
            assert u == w == 0
            # Pair equal-weight rows of opposite W with the same word, at fixed X.
            paired = 2*sum(min(sum(n for n, k, (x, a, v) in zip(wt, j, rows)
                                   if k == c and v == b) for b in S) for c in set(j))
            price_j += debit*F(paired, sum(wt))
        matches = [refinements(norm(j[i:i+4])) for i in range(0, len(j), 4)]
        for pair in product(*matches):
            update(costs, pair, price_j)
    return costs


@cache
def early(u, w, debit=0, portion=0):
    p, q = weights(1, u), weights(1, w)
    allowed = [t for t in parts(4) if separates(t)]
    assert len(allowed) == 4
    odd = stats(q, [4*y+9*v for y, v in R])
    out = {}
    for h in allowed:
        right = rate(h, q)+min(price(g, odd, sum(q)) for g in allowed if h in refinements(g))
        for pair in product(allowed, repeat=2):
            left = sum(q[k]*rate(pair[k % 2], p) for k in range(4))/sum(q)
            for k in range(4):
                c = h[k] == h[k ^ 1]
                j = relay(u, w, 0 if c else R[k][1], debit)[pair if c else (pair[k % 2],)]
                left += q[k]*j/sum(q)
            update(out, h, left+(1-portion)*right)
    return min(out.values())


@cache
def last_even(u, y0, blind):
    # W is disclosed. If H merges Y vary both Y, forcing a common second book.
    ys = S if blind else (1,)
    wt = [m*(7 if y == y0 else 1) for y in ys for m in weights(1, u)]
    table = stats(wt, [4*(x+y)+9*r for y in ys for x, r in R])
    result = {}
    for j in parts(len(wt)):
        req = norm(zip(j[:4], j[-4:]))
        v = price(j, table, sum(wt))
        for f in refinements(req):
            update(result, f, v)
    return result


@cache
def last_odd(w, x, merged):
    xs = S if merged else (1,)
    wt = [m*(7 if a == x else 1) for a in xs for m in weights(1, w)]
    table = stats(wt, [16*a+4*y+9*b for a in xs for y, b in R])
    result = {}
    for g in parts(len(wt)):
        req = norm(zip(g[:4], g[-4:]))
        v = price(g, table, sum(wt))
        for h in refinements(req):
            update(result, h, v)
    return result


def terminal(u, w, x, y, credit):
    p, q = weights(1, u), weights(y, w)
    even = [min(rate(f, p)+credit*collision(f, p)+v for f, v in last_even(u, y, blind).items())
            for blind in (False, True)]
    choices = {}
    for h in parts(4):
        left = sum(m*even[h[k] == h[k ^ 2]] for k, m in enumerate(q))/sum(q)
        right = rate(h, q)+min(last_odd(w*y, x*y, b)[h if y == 1 else norm(h[::-1])]-b*credit for b in (0, 1))
        choices[h] = left+right
    return min(choices.values())



def scalar(w):
    p = weights(1, w)
    tab = stats(p, [9*a for _, a in R])
    return min(rate(g, p)+price(g, tab, sum(p)) for g in parts(4) if separates(g))


if __name__ == '__main__':
    print(scalar(0), scalar(1))
    grid = {}
    for i in range(11):
        portion = F(i, 10)
        debit = portion*(scalar(0)-scalar(1))
        first = early(0, 0, debit)
        second = portion*scalar(1)+sum(early(u, w, 0, portion) for u, w in R)/4
        print(i, float(first), float(second), float(first+second))
        grid[i] = (first, second)
    first, second = max(grid.values(), key=sum)
    choices = {}
    for i in range(21):
        credit = F(i, 1000)
        last = sum(terminal(u, w, x, y, credit) for u, w, x, y in product(S, repeat=4))/16
        total = F(7221, 1024)+3*(first+second+last)
        print(i, float(last), float(total))
        choices[i] = (last, total)
    Path('floor.json').write_text(json.dumps(dict(early=grid, credits=choices),
                                            indent=2, default=str)+'\n')
