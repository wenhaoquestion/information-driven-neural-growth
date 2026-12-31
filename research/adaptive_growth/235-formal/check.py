"""Exact four-edit prices. Run verify.sh for the pinned dependencies."""

from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from math import comb, prod
from pathlib import Path
from typing import NamedTuple

from cap_check import majority
from sync_check import vote

D, M, N = 8, 4, 256
ODD = range(1, 10, 2)
CAPS = (504, 636, 764, 1660)
GUESS = (0, 0, 0, 0, 0, 0)
HALF = F(1, 2)


class Cost(NamedTuple):
    peak: int
    reads: F
    errors: F

    def bill(self):
        return self.reads + 2*N*self.errors


def groups(g):
    return tuple(M//g + (i < M % g) for i in range(g))


@cache
def hit(t):
    return (1-majority(t))**D


@cache
def validate(t, good):
    a, e = good*hit(t), majority(t)
    f = 2*e*(1-e)
    return a*f + (1-a)*(1-f), a*e*e + (1-a)*f/2


def binom(n, x, p):
    return comb(n, x)*p**x*(1-p)**(n-x)


@cache
def start(g, h, t, a):
    # Enumerate counts of rejections in groups with correct/incorrect
    # outer estimates. Keep group counts for the refresh fee as well.
    fees = g*D*h+M*(D+2)*t
    errors = M*sum(w*(bad+split/2) for good, w in enumerate((1-hit(h), hit(h)))
                   for split, bad in (validate(t, good),))
    serve = {}
    represented = F(0)
    sizes = groups(g)
    for flags in product(range(2), repeat=g):
        base = prod(hit(h) if f else 1-hit(h) for f in flags)
        laws = [validate(t, f)[0] for f in flags]
        for row in product(*(range(n+1) for n in sizes)):
            w = base*prod(binom(n, x, p) for n, x, p in zip(sizes, row, laws))
            r = sum(row)
            s = min(a, r)
            correct = sum(x*f for x, f in zip(row, flags))
            den = comb(r, s)
            represented += w*sum(1-F(comb(r-x, s), den) for x in row)
            for j in range(max(0, s+correct-r), min(s, correct)+1):
                prob = F(comb(correct, j)*comb(r-correct, s-j), den)
                serve[j, s-j] = serve.get((j, s-j), F(0)) + w*prob
    assert sum(serve.values()) == 1
    return fees, errors, serve, represented


@cache
def second(i, j, p, b):
    # Error change relative to guessing on the i+j selected positions.
    x, wx = validate(p, 1)
    y, wy = validate(p, 0)
    change = i*(wx+(x-1)/2)+j*(wy+(y-1)/2)
    served = good = F(0)
    if b:
        for l, r in product(range(i+1), range(j+1)):
            if l+r:
                w = binom(i, l, x)*binom(j, r, y)*min(b, l+r)
                served += w
                good += w*l/(l+r)
    return change, served, good


@cache
def retry(g, h, t, a, p, b):
    fee, err, mass, represented = start(g, h, t, a)
    active = sum(w*(i+j) for (i, j), w in mass.items())
    if b == -1:  # refresh
        return (fee + D*p*represented + (D+1)*p*active,
                err-active*hit(p)**2*(HALF-majority(p)), F(0), F(0))
    late = good = F(0)
    for (i, j), w in mass.items():
        change, count, correct = second(i, j, p, b)
        err += w*change
        late += w*count
        good += w*correct
    return fee+(D+2)*p*active, err, late, good


def price(g, refresh, plan):
    h, t, a, p, b, q = plan
    if not h:
        return Cost(0, F(0), M*HALF)
    peak = g*D*h+M*(D+2)*t
    if not a:
        return Cost(peak, F(peak), start(g, h, t, a)[1])
    reads, err, late, good = retry(g, h, t, a, p, -1 if refresh else b)
    if refresh:
        peak += min(g, a)*D*p + (D+1)*p*a
    else:
        peak += a*(D+2)*p + b*(D+1)*q
        if b:
            reads += (D+1)*q*late
            err -= good*hit(q)*(HALF-majority(q))
    assert reads <= peak and 0 <= err <= M*HALF
    return Cost(peak, reads, err)


def plans(refresh):
    yield GUESS
    for h, t in product(range(1, 18, 2), ODD):
        yield h, t, 0, 0, 0, 0
        for a, p in product(range(1, M+1), ODD):
            yield h, t, a, p, 0, 0
            if not refresh:
                for b, q in product(range(1, a+1), ODD):
                    yield h, t, a, p, b, q

# Independent check by ordered masks and explicit uniform subsets.
@cache
def address(t):
    return prod(vote(t, i % 2)[i % 2] for i in range(D))


@cache
def votes(t, good, bit):
    h = address(t) if good else F(0)
    bad = split = F(0)
    for pair, w in enumerate((1-h, h)):
        left, right = (bit, bit) if pair else (0, 1)
        for x, y in product(range(2), repeat=2):
            mass = w*vote(t, left)[x]*vote(t, right)[y]
            if x != y:
                split += mass
            elif x != bit:
                bad += mass
    return bad, split


@cache
def final_error(t, good, fresh):
    h = address(t)**(1+fresh) if good else F(0)
    values = []
    for bit in range(2):
        values.append(sum(w*vote(t, bit if pair else f)[1-bit]/2
                          for pair, w in enumerate((1-h, h)) for f in range(2)))
    assert values[0] == values[1]
    return values[0]


@cache
def ordered(stage, flags, slots):
    laws = [votes(stage, f, 0) for f in flags]
    assert laws == [votes(stage, f, 1) for f in flags]
    out = {}
    for mask in product(range(2), repeat=len(flags)):
        r = [i for i, x in enumerate(mask) if x]
        w = prod(law[1] if x else 1-law[1] for x, law in zip(mask, laws))
        size = min(slots, len(r))
        for selected in combinations(r, size):
            key = selected, len(r)-size
            out[key] = out.get(key, F(0)) + w/comb(len(r), size)
    assert sum(out.values()) == 1
    return sum(law[0] for law in laws), out


@cache
def finish(flags, p, b, q, stop_four):
    err, cases = ordered(p, flags, b)
    fee = peak = 0
    for (selected, skipped), w in cases.items():
        if stop_four and len(selected)+skipped == M:
            selected, skipped = (), M
        price = len(selected)*(D+1)*q
        fee += w*price
        peak = max(peak, price)
        err += w*(skipped*HALF+sum(final_error(q, flags[i], False) for i in selected))
    return Cost(peak, fee, err)


def replay(g, refresh, plan, stop_four=False):
    h, t, a, p, b, q = plan
    if not h:
        return Cost(0, F(0), M*HALF)
    ids = [i for i, n in enumerate(groups(g)) for _ in range(n)]
    initial = sum(D*h for _ in set(ids))+sum((D+2)*t for _ in ids)
    fee = err = F(0)
    peak = 0
    for row in product(range(2), repeat=g):
        prob = prod(address(h) if x else 1-address(h) for x in row)
        flags = tuple(row[i] for i in ids)
        wrong, cases = ordered(t, flags, a)
        err += prob*wrong
        for (selected, skipped), w in cases.items():
            err += prob*w*skipped*HALF
            count = len(selected)
            if not count:
                tail = Cost(0, 0, 0)
            elif refresh:
                active = {ids[i] for i in selected}
                cost = D*p*len(active)+(D+1)*p*count
                tail = Cost(cost, cost, count*final_error(p, True, True))
            else:
                late = finish(tuple(flags[i] for i in selected), p, b, q, stop_four)
                fee2 = count*(D+2)*p
                tail = Cost(fee2+late.peak, fee2+late.reads, late.errors)
            fee += prob*w*(initial+tail.reads)
            err += prob*w*tail.errors
            peak = max(peak, initial+tail.peak)
    return Cost(peak, fee, err)


def report(label, x):
    print(label, "peak", x.peak, "reads", x.reads, "errors", x.errors, "bill", x.bill())
    print(label, "millionths", *(round(y*10**6) for y in (x.reads, x.errors, x.bill())))


def best(g, refresh):
    results = {c: [] for c in CAPS}
    for plan in plans(refresh):
        x = price(g, refresh, plan)
        v = x.bill()
        for c, rows in results.items():
            if x.peak <= c:
                if not rows or v < rows[0][0]:
                    rows.clear()
                if not rows or v == rows[0][0]:
                    rows.append((v, plan, x))
    return results


def marginal():
    # Post hoc decomposition of plans already in the frozen menu.
    h, t, p, q = 9, 3, 3, 7
    u = hit(h)
    x, y = (validate(t, f)[0]*validate(p, f)[0] for f in (1, 0))
    saving = 2*N*hit(q)*(HALF-majority(q))
    charge = (D+1)*q
    print("marginal threshold", charge/saving, "millionths", round(charge/saving*10**6))
    for g in (1, M):
        law = {}
        for r in range(1, M+1):
            if g == 1:
                w = u*binom(M, r, x)+(1-u)*binom(M, r, y)
                good = u*binom(M, r, x)/w
            else:
                z = u*x+(1-u)*y
                w = binom(M, r, z)
                good = u*x/z
            law[r] = w, charge-saving*good
            print("conditional", g, r, "good", round(good*10**6),
                  "net", round(law[r][1]*10**6))
        base = price(g, False, (h, t, M, p, 0, 0))
        for b in range(M+1):
            plan = h, t, M, p, b, q if b else 0
            xcost = price(g, False, plan)
            assert xcost == replay(g, False, plan)
            assert xcost.bill() == base.bill()+sum(min(r, b)*w*v for r, (w, v) in law.items())
            print("slots", g, b, "peak", xcost.peak, "bill", round(xcost.bill()*10**6))
        if g == 1:
            # Decline the last service if all four edits reject twice.
            for b in (2, 3):
                conditional = base.bill()+sum(min(r, b)*w*min(0, v) for r, (w, v) in law.items())
                direct = replay(g, False, (h, t, M, p, b, q), stop_four=True)
                assert conditional == direct.bill() and direct.peak <= min(CAPS)
                print("conditional bill", b, direct.peak, conditional, round(conditional*10**6))


def main():
    sample = (5, 5, 2, 3, 1, 7)
    x = price(2, False, sample)
    assert replay(2, False, sample) == x
    report("sample", x)
    previous = Path("seven_results.txt").read_text().splitlines()
    old = [F(s.split()[2]) for s in previous if s.startswith("  seven bill ")][-4:]
    # Walk fractions are stored in the earlier staggered comparison.
    rows = Path("local_results.txt").read_text().splitlines()
    walks = [F(dict(x.split("=") for x in s.split()[1:])["walk"])
             for s in rows if s.startswith("  bills ")][-4:]
    assert len(walks) == len(old) == 4
    summaries = {}
    for g in range(1, M+1):
        print("groups", groups(g))
        for refresh, name in enumerate(("keep", "refresh")):
            for c, opts in best(g, refresh).items():
                for _, plan, value in opts:
                    assert replay(g, refresh, plan) == value and value.peak <= c
                print(name, c, "ties", len(opts), "plans", [item[1] for item in sorted(opts)])
                v, _, x = min(opts)
                report(name, x)
                summaries[g, name, c] = v
    for g in range(1, M+1):
        for c, prior, walk in zip(CAPS, old, walks):
            prices = {"keep": summaries[g, "keep", c], "refresh": summaries[g, "refresh", c],
                      "separate": min(summaries[M, s, c] for s in ("keep", "refresh")),
                      "seven": prior, "walk": walk, "guess": M*N}
            print("row", g, c, *(f"{k}={round(v*10**6)}" for k, v in prices.items()))
            print("winners", *(k for k, v in prices.items() if v == min(prices.values())))
    marginal()
    print("All grouped prices, ordered outcomes and caps match")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    main()
