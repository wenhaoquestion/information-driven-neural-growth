"""Pathwise gate identities for opposite signs, plus an exact count example."""

from itertools import product
from math import comb, exp, isclose, log, log1p
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
from gate_head import gate_branch


def loglike(beta, h, w, labels):
    return sum(y*(base+beta*x)-log1p(exp(base+beta*x))
               for base, x, y in zip(h, w, labels))


def identities():
    # Contrasting logits, signs, and all 64 possible label vectors.
    h = (-2.05, -.75, -.25, .05, 1.05, 1.25)
    w = (-1, 1, 1, -1, 1, -1)
    for old, new in product((-1., -.5, .5, 1.), repeat=2):
        if old*new >= 0.:
            continue
        c = 1+abs(old/new)
        assert c*log(10) > log(20)
        gap = None
        for labels in product((0, 1), repeat=len(h)):
            s, k, t = (loglike(b, h, w, labels) for b in (old, 0., new))
            g, d, a = t-s, k-s, t-k
            delta = g-c*a
            assert delta > 0
            if gap is None:
                gap = delta
            assert isclose(gap, delta, abs_tol=1e-13)
            assert isclose(d, (c-1)*a+delta, abs_tol=1e-13)
    print("Passed all eight opposite-sign moves on all 64 label vectors.")


def count_example():
    n, h = 64, .25
    p = 1/(1+exp(-h-1))
    totals = {c: 0. for c in ("S", "K", "T")}
    strict_veto = 0.
    boundaries = []
    last = None
    for pos in range(n+1):
        labels = (1,)*pos+(0,)*(n-pos)
        s, k, t = (loglike(b, (h,)*n, (1,)*n, labels) for b in (-1., 0., 1.))
        g, d, a = t-s, k-s, t-k
        branch, _ = gate_branch("separate", "replace", n, g, d, a)
        assert (branch=="T") == (a>=log(10))
        mass = comb(n, pos)*p**pos*(1-p)**(n-pos)
        totals[branch] += mass
        if g>=log(20) and branch != "T":
            strict_veto += mass
        if branch != last:
            boundaries.append((pos, branch))
            last = branch
        if pos == 45:
            print(f"45/64 positive: G_ST={g:.8f}, G_SK={d:.8f}, G_KT={a:.8f}, branch={branch}")
    assert boundaries == [(0, "S"), (32, "K"), (46, "T")]
    assert abs(sum(totals.values())-1) < 2e-15
    assert abs(strict_veto-.10315238291312664) < 1e-14
    print("First positive count in each branch:", boundaries)
    print("S, K, T masses", totals, "strict pass and separate veto", strict_veto)


if __name__ == "__main__":
    identities()
    count_example()
