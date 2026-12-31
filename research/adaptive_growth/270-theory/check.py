"""Reprice using sign-level losses, direct suffix sums and forward replay."""
from collections import defaultdict
import csv
from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import comb, sqrt
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

root = Path(__file__).resolve().parent
L = (1-sqrt(10)/6)/.96
m = .96
w = (62443/6400-2*3321/400*L)/(25/128*18*m*(1-m*L))
assert .886 < w < .887


def rows(file):
    with (root/file).open() as f:
        return list(csv.reader(f))[1:]


def toy():
    # Joint, unnormalized error and cost over ordered leaves of the tree.
    def node(word):
        mass = [Q(3**word.count(i), 2*4**len(word)) for i in range(2)]
        return min(mass), sum(mass)

    @cache
    def best(word, remaining):
        stop, mass = node(word)
        if not remaining:
            return stop, 0
        return min([(stop, 0)] + [
            (mass*k/64+sum(best(word+suffix, remaining-1)[0]
                           for suffix in product(range(2), repeat=k)), k)
            for k in range(1, 6-len(word))
        ])

    values = [best((), i) for i in (1, 2, 5)]
    assert [v for v, _ in values] == [Q(93, 512), Q(43, 256), Q(1331, 8192)]
    assert values[1][1] == 3
    for prefix in product(range(2), repeat=3):
        assert best(prefix, 1)[1] == (0 if len(set(prefix)) == 1 else 2)
    print("Bit example, one, two, sequential:", *(v for v, _ in values))


@cache
def bill(y, fit, both):
    # Integrate raw service signs, source and flip, for positive probe orientation.
    value = both*(.5+64/32)
    for source, x, z, flip in product((-1, 1), repeat=4):
        pred = 3/8*((1+fit)*x+both*(1-fit)*z)
        label = (x if source == 1 else z)*flip
        value += (1+source*y)*(7 if flip == 1 else 1)*(pred-label)**2
    return value


def laws():
    components = defaultdict(list)
    mixes = defaultdict(lambda: defaultdict(float))
    for _, r, i, weight, a, b, c, d, flag, mass, u in rows("tests.csv"):
        t = float(Q(u)) if (a, b) == (c, d) else 1-float(Q(u))
        sign = int(c)*int(d)
        components[int(r), i].append((int(flag), sign, t, float(Q(mass))/128))
        # Combine orientations of the same product under the reflection mixture.
        mixes[flag, sign][int(r), t] += float(Q(weight)*Q(mass))
    assert len(components) == 24
    return components, mixes


@cache
def binom(n, t):
    return [comb(n, i)*t**i*(1-t)**(n-i) for i in range(n+1)]


def reprice(mixes):
    # Price each count in two stages by pushing the atoms through the
    # first binomial law and then through a fresh conditional binomial.
    @cache
    def value(f, sign, strength, fit, first, j, extra):
        cost = 0.
        for i in range(extra+1):
            x = y = 0.
            for (r, t), mass in mixes[f, sign].items():
                p = mass*binom(first, t)[j]*binom(extra, t)[i]
                if r:
                    y += L*p
                else:
                    x += (1-L)*p
            if not x+y:
                continue
            true = strength*y/(x+y)
            working = true if fit else strength*L
            baseline = bill(true, strength*L, 1)
            terminal = min(bill(true, working, b) for b in (0, 1))
            cost += (x+y)*(baseline-terminal-.01*(first+extra))
        return cost

    for cap, batches, mode, f, _, _, upper in rows("prices.csv"):
        cap = int(cap)
        results = []
        for strength in ((m,) if mode == "free" else (0, .75, m)):
            total = 0
            for sign in (-1, 1):
                def after(first, j):
                    last = cap-first if first and batches == "2" else 0
                    return max(value(f, sign, strength, mode == "free", first, j, b)
                               for b in range(last+1))
                total += max(sum(after(a, j) for j in range(a+1)) for a in range(cap+1))
            results.append(10**6*total/(21 if int(f) else 107))
        assert int(upper)-1 < results[-1] < int(upper) and max(results) <= int(upper)
        print("Test", cap, batches, mode, f, "millionths %.3f" % results[-1])

def replay(components):
    fits = {}
    groups = defaultdict(lambda: defaultdict(lambda: defaultdict(dict)))
    for row in rows("fits.csv"):
        k, f, s, n, j, b, x, y = map(int, row)
        fits[k, f, s, n, j] = (b/1e9, (L+x/1e9)*m, (L+y/1e9)*m)
    for row in rows("buy.csv"):
        k, f, s, a, j, l, z = map(int, row)
        groups[k, f, s][a][j][l] = z
    params = {16: ((.244609424, .265151375), .015264226),
              14: ((.247864189, .283107283), .013839827),
              13: ((.209890685, .238474319), .020230325)}
    tau = .001

    @cache
    def saving(k, r, f, sign, t):
        weights, tilt = params[k]
        rate = sum(sum(counts[0].values()) for counts in groups[k, f, -1].values())/1e9
        pay = tau*rate
        skip_one = (w+tau*(tilt-rate+weights[f]))/(1-pay)
        assert 0 < pay < 1 and 0 < skip_one < 1
        one, two = [bill(m*r, m*L, b) for b in (0, 1)]
        old = w*one+(1-w)*two
        if sign == 0:
            install = weights[f]/rate
            paid = two*install+one*(1-install)
        else:
            paid = reach = prepaid = length = 0.
            for a, counts in groups[k, f, sign].items():
                choose = sum(counts[0].values())/(1e9*rate)
                prepaid += choose*a
                for j, p in enumerate(binom(a, t)):
                    choices = counts[j]
                    for l, z in choices.items():
                        use = choose*p*z/sum(choices.values())
                        prepaid += use*l
                        for h, q in enumerate(binom(l, t)):
                            b, x, y = fits[k, f, sign, a+l, j+h]
                            paid += use*q*(b*bill(m*r, x, 1)+(1-b)*bill(m*r, y, 0))
                            reach += use*q
                            length += use*q*(a+l)
            assert abs(reach-1) < 1e-12 and abs(length-prepaid) < 1e-12
            paid += .01*prepaid
        new = pay*(paid+.01)+(1-pay)*(one*skip_one+two*(1-skip_one))
        return (old-new)/tau

    for k in params:
        for r in (0, 1):
            vals = [sum(mass*saving(k, r, f, s, t) for f, s, t, mass in atoms)
                    for (i, _), atoms in components.items() if i == r]
            assert len(vals) == 12 and min(vals) > (.00001 if k == 13 else .00002)
            print("Policy", k, "endpoint", r, "range %.8f %.8f" % (min(vals), max(vals)))
        # Section 7 of #264, with positive removals and warning by status.
        middle = 0.
        for sign, intact, changed in [(-1, 11.5, 4), (1, 12.5, 4), (0, 96, 0)]:
            for units, t, warn in [(intact, .1, .125), (changed, .9, .75)]:
                for f in (0, 1):
                    middle += units/128*(warn if f else 1-warn)*saving(k, .5, f, sign, t)
        assert -.18 < middle < 0
        print("Policy", k, "middle %.8f" % middle)


if __name__ == "__main__":
    toy()
    components, mixes = laws()
    reprice(mixes)
    replay(components)
