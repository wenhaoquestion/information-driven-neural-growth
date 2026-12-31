"""Rational lower check via local inequalities. No design or replay imports."""
from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import json

B = (0, 1)
M = range(4)
C = tuple(product(B, repeat=2))
UNIT = 224**2


def mass(a, b):
    return 7 if a == b else 1


@cache
def parts(n):
    # All partitions on <=4 points by normalizing all labelings.
    def normalize(seq):
        labels = {}
        return tuple(labels.setdefault(k, len(labels)) for k in seq)
    assert 1 <= n <= 4
    return sorted({normalize(a) for a in product(M, repeat=n)})


def separate(values):
    # A word must recover the indicated bit. Partition each bit's
    # inputs independently, then combine with disjoint labels.
    keys = sorted(values)
    a, b = [[k for k in keys if values[k] == i] for i in B]
    for p, q in product(parts(len(a)), parts(len(b))):
        if max(p)+max(q) <= 2:
            yield dict(zip(a+b, p+tuple(v+max(p)+1 for v in q)))


def fee(masses):
    n = len(masses)
    total = sum(masses)
    return Q(total if n == 4 else total-max(masses) if n == 3 else 0, 40)


def risk(cell):
    weight = sum(m for m, _ in cell)
    return Q(sum(m*n*(x-y)**2 for i, (m, x) in enumerate(cell)
                 for n, y in cell[:i]), UNIT*weight)


def mode(mask, old, fresh, lag):
    return fresh, (lag if mask & (1 << (old ^ fresh)) else None)


@cache
def history(early, x, r):
    rows = defaultdict(int)
    # Absolute mass has denominator 4*8**3. The final flip decides whether
    # the even receiver's private copy of the old x was overwritten.
    for x0, u0, u, changed in product(B, repeat=4):
        if r == (0 if early and x != x0 else u0):
            ell = 0 if early and changed else x0
            rows[u, ell] += mass(x0, x)*mass(u0, u)*mass(changed, 0)
    return rows


@cache
def now(early, x, r, w, a, b):
    rows = defaultdict(list)
    weights = [defaultdict(int) for _ in range(2)]
    missing = 0
    for (u, ell), m in history(early, x, r).items():
        for X, W, d in product(B, repeat=3):
            wt = m*mass(x, X)*mass(w, W)*mass(0, d)
            f, h = mode(a, x, X, u), mode(b, 0, d, W)
            weights[0][f] += wt
            weights[1][h] += wt
            missing += wt*(h[1] is None)
            rows[h].append(((X, -1 if f[1] is None else u, W), ell, wt, 162*(u+W-1)))
    cost = fee(weights[0].values())+2*fee(weights[1].values())+Q(7*81**2*missing, 16*UNIT)
    for block in rows.values():
        best = None
        for enc in separate({k: k[0] for k, *_ in block}):
            totals, cells = defaultdict(int), defaultdict(list)
            for key, side, m, target in block:
                totals[enc[key]] += m
                cells[enc[key], side].append((m, target))
            val = fee(totals.values())+sum(risk(cell) for cell in cells.values())
            if best is None or val < best:
                best = val
        cost += best
    return cost/(16*8**6)


