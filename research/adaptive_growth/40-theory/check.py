"""Independent verification from raw signs. No import of the table builder."""
import csv
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import prod
from pathlib import Path

LOW, HIGH = F(5, 8), F(7, 8)
COPY, SWAP = F(1), F(0)
TRIPLES = list(product((-1, 1), repeat=3))
ROWS = {(r["design"], r["n"]): r for r in csv.DictReader(
    Path(__file__).with_name("results.csv").read_text().splitlines())}


def probability(t, p):
    x, z, y = t
    return (p * (7 if x == y else 1) + (1-p)*(7 if z == y else 1))/32


@cache
def bill(p, u, buy):
    def predict(x, z):
        if buy:
            return F(3, 4)*(u*x + (1-u)*z)
        return F(3, 4)*(u*x if u >= F(1, 2) else (1-u)*z)
    error = sum(probability(t, p) * (t[2] - predict(*t[:2]))**2 for t in TRIPLES)
    return 64*error + buy*(F(1, 2) + 64*F(1, 32))


@cache
def best(p):
    return min(bill(p, p, False), bill(p, p, True))


A = bill(LOW, LOW, False) - best(LOW)
B = bill(HIGH, HIGH, True) - best(HIGH)
assert (A, B) == (F(41, 16), F(31, 16))


def samples(mode, n):
    if mode == "world":
        yield LOW, HIGH, COPY
        yield 1-LOW, 1-HIGH, SWAP
        return
    for seq in product(TRIPLES, repeat=n):
        def joint(p):
            return prod((probability(t, p) for t in seq), start=F(1))
        if mode == "fresh":
            yield joint(LOW), joint(HIGH), None
        else:
            i, s = joint(COPY), joint(SWAP)
            yield LOW*i+(1-LOW)*s, HIGH*i+(1-HIGH)*s, i


@cache
def local(a, b, q):
    u = (q*a*LOW + (1-q)*b*HIGH)/(q*a + (1-q)*b)
    buy = bill(u, u, True) < bill(u, u, False)
    return a*(bill(LOW, u, buy)-best(LOW)), b*(bill(HIGH, u, buy)-best(HIGH))


def verify(mode, n):
    row = ROWS[mode, str(n)]
    data = list(samples(mode, n))
    assert sum(a for a, _, _ in data) == sum(b for _, b, _ in data) == 1
    # Dual at every possible kink, independently of likelihood ordering.
    knots = {B*b/(A*a+B*b) for a, b, _ in data}
    dual = max(sum(min(q*a*A, (1-q)*b*B) for a, b, _ in data) for q in knots)
    assert dual == F(row["purchase"])
    cut, split = F(row["cutoff_H_over_L"]), F(row["keep_at_cutoff"])
    losses = [F(0), F(0)]
    target = [F(0), F(0)]
    for a, b, i in data:
        keep = split if b == cut*a else int(b > cut*a)
        losses[0] += a*keep*A
        losses[1] += b*(1-keep)*B
        if i is not None:
            for j, (p, mass) in enumerate(((LOW, a), (HIGH, b))):
                t = p*i/mass
                # Decide from i versus s. Recover s from a = LOW*i + (1-LOW)*s.
                s = (a-LOW*i)/(1-LOW)
                guess = COPY if i >= s else SWAP
                target[j] += mass*(bill(t, guess, False)-best(t))
    assert losses == [dual, dual]
    if mode != "fresh":
        assert max(target) == F(row["served_device_upper"])

    def pair(q):
        terms = [local(a, b, q) for a, b, _ in data]
        return tuple(map(sum, zip(*terms)))

    w = F(row["prob_left"])
    q0, q1 = F(row["q_left"]), F(row["q_right"])
    assert 0 <= w <= 1 and 0 <= q0 <= q1 <= 1
    x, y = pair(q0), pair(q1)
    upper = max(w*l+(1-w)*r for l, r in zip(x, y))
    lower = max(q*l+(1-q)*h for q, (l, h) in ((q0, x), (q1, y)))
    assert F(row["fit_lower"]) <= lower <= upper <= F(row["fit_upper"])
    print(mode, n, len(data), "transcripts, purchase", dual, "fit %.10f" % lower)


if __name__ == "__main__":
    assert len(ROWS) == 25
    verify("world", "")
    for design in ("one", "fresh"):
        for size in range(5):
            verify(design, size)
    floor = ROWS["world", ""]
    assert F(floor["purchase"]) == F(6355, 6752)
    assert F(floor["keep_at_cutoff"]) == F(124, 211)
    fresh = [ROWS["fresh", str(n)] for n in range(5)]
    assert F(fresh[2]["purchase"]) < F(floor["purchase"]) < F(fresh[1]["purchase"])
    assert F(fresh[4]["fit_upper"]) < F(floor["fit_lower"])
    assert F(floor["fit_upper"]) < F(fresh[3]["fit_lower"])
    print("First strict improvements over one disclosed world at 2 and 4 audits.")
