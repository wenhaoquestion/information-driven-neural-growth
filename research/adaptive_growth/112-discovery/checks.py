"""Challenge path disclosures, label reduction, lengths and risk independently."""
from functools import cache
from itertools import combinations, product
from fractions import Fraction as Q

from certify import parts, extra, jrows, choices, DEN


def paths(mask):
    @cache
    def propagate(*cuts):
        state = [set() for _ in range(6)]
        before, out = {}, {}
        for t in range(4):
            live = [s | {(i, t)} for i, s in enumerate(state)]
            for k in (1, 2):
                for i in range(6):
                    before[i, t, k] = live[i]
                words = [set() if (i, t, k) in cuts else live[i] for i in range(6)]
                live = [s | words[i-1] for i, s in enumerate(live)]
            for i in range(6):
                out[i, t] = live[i]
                state[i] = live[i] if mask >> i & 1 else set()
        return before, out

    b, out = propagate()
    for t in (1, 2, 3):
        f, h, g, hp, j = (0, t, 1), (5, t, 1), (0, t, 2), (1, t, 1), (1, t, 2)
        x, y, u, w, v = (0, t), (1, t), (4, t-1), (5, t-1), (3, t-1)
        hidden = {x, y, u, w, (4, t), (5, t)}
        assert b[f] & hidden <= {x, u, w}
        assert b[hp] & hidden <= {y, w}
        assert not b[2, t, 1] & hidden
        assert propagate(f)[0][j] & hidden <= {y, w}
        assert not propagate(hp)[0][2, t, 2] & hidden
        assert not propagate(hp, j)[1][2, t] & hidden
        assert (u in b[f]) == bool(mask & 1)
        other = {x, u, v, (5, t), (4, t), (3, t)}
        assert b[f] & other <= {x, u}
        assert b[h] & other <= {u, v, (5, t)}
        assert propagate(h)[0][g] & other <= {u, x}
        assert not propagate(f, g)[1][1, t] & other
        if t < 3:
            held = {x, y, (0, t+1), (1, t+1)}
            assert not propagate(hp, j)[1][4, t+1] & held
            assert not out[4, t+1] & {(0, t+1), (1, t+1)}
            assert not propagate(j)[0][2, t+1, 1] & {x}
            assert not propagate(g)[0][1, t+1, 1] & {(5, t)}
            if not mask & 4:
                assert not propagate(hp)[1][4, t+1] & held
    propagate.cache_clear()


def tables():
    for n in range(1, 9):
        labels = {tuple(sorted(set(p), key=p.index).index(k) for k in p)
                  for p in product(range(4), repeat=n)}
        assert len(labels) == len(parts(n)) and labels == set(parts(n))
    for n in range(1, 5):
        trees = [ls for ls in product([1, 2], repeat=n) if sum(4 >> k for k in ls) <= 4]
        for w in product([1, 7, 49], repeat=n):
            assert extra(range(n), w) == min(sum(a*(k-1) for a, k in zip(w, ls))
                                              for ls in trees)

    def pairwise(js, w, values, domain):
        total = 0
        for label in set(js):
            ids = [k for k in domain if js[k] == label]
            if len(ids) < 2:
                continue
            cross = sum(w[i]*w[j]*(values[i]-values[j])**2 for i, j in combinations(ids, 2))
            total += Q(cross, DEN*sum(w[i] for i in ids))
        return total

    for y, v, ratio in [(1, 0, 7), (0, -1, 7), (1, -1, 49)]:
        rows = jrows(-1, y, v, ratio)
        assert len(rows) == len(parts(8)) == 2795
        wt = [c*w for c in [ratio, 1] for w in [7, 1, 49, 7]]
        target = [4*(x+y*k)+81*(u+v*k) for k in (1, -1)
                  for x, u in product((-1, 1), repeat=2)]
        future = [81*(x+y*k) for k in (1, -1) for x in (-1, 1) for _ in range(2)]
        for j, (req, _, err, _, projection) in zip(parts(8), rows):
            assert pairwise(j, wt, target, range(8)) == err
            if not v:
                assert projection == sum(pairwise(j, wt, future, range(k, 8, 2))
                                         for k in (0, 1))
                for f in parts(4):
                    possible = all(j[a+t] == j[b+t] for t in (0, 4)
                                   for a, b in combinations(range(4), 2) if f[a] == f[b])
                    assert possible == (f in choices(req[0]))


if __name__ == '__main__':
    for m in range(64):
        paths(m)
    tables()
    print('All masks, path cuts, labeled functions, lengths and paired rows passed.')
