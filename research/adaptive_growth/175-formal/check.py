"""Exact local and synchronized majority menus. Use verify.sh for dependencies."""

from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement, product
from typing import NamedTuple

import cap_check
import pool_check
import sync_check as sync


def sizes(d):
    return (0, *range(1, 2*d+2, 2))


@lru_cache(None)
def first(d, h):
    price = (2*d+2)*h
    if not h:
        return price, F(0), F(1, 2)
    reject, wrong = cap_check.validation(d, cap_check.majority(h), h)
    return price, reject, wrong


def retry(d, t):
    return sync.fee(d, t)+(2 << d)*sync.retry_error(d, t)


@lru_cache(None)
def local(d, left, balance):
    if not left:
        return F(0), ()
    costs = {}
    for h in sizes(d):
        price, reject, wrong = first(d, h)
        avail = balance-price
        if avail < 0:
            continue
        accept = local(d, left-1, avail)[0]
        if not h:
            costs[h, 0] = (1 << d)+accept
            continue
        for t in sizes(d):
            pay = sync.fee(d, t)
            if pay <= avail:
                again = local(d, left-1, avail-pay)[0]
                costs[h, t] = (price+(2 << d)*wrong+(1-reject)*accept
                               + reject*(retry(d, t)+again))
    opt = min(costs.values())
    return opt, tuple(sorted(k for k, v in costs.items() if v == opt))


@lru_cache(None)
def joint_retry(d, count, reserve):
    menu = sync.menu(d, count, reserve, False)
    return sum(retry(d, x) for x in menu[0]), tuple(menu)


def synchronized(d, m, cap, fixed):
    costs = {}
    for hs in combinations_with_replacement(sizes(d), m):
        balance = cap-sum(first(d, h)[0] for h in hs)
        if balance < 0:
            continue
        # Poisson binomial count including unequal initial settings.
        mass = [F(1)]
        cost = F(0)
        for h in hs:
            price, reject, wrong = first(d, h)
            cost += price+(2 << d)*wrong
            nxt = [F(0)]*(len(mass)+1)
            for i, w in enumerate(mass):
                nxt[i] += w*(1-reject)
                nxt[i+1] += w*reject
            mass = nxt
        assert sum(mass) == 1
        costs[hs] = cost+sum(w*joint_retry(d, i, balance)[0]
                             for i, w in enumerate(mass) if w)
    best = min(costs.values())
    opts = tuple(sorted(k for k, v in costs.items() if v == best))
    for hs in set(opts) | {(fixed,)*m}:
        # Reconstruct by ordered patterns for the winners and the old control.
        balance = cap-sum(first(d, h)[0] for h in hs)
        subtotal = F(0)
        for rejected in product(range(2), repeat=m):
            w = F(1)
            base = 0
            for x, h in zip(rejected, hs):
                price, r, wrong = first(d, h)
                base += price+(2 << d)*wrong
                w *= r if x else 1-r
            if w:
                subtotal += w*(base+joint_retry(d, sum(rejected), balance)[0])
        assert subtotal == costs[hs]
    reserve = cap-m*first(d, fixed)[0]
    plan = tuple(joint_retry(d, i, reserve)[1][0] for i in range(m+1))
    assert sync.analytic(d, m, fixed, cap, plan).bill == costs[(fixed,)*m]
    return best, opts, costs[(fixed,)*m]


class Path(NamedTuple):
    mass: F
    fees: int
    guesses: int
    wrong: int
    retry_errors: F


def leaves(d, cap, bits, public=False):
    # Enumerate all ordered initial outcomes via the released raw
    # majority recursion. Retry errors are integrated on each path.
    def advance(left, paid, triggered, w, guesses, wrong, errors):
        assert 0 <= paid <= cap
        if left == 0:
            yield Path(w, paid, guesses, wrong, errors)
            return
        balance = cap-paid
        if public:
            h = 5 if triggered else 3
            free = balance-(2*d+2)*h-50*(left-1)
            t = max(x for x in (0, 1, 3) if sync.fee(d, x) <= free)
        else:
            h, t = local(d, left, balance)[1][0]
        if h == 0:
            yield from advance(left-1, paid, triggered, w, guesses+1, wrong, errors)
            return
        bit = bits[-left]
        paid += (2*d+2)*h
        for state, prob in enumerate(sync.outcomes(d, h, bit)):
            if state == 2:
                price = sync.fee(d, t)
                loss = sync.last_error(d, t, bit) if t else F(0)
                yield from advance(left-1, paid+price, True, w*prob, guesses+(t == 0),
                                   wrong, errors+loss)
            else:
                yield from advance(left-1, paid, triggered, w*prob, guesses,
                                   wrong+(state == 1), errors)

    return list(advance(len(bits), 0, False, F(1), 0, 0, F(0)))


def verify_paths(d, m, cap, public=False):
    bills = []
    for bits in product(range(2), repeat=m):
        paths = leaves(d, cap, bits, public)
        assert sum(p.mass for p in paths) == 1
        bills.append(sync.priced(d, sum(p.mass for p in paths if p.guesses),
                                 sum(p.mass*p.guesses for p in paths),
                                 sum(p.mass*p.fees for p in paths),
                                 sum(p.mass*p.wrong for p in paths),
                                 sum(p.mass*p.retry_errors for p in paths)))
    assert max(x.bill for x in bills) == bills[-1].bill
    return bills[-1], max(p.fees for p in paths)


def report(d, m, fixed, lead, orient, caps):
    for cap in caps:
        value, choices = local(d, m, cap)
        x, peak = verify_paths(d, m, cap)
        assert peak <= cap and x.bill == value
        sync_value, initial, prior = synchronized(d, m, cap, fixed)
        walk = pool_check.attempts(d, lead, orient, m, cap)
        costs = {"local": value, "sync": sync_value, "prior": prior,
                 "walk": walk.bill, "guess": m << d}
        print(f"d={d} m={m} cap={cap} peak={peak} first={choices} initial={initial}")
        seen = {(m, cap)}
        for left in range(m, 0, -1):
            for _, balance in sorted(s for s in seen if s[0] == left):
                opts = local(d, left, balance)[1]
                print("  action", left, balance, opts)
                for h, t in opts:
                    after = balance-first(d, h)[0]
                    seen.add((left-1, after))
                    if h:
                        seen.add((left-1, after-sync.fee(d, t)))
        for hs in initial:
            reserve = cap-sum(first(d, h)[0] for h in hs)
            print("  sync retries", hs, [joint_retry(d, j, reserve)[1]
                                          for j in range(m-hs.count(0)+1)])
        sync.row("local", x)
        sync.row("walk", walk)
        assert sync_value <= prior and max(value, sync_value) <= m << d
        print("  local_minus_sync", value-sync_value)
        print("  bills", *(f"{k}={v}" for k, v in costs.items()))
        print("  millionths", *(round(v*10**6) for v in costs.values()),
              "winners", [k for k, v in costs.items() if v == min(costs.values())])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    report(4, 3, 3, 1, 1, (90, 141, 189, 333))
    report(8, 4, 7, 2, 5, (504, 636, 764, 1660))
    x, peak = verify_paths(4, 3, 189, True)
    sync.row("public", x)
    print("Public check in millionths", *(round(z*10**6) for z in
                                          (x.any_guess, x.fees, x.bill)), "peak", peak)
    print("All local, synchronized and pattern checks passed")
