"""Finite minimax certificates. Run with Python 3.12 without -O."""
import csv
import sys
from fractions import Fraction as F
from math import comb

COUNTS = (*range(9), 16, 32, 64)
A, B = F(41, 16), F(31, 16)


def experiment(design, n):
    """Return (common denominator, [(L mass numerator, H mass numerator)])."""
    if design == "world":
        return 8, [(5, 7), (3, 1)]
    cells = []
    if design == "one":
        # P_I(+,-,0)=(7,1,8)/16 and P_S reverses the votes.
        dist = {0: 1}
        for depth in range(1, n+1):
            dist = {k: 7*dist.get(k-1, 0) + dist.get(k+1, 0) + 8*dist.get(k, 0)
                    for k in range(-depth, depth+1)}
        for k in range(-n, n+1):
            i, s = dist[k], dist[-k]
            cells.append((5*i + 3*s, 7*i + s))
        den = 8 * 16**n
    else:
        assert design == "fresh"
        # Condition on m disagreements and then on j matches to X.
        for m in range(n+1):
            for j in range(m+1):
                w = comb(n, m) * comb(m, j) * 32**(n-m)
                cells.append((w * 19**j * 13**(m-j), w * 25**j * 7**(m-j)))
        den = 64**n
    assert sum(a for a, _ in cells) == sum(b for _, b in cells) == den
    return den, cells


def purchase(den, cells):
    """Fill the required mass of the keep decision in likelihood order."""
    left = 31 * den
    low = high = 0
    for a, b in sorted(cells, key=lambda row: F(row[1], row[0]), reverse=True):
        mass = 41*a + 31*b
        if left <= mass:
            keep = F(left, mass)
            risk = A * (low + keep*a) / den
            assert risk == B * (den - high - keep*b) / den
            return risk, F(b, a), keep
        left -= mass
        low += a
        high += b
    raise AssertionError("no boundary")


def fit_pair(den, cells, q):
    """Enclose each state's regret for the Bayes rule at q, rounding down."""
    scale = 2**80
    low = high = 0
    for a, b in cells:
        x = a*q.numerator
        y = b*(q.denominator - q.numerator)
        # t=x/(x+y). The squared miss in t is proportional to y² or x².
        z = (x+y)**2
        buy = 9 * (3*x+y)**2 > 40*z
        lcost = 72*y*y if buy else 41*z + 36*y*y
        hcost = 31*z + 72*x*x if buy else 36*x*x
        low += scale*a*lcost // (16*den*z)
        high += scale*b*hcost // (16*den*z)
    return F(low, scale), F(high, scale), F(len(cells), scale)


def fitted(den, cells):
    """Return a lower bound and a feasible mixture attaining the upper bound."""
    lower = F(0)
    lo, hi = F(0), F(1)
    plus, minus = fit_pair(den, cells, lo), fit_pair(den, cells, hi)
    for _ in range(48):
        q = (lo + hi)/2
        l, h, err = fit_pair(den, cells, q)
        lower = max(lower, q*l + (1-q)*h)
        if abs(l-h) <= err:
            return lower, max(l, h) + err, q, q, F(1)
        if l > h:
            lo, plus = q, (l, h, err)
        else:
            hi, minus = q, (l, h, err)
    dl = plus[0] - plus[1]
    dh = minus[1] - minus[0]
    assert dl > 0 and dh > 0
    w = dh / (dl + dh)
    upper = w*plus[0] + (1-w)*minus[0] + err
    assert upper == w*plus[1] + (1-w)*minus[1] + err
    return lower, upper, lo, hi, w


def target_control(den, cells):
    """Serve the audited world. Keep, predict the more likely world at even odds."""
    costs = [F(0), F(0)]
    for a, b in cells:
        # Invert the mixture to get state masses (same common denominator).
        i, s = F(3*b-a, 2), F(7*a-5*b, 2)
        for j, (p, mass) in enumerate(((F(5, 8), a), (F(7, 8), b))):
            t = p*i/mass
            assert t + (1-p)*s/mass == 1
            # Subtract the known-world irreducible error from both bills.
            one = 36 * (1 - max(t, 1-t)**2)
            add = 72*t*(1-t) + F(5, 2)
            guess = 72 * (1-t if i >= s else t)
            costs[j] += mass*(guess-min(one, add))/den
    assert min(costs) >= 0
    return max(costs)


def main():
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("design n purchase cutoff_H_over_L keep_at_cutoff fit_lower fit_upper "
                 "q_left q_right prob_left served_device_upper".split())
    for design in ("world", "one", "fresh"):
        previous = [F(10)]*3
        for n in (COUNTS if design != "world" else (None,)):
            den, cells = experiment(design, n)
            r, cut, keep = purchase(den, cells)
            fit = fitted(den, cells)
            lower, upper = fit[:2]
            assert 0 < r <= upper and 0 <= upper-lower <= F(1, 10**10)
            assert r <= previous[0] and lower <= previous[2]
            previous = r, lower, upper
            if design == "world":
                floor, full_floor = r, upper
            if design == "one":
                assert r > floor and lower > full_floor
            target = target_control(den, cells) if design != "fresh" else ""
            out.writerow((design, n, r, cut, keep, *fit, target))


if __name__ == "__main__":
    main()
