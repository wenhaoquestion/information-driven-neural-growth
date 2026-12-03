"""Finite joint distribution of three R22 split decisions at four panel-end looks."""

from collections import defaultdict
from itertools import product
from math import comb, exp, fsum, isclose, log, log1p

import numpy as np


GRID = (-1.5, -1, -0.5, -0.25, -0.125, 0, 0.125, 0.25, 0.5, 1, 1.5)
A, B = log(20), log(10)
N, H = 24, 4
NAMES = ("I", "P", "T")
both, discord = exp(0.8), 2 * exp(-0.4)
M = (both + discord / (1 + exp(-0.45))) / (1 + both + discord)


def shifted(b):
    return M * exp(b) / (1 - M + M * exp(b))


TABLE = np.array(
    [(shifted(0), shifted(0)), (shifted(0.5), shifted(0.5)), (shifted(0), shifted(1.5))]
)


def gains(k, l, r, n=N):
    wins = np.array([l, r])
    ll = np.log(TABLE) @ wins + np.log1p(-TABLE) @ (k * n - wins)
    w, f, d = ll[2] - ll[0], ll[1] - ll[0], ll[2] - ll[1]
    assert abs(w - f - d) < 1e-11
    return w, f, d


def decisions(w, f, d, k, h=H, barriers=(A, B)):
    a, b = barriers
    whole = w >= a
    refit = 1 if f >= a else 0
    close = whole or w <= -a or k == h
    patient_close = (whole and d >= b) or w <= -a or k == h
    u = (2 if whole else refit) if close else None
    m = (2 if whole and d >= b else refit) if close else None
    p = (2 if whole and d >= b else refit) if patient_close else None
    return u, m, p


def nomination():
    # Four 48-reading histories with 96 available A labels per child in total.
    def ll(b, n, k):
        return k * log(shifted(b)) + (n - k) * log1p(-shifted(b))

    choose = lambda n, s: max(GRID, key=lambda b: ll(b, n, s))
    assert (choose(96, 64), choose(96, 86), choose(192, 150)) == (0, 1.5, 0.5)
    assert ll(0, 96, 64) + ll(1.5, 96, 86) > ll(0.5, 192, 150)


def bins(n, p):
    return np.array([comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1)])


def enumerate_stops(theta, n=N, h=H, barriers=(A, B)):
    left, right = (bins(n, p) for p in theta)
    alive = {(None, None, 0): np.ones((1, 1))}
    out = defaultdict(float)
    for k in range(1, h + 1):
        size = k * n + 1
        after = defaultdict(lambda: np.zeros((size, size)))
        rules = {}
        for l, r in product(range(size), repeat=2):
            rules[l, r] = decisions(*gains(k, l, r, n), k, h, barriers)
        for meta, prior in alive.items():
            mass = np.apply_along_axis(np.convolve, 0, prior, left)
            mass = np.apply_along_axis(np.convolve, 1, mass, right)
            for (l, r), w in np.ndenumerate(mass):
                if w == 0:
                    continue
                u, m, p = rules[l, r]
                if meta[2]:
                    used = meta
                elif m is not None:
                    used = u, m, k
                else:
                    used = meta
                if p is None:
                    after[used][l, r] += w
                else:
                    assert used[2] > 0
                    out[(*used, p, k)] += w
        alive = after
    assert not alive and isclose(fsum(out.values()), 1, abs_tol=2e-13)
    assert all(m != 2 or (p == 2 and j == k) for (u, m, j, p, k) in out)
    return out


def walk(path, n=N, barriers=(A, B)):
    u = m = p = None
    j = k = 0
    l = r = 0
    record = []
    for step, (a, b) in enumerate(path, 1):
        l += a
        r += b
        wf = gains(step, l, r, n)
        ur, mr, pr = decisions(*wf, step, len(path), barriers)
        record.append(tuple(round(x, 4) for x in wf))
        if m is None and mr is not None:
            u, m, j = ur, mr, step
        if pr is not None:
            p, k = pr, step
            break
    return (u, m, j, p, k), record


