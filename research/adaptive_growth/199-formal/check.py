"""Exact comparison of component noise and noise after aggregation."""

from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import comb, prod
from pathlib import Path

import late_check as prior
import local_check as local
import sync_check as sync


def channel(w):
    # Even and odd flip masses on the w independent inputs.
    yes, no = 1, 0
    for _ in range(w):
        yes, no = 7*yes+no, yes+7*no
    assert yes+no == 8**w and yes-no == 6**w
    return yes, no


@lru_cache(None)
def branches(w, count):
    yes, no = channel(w)
    return [(comb(count, j), yes**(count-j)*no**j, no**(count-j)*yes**j)
            for j in range(count+1)]


@lru_cache(None)
def pair(a, b, c):
    # Uniform-prior ML success equals each word's success with uniform
    # ties by translation. Columns give likelihoods at bits zero and one.
    mass = 0
    for i, x, y in branches(1, a):
        for j, u, v in branches(1, b):
            same = max(x*u, y*v)
            diff = max(x*v, y*u)
            mass += i*j*sum(k*max(same*p, diff*q) for k, p, q in branches(2, c))
    return F(mass, 4*8**(a+b+2*c))


@lru_cache(None)
def group(a, masks, component=True):
    # Independent reconstruction from transmission of zero. Count ties
    # explicitly. Keep the likelihood of every possible transmitted word.
    size = 1 << a
    scale = 720720  # divisible by 1 through 16
    types = []
    power = 0
    for mask, copies in Counter(masks).items():
        assert 0 < mask < size
        w = mask.bit_count() if component else 1
        power += w*copies
        bits = [(mask & word).bit_count() % 2 for word in range(size)]
        types.append([(n, [v if bit else u for bit in bits])
                      for n, u, v in branches(w, copies)])

    def visit(index, count, likelihood):
        if index == len(types):
            true = likelihood[0]
            if max(likelihood) > true:
                return 0
            return count*true*(scale//likelihood.count(true))
        return sum(visit(index+1, count*mult, [p*q for p, q in zip(likelihood, factors)])
                   for mult, factors in types[index])

    return F(visit(0, 1, [1]*size), scale*8**power)


def options(d, post):
    R = 2*d+1
    e = prior.code.majority(R)
    prices = {"guess": prior.Option(1, 0, F(1, 2))}

    def add(name, width, a, reads, p):
        fee = 2*(d//a)*reads+R
        error = e+(1-2*e)*(1-p**(2*d//a))
        prices[name] = prior.Option(width, fee, error)

    singles = [1, 2, 4, 8]
    pairs = [x for x in range(1, 16) if x.bit_count() == 2]
    codes = [(f"bit{k}", 1, [1]*k) for k in [*range(1, R+1, 2), 6]]
    codes += [(f"pair{k}", 2, [1, 2, 3]*k) for k in range(1, 6)]
    for k in range(1, d//4+1):
        codes.extend([(f"overlap{k}", 4, (singles+pairs+[3, 12])*k),
                      (f"even{k}", 4, pairs*(2*k)),
                      (f"wide{k}", 4, list(range(4, 16))*k)])
    for name, a, masks in codes:
        width = max(x.bit_count() for x in masks)
        p = group(a, tuple(masks))
        old = group(a, tuple(masks), False)
        assert old == post[d, name] and p <= old
        if width == 1:
            assert p == old
        if a == 2:
            assert p == pair(*(masks.count(i) for i in (1, 2, 3)))
        if name.startswith("even"):
            assert p <= F(1, 2)
        add(name, width, a, len(masks), p)
        print("  group", name, "width", width, "fee", prices[name].fee, "p", p, "post", old)
    base = tuple(prices)

    # At a fixed pair fee only strict inferiors can be discarded.
    for length in range(1, 2*R+1):
        probs = {(a, length-c-a, c): pair(a, length-c-a, c)
                 for c in range(length+1) for a in range((length-c)//2+1)}
        record = []
        for parity in (False, True):
            best = max(p for (_, _, c), p in probs.items() if bool(c) == parity)
            winners = sorted(key for key in probs if bool(key[2]) == parity and probs[key] == best)
            for a, b, c in winners:
                masks = tuple([1]*a + [2]*b + [3]*c)
                assert group(2, masks) == best
                add(f"P{a}.{b}.{c}", 1+int(parity), 2, length, best)
            record.append((best, winners))
        print("  pair fee", length, "plain", *record[0], "xor", *record[1],
              "better", record[1][0] > record[0][0])
    return prices, base


def paths(d, hs, plan, cap, prices):
    # Outcomes on the all-one decision vector, in edit order. A zero
    # initial setting is an immediate guess (state 3).
    states = [enumerate(sync.outcomes(d, h, 1)) if h else [(3, F(1))] for h in hs]
    mass = timeout = guesses = fees = wrong = retry = F(0)
    peak = 0
    for outcomes in product(*states):
        status, probs = zip(*outcomes)
        w = prod(probs)
        mass += w
        actions = plan[status.count(2)]
        assert len(actions) == status.count(2)
        cost = (2*d+2)*sum(hs)+sum(prices[x].fee for x in actions)
        assert cost <= cap
        peak = max(cost, peak)
        miss = actions.count("guess")+status.count(3)
        timeout += w*bool(miss)
        guesses += w*miss
        fees += w*cost
        wrong += w*status.count(1)
        retry += w*sum(prices[x].error for x in actions if x != "guess")
    assert mass == 1
    return sync.priced(d, timeout, guesses, fees, wrong, retry), peak


def compare_menu(d, m, cap, label, prices, names):
    value = {x: prices[x].fee+(2 << d)*prices[x].error for x in names}
    names = [x for x in names if not any(prices[y].fee <= prices[x].fee
                                         and value[y] < value[x] for y in names)]

    @lru_cache(None)
    def fill(j, balance):
        if j == 0:
            return F(0), ((),)
        best = None
        ties = set()
        for x in names:
            if prices[x].fee > balance:
                continue
            rest, tails = fill(j-1, balance-prices[x].fee)
            price = rest+value[x]
            if best is None or price < best:
                best, ties = price, set()
            if price == best:
                ties.update(tuple(sorted((x, *tail))) for tail in tails)
        return best, tuple(sorted(ties))

    table = {}
    for hs in combinations_with_replacement(local.sizes(d), m):
        paid, mistakes, counts = prior.prefix(d, hs)
        if paid <= cap:
            table[hs] = paid+(2 << d)*mistakes+sum(
                p*fill(j, cap-paid)[0] for j, p in enumerate(counts) if p)
    optimum = min(table.values())
    initials = sorted(hs for hs, p in table.items() if p == optimum)
    print("  menu", label, "initial", initials)
    for hs in initials:
        balance = cap-(2*d+2)*sum(hs)
        choices = [fill(j, balance)[1] for j in range(m-hs.count(0)+1)]
        for j, ties in enumerate(choices):
            for items in ties:
                assert sum(prices[x].fee for x in items) <= balance
                assert sum(value[x] for x in items) == fill(j, balance)[0]
        stats, peak = paths(d, hs, [z[0] for z in choices], cap, prices)
        assert stats.bill == optimum
        print("    retries", choices, "peak", peak)
        sync.row("validated", stats)
    direct, ties = fill(m, cap)
    for items in ties:
        assert sum(prices[x].fee for x in items) <= cap
        assert sum(value[x] for x in items) == direct
    print("    direct", ties, direct)
    return optimum, direct


def partial(prices):
    policy = [("pair4", "pair4", "bit1", "guess")[:j] for j in range(5)]
    stats, peak = paths(8, (7,)*4, policy, 764, prices)
    _, r, w = local.first(8, 7)
    paid = 4*r-4*r**3+2*r**4
    small = 4*r**3-3*r**4
    fees = 504+113*paid+33*small
    loss = 4*w+paid*prices["pair4"].error+small*prices["bit1"].error+r**4/2
    assert peak == 763 and stats.any_guess == stats.guesses == r**4
    assert fees == stats.fees and stats.bill == fees+512*loss
    sync.row("partial", stats)
    print("Public example", pair(4, 4, 4), "peak", peak, "millionths",
          *(round(p*10**6) for p in (stats.any_guess, fees, stats.bill)))


def released():
    rows = {}
    post = {}
    for line in Path("late_results.txt").read_text().splitlines():
        if line.startswith("Recovery menu d="):
            d = int(line.split("=")[1])
        if " group " in line:
            fields = line.split()
            post[d, fields[0]] = F(fields[6])
        if line.startswith("d="):
            key = tuple(int(x.split("=")[1]) for x in line.split())
        if line.startswith("  bills "):
            rows[key] = {k: F(v) for k, v in (a.split("=") for a in line.split()[1:])}
    assert len(rows) == 8
    return rows, post


def run():
    for w in range(1, 65):
        a, b = channel(w)
        if w <= 12:
            assert b == sum(comb(w, j)*7**(w-j) for j in range(1, w+1, 2))
        if w >= 2:
            assert w*9**(w-2) <= 2*16**(w-2)
        if w <= 8:
            print("Width", w, "flip", F(b, a+b))
    previous, post = released()
    for d in (4, 8):
        print("Recovery menu", d)
        prices, base = options(d, post)
        for (depth, m, cap), old in previous.items():
            if depth != d:
                continue
            print(f"d={d} m={m} K={cap}")
            result = dict(old)
            for label, width, extended in (("C1", 1, False), ("C2", 2, False),
                                            ("C4", 4, False), ("A1", 1, True),
                                            ("A4", 4, True)):
                names = [k for k in (prices if extended else base) if prices[k].width <= width]
                v, direct = compare_menu(d, m, cap, label, prices, names)
                if label == "C1":
                    assert (v, direct) == (old["v1"], old["d1"])
                if label[0] == "C":
                    assert old["v"+label[1]] <= v <= old["v1"]
                    assert old["d"+label[1]] <= direct <= old["d1"]
                result["v"+label] = v
                result["d"+label] = direct
            for k in "vd":
                assert result[k+"A4"] <= min(result[k+"A1"], result[k+"C4"])
            print("  bills", *(f"{k}={v}" for k, v in result.items()))
            print("  millionths", *(f"{k}={round(v*10**6)}" for k, v in result.items()))
        if d == 8:
            partial(prices)
    print("All component, menu, peak and control checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    run()
