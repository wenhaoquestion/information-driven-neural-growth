"""Exact prices of seven global lists. Run verify.sh for pinned controls."""

from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import prod

from cap_check import majority
from grouped_check import Cost, binom, final_error, hit, ordered, validate
import hidden_check as old
from sync_check import vote


M, D, N = 4, 8, 256
ALL = (1 << M)-1
ODD = (1, 3, 5, 7, 9)
CAPS = (504, 636, 764, 1660)
INFO = ("hidden", "row", "coordinate")
RULES = ("unique", "uniform")
HALF = F(1, 2)


def columns(h, info, special):
    # Row zero and column zero contain the exception. Common bits are
    # zero. A set bit of the match mask means agreement with ground truth.
    scale = 8**h
    error = int(majority(h)*scale)
    assert F(error, scale) == majority(h)
    allowed = {"hidden": ALL, "row": 1, "coordinate": ALL*special}[info]
    mass = Counter()
    for mask in range(16):
        flips = (mask ^ special).bit_count()
        w = error**flips*(scale-error)**(M-flips)
        for coin in (0, 1):
            pooled = ALL if mask.bit_count()+coin > 2 else 0
            mass[ALL ^ special ^ pooled, (mask ^ pooled) & allowed] += w
    assert sum(mass.values()) == 2*scale**M
    return mass


@cache
def scan(h, info, rule):
    # Alongside each unmarked outcome keep one path for EACH possible
    # marked deviation. Divide only the latter by the final count.
    plain = Counter({(0, ALL): 1})
    marked = Counter()
    for p in range(D):
        a, b = Counter(), Counter()
        for (match, eligible), w in columns(h, info, int(p == 0)).items():
            j = eligible.bit_count()
            for (k, base), v in plain.items():
                a[k+j, base & match] += v*w
                for i in range(M):
                    flag = 1 << i
                    if flag & eligible:
                        b[k+j, base & match, base & (match ^ flag),
                          not (match & flag)] += v*w
            for (k, base, plan, diff), v in marked.items():
                b[k+j, base & match, plan & match, diff] += v*w
        plain, marked = a, b
    den = (2*8**(M*h))**D
    assert sum(plain.values()) == den
    totals = Counter()
    law = Counter()
    for (k, base, plan, diff), v in marked.items():
        totals[k, base] += v
        if k == 1 or rule == "uniform":
            law[base.bit_count(), plan.bit_count(), diff] += F(v, k*den)
    for (k, base), v in plain.items():
        assert totals[k, base] == k*v
        if not k or (rule == "unique" and k > 1):
            law[base.bit_count(), -1, False] += F(v, den)
    assert sum(law.values()) == 1
    return law


@cache
def fixed_cell(h, info, rule):
    # Independent ordering. Choose a representative proposed cell up
    # front, or none. Use an explicit four-bit vector and ordered votes.
    truth = (1, 0, 0, 0)
    law = Counter()
    reps = [(None, None, 1)]
    for i, p in product(range(2), repeat=2):
        if (info == "row" and i) or (info == "coordinate" and p):
            continue
        reps.append((i, p, (M-1 if i else 1)*(D-1 if p else 1)))
    for row, col, mult in reps:
        whole = tuple(range(M))
        dp = {(0, whole, whole, False): F(1)}
        for p in range(D):
            x = truth if p == 0 else (0,)*M
            choices = Counter()
            for y in product(range(2), repeat=M):
                weight = prod(vote(h, u)[v] for u, v in zip(x, y))
                center = (0, 1) if sum(y) == 2 else (int(sum(y) > 2),)
                for bit in center:
                    ids = [i for i in whole if y[i] != bit
                           and (info != "row" or i == 0)
                           and (info != "coordinate" or p == 0)]
                    if p == col and row not in ids:
                        continue
                    choices[bit, len(ids)] += weight/len(center)
            nxt = Counter()
            for (k, same, changed, diff), w in dp.items():
                for (bit, j), z in choices.items():
                    left = tuple(i for i in same if x[i] == bit)
                    right = tuple(i for i in changed if x[i] == (bit ^ (i == row and p == col)))
                    check = diff or (p == col and x[row] != bit)
                    nxt[k+j, left, right, check] += w*z
            dp = nxt
        for (k, base, plan, diff), w in dp.items():
            offer = (k == 1 if rule == "unique" else k > 0)
            if row is None and not offer:
                law[len(base), -1, False] += w
            if row is not None and offer:
                law[len(base), len(plan), diff] += mult*w/k
    assert sum(law.values()) == 1
    return law


def example():
    proposal = confirm = incorrect = F(0)
    for (_, k, opposite), w in scan(5, "hidden", "unique").items():
        if k >= 0:
            proposal += w
            z = w*vote(7, int(opposite))[1]
            confirm += z
            if k < M:
                incorrect += z
    values = proposal, confirm, incorrect, 160+7*proposal
    print("public fractions", *values)
    print("public billionths", *(round(x*10**9) for x in values))


@cache
def rescue(good, p, a):
    # Start by guessing on all validation splits. Replace guesses
    # only for the paid full searches. Their success ignores the old gate.
    x, wx = validate(p, 1)
    y, wy = validate(p, 0)
    err = good*(wx+x/2)+(M-good)*(wy+y/2)
    served = sum(binom(good, i, x)*binom(M-good, j, y)*min(a, i+j)
                 for i in range(good+1) for j in range(M-good+1))
    return 40*p+85*served, err-served*hit(5)**2*(HALF-majority(5))