def exhaustive_check():
    n, h = 1, 3
    theta = TABLE[1]
    one = list(product(range(n + 1), repeat=2))
    for barriers in ((A, B), (0.45, 0.32)):
        direct = defaultdict(float)
        for path in product(one, repeat=h):
            prob = np.prod([bins(n, theta[0])[l] * bins(n, theta[1])[r] for l, r in path])
            direct[walk(path, n, barriers)[0]] += prob
        fast = enumerate_stops(theta, n, h, barriers)
        if barriers != (A, B):
            assert any(j < k for (u, m, j, p, k) in direct)
        assert set(fast) == set(direct) and max(abs(v - fast[k]) for k, v in direct.items()) < 1e-12


def witnesses():
    for future, expected in (
        ((16, 22), (2, 1, 1, 2, 2)),
        ((18, 18), (2, 1, 1, 1, 4)),
        ((9, 18), (2, 1, 1, 0, 4)),
    ):
        path = [(19, 22)] + [future] * 3
        actual, stages = walk(path)
        assert actual == expected
        print(
            "path",
            path,
            "unguarded/matched/shared close/patient/patient close",
            actual,
            "gains W/F/D",
            [[float(x) for x in row] for row in stages],
        )
    assert decisions(A, A, 0, 1) == (2, 1, None)
    assert decisions(A, 0, A, 1) == (2, 2, 2)
    # Identity checks at every sign of a whole gain, including inclusive thresholds.
    for w in (-A, -0.5, 0.0, 0.5, A):
        for j in (1, H):
            u, m, p = decisions(w, 0, w, j)  # P=I
            assert u == m == p
            _, m, p = decisions(w, w, 0, j)  # T=P
            assert m != 2 and p != 2


def summarize(truth, dist):
    cost = -32 * (truth * np.log(TABLE) + (1 - truth) * np.log1p(-TABLE)).sum(axis=1)

    def expect(fn):
        return fsum(p * fn(u, m, j, c, k) for (u, m, j, c, k), p in dist.items())

    print("fresh 64-row expected losses I/P/T", *(f"{v:.7f}" for v in cost))
    for field, title in ((0, "unguarded"), (1, "matched"), (3, "patient")):
        freq = [fsum(v for key, v in dist.items() if key[field] == z) for z in range(3)]
        stage = 2 if field != 3 else 4
        mean = fsum(key[stage] * v for key, v in dist.items())
        print(
            title,
            "I/P/T",
            *(f"{v:.7f}" for v in freq),
            "mean stages",
            f"{mean:.7f}",
            "expected excess first common panel",
            f"{sum(freq * (cost - min(cost))):.7f}",
        )
    print("paired matched->patient I/P/T rows then columns")
    for a in range(3):
        print(*(f"{expect(lambda u, m, j, c, k: m == a and c == b):.7f}" for b in range(3)))
    waiting = expect(lambda u, m, j, c, k: (k - j) * (cost[0] - cost[m]))
    after = expect(lambda u, m, j, c, k: cost[c] - cost[m])
    print(
        "initial split screened",
        f"{expect(lambda u, m, j, c, k: u == 2 and m != 2):.7f}",
        "later promoted",
        f"{expect(lambda u, m, j, c, k: m != 2 and c == 2):.7f}",
        "additional stages",
        f"{expect(lambda u, m, j, c, k: k - j):.7f}",
    )
    print(
        "patient-minus-matched cost during additional waiting / per panel after both close / total through one",
        *(f"{v:.7f}" for v in (waiting, after, waiting + after)),
    )


if __name__ == "__main__":
    nomination()
    exhaustive_check()
    witnesses()
    print("A probabilities by law and child", TABLE)
    for name, theta in zip(NAMES, TABLE):
        print("truth", name)
        summarize(theta, enumerate_stops(theta))
