"""Four replies. Check polynomials on closed intervals using rational arithmetic."""
from fractions import Fraction as Q
from math import comb

poly = list(map(Q, ("1.00025", "-.03751", "1.93499", "-8.576405", "5.69955")))


def bernstein(coeffs, left, right):
    n = len(coeffs)-1
    power = [sum(coeffs[i]*comb(i, j)*left**(i-j) for i in range(j, n+1))
             * (right-left)**j for j in range(n+1)]
    return [sum(power[j]*Q(comb(k, j), comb(n, j)) for j in range(k+1))
            for k in range(n+1)]


def ranges(parts):
    lo, hi, slope = [], [], []
    for i in range(parts):
        a, b = Q(i, 4*parts), Q(i+1, 4*parts)
        lo.extend(bernstein(poly, a, b))
        hi.extend(bernstein(poly, 1-b, 1-a))
        slope.extend(bernstein([poly[0]-Q(".9"), poly[1]+Q(".9"), *poly[2:]], 1-b, 1-a))
    return min(lo), max(lo), min(hi), max(slope)


if __name__ == "__main__":
    a, b, c, d = ranges(64)
    assert a > Q("1.00005") and b < Q("1.01245")
    assert c > Q(".00002") and d == Q(".020875")
    # Cubic envelope for the pair-specific test. Divide by u first.
    # (1-4u/3)^2 (1+3u) >= 1-u, (1-u)^2 (1+3u) <= 1+u
    assert min(bernstein([Q(4, 3), -Q(56, 9), Q(16, 3)], Q(0), Q(1, 4))) >= 0
    assert min(bernstein([Q(5), Q(-3)], Q(0), Q(1, 4))) >= 0
    w = bernstein(poly, Q(0), Q(1))
    assert all(abs(Q("7.9895")-128*v) < 160 for v in w+[0])
    assert 7*Q("1.013")+8*Q(".021")+Q(".8")*Q(".9") == Q("7.979")
    print("Bernstein bounds on 64 pieces per interval:", a, b, c, d)
    print("Four reply scores for counts 0..4:", *w)
    print("Endpoint gap in units of 1/128:", 8-Q("7.979"))

    # Stress check at the two saved pairs, followed by a floating grid.
    from math import sqrt
    import csv
    from pathlib import Path
    with Path(__file__).with_name("endpoints.csv").open() as f:
        by = list(csv.DictReader(f))
    for law in ("two", "paid"):
        for r in (0, 1):
            observed = Q(0)
            for row in by:
                if row["law"] != law or int(row["r"]) != r:
                    continue
                if int(row["d1"])*int(row["d2"]) != -1:
                    continue
                u = Q(row["error"])
                change = any(row["c"+j] != row["d"+j] for j in ("1", "2"))
                p = 1-u if change else u
                observed += 128*Q(row["probability"])*sum(
                    comb(4, j)*p**j*(1-p)**(4-j)*w[j] for j in range(5))
            assert 8-9*r <= observed <= Q("1.013")*(16-9*r)+Q(".888")

    # Across the full x range test both ends of the score envelope, which
    # also dominate histories assigning mistakes to zero products.
    L = (1-sqrt(10)/6)*25/24
    m, n, P, A, D = .96, .75, 25/128, 3321/400, 62443/6400
    psi = lambda y: 2.5-9*(1-y)**2
    T = 18*m*(1-m*L)
    w0 = (D-2*A*L)/(P*T)
    assert .886 < w0 < .887
    for eps in (.0001, .02):
        for i in range(1001):
            x = i/1000
            slack = D*x-A*x*x-P*max(0, psi(m*x))-.5*max(0, psi(n*x))
            for avg in (8-9*x, 1.013*(16-9*x)+.888):
                h = 7.9895-avg
                t = min(.0005, eps/5)
                gain = P*T*t*(x-L)*h
                assert gain >= -eps and slack+gain > .004*t
                t = min(1.e-8, eps/100)
                gain = 9*n*n*(2*t*(x-L)*h-25600*t*t)
                assert gain >= -eps and slack+gain > .02*t
    print("Free controls pass both envelope ends on 1001 grid points at two allowances.")
