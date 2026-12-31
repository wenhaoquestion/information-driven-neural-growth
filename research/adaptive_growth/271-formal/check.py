"""Strict exceedance prices on released seven-list schedules. Use verify.sh."""

from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import comb, factorial, isqrt

import single_check as one
from cap_check import majority
from grouped_check import Cost, binom, ordered, validate
from sync_check import vote

M, D, N = 4, 8, 256
LIMITS = (480, 500, 525)


def exponential():
    # Bound sqrt(8) by integer squaring. For exp(x), terms after
    # degree 40 start at x^41/41! and ratios are at most x/42.
    scale = 10**24
    a = isqrt(8*scale**2)
    l, u = F(a, scale), F(a+1, scale)
    assert l*l < 8 < u*u and u < 3
    lo = sum(l**i/factorial(i) for i in range(41))
    hi = sum(u**i/factorial(i) for i in range(41))+u**41/factorial(41)/(1-u/42)
    # Round outward so all subsequent comparisons use short fractions.
    floor = (1/hi)*scale
    ceil = (1/lo)*scale
    return F(int(floor), scale), F(int(ceil)+1, scale)


def point(x):
    return x, x


TAILS = {"poly": point(F(1, D**3)), "root": exponential(),
         "inverse": point(F(1, N)), "hard": point(F(0))}


def over(law, k):
    return sum((w for q, w in law.items() if q > k), F(0))


def quantile(law, bounds):
    # All support points have positive mass. Check both sides of the
    # first affordable integer, including exact equality.
    low, high = bounds
    tail = F(1)
    for q, w in sorted(law.items()):
        assert w > 0 and tail > high
        tail -= w
        if tail <= low:
            assert over(law, q) == tail and over(law, q-1) > high
            return q
    raise AssertionError("missing cutoff")


def reads(law):
    assert sum(law.values()) == 1
    assert all(isinstance(w, F) for w in law.values())
    return sum(q*w for q, w in law.items())


def add(law, prefix, weight, sub):
    if weight:
        for q, w in sub.items():
            law[prefix+q] += weight*w


@cache
def confirmed(good, b):
    # Within a gate type, first rejection and then fresh rejection.
    x, y = (validate(3, v)[0] for v in (1, 0))
    law = Counter()
    for i, j in product(range(good+1), range(M-good+1)):
        w = binom(good, i, x)*binom(M-good, j, y)
        for s, t in product(range(i+1), range(j+1)):
            q = 24+30*(i+j)+45*min(b, s+t)
            law[q] += w*binom(i, s, x)*binom(j, t, y)
    assert reads(law) == 24+one.old.inner(good, 1, b, 5)[0]
    return law


@cache
def fallback(good, p, a):
    x, y = (validate(p, v)[0] for v in (1, 0))
    law = Counter()
    for i, j in product(range(good+1), range(M-good+1)):
        law[40*p+85*min(a, i+j)] += binom(good, i, x)*binom(M-good, j, y)
    assert reads(law) == one.rescue(good, p, a)[0]
    return law


@cache
def masks(good, confirmed_path, p, slots):
    flags = (1,)*good+(0,)*(M-good)
    law = Counter()
    if confirmed_path:
        for (ids, _), u in ordered(3, flags, M)[1].items():
            # The empty product is an integer. Give the empty retry
            # its exact unit mass directly, before any division.
            if not ids:
                law[2*3*M] += u
                continue
            remaining = tuple(flags[i] for i in ids)
            for (served, _), w in ordered(3, remaining, slots)[1].items():
                q = 2*3*M+(D+2)*3*len(ids)+(D+1)*5*len(served)
                law[q] += u*w
    else:
        for (served, _), u in ordered(p, flags, slots)[1].items():
            law[M*(D+2)*p+(2*D+1)*5*len(served)] += u
    return law


