"""Four edits, two candidates. Use verify.sh for the pinned controls."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from math import comb, prod
from pathlib import Path

from cap_check import majority
from grouped_check import Cost, finish, hit, ordered, second, validate
from sync_check import vote


M, D, N = 4, 8, 256
CAPS = (504, 636, 764, 1660)
REPS = range(1, 10, 2)
HALF = F(1, 2)
GUESS = (0, 0, 0, 0, 0)
BAL = tuple((w, 2) for w in range(1, D+1))
EDGE = ((0, 0), (1, 1), (1, 2))
FULL = ((0, 0),) + tuple(product(range(1, D+1), (1, 2)))


@cache
def ranks(d, k, a, b, mult):
    # Counts for the two true words and the anonymous other words.
    # For equality set k=0 and use a dummy second word.
    hist = Counter((a, b, *mult))
    hist[0] += (1 << d)-2-len(mult)

    def include(*counts):
        low = min(counts)
        slots = 2-sum(count for x, count in hist.items() if x > low)
        need = counts.count(low)
        return F(comb(min(slots, hist[low]), need), comb(hist[low], need)) if slots >= need else F(0)

    left, right, both = include(a), include(b), include(a, b)
    law = Counter()
    for c, w in [(M, both), (M-k, left-both), (k, right-both),
                 (0, 1-left-right+both)]:
        law[c] += w
    assert sum(law.values()) == 1 and min(law.values()) >= 0
    return tuple(F(law[i]) for i in range(5))


def masses(d, h, distance):
    flip = int(majority(h)*8**h)
    good = 8**h-flip
    weight = [flip**j*good**(d-j) for j in range(d+1)]
    other = (1 << distance)-1 if distance else 1
    return other, [(weight[x.bit_count()], weight[(x ^ other).bit_count()])
                   for x in range(1 << d)]


@cache
def frequency(d, h, distance, k):
    # Each transition chooses labelled edits among the still unassigned
    # positions. Collapse only the multiplicities of other words.
    other, weights = masses(d, h, distance)
    table = {(M-k, k, ()): 1}
    for index, (p, q) in enumerate(weights):
        if index in (0, other):
            continue
        nxt = defaultdict(int, table)
        for (i, j, mult), v in table.items():
            for a in range(i+1):
                for b in range(j+1):
                    if a+b:
                        key = i-a, j-b, tuple(sorted((*mult, a+b)))
                        nxt[key] += v*comb(i, a)*comb(j, b)*p**a*q**b
        table = nxt
    bins = Counter()
    for (i, j, mult), v in table.items():
        for a in range(i+1):
            for b in range(j+1):
                z = comb(i, a)*weights[0][0]**a*weights[other][0]**(i-a)
                y = comb(j, b)*weights[0][1]**b*weights[other][1]**(j-b)
                bins[a+b, i+j-a-b, mult] += v*z*y
    den = 8**(M*d*h)
    assert sum(bins.values()) == den
    ans = [F(0)]*5
    for key, v in bins.items():
        for i, x in enumerate(ranks(d, k, *key)):
            ans[i] += x*v/den
    assert sum(ans) == 1 and all(isinstance(x, F) for x in ans)
    return tuple(ans)


@cache
def totals(h, k):
    # Distribution of raw ones at a coordinate with k true ones.
    n0, n1 = (M-k)*h, k*h
    count = [0]*(M*h+1)
    for a, b in product(range(n0+1), range(n1+1)):
        count[a+b] += comb(n0, a)*comb(n1, b)*7**(n0-a+b)
    assert sum(count) == 8**(M*h)
    return [F(x, 8**(M*h)) for x in count]


@cache
def contrast(d, h, distance, k):
    assert distance <= 1
    mid = 2*h
    common, special = totals(h, 0), totals(h, k)
    law = [F(0)]*5
    for s in range(mid+1):
        def raw(v):
            return v[mid-s] + (v[mid+s] if s else 0)

        # Unchosen common coordinates must yield zero by majority.
        exact = common[mid-s] if s else common[mid]/2
        farther = sum(common[:mid-s], F(0))

        def tie(n, extra):
            return sum(comb(n, j)*exact**j*farther**(n-j)/(1+j+extra)
                       for j in range(n+1))

        law[M] += raw(special)*tie(d-1, 0)
        # Choose one of the common coordinates. The special one then
        # supplies the same majority to both candidates.
        for c, direction in ((M-k, -1), (k, 1)):
            eq = special[mid+direction*s] if s else special[mid]/2
            far = sum(special[mid+direction*j] for j in range(s+1, mid+1))
            law[c] += (d-1)*raw(common)*(eq*tie(d-2, 1)+far*tie(d-2, 0))
    law[0] += 1-sum(law)
    assert min(law) >= 0 and sum(law) == 1 and all(isinstance(x, F) for x in law)
    return tuple(law)


@cache
def assigned(method, d, h, r, row):
    law = method(d, h, *row)
    err = majority(r)
    ans = tuple(sum(law[c]*comb(c, i)*(1-err)**i*err**(c-i)
                    for c in range(i, M+1)) for i in range(M+1))
    assert sum(ans) == 1
    return ans


def direct_frequency(d, h, distance, k):
    second_word, weights = masses(d, h, distance)
    pairs = list(combinations(range(1 << d), 2))
    law = [F(0)]*5
    for words in product(range(1 << d), repeat=4):
        count = Counter(words)
        mass = prod(weights[x][int(i < k)] for i, x in enumerate(words))
        freq = [count[x]+count[y] for x, y in pairs]
        top = max(freq)
        ticket = F(mass, freq.count(top))
        for pair, score in zip(pairs, freq):
            if score == top:
                law[(0 in pair)*(M-k)+(second_word in pair)*k] += ticket
    return tuple(p/8**(4*d*h) for p in law)


def by_columns(d, h, distance, k):
    # Refine the equality partition of four observations and two
    # labelled true words, one coordinate at a time. No word histogram.
    prob = vote(h, 0)
    den = prob[0].denominator
    dp = {(0, 0, 0, 0, 0, 0): 1}
    for p in range(d):
        bit = int(p < distance)
        step = []
        for y in product(range(2), repeat=M):
            weight = prod(int(den*prob[x ^ (bit if i < k else 0)]) for i, x in enumerate(y))
            step.append((y+(0, bit), weight))
        nxt = Counter()
        for labels, mass in dp.items():
            for col, w in step:
                names = {}
                key = tuple(names.setdefault(pair, len(names)) for pair in zip(labels, col))
                nxt[key] += mass*w
        dp = nxt
    assert sum(dp.values()) == den**(d*M)
    laws = [F(0)]*5
    for labels, mass in dp.items():
        counts = Counter(labels[:M])
        sizes = Counter({labels[4]: M-k})
        sizes[labels[5]] += k
        if len(counts) == 1:
            winner = labels[0]
            # All other words, observed or absent as truths, tie at zero.
            for other, n in sizes.items():
                if other != winner:
                    laws[sizes[winner]+n] += F(mass, (1 << d)-1)
            unused = (1 << d)-len(set(sizes) | {winner})
            laws[sizes[winner]] += F(mass*unused, (1 << d)-1)
        else:
            pairs = list(combinations(counts, 2))
            scores = [counts[i]+counts[j] for i, j in pairs]
            target = max(scores)
            for (i, j), s in zip(pairs, scores):
                if s == target:
                    laws[sizes[i]+sizes[j]] += F(mass, scores.count(target))
    return tuple(x/den**(d*M) for x in laws)


@cache
def raw_votes(h, k):
    # Direct bit strings for small columns, sequential flips otherwise.
    if h <= 3:
        hist = Counter()
        for y in range(1 << (M*h)):
            flips = (y ^ ((1 << (k*h))-1)).bit_count()
            hist[y.bit_count()] += 7**(M*h-flips)
    else:
        hist = {0: 1}
        for j in range(M*h):
            bit = int(j < k*h)
            nxt = Counter()
            for count, w in hist.items():
                nxt[count+bit] += 7*w
                nxt[count+1-bit] += w
            hist = nxt
    law = Counter()
    for x, mass in hist.items():
        # Mask of edits compatible with the pooled majority.
        for coin in range(2):
            bit = coin if x == 2*h else int(x > 2*h)
            mask = sum(1 << i for i in range(M) if int(i < k) == bit)
            law[abs(x-2*h), mask] += F(mass, 2*8**(M*h))
    assert sum(law.values()) == 1
    return law


def direct_contrast(d, h, k):
    # Scan a random order, keeping the earliest minimizer. Only the
    # position of the special coordinate matters by exchangeability.
    law = [F(0)]*5
    for special in range(d):
        dp = {(2*h+1, 15, 15): F(1, d)}
        for pos in range(d):
            table = defaultdict(F)
            for (best, saved, mask), v in dp.items():
                for (s, new), w in raw_votes(h, k if pos == special else 0).items():
                    key = (s, new, mask & saved) if s < best else (best, saved, mask & new)
                    table[key] += v*w
            dp = table
        for (_, _, mask), v in dp.items():
            law[mask.bit_count()] += v
    return tuple(law)


def example():
    for row in [(0, 0), *product(range(1, 4), (1, 2))]:
        for h in (1, 3):
            assert frequency(3, h, *row) == direct_frequency(3, h, *row)
    for row in FULL:
        for h in REPS:
            assert frequency(D, h, *row) == by_columns(D, h, *row)
    for k in range(3):
        for h in REPS:
            assert contrast(8, h, int(k > 0), k) == direct_contrast(8, h, k)
    c = contrast(8, 3, 1, 2)
    a = assigned(contrast, 8, 3, 5, (1, 2))
    wrong = sum((M-i)*w for i, w in enumerate(a))
    assert a[4] == c[4]*vote(5, 1)[1]**4
    assert wrong == M-sum(i*w for i, w in enumerate(c))*vote(5, 0)[0]
    print("public exact", *c, a[4], wrong)
    print("public billionths", *(round(x*10**9) for x in (*c, a[4], wrong)))


def plans():
    yield GUESS
    for h, r in product(REPS, repeat=2):
        yield h, r, 0, 0, 0
        yield h, r, 1, 0, 0
        for b, q in product(range(1, 5), (5, 7)):
            yield h, r, 1, b, q


@cache
def inner(good, retry, b, q):
    # Conditional first validation and provisional guess on disagreement.
    x, wx = validate(3, 1)
    y, wy = validate(3, 0)
    err = good*(wx+x/2)+(M-good)*(wy+y/2)
    extra = F(0)
    if retry:
        for i, j in product(range(good+1), range(M-good+1)):
            w = comb(good, i)*x**i*(1-x)**(good-i)
            w *= comb(M-good, j)*y**j*(1-y)**(M-good-j)
            change, count, correct = second(i, j, 3, b)
            extra += w*(30*(i+j)+9*q*count)
            err += w*change
            if b:
                err -= w*correct*hit(q)*(HALF-majority(q))
    return extra, err


@cache
def ordered_inner(good, retry, b, q):
    flags = (1,)*good+(0,)*(M-good)
    err, cases = ordered(3, flags, M if retry else 0)
    extra = F(0)
    peak = 0
    for (ids, skipped), w in cases.items():
        err += w*skipped*HALF
        if ids:
            x = finish(tuple(flags[i] for i in ids), 3, b, q, False)
            err += w*x.errors
            extra += w*(30*len(ids)+x.reads)
            peak = max(peak, 30*len(ids)+x.peak)
    assert peak == 120*retry + b*9*q
    assert (extra, err) == inner(good, retry, b, q)
    return extra, err


def peak(plan):
    h, r, retry, b, q = plan
    return 32*h + 4*r + 216 + 120*retry + 9*b*q if h else 0


@cache
def price(method, plan, row):
    h, r, retry, b, q = plan
    if not h:
        return Cost(0, F(0), M*HALF)
    fee = 32*h+4*r+216
    err = F(0)
    for i, w in enumerate(assigned(method, D, h, r, row)):
        extra, mistakes = inner(i, retry, b, q)
        fee += w*extra
        err += w*mistakes
    assert fee <= peak(plan) and 0 <= err <= M*HALF
    return Cost(peak(plan), fee, err)


def replay(method, plan, row):
    # Given coverage, enumerate membership vote outcomes in order.
    h, r, retry, b, q = plan
    if not h:
        return Cost(0, F(0), M*HALF)
    fee = 4*(8*h+r+2*8*3+2*3)
    err = F(0)
    for c, v in enumerate(method(D, h, *row)):
        for votes in product(range(2), repeat=c):
            w = v*prod(vote(r, 1)[x] for x in votes)
            extra, mistakes = ordered_inner(sum(votes), retry, b, q)
            fee += w*extra
            err += w*mistakes
    return Cost(peak(plan), fee, err)


def best(method, cases):
    bycap = {c: [] for c in CAPS}
    for plan in plans():
        costs = {row: price(method, plan, row).bill() for row in cases}
        value = max(costs.values())
        worst = tuple(row for row, cost in costs.items() if cost == value)
        for cap, opts in bycap.items():
            if peak(plan) <= cap:
                if not opts or value < opts[0][0]:
                    opts.clear()
                if not opts or value == opts[0][0]:
                    opts.append((value, plan, worst))
    return bycap


def controls():
    # Exact released bills, including the better of the two grouped menus.
    old = {}
    for line in Path("grouped_results.txt").read_text().splitlines():
        a = line.split()
        if line.startswith("groups "):
            g = len(line.split("(")[1].strip(")").strip(",").split(","))
        if a[0] in ("keep", "refresh") and "ties" in a:
            cap = int(a[1])
        if a[0] in ("keep", "refresh") and a[1] == "peak":
            old[g, cap, a[0]] = F(a[-1])
    prior = [F(s.split()[2]) for s in Path("seven_results.txt").read_text().splitlines()
             if s.startswith("  seven bill ")][-4:]
    walk = [F(dict(s.split("=") for s in line.split()[1:])["walk"])
            for line in Path("local_results.txt").read_text().splitlines()
            if line.startswith("  bills ")][-4:]
    assert len(old) == 32 and len(prior) == len(walk) == 4
    for cap, seven, free in zip(CAPS, prior, walk):
        a, b = [min(old[g, cap, s] for s in ("keep", "refresh")) for g in (2, 4)]
        yield cap, (a, b, seven, free, F(N*M))


def main():
    example()
    answers = {}
    for name, cases in (("balanced", BAL), ("full", FULL),
                        ("near", ((1, 2),)), ("edge", EDGE)):
        for method in (frequency, contrast):
            if method == contrast and name in ("balanced", "full"):
                continue
            for cap, opts in best(method, cases).items():
                print("domain", name, method.__name__, cap, "ties", len(opts))
                for value, plan, worst in sorted(opts):
                    for row in cases:
                        assert replay(method, plan, row) == price(method, plan, row)
                    assert peak(plan) <= cap
                    print(" plan", plan, "peak", peak(plan), "worst", worst)
                v, plan, worst = min(opts)
                print(" bill", v, "millionths", round(v*10**6))
                answers[cap, name, method.__name__] = v
                for row in worst:
                    x = price(method, plan, row)
                    print("  worst", row, "reads", x.reads, "errors", x.errors)
    for cap, row in controls():
        values = [answers[cap, name, method] for name in ("balanced", "full", "near", "edge")
                  for method in ("frequency", "contrast") if (cap, name, method) in answers]
        print("row", cap, *(round(v*10**6) for v in (*values, *row)))
        print("near winners", *(key for key, v in zip(("frequency", "contrast", "revealed",
              "separate", "prior", "walk", "guess"), (*values[2:4], *row))
              if v == min(*values[2:4], *row)))
    print("All candidate, assignment, ordered price and cap checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    main()
