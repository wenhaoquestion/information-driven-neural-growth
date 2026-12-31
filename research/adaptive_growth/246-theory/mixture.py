"""Recover a rational three-reply obstruction from a small active set."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

from laws import check, channel, record, header

# Negative, positive, one zero and two zeros are four distinct orbits.
cells = [(-1, 1), (1, -1), (-1, -1), (1, 1),
         (-1, 0), (0, -1), (1, 0), (0, 1), (0, 0)]
basis = []
for line in Path(__file__).with_name("basis.txt").read_text().splitlines():
    r, rates, free, tight = line.split()
    basis.append((int(r), [Q(int(v), 320) for v in rates.split(",")], free, tight))


def unpack(i, z):
    """Use the same linear map to construct the matrix and recover laws."""
    r, u, free, tight = basis[i]
    w = z[0]
    z = list(z)+[Q(0)]*(20-len(z))
    h, g = z[16]+z[17], z[18]+z[19]
    totals = [Q(8-r, 2)*w]*2+[Q(16+r, 2)*w+h+g/2]*2
    totals += [16*w-(h+g)/4]*4+[32*w-h]
    rows = {}

    def add(c, d, l, m, e):
        if m:
            assert (c, d, l) not in rows
            rows[c, d, l] = m, e

    for j, c in enumerate(cells):
        add(c, c, 1, z[1+j], u[2*j+1])
        add(c, c, 0, totals[j]-z[1+j], u[2*j])
    for l in (0, 1):
        for b in (0, 1):
            c = cells[2*r+b]
            add(c, cells[2*r+1-b], l, z[10+l]/2, u[18+l])
            add(c, cells[2*(1-r)+b], l, z[12+l]/2, Q(0))
            add(c, cells[2*(1-r)+1-b], l, z[14+l]/2, Q(1, 4))
        for j in range(4):
            c = cells[4+j]
            add(c, cells[8], l, z[16+l]/4, u[20+l])
            add(cells[8], c, l, z[16+l]/4, u[20+l])
            add(c, cells[4+(j+2)%4], l, z[18+l]/4, u[20+l])
    return rows, totals


def column(i, j):
    r, _, free, tight = basis[i]
    z = [Q(int(t == j)) for t in range(len(free))]
    w = z[0]
    rows, totals = unpack(i, z)
    v = defaultdict(Q)
    v["weight", r] = w
    for t, m in enumerate(totals):
        if tight[t] == "x":
            v[i, "tight", t] = m-z[1+t]
    for l in (0, 1):
        v[i, "changed", l] = -(2+4*l)*w
        v[i, "error", l] = -Q(8 if l else 120, 10)*w
    v[i, "warned"] = -15*w
    for (c, d, l), (m, u) in rows.items():
        s = int(c != d)
        v[i, "error", s] += m*u
        if s:
            v[i, "changed", l] += m
        else:
            v[i, "warned"] += m*l
        orb = (0, 0, 1, 1, 2, 2, 2, 2, 3)[cells.index(d)]
        for k in range(4):
            v["mom", l, orb, k] += (-1)**r*m*(1-u if s else u)**k
    return v


def solve():
    """Exact elimination on the proposed support. Reject missing pivots."""
    coords = [(i, j) for i, (_, _, free, _) in enumerate(basis)
              for j, t in enumerate(free) if t == "x"]
    cols = [column(i, j) for i, j in coords]
    keys = dict.fromkeys(k for v in cols for k in v)
    matrix = [[v[k] for v in cols]+[Q(int(k[0] == "weight"))] for k in keys]
    for j in range(len(coords)):
        h = next(n for n in range(j, len(matrix)) if matrix[n][j])
        matrix[j], matrix[h] = matrix[h], matrix[j]
        matrix[j] = [x/matrix[j][j] for x in matrix[j]]
        for t, row in enumerate(matrix):
            if t != j and row[j]:
                matrix[t] = [x-row[j]*y for x, y in zip(row, matrix[j])]
    assert not any(any(row) for row in matrix[len(coords):])
    answer = [[Q(0)]*len(free) for _, _, free, _ in basis]
    for (i, j), row in zip(coords, matrix):
        assert row[-1] > 0
        answer[i][j] = row[-1]
    return answer


def transform(c, sign, exchange):
    a, b = c
    return (sign*b, sign*a) if exchange else (sign*a, sign*b)


def orbit(rows):
    for sign, swap in product((-1, 1), (False, True)):
        yield {(transform(c, sign, swap), transform(d, sign, swap), l): pair
               for (c, d, l), pair in rows.items()}


if __name__ == "__main__":
    writer = header()
    mass = [0, 0]
    obs = [[defaultdict(Q) for _ in range(5)] for _ in range(2)]
    for i, z in enumerate(solve()):
        r, _, _, _ = basis[i]
        w = z[0]
        rows = {key: (m/w, u) for key, (m, u) in unpack(i, z)[0].items()}
        record(writer, i, r, w, rows)
        mass[r] += w
        for copy in orbit(rows):
            check(copy, r)
            for k in range(5):
                for key, value in channel(copy, k).items():
                    obs[r][k][key] += value*w/4
    assert mass == [1, 1]
    for k in range(5):
        assert (obs[0][k] == obs[1][k]) == (k < 4)