@cache
def pool(h, replay):
    # Undo the known flip before raw pooling. An even majority with a
    # fair tie has the accuracy of discarding one vote uniformly.
    if replay:
        k = M*h
        right = sum(comb(k, i)*7**(k-i) for i in range(k//2))
        tie = comb(k, k//2)*7**(k//2)
        ok = F(2*right+tie, 2*8**k)
        assert ok == 1-majority(k-1)
    else:
        ok = 1-majority(M*h-1)
    return ok**D


def branches(plan, replay):
    rule, h, r, p, a, b = plan
    if rule == "pool":
        ok = pool(h, replay)
        for g, w in ((M, ok), (0, 1-ok)):
            yield 32*h+96, True, g, w
        return
    outer = one.fixed_cell if replay else one.scan
    for (base, assigned, diff), w in outer(h, "hidden", rule).items():
        if assigned == -1:
            yield 32*h, False, base, w
            continue
        if not r:
            prob = F(1)
        elif replay:
            prob = vote(r, int(diff))[1]
        else:
            prob = 1-majority(r) if diff else majority(r)
        yield 32*h+96+r, True, assigned, w*prob
        if prob < 1:
            yield 32*h+96+r, False, base, w*(1-prob)


def histogram(plan, replay=False):
    if plan[0] == "guess":
        return Counter({0: F(1)})
    p, a, b = plan[3:]
    law = Counter()
    for prefix, passed, good, w in branches(plan, replay):
        if replay:
            sub = masks(good, passed, p, b if passed else a)
        else:
            sub = confirmed(good, b) if passed else fallback(good, p, a)
        add(law, prefix, w, sub)
    return law


def pool_price(plan, replay=False):
    sub = one.old.ordered_inner if replay else one.old.inner
    fee = errors = F(0)
    for prefix, _, good, w in branches(plan, replay):
        more, bad = sub(good, 1, plan[-1], 5)
        fee += w*(prefix+24+more)
        errors += w*bad
    return Cost(32*plan[1]+96+144+45*plan[-1], fee, errors)


def menu():
    yield ("guess", 0, 0, 0, 0, 0), Cost(0, F(0), F(2))
    for rule, trust in product(one.RULES, (True, False)):
        for settings, price in one.menus("hidden", rule, trust):
            if settings[0]:
                yield (rule, *settings), price
    for h, b in product(one.ODD, range(M+1)):
        plan = "pool", h, 0, 0, 0, b
        yield plan, pool_price(plan)


def example():
    law = confirmed(4, 3)
    assert law == masks(4, True, 0, 3)
    print("example mean and strict tail", reads(law), over(law, 159))
    print("example billionths", round(reads(law)*10**9), round(over(law, 159)*10**9))
    for key, bounds in TAILS.items():
        k = quantile(law, bounds)
        print("cutoff", key, k, *(round(over(law, j)*10**9) for j in (k-1, k)))


def summarize(info, limit, key, fits):
    k = min(x[0][key] for x in fits)
    primary = [x for x in fits if x[0][key] == k]
    price = min(x[1].bill() for x in primary)
    winners = [x for x in primary if x[1].bill() == price]
    print("row", info, limit, key, k, len(fits), len(primary), len(winners))
    for _, cost, plan, law in winners:
        replay = histogram(plan, True)
        assert reads(replay) == cost.reads and replay == law
        if plan[0] == "pool":
            assert pool_price(plan, True) == cost
        else:
            assert one.replay("hidden", plan[0], plan[1:]) == cost
        after = over(law, k)
        before = over(law, k-1)
        low, high = TAILS[key]
        assert before > high and after <= low
        excess = sum((max(q-k, 0)*w for q, w in law.items()), F(0))
        print(" winner", *plan, "peak", cost.peak)
        print(" bill", price, "reads", cost.reads, "errors", cost.errors)
        print(" tails", before, after, "excess", excess)
        print(" millionths", *(round(x*10**6) for x in
              (price, cost.reads, before, after, excess, N*M*after, price+N*M*after)))


def main():
    example()
    print("root enclosure", *TAILS["root"])
    rows = []
    plans = set()
    for plan, cost in menu():
        assert plan not in plans
        plans.add(plan)
        if cost.bill() <= max(LIMITS):
            law = histogram(plan)
            assert max(law) == cost.peak and reads(law) == cost.reads
            cuts = {key: quantile(law, b) for key, b in TAILS.items()}
            assert cuts["hard"] == cost.peak
            rows.append((cuts, cost, plan, law))
    assert len(plans) == 3026
    print("plans", len(plans), "within largest bill limit", len(rows))
    for info, limit in product(("hidden", "revealed"), LIMITS):
        fits = [x for x in rows if x[1].bill() <= limit
                and (info == "revealed" or x[2][0] != "pool")]
        if not fits:
            print("infeasible", info, limit)
            continue
        for key in TAILS:
            summarize(info, limit, key, fits)
    print("All exact cutoff, ordered distribution and bill checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
