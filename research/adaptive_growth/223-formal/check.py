"""Seven lists versus prepayment. Run via verify.sh for released dependencies."""

from fractions import Fraction as F
from functools import cache
from itertools import combinations_with_replacement, product
from math import comb, prod
from pathlib import Path
from typing import NamedTuple

from cap_check import majority
from local_check import first, sizes
from sync_check import hit_law, outcomes, vote


HALF = F(1, 2)


@cache
def hits(d, t):
    # Start from all correct. Reverse one vote majority of minimum margin.
    tail = second = direct = F(0)
    for j in range(t, 0, -2):
        errors = (t-j)//2
        correct = F(comb(t, errors)*7**(t-errors), 8**t)
        wrong = F(comb(t, errors)*7**errors, 8**t)
        second += ((tail+correct)**d - tail**d)/7**j
        # Directly place one wrong majority with s equally uncertain peers.
        direct += d*wrong*sum(comb(d-1, s)*correct**s*tail**(d-1-s)/(s+1)
                              for s in range(d))
        tail += correct
    assert tail == 1-majority(t) and second == direct
    pair, other = tail**(2*d), tail**d * second
    assert pair == hit_law(d, t)[1] and 0 < other < 1-pair
    return pair, other


class Retry(NamedTuple):
    name: tuple
    peak: int
    fees: F
    error: F

    def bill(self, d):
        return self.fees + (2 << d)*self.error


def price(d, wait, name):
    mode, t, r, k = name
    if mode == "guess":
        return Retry(name, 0, F(0), HALF)
    a, b = hits(d, t)
    p = majority(r)
    if mode == "plain":
        fee = 2*d*t+r
        return Retry(name, fee, F(fee), a*p+(1-a)*HALF)
    split = 2*p*(1-p)
    buy = a*split+(1-a)*(1-split)
    bad = a*p**2+(1-a)*p*(1-p)
    rescue = a*split if mode == "same" else b*(1-split)
    cost = 2*d*t+2*r
    return Retry(name, cost+k, cost+(buy if wait else F(1))*k,
                 bad+buy*HALF-rescue*(HALF-majority(k)))


def menu(d, wait):
    rr = sizes(d)[1:]
    yield price(d, wait, ("guess", 0, 0, 0))
    for t, r in product(rr, repeat=2):
        yield price(d, wait, ("plain", t, r, 0))
        for mode, k in product(("same", "second"), rr):
            yield price(d, wait, (mode, t, r, k))


@cache
def frontier(d, wait):
    # Dominated in both reserve and bill, with lexicographic tie handling.
    best = {}
    for x in menu(d, wait):
        key = x.bill(d), x.name, x
        if x.peak not in best or key < best[x.peak]:
            best[x.peak] = key
    keep = []
    for _, (bill, _, x) in sorted(best.items()):
        if not keep or bill < keep[-1].bill(d):
            keep.append(x)
    return tuple(keep)


@cache
def fill(d, wait, count, balance):
    if count == 0:
        return F(0), ()
    options = []
    for x in frontier(d, wait):
        if x.peak <= balance:
            amount, plan = fill(d, wait, count-1, balance-x.peak)
            options.append((amount+x.bill(d), tuple(sorted((*plan, x)))))
    return min(options)


def initial(d, hs):
    fee = 0
    loss = F(0)
    mass = [F(1)]
    for h in hs:
        cost, reject, wrong = first(d, h)
        fee += cost
        loss += (2 << d)*wrong
        nxt = [F(0)]*(len(mass)+1)
        for i, w in enumerate(mass):
            nxt[i] += w*(1-reject)
            nxt[i+1] += w*reject
        mass = nxt
    assert sum(mass) == 1
    return fee, loss, mass


def optimum(d, m, cap, wait):
    costs = {}
    for hs in combinations_with_replacement(sizes(d), m):
        fee, loss, mass = initial(d, hs)
        if fee <= cap:
            costs[hs] = fee+loss+sum(
                w*fill(d, wait, j, cap-fee)[0] for j, w in enumerate(mass) if w)
    v = min(costs.values())
    return v, sorted(hs for hs, x in costs.items() if x == v)