@cache
def terminal(X, p, q):
    # Exact probability numerators with denominator 8*32**2.
    inputs = tuple(product(B, repeat=3))
    weights = [mass(X, f)*(p if u else 32-p)*(q if v else 32-q) for f, u, v in inputs]
    targets = [224*f+162*v-193 for f, u, v in inputs]
    best, profiles = None, set()
    for enc in separate({(f, u): u for f, u in C}):
        groups = defaultdict(list)
        for i, (f, u, _) in enumerate(inputs):
            groups[enc[f, u]].append(i)
        score = fee([sum(weights[i] for i in g) for g in groups.values()])
        winners = []
        for group in groups.values():
            records = []
            for part in parts(len(group)):
                cells = [[i for i, code in zip(group, part) if code == k] for k in set(part)]
                val = fee([sum(weights[i] for i in cell) for cell in cells])
                val += sum(risk([(weights[i], targets[i]) for i in cell]) for cell in cells)
                records.append((val, cells))
            value = min(v for v, _ in records)
            score += value
            winners.append([c for v, c in records if v == value])
        if best is None or score < best:
            best, profiles = score, set()
        if score == best:
            for selection in product(*winners):
                row = [None]*8
                for group in selection:
                    for cell in group:
                        mean = Q(sum(weights[i]*targets[i] for i in cell),
                                 sum(weights[i] for i in cell))
                        for i in cell:
                            row[i] = mean
                profiles.add(tuple(row))
    assert len(profiles) == 1
    return best/(8*32**2), profiles.pop()


@cache
def later(early, x, r, v, a, b):
    # Compute the two posterior probabilities from histories directly.
    groups = defaultdict(list)
    for (u, _), m in history(early, x, r).items():
        for X, V, dz in product(B, repeat=3):
            h = mode(a, x, X, u), mode(b, 0, dz, V)
            groups[h].append((m*mass(x, X)*mass(v, V)*mass(0, dz), u, V))
    cost = Q(0)
    for ((X, _), _), rows in groups.items():
        s = sum(m for m, *_ in rows)
        p, q = [Q(sum(m*4*mass(1, row[i]) for m, *row in rows), s) for i in B]
        assert p.denominator == q.denominator == 1
        cost += s*terminal(X, int(p), int(q))[0]
    return cost/(16*8**6)


def check(name):
    early = name == 'Early'
    result = json.loads(Path('replay.json').read_text())[name]
    design = json.loads(Path('search.json').read_text())[name]
    # At each context pair price a future contribution for odd mask 1.
    minimum, loose, gaps = 0, 0, []
    for (x, r), (y, w) in product(C, repeat=2):
        A = {(a, b): now(early, x, r, w, a, b) for a, b in product(M, repeat=2)}
        T = {(a, b): later(early, x, r, w, a, b) for a, b in product(M, repeat=2)}
        base = A[1, 1]+T[1, 1]
        minimum += base
        loose += A[1, 1]+T[3, 1]
        for a, b, c in product(M, repeat=3):
            margin = A[a, b]+T[c, b]+T[a, 1]-T[c, 1]-base
            if (a, b) == (1, 1):
                assert margin == 0
            else:
                assert margin > 0
                gaps.append(margin)
    assert len(gaps) == 960
    assert loose == Q(design['search']['loose'][0]) < minimum
    assert minimum == Q(design['search']['optimum'][0])
    prefix = Q(113763, 401408) if early else Q(3, 10)
    value = Q(6357, 1024)+prefix+3*(minimum+Q(21, UNIT))
    assert value == Q(result['interval'][1]) == Q(result['variants']['3']['bill'])

    # For either fixed Z all combinations occur at mask 1. Distinct
    # optimal reconstructions cannot share an identical two-endpoint state.
    sizes = []
    for X in B:
        profiles, matrix = {}, []
        for p in (4, 9 if early else 7, 25, 28):
            row = ''
            for q in (4, 7, 25, 28):
                vector = terminal(X, p, q)[1]
                row += profiles.setdefault(vector, chr(97+len(profiles)))
            matrix.append(row)
        if X == 0:
            assert matrix == (['abcd', 'efgd', 'ehgd', 'ihjd'] if early else
                              ['abcd', 'ebfd', 'egfd', 'hgid'])
        sizes.append(len(profiles))
    assert sizes == [10 if early else 9]*2
    print(name, 'strict comparisons', len(gaps), 'least margin', min(gaps),
          'profiles', sizes, 'restricted optimum', value)


if __name__ == '__main__':
    for prefix in ('Early', 'Late'):
        check(prefix)
