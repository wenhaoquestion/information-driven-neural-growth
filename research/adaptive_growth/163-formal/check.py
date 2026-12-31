"""Synchronized costs. Run via verify.sh with the pinned earlier controls."""

from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import comb, prod
from typing import NamedTuple

import cap_check as single
import pool_check as pool


def fee(d, t):
    return 2*d*t+2*d+1 if t else 0


@lru_cache(None)
def retry_error(d, t):
    if not t:
        return F(1, 2)
    q = single.majority(2*d+1)
    hit = (1-single.majority(t))**(2*d)
    return hit*q+(1-hit)*(1-q)  # b = 1


def menu(d, count, reserve, separate):
    sizes = [0]+list(range(1, 2*d+2, 2))
    scores = {}
    for ts in combinations_with_replacement(sizes, count):
        prices = [fee(d, t) for t in ts]
        if (max(prices, default=0) if separate else sum(prices)) <= reserve:
            scores[ts[::-1]] = sum(prices)+(2 << d)*sum(retry_error(d, t) for t in ts)
    best = min(scores.values())
    return sorted(ts for ts, v in scores.items() if v == best)


def fill(d, count, reserve):
    sizes = []
    for _ in range(count):
        t = max((t for t in range(1, 2*d+2, 2) if fee(d, t) <= reserve), default=0)
        sizes.append(t)
        reserve -= fee(d, t)
    return tuple(sizes)


class Bill(NamedTuple):
    any_guess: F
    guesses: F
    fees: F
    wrong_agreements: F
    retry_errors: F
    bill: F


def priced(d, any_guess, guesses, fees, wrong, retry):
    return Bill(any_guess, guesses, fees, wrong, retry,
                fees+(2 << d)*(wrong+retry+guesses/2))


def analytic(d, m, h, K, plan):
    reject, wrong = single.validation(d, single.majority(h), h)
    fees = m*F(2*d*h+2*h)
    any_guess = guesses = retry = F(0)
    for s, ts in enumerate(plan):
        assert len(ts) == s and all(not t or t in range(1, 2*d+2, 2) for t in ts)
        address = d*sum(ts)
        batches = [m*d*h, m*d*h, 2*m*h, address, address, (s-ts.count(0))*(2*d+1)]
        assert sum(batches) <= K
        w = comb(m, s)*reject**s*(1-reject)**(m-s)
        any_guess += w*(0 in ts)
        guesses += w*ts.count(0)
        fees += w*sum(batches[3:])
        retry += w*sum(retry_error(d, t) for t in ts if t)
    return priced(d, any_guess, guesses, fees, m*wrong, retry)


# Independent enumeration. Propagate raw 7:1 answer weights through
# each majority and enumerate ordered agreement/rejection patterns.
@lru_cache(None)
def vote(t, bit):
    counts = [1]
    for _ in range(t):
        nxt = [0]*(len(counts)+1)
        for ones, x in enumerate(counts):
            nxt[ones+bit] += 7*x
            nxt[ones+1-bit] += x
        counts = nxt
    assert sum(counts) == 8**t
    return (F(sum(counts[:t//2+1]), 8**t), F(sum(counts[t//2+1:]), 8**t))


@lru_cache(None)
def hit_law(d, t):
    hit = F(1)
    for a in range(2*d):
        bit = a % 2
        hit *= vote(t, bit)[bit]
    return (1-hit, hit)


@lru_cache(None)
def outcomes(d, h, b):
    # Indices for correct agreement, wrong agreement and disagreement.
    mass = [F(0)]*3
    for hit, w in enumerate(hit_law(d, h)):
        left, right = (b, b) if hit else (0, 1)
        for x, y in product(range(2), repeat=2):
            mass[2 if x != y else int(x != b)] += w*vote(h, left)[x]*vote(h, right)[y]
    assert sum(mass) == 1
    return mass


@lru_cache(None)
def last_error(d, t, b):
    return sum(w*vote(2*d+1, b if hit else 0)[1-b]
               for hit, w in enumerate(hit_law(d, t)))


@lru_cache(None)
def patterns(d, h, bits):
    ans = []
    for state in product(range(3), repeat=len(bits)):
        mass = prod(outcomes(d, h, b)[x] for b, x in zip(bits, state))
        pending = tuple(b for b, x in zip(bits, state) if x == 2)
        ans.append((mass, state.count(1), pending))
    assert sum(w for w, _, _ in ans) == 1
    return ans


@lru_cache(None)
def enumerate_bits(d, m, h, K, plan):
    bills = []
    for bits in product(range(2), repeat=m):
        timeout = guesses = fees = wrong = retry = F(0)
        for w, a, pending in patterns(d, h, bits):
            ts = plan[len(pending)]
            cost = m*(2*d+2)*h
            err = F(0)
            for t, b in zip(ts, pending):
                if t:
                    cost += 2*d*t+2*d+1
                    err += last_error(d, t, b)
            assert cost <= K
            timeout += w*(0 in ts)
            guesses += w*ts.count(0)
            fees += w*cost
            wrong += w*a
            retry += w*err
        bills.append(priced(d, timeout, guesses, fees, wrong, retry))
    assert bills[-1].bill == max(x.bill for x in bills)
    return bills[-1]


def row(label, values):
    print(" ", label, *(f"{name}={value}" for name, value in values._asdict().items()),
          "millionths="+str(round(values.bill*10**6)))


def compare(d, m, h, lead, orient):
    R = 2*d+1
    P = 2*d*h+2*h
    for t in [0, 1, 3, R]:
        C = fee(d, t)
        K = m*(P+C)
        print(f"d={d} m={m} h={h} t={t} cap={K} equal={P+C}")
        counts = range(m+1)
        plans = {"fill": tuple(fill(d, s, m*C) for s in counts)}
        for name in ("pool", "separate"):
            minimizers = [menu(d, s, C if name == "separate" else m*C,
                               name == "separate") for s in counts]
            print(" ", name, "optimal menus by rejection count", minimizers)
            plans[name] = tuple(opts[0] for opts in minimizers)
        for u in [0, 1, 3, R]:
            if u <= t:
                plans[f"fixed{u}"] = tuple((u,)*s for s in counts)
        print("  fill by rejection count", plans["fill"])
        costs = {"guess": m << d}
        for name, plan in plans.items():
            x = analytic(d, m, h, K, plan)
            assert x == enumerate_bits(d, m, h, K, plan)
            if name.startswith("fixed"):
                u = int(name[5:])
                a = single.six(d, h, h, u, P+fee(d, u))
                assert x.fees == m*a[2] and x.bill == m*(a[2]+(2 << d)*a[4])
            if d == 4 and t == 3 and name == "fill":
                assert plan[3] == (9, 1, 0)
                print("Public check in millionths",
                      *(round(z*10**6) for z in (x.any_guess, x.fees, x.bill)))
            row(name, x)
            costs[name] = x.bill
        walk = pool.attempts(d, lead, orient, m, K)
        costs["walk"] = walk.bill
        row("walk", walk)
        assert costs["pool"] <= min(costs["fill"], costs["separate"])
        assert costs["separate"] <= min(v for k, v in costs.items() if k.startswith("fixed"))
        print("  guess", m << d, "winners", [k for k, v in costs.items()
                                             if v == min(costs.values())])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    compare(4, 3, 3, 1, 1)
    compare(8, 4, 7, 2, 5)
    print("All pattern, cap, worst-bit and fixed-control checks passed")