@cache
def branch(d, wait, name, bit):
    # Enumerate the hit class, two probe decisions and final orientation.
    mode, t, r, k = name
    if mode == "guess":
        return 0, F(0), HALF
    e = fee = mass = F(0)
    peak = 0
    a, b = hits(d, t)
    for index, w in enumerate((a, b, 1-a-b)):
        left, right = (bit, bit) if index == 0 else (0, 1)
        for x, y, f in product(range(2), repeat=3):
            p = w*vote(r, left)[x]*vote(r, right)[y]/2
            mass += p
            if mode == "plain":
                pay = 2*d*t+r
                err = int((x, y)[f] != bit)
            else:
                pay = 2*d*t+2*r+(k if x != y or not wait else 0)
                hit = index == (0 if mode == "same" else 1)
                err = int(x != bit) if x == y else vote(k, bit if hit else f)[1-bit]
            fee += p*pay
            e += p*err
            if p:
                peak = max(peak, pay)
    assert mass == 1
    return peak, fee, e


def replay(d, cap, wait, hs, v):
    # Ordered correct, wrong, rejected states. Include immediate guesses.
    fee = sum((2*d+2)*h for h in hs)
    plans = [fill(d, wait, i, cap-fee)[1] for i in range(1+sum(h > 0 for h in hs))]
    states = []
    for h in hs:
        law = outcomes(d, h, 1) if h else (HALF, HALF, 0)
        if h:
            assert law == outcomes(d, h, 0)
        states.append(tuple(enumerate(law)))
    mass = fees = errors = forced = F(0)
    peak = 0
    for row in product(*states):
        w = prod(p for _, p in row)
        if not w:
            continue
        labels = [i for i, _ in row]
        retry = plans[labels.count(2)]
        mass += w
        peak = max(peak, fee+sum(x.peak for x in retry))
        forced += w*any(x.name[0] == "guess" for x in retry)
        fees += w*(fee+sum(x.fees for x in retry))
        errors += w*(labels.count(1)+sum(x.error for x in retry))
    assert peak <= cap and mass == 1 and fees+(2 << d)*errors == v
    for row in plans:
        for x in row:
            for bit in range(2):
                assert branch(d, wait, x.name, bit) == x[1:]
    print("   initial", hs, "peak", peak, "fees", fees, "forced", forced)
    print("   plans", [[x.name for x in row] for row in plans])

def example():
    name = ("second", 5, 3, 5)
    a, b = hits(8, 5)
    paid = price(8, False, name)
    late = price(8, True, name)
    for wait, x in enumerate((paid, late)):
        for bit in range(2):
            assert branch(8, bool(wait), name, bit) == x[1:]
    assert paid.peak == late.peak == paid.fees and paid.error == late.error
    p = (late.fees-86)/5
    print("single", a, b, p, "peak", late.peak, "fees", late.fees, "error", late.error)
    print("hits and split in trillionths", *(round(x*10**12) for x in (a, b, p)))
    print("single millionths", *(round(x*10**6) for x in
                                  (late.fees, late.bill(8), paid.fees, paid.bill(8))))


def main():
    example()
    lines = Path("local_results.txt").read_text().splitlines()
    old = iter(line.split()[1:] for line in lines if line.startswith("  bills "))
    for d, m, caps in [(4, 3, (90, 141, 189, 333)), (8, 4, (504, 636, 764, 1660))]:
        for wait in (False, True):
            for x in frontier(d, wait):
                for bit in range(2):
                    assert branch(d, wait, x.name, bit) == x[1:]
        for cap in caps:
            print("d", d, "m", m, "cap", cap)
            values = {k: F(x) for k, x in (item.split("=") for item in next(old))}
            del values["prior"]  # Equal initial setting, nested in sync.
            for key, wait in (("prepaid", False), ("seven", True)):
                v, opts = optimum(d, m, cap, wait)
                print(" ", key, "bill", v, "ties", len(opts))
                values[key] = v
                for hs in opts:
                    replay(d, cap, wait, hs, v)
            assert values["seven"] <= values["prepaid"] <= values["sync"]
            print("  saving", values["prepaid"]-values["seven"])
            print("  millionths", *(f"{k}={round(x*10**6)}" for k, x in values.items()))
            print("  winners", *(k for k, x in values.items() if x == min(values.values())))
    assert next(old, None) is None
    print("All margin, probe, ordered path and cap checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    main()
