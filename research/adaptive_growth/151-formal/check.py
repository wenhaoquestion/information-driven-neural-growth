"""Exact integer and rational checks for pooled and individual deadlines."""

from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb
from typing import NamedTuple

import cap_check
import previous


class Stats(NamedTuple):
    timeout: F       # any unfinished edit
    boundary: F      # all done, last completed at exactly the cap
    reads: F
    unfinished: F
    wrong: F         # expected number of wrong agreements
    bill: F


def stats(d, m, cap, timeout, boundary, reads, unfinished, wrong):
    assert 0 <= timeout <= 1 and 0 <= boundary <= 1-timeout
    assert timeout <= unfinished <= m*timeout
    assert 0 <= wrong <= m-unfinished and 0 <= reads <= cap
    bill = reads + (2 << d)*(wrong+unfinished/2)
    return Stats(timeout, boundary, reads, unfinished, wrong, bill)


@lru_cache(None)
def duration(d, h, r, t, cap):
    # Distribution of the time for t full attempts if service continued.
    # At h=2, 2dt successful two-read excursions and any failed ones.
    base = t*(2*d*h+2*r)
    assert h in (1, 2) and base <= cap
    if h == 1:
        return F(1), F(cap == base), F(cap-base)
    successes = 2*d*t
    pairs = (cap-base)//2
    cdf = at = saved = 0
    mass = 50**successes * 64**pairs
    for f in range(pairs+1):
        left = cap-base-2*f
        cdf += mass
        if left == 0:
            at += mass
        saved += left*mass
        if f < pairs:
            num = mass*14*(successes+f)
            den = 64*(f+1)
            mass, rem = divmod(num, den)
            assert rem == 0
    scale = 64**(successes+pairs)
    return F(cdf, scale), F(at, scale), F(saved, scale)


