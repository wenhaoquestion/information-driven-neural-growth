"""Independent calculation from ordered words, sign outcomes and power series."""
import csv
from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import comb, isqrt
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

S = 10**20
radical = isqrt(10*S*S)
rates = 10**9
unit = S*rates
noise = (-1, 1)
den = 750000
loss_scale = 25*(8*den)**2
lines = [(4728251, -27515, 4728254, -17215, -46537, 2629134),
         (-5025151, 11731, 11734, -76608, 267, -3249427)]


@cache
def loss(i, d, dual):
    # Return a+b sqrt(10) scaled by loss_scale. Sum 64 actual sign losses.
    a, b = (loss_scale*(50+64*100//32)//100 if dual else 0), 0
    for source, x, z, flip in product(noise, repeat=4):
        y = flip*(x if source == 1 else z)
        mass = (25+24*i*source)*(7 if flip == 1 else 1)
        # Fit at 1 - sqrt(10)/6 + (24/25) d/10000.
        p = 3*(x+dual*z)*den+3*(x-dual*z)*(den+72*d)-8*den*y
        q = -3*(x-dual*z)*125000
        a += mass*(p*p+10*q*q)
        b += mass*2*p*q
    return a, b


def difference(x, y):
    a, b = x[0]-y[0], x[1]-y[1]
    return (S*a+b*(radical+int(b < 0)))//loss_scale


def paths(encoded):
    parts = encoded.split("/")
    first = len(parts)-1
    leaf, prepaid = Counter(), Counter()
    assert 0 <= first <= 16
    prepaid[0, 0] = first
    for prefix in range(1 << first):
        j = prefix.bit_count()
        part = parts[j]
        extra = len(part)-1
        n = first+extra
        assert 0 <= extra <= 16-first and (first or extra == 0)
        prepaid[first, j] += extra
        for word in range(1 << extra):
            h = word.bit_count()
            assert part[h] in "012"
            leaf[n, j+h, int(part[h])] += 1
    assert sum(count*(1 << (16-n)) for (n, _, _), count in leaf.items()) == 2**16
    return leaf, prepaid


def expand(bills, change):
    # Directly expand each actual word. No fictitious suffix.
    out = [0]*17
    for (n, ones), bill in bills.items():
        degree = n-ones if change else ones
        for j in range(n-degree+1):
            out[degree+j] += bill*comb(n-degree, j)*(-1)**j
    return out


def interval(poly, k=0, den=4):
    # Cover [k/den,(k+1)/den] by u=(2k+1+z)/(2den), |z|<=1.
    # Multiply by (2den)^16 and bound the tail by its absolute sum.
    coeff = [v*(2*den)**(16-h) for h, v in enumerate(poly)]
    terms = [sum(coeff[q]*comb(q, j)*(2*k+1)**(q-j) for q in range(j, 17))
             for j in range(17)]
    lower = terms[0]-sum(map(abs, terms[1:]))
    if lower > 0:
        return 1, F(lower, (2*den)**16)
    assert terms[0] > 0 and den < 2**20
    na, a = interval(poly, 2*k, 2*den)
    nb, b = interval(poly, 2*k+1, 2*den)
    return na+nb, min(a, b)


def check():
    rules = []
    with Path(__file__).with_name("plans.csv").open() as stream:
        for row in csv.DictReader(stream):
            f, w, z = (int(row[k]) for k in ("flag", "weight", "zero"))
            offsets = [int(row["shift"+str(k)]) for k in range(3)]
            assert w > 0 and f in (0, 1) and z in (0, 1, 2)
            rules.append((f, w, z, offsets, [paths(row[k]) for k in ("negative", "positive")]))
    leaves = sum(sum(x.values()) for *_, pair in rules for x, y in pair)
    print("Rows", len(rules), "ordered leaves on nonzero products", leaves)
    print("Endpoint warning product changed intervals slack_floor_in_billionths")
    diagonal = []
    for i, line in enumerate(lines):
        a, d, M, c0, c1, e = (x*(unit//10**6) for x in line)
        baseline = loss(i, 0, True)
        # The skip adjustment removes single choices and adds dual choices.
        skip = 935013666*difference(loss(i, 0, False), baseline)
        net = [0, 0]
        for f, c in enumerate((c0, c1)):
            group = [(w, z, [loss(i, v, v < 0) for v in ds], pair)
                     for flag, w, z, ds, pair in rules if flag == f]
            net[f] = sum(w*(difference(baseline, bills[z])-S//100)
                         for w, z, bills, _ in group)
            for s, intact in enumerate((a, d)):
                fees, terminal, savings = Counter(), Counter(), Counter()
                for w, z, bills, pair in group:
                    leaf, prepaid = pair[s]
                    for nj, count in prepaid.items():
                        fees[nj] += w*count
                    for (n, j, label), count in leaf.items():
                        terminal[n, j] += w*count*n
                        savings[n, j] += w*count*difference(bills[z], bills[label])
                assert expand(fees, 0) == expand(terminal, 0)
                for changed in (0, 1):
                    poly = [g-h*(S//100) for g, h in
                            zip(expand(savings, changed), expand(fees, changed))]
                    poly[0] -= c if changed else intact
                    if changed:
                        poly[1] -= e
                    count, margin = interval(poly)
                    print(i, f, 2*s-1, changed, count, margin//S)
            # One change, charged using the difference in numbers of zeros.
            for src, dst in product(product((-1, 0, 1), repeat=2), repeat=2):
                if src == dst:
                    continue
                foregone = {-1: a, 0: 0, 1: d}[src[0]*src[1]]
                missing = c+max(0, e//4) if 0 in dst else 0
                assert 2*(foregone+missing) <= M*(2+dst.count(0)-src.count(0))
        for x in (0, 1):
            v = (16-9*x)*a+(16+9*x)*d+2*c0+6*c1+4*e//5-8*M
            v += 107*net[0]+21*net[1]+128*skip
            diagonal.append(F(v, 128*unit))
    low, right, left, high = diagonal
    print("Diagonal margin floors in billionths", low*rates//1, high*rates//1)
    assert min(low, high) > F(3, 100000)
    J = low+high-left-right
    print("Curvature", J)
    assert 0 < J < 1


if __name__ == "__main__":
    check()
