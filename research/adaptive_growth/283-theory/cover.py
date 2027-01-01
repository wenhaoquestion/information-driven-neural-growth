"""Integer upper bound over every advance pair. No numerical optimizer."""
from functools import cache
from fractions import Fraction as Q
from math import comb

from laws import W, experiment

K = 16
unit = 10**20
grid = 1000
scale = unit*grid**2
C = 9*Q(24, 25)**2
low, high = Q(".49266012844"), Q(".49266012845")
tl, th = Q("9.1073596612"), Q("9.1073596613")
assert 36*(1-Q(".96")*low)**2 > 10 > 36*(1-Q(".96")*high)**2 > 0
assert tl**2 < 10*(3*Q(".96"))**2 < th**2
assert high < Q(1, 2) and max(1-low, high) <= Q(512, grid)
hl, hh = low*(1-low), high*(1-high)


def ceil(q):
    return -(-q//1)


def terms(x, y):
    # Weighted per-word improvements before the reply charges.
    d = y-x
    s = (1-high)*x+low*y
    G = ceil(unit*d*(tl*hl if d < 0 else th*hh))
    H = ceil(unit*2*C*d*(hl if d < 0 else hh))
    J = ceil(-unit*4*C*d*(hh if d < 0 else hl))
    return G*grid**2, H*grid, J*grid, (unit*C*s)//1, (unit*s/100)//1*grid**2


def prepare(rows):
    table = []
    for k in range(K+1):
        layer = []
        for j in range(k+1):
            layer.append(terms(*(sum(w*t**j*(1-t)**(k-j) for t, w in row.items())
                                 for row in rows)))
        table.append(layer)
    return table


pascal = [[comb(k, j) for j in range(k+1)] for k in range(K+1)]


def best(table, p, q):
    # Offsets are p/grid and q/grid. Each improvement uses scale.
    pp, qq = p*p, 2*q*q
    terminal = [[max(g+h*p-b*pp, z*q-b*qq) for g, h, z, b, fee in layer]
                for layer in table]
    totals = [terminal[0][0]]
    for a in range(1, K+1):
        value = -a*table[0][0][-1]
        for j in range(a+1):
            fee = table[a][j][-1]
            opt = terminal[a][j]
            for l in range(1, K-a+1):
                layer = terminal[a+l]
                gross = sum(count*layer[j+i] for i, count in enumerate(pascal[l]))
                opt = max(opt, gross-l*fee)
            value += pascal[a][j]*opt
        totals.append(value)
    return max(totals)


def certify(rows, flag):
    neg, pos = [prepare(rows[flag, sign]) for sign in (-1, 1)]
    zeros = sum(rows[flag, 0][0].values())
    assert rows[flag, 0][0] == rows[flag, 0][1]
    weight = (unit*C*zeros)//1

    @cache
    def evaluate(p, q):
        val = best(neg, p, q)+best(pos, p, q)-weight*min(p*p, 2*q*q)
        return Q(val, scale*W[flag])

    leaves = []

    def visit(p, q, width):
        corner = max(evaluate(p+i, q+j) for i in (0, width) for j in (0, width))
        # Each fixed decision tree is a separable quadratic. Interpolating
        # four corners loses at most this amount, uniformly over trees.
        allowance = C*width**2/(2*grid**2)
        bound = ceil(10**6*(corner+allowance))
        if bound <= 9980:
            leaves.append((flag, p, q, width, ceil(corner*10**6), bound))
            return
        assert width > 1, (flag, p, q, width, float(corner))
        half = width//2
        for i in (0, half):
            for j in (0, half):
                visit(p+i, q+j, half)

    visit(0, 0, 512)
    assert sum(row[3]**2 for row in leaves) == 512**2
    return leaves


if __name__ == "__main__":
    print("warning,p,q,width,corner_upper_millionths,box_upper_millionths")
    rows = experiment()
    for flag in (0, 1):
        for row in certify(rows, flag):
            print(*row, sep=",")