@lru_cache(None)
def attempts(d, h, r, m, cap):
    p = F(1, 1+7**h)
    a = (1-p)**(2*d)
    e = F(sum(comb(r, j)*7**j for j in range(r//2+1)), 8**r)
    good = a*(1-e)**2 + (1-a)*e*(1-e)
    bad = a*e**2 + (1-a)*e*(1-e)
    accept = good+bad
    reject = 1-accept
    done = [F(0)]*(m+1)
    boundary = saved = F(0)
    for t in range(1, cap//(2*d*h+2*r)+1):
        cdf, at, surplus = duration(d, h, r, t, cap)
        for s in range(1, min(m, t)+1):
            prob = comb(t-1, s-1)*accept**s*reject**(t-s)
            done[s] += prob*cdf
            if s == m:
                boundary += prob*at
                saved += prob*surplus
    completed = sum(done)
    return stats(d, m, cap, 1-done[m], boundary, cap-saved, m-completed,
                 completed*bad/accept)


def separate(d, h, r, m, k):
    x = attempts(d, h, r, 1, k)
    # Spending exactly mk with no timeout requires m exact-boundary finishes.
    return stats(d, m, m*k, 1-(1-x.timeout)**m, x.boundary**m,
                 m*x.reads, m*x.unfinished, m*x.wrong)


def convolution(d, h, r, maxcap, menus):
    # Independent reconstruction by exact stopping time. First branch
    # on every raw flip for one edit, then convolve consecutive finishes.
    one, err = cap_check.raw_dp(d, h, r, maxcap, 0)
    assert (one, err) == cap_check.raw_dp(d, h, r, maxcap, 1)
    steps = [(t, x, err[t]) for t, x in enumerate(one) if x]
    reach = [1]+[0]*maxcap
    count = [0]*(maxcap+1)
    mistakes = [0]*(maxcap+1)
    for m in range(1, max(menus)+1):
        ends = [0]*(maxcap+1)
        for start, w in enumerate(reach):
            if not w:
                continue
            for length, x, y in steps:
                t = start+length
                if t > maxcap:
                    break
                ends[t] += w*x
                mistakes[t] += w*y
        reach = ends
        for t, x in enumerate(ends):
            count[t] += x
        for cap in menus.get(m, []):
            scale = 8**cap

            def extend(weights):
                return sum(w << (3*(cap-t)) for t, w in enumerate(weights[:cap+1]))

            unused = extend([(cap-t)*w for t, w in enumerate(ends[:cap+1])])
            out = stats(d, m, cap, 1-F(extend(ends), scale), F(ends[cap], scale),
                        cap-F(unused, scale), m-F(extend(count), scale),
                        F(extend(mistakes), scale))
            assert out == attempts(d, h, r, m, cap)


def report(label, x):
    print(f"  {label} timeout={x.timeout} boundary={x.boundary}")
    print(f"    reads={x.reads} unfinished={x.unfinished} wrong={x.wrong} bill={x.bill}")


def compare(d):
    caps = (22, 30) if d == 4 else (42, 126)
    sizes = (1, 2, 4, 8)
    menus = {m: [m*k for k in caps] for m in sizes}
    for h, r in [(2, 3), (1, 1) if d == 4 else (2, 5)]:
        convolution(d, h, r, max(sizes)*max(caps), menus)
        for k in caps:
            old = cap_check.sequential(d, h, r, k)
            single = attempts(d, h, r, 1, k)
            assert single[:3] == old[:3] and single.wrong+single.unfinished/2 == old[3]
            for m in sizes:
                pool = attempts(d, h, r, m, m*k)
                alone = separate(d, h, r, m, k)
                if m == 1:
                    assert pool == alone
                guess = m*(1 << d)
                costs = {"pool": pool.bill, "separate": alone.bill, "guess": F(guess)}
                winners = [s for s in costs if costs[s] == min(costs.values())]
                print(f"d={d} h={h} r={r} m={m} k={k} K={m*k} guess={guess} "
                      f"pool_minus_separate={pool.bill-alone.bill} winners={winners}")
                report("pool", pool)
                report("separate", alone)
    print(f"All matched deadlines d={d} passed both recursions")

def interleaved():
    # Uniform product of the single-edit five-site prior on two edits.
    rows, _, _ = previous.matrix(4, 32)
    sites = [(1 << a, 0) for a in range(4)]+[(0, 8)]
    sample = [rows[32*i+2*j+b] for i, j in sites for b in (0, 1)]
    m, s, K = 2, len(sites), 10
    for local in [5, 10]:
        h = local//s
        totals = [0, 0]
        mass = reads = 0
        for ys in product(range(2), repeat=K):
            state, used, ref = 0, [0, 0], [1, 1]
            w = [[1]*len(sample) for _ in range(m)]
            for t, y in enumerate(ys):
                a = (state+t) % 2
                if used[a] == local:
                    a = 1-a
                used[a] += 1
                u, v = sites[(state+t) % s]
                q = [2*(state % 4), 14, 136+64*(16*u+v)+2*(state % 32)][t % 3]+t % 2
                ref[a] *= 7 if q % 2 == y else 1
                for j, row in enumerate(sample):
                    w[a][j] *= 7 if row[q] == y else 1
                state = 2*state+y
            assert max(used) <= local and sum(used) == K
            mass += sum(w[0])*sum(w[1])
            for i in range(m):
                act = (state >> i) & 1
                error = sum(w[i][1-act::2])
                assert (7+6*h)*s*ref[i] <= 7**(h+1)*error+6*used[i]*ref[i]
                totals[i] += error*sum(w[1-i])
                reads += used[i]*sum(w[i])*sum(w[1-i])
        assert mass == (2*s)**m * 8**K and reads == K*mass
        bound = F((7+6*h)*s-6*local, 2*s*7**(h+1))
        assert min(F(x, mass) for x in totals) >= bound
        print(f"Interleaved d=4 m=2 K={K} local={local} paths={2**K} "
              f"mean_errors={F(sum(totals), mass)} lower={m*bound}")


def simple_bound():
    for d in range(3, 129):
        # Least odd h >= 8 log2(d), using integer arithmetic.
        h = (d**8-1).bit_length()
        h += 1-h % 2
        q = cap_check.majority(h)
        reject, wrong = cap_check.validation(d, q, 2*d+1)
        assert reject*4*d <= 1 and wrong*2**d <= 1
        t = 1
        while d**t < 2**d:
            t += 1
        assert 4**t * reject**t <= F(1, 2**d)
    print("Simple rejection bounds and timeout thresholds d=3..128 passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    compare(4)
    compare(8)
    for label, x in [("pool", attempts(4, 2, 3, 2, 60)), ("separate", separate(4, 2, 3, 2, 30))]:
        print("Public example in millionths", label,
              *(round(v*10**6) for v in (x.reads, x.unfinished, x.bill)))
    interleaved()
    simple_bound()
