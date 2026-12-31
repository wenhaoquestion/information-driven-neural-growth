"""Exact costs for late measurements. Run via verify.sh for pinned inputs."""

from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import comb, lcm, prod
from typing import NamedTuple

import control_check as code
import local_check as local
import pool_check as pool
import sync_check as sync


class Option(NamedTuple):
    width: int
    fee: int
    error: F


def success(a, masks):
    # Translation by any transmitted word preserves Hamming distances.
    # For transmission of zero, track each competitor's distance minus
    # the true distance, grouping repeated reads by number of flips.
    size = 1 << a
    scale = lcm(*range(1, size+1))
    data = []
    for mask, copies in Counter(masks).items():
        changes = [x-1 for x in range(1, size) if (mask & x).bit_count() % 2]
        branches = [(copies-2*f, comb(copies, f)*7**(copies-f)) for f in range(copies+1)]
        data.append((changes, branches))
    delta = [0]*(size-1)

    def count(i, mass):
        if i == len(data):
            return 0 if min(delta) < 0 else mass*(scale//(1+delta.count(0)))
        affected, branches = data[i]
        value = 0
        for step, w in branches:
            for j in affected:
                delta[j] += step
            value += count(i+1, mass*w)
            for j in affected:
                delta[j] -= step
        return value

    p = F(count(0, 1), scale*8**len(masks))
    if len(masks) <= 15:
        mat, den, _ = code.confusion(a, masks)
        assert all(p == F(mat[i][i], den) for i in range(size))
    return p


@lru_cache(None)
def designs(d):
    R = 2*d+1
    q = code.majority(R)
    singles = [1, 2, 4, 8]
    pairs = [x for x in range(1, 16) if x.bit_count() == 2]
    result = {"guess": Option(1, 0, F(1, 2))}

    def add(name, a, masks):
        assert d % a == 0 and all(0 < x < 1 << a for x in masks)
        width = max(x.bit_count() for x in masks)
        p = success(a, masks)
        fee = 2*(d//a)*len(masks)+R
        hit = p**(2*d//a)
        error = q+(1-2*q)*(1-hit)
        result[name] = Option(width, fee, error)
        print(" ", name, "width", width, "fee", fee, "group", p, "error", error)
        return p

    print("Recovery menu d="+str(d))
    for t in [*range(1, R+1, 2), 6]:
        name = f"bit{t}"
        add(name, 1, [1]*t)
        if t % 2:
            assert result[name].error == sync.retry_error(d, t)
    for k in range(1, 6):
        p = add(f"pair{k}", 2, [1, 2, 3]*k)
        if k == 2:
            assert p == F(14749, 16384)
        if k == 4:
            assert p == F(2111917199, 2147483648)
    for k in range(1, d//4+1):
        add(f"overlap{k}", 4, (singles+pairs+[3, 12])*k)
        p = add(f"even{k}", 4, pairs*(2*k))
        assert p <= F(1, 2)
        add(f"wide{k}", 4, list(range(4, 16))*k)
    return result


@lru_cache(None)
def recover(d, width, count, balance):
    # Enumerate by the first assignment. Collapse permutations only.
    if count == 0:
        return F(0), ((),)
    best = None
    choices = set()
    for name, x in designs(d).items():
        if x.width > width or x.fee > balance:
            continue
        value, tails = recover(d, width, count-1, balance-x.fee)
        value += x.fee+(2 << d)*x.error
        if best is None or value < best:
            best, choices = value, set()
        if value == best:
            choices.update(tuple(sorted((name, *tail))) for tail in tails)
    return best, tuple(sorted(choices))


@lru_cache(None)
def prefix(d, hs):
    mass = [F(1)]
    fee = 0
    errors = F(0)
    for h in hs:
        p, r, w = local.first(d, h)
        fee += p
        errors += w
        nxt = [F(0)]*(len(mass)+1)
        for j, prob in enumerate(mass):
            nxt[j] += prob*(1-r)
            nxt[j+1] += prob*r
        mass = nxt
    assert sum(mass) == 1
    return fee, errors, tuple(mass)


def optimize(d, m, width, K):
    costs = {}
    for hs in combinations_with_replacement(local.sizes(d), m):
        fee, errors, mass = prefix(d, hs)
        if fee <= K:
            costs[hs] = fee+(2 << d)*errors+sum(
                w*recover(d, width, j, K-fee)[0] for j, w in enumerate(mass) if w)
    best = min(costs.values())
    return best, tuple(sorted(hs for hs, bill in costs.items() if bill == best))


def paths(d, hs, plan, K):
    # Reconstruct prices over ordered initial outcomes independently of
    # the count recursion. State 3 means a deliberate initial guess.
    stages = [enumerate(sync.outcomes(d, h, 1)) if h else [(3, F(1))] for h in hs]
    total = fees = guesses = wrong = retry = timeout = F(0)
    peak = 0
    for answers in product(*stages):
        state, probs = zip(*answers)
        items = plan[state.count(2)]
        assert len(items) == state.count(2)
        paid = sum((2*d+2)*h for h in hs)+sum(designs(d)[x].fee for x in items)
        assert paid <= K
        peak = max(peak, paid)
        miss = state.count(3)+items.count("guess")
        w = prod(probs)
        total += w
        fees += w*paid
        timeout += w*bool(miss)
        guesses += w*miss
        wrong += w*state.count(1)
        retry += w*sum(designs(d)[x].error for x in items if x != "guess")
    assert total == 1
    return sync.priced(d, timeout, guesses, fees, wrong, retry), peak

def check_example():
    plan = [("pair4", "pair4", "bit1", "guess")[:k] for k in range(5)]
    stats, peak = paths(8, (7,)*4, plan, 764)
    _, r, wrong = local.first(8, 7)
    large = 4*r-4*r**3+2*r**4
    small = 4*r**3-3*r**4
    fees = 504+113*large+33*small
    loss = 4*wrong+large*designs(8)["pair4"].error+small*designs(8)["bit1"].error+r**4/2
    assert peak == 763 and stats.any_guess == stats.guesses == r**4
    assert stats.fees == fees and stats.bill == fees+512*loss
    sync.row("public", stats)
    print("Public example in millionths", *(round(a*10**6) for a in
                                          (stats.any_guess, stats.fees, stats.bill)), "peak", peak)


def compare(d, m, caps, fixed, lead, orient):
    designs(d)
    for K in caps:
        prior = local.synchronized(d, m, K, fixed)[0]
        walk = pool.attempts(d, lead, orient, m, K)
        costs = {"guess": F(m << d), "walk": walk.bill}
        print(f"d={d} m={m} K={K}")
        sync.row("walk", walk)
        for width in (1, 2, 4):
            price, initial = optimize(d, m, width, K)
            if width == 1:
                assert price == prior
            print("  width", width, "initial", initial)
            for hs in initial:
                rem = K-prefix(d, hs)[0]
                choices = [recover(d, width, k, rem)[1] for k in range(m-hs.count(0)+1)]
                result, peak = paths(d, hs, [x[0] for x in choices], K)
                assert result.bill == price
                print("    retries", choices, "peak", peak)
                sync.row("validated", result)
            direct, opts = recover(d, width, m, K)
            assert all(sum(designs(d)[x].fee for x in ts) <= K for ts in opts)
            print("    direct", opts, "price", direct)
            if width > 1:
                assert price <= costs[f"v{width//2}"]
                assert direct <= costs[f"d{width//2}"]
            costs[f"v{width}"], costs[f"d{width}"] = price, direct
        print("  bills", *(f"{k}={v}" for k, v in costs.items()))
        print("  millionths", *(round(v*10**6) for v in costs.values()),
              "winners", [k for k, v in costs.items() if v == min(costs.values())])


def layers():
    tests = 0
    for d in range(3, 13):
        triples = [x for x in range(1 << d) if x.bit_count() == 3]
        for mask in range(1, 1 << d):
            counts = Counter((mask & x).bit_count() for x in triples)
            incidence = sum(k*v for k, v in counts.items())
            changes = counts[1]+counts[3]
            assert changes <= incidence
            assert d*incidence == 3*len(triples)*mask.bit_count()
            tests += 1
    print("Layer incidence checked for", tests, "nonempty masks at d=3..12")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    compare(4, 3, (90, 141, 189, 333), 3, 1, 1)
    compare(8, 4, (504, 636, 764, 1660), 7, 2, 5)
    check_example()
    layers()
    print("All recovery, pattern and control checks passed")