@cache
def replay_rescue(good, p, a):
    flags = (1,)*good+(0,)*(M-good)
    err, cases = ordered(p, flags, a)
    fee = peak = M*(D+2)*p
    for (ids, skipped), w in cases.items():
        extra = len(ids)*(2*D+1)*5
        fee += w*extra
        peak = max(peak, M*(D+2)*p+extra)
        err += w*(skipped*HALF+len(ids)*final_error(5, 1, True))
    assert peak == 40*p+85*a
    assert (fee, err) == rescue(good, p, a)
    return fee, err


def reserve(h, r, p, a, b):
    yes, no = 144+45*b, 40*p+85*a
    return 32*h+(96+r+max(yes, no) if r else max(96+yes, no))


@cache
def split(h, info, rule, r):
    # Mass of correct word counts on each branch. A negative count
    # is the sentinel for an absent proposal.
    paid = F(32*h)
    yes, no = Counter(), Counter()
    for (base, plan, diff), w in scan(h, info, rule).items():
        if plan < 0:
            no[base] += w
        else:
            paid += (96+r)*w
            t = (1-majority(r) if diff else majority(r)) if r else F(1)
            yes[plan] += w*t
            no[base] += w*(1-t)
    assert sum(yes.values())+sum(no.values()) == 1
    return paid, yes, no


def menus(info, rule, trust):
    yield (0,)*5, Cost(0, F(0), M*HALF)
    for h, r in product(ODD, (0,) if trust else ODD):
        paid, yes, no = split(h, info, rule, r)
        for p, a, b in product((3, 5), range(M+1), range(M+1)):
            fee, err = paid, F(0)
            for k, w in yes.items():
                extra, wrong = old.inner(k, 1, b, 5)
                fee += w*(24+extra)
                err += w*wrong
            for k, w in no.items():
                extra, wrong = rescue(k, p, a)
                fee += w*extra
                err += w*wrong
            cap = reserve(h, r, p, a, b)
            assert fee <= cap and 0 <= err <= M*HALF
            yield (h, r, p, a, b), Cost(cap, fee, err)


def replay(info, rule, settings):
    h, r, p, a, b = settings
    if not h:
        return Cost(0, F(0), F(2))
    fee, err = F(M*D*h), F(0)
    peak = 0
    for (base, plan, diff), w in fixed_cell(h, info, rule).items():
        if plan < 0:
            replies, spent = (1, 0), 0
        else:
            replies = vote(r, int(diff)) if r else (0, 1)
            spent = M*D*3+r
        for passed, prob in enumerate(replies):
            if not prob:
                continue
            if passed:
                extra, wrong = old.ordered_inner(plan, 1, b, 5)
                reads = 2*3*M+extra
                top = M*2*3+M*(D+2)*3+b*(D+1)*5
            else:
                reads, wrong = replay_rescue(base, p, a)
                top = M*(D+2)*p+a*(2*D+1)*5
            fee += w*prob*(spent+reads)
            err += w*prob*wrong
            peak = max(peak, M*D*h+spent+top)
    return Cost(peak, fee, err)


def compare(info, rule, trust):
    all_plans = list(menus(info, rule, trust))
    for cap in CAPS:
        fits = [(cost.bill(), plan, cost) for plan, cost in all_plans if cost.peak <= cap]
        low = min(fits)[0]
        winners = sorted(x for x in fits if x[0] == low)
        print(info, rule, "trust" if trust else "check", cap,
              "feasible", len(fits), "ties", len(winners))
        for _, plan, cost in winners:
            assert cost == replay(info, rule, plan)
            print(" plan", plan, "peak", cost.peak, "millionths",
                  round(cost.reads*10**6), round(cost.errors*10**6))
        print(" bill", low, "millionths", round(low*10**6))
        yield cap, low


def main():
    example()
    for h, info, rule in product(ODD, INFO, RULES):
        assert scan(h, info, rule) == fixed_cell(h, info, rule)
    print("All 30 outer distributions agree")
    values = {cap: [] for cap in CAPS}
    for info, rule, trust in product(INFO, RULES, (True, False)):
        for cap, low in compare(info, rule, trust):
            values[cap].append(low)
    for method in (old.frequency, old.contrast):
        for cap, opts in old.best(method, ((1, 1),)).items():
            print("old", method.__name__, cap, "ties", len(opts))
            for bill, plan, _ in sorted(opts):
                price = old.replay(method, plan, (1, 1))
                assert price == old.price(method, plan, (1, 1))
                assert price.bill() == bill and price.peak <= cap
                print(" plan", plan, "peak", price.peak)
            low = opts[0][0]
            print(" bill", low, "millionths", round(low*10**6))
            values[cap].append(low)
    for cap, (_, _, seven, walk, guess) in old.controls():
        row = values[cap]+[seven, walk, guess]
        print("row", cap, *(round(v*10**6) for v in row))
        for i, info in enumerate(INFO):
            allowed = [*range(4*i, 4*i+4), 12, 13, 14, 16]
            win = min(row[j] for j in allowed)
            print(" winners", info, *(j for j in allowed if row[j] == win))
    print("All screen, ordered bill and peak checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
