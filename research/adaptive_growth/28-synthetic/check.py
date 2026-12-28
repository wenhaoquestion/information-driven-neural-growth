"""Independent count, raw-history replay, boundary checks and byte comparison."""

from fractions import Fraction as Q
from io import StringIO
from itertools import product
from math import comb, prod

import policy
import score

HALF = Q(1, 2)
PRICE = Q(1, 32)
FEE = Q(1, 2)
T = 64


def count_curve(rho):
    """Enumerate how many triples favor each world, in any order.

    Count the positions where signs differ, then the X wins among them.
    No transitions, issued coefficients or posterior code from the scorer.
    """
    a, m = rho.numerator, rho.denominator
    plus, minus, neutral = m + a, m - a, 2 * m
    one, both, skip, paid = [], [], [], []
    for n in range(T):
        weights = [0] * (2 * n + 1)
        for k in range(n + 1):
            base = comb(n, k) * neutral ** (n - k)
            for wins in range(k + 1):
                weights[n + 2 * wins - k] += base * comb(k, wins) * plus**wins * minus**(k - wins)
        assert sum(weights) == (4 * m) ** n
        first = second = optional = uses = Q(0)
        for i, j in zip(weights, reversed(weights)):
            if not i + j:
                continue
            mass = Q(i + j, 2 * (4 * m) ** n)
            top = Q(max(i, j), i + j)
            u = 1 - (rho * top) ** 2
            v = u - (rho * (1 - top)) ** 2
            first += mass * u
            second += mass * v
            optional += mass * min(u, v + PRICE)
            uses += mass * (u > v + PRICE)
        one.append(first)
        both.append(second)
        skip.append(optional)
        paid.append(uses)
    return one, both, skip, paid


def ceiling(horizon, b, prior):
    """Sharp for a symmetric prior. The last batch may be short."""
    end = horizon - horizon % b
    scale = Q(b, 1 - Q(1, 2**b))
    return prior * (1 - prior) * (scale * (1 - Q(1, 2**end)) + Q(horizon - end, 2**end))


def check_variance():
    # Check the one-disagreement inequality directly from Bayes' rule.
    for p, rho in product((Q(i, 8) for i in range(9)), (Q(0), HALF, Q(3, 4), Q(1))):
        variance = Q(0)
        for sign in (-1, 1):
            joint = p * (1 + sign * rho) / 2
            chance = joint + (1 - p) * (1 - sign * rho) / 2
            if chance:
                variance += chance * (joint / chance - p) ** 2
        assert variance >= (rho * min(p, 1 - p)) ** 2
        if 0 < p < 1:
            assert variance == 4 * (rho * p * (1 - p))**2 / (1 - (rho * (2*p - 1))**2)
    # With perfect copying, exactly the requests before a released disagreement benefit.
    for t in range(1, T + 1):
        for b in range(1, t + 1):
            assert ceiling(t, b, HALF) == sum(Q(1, 4 * 2**(i - i % b)) for i in range(t))


def check_grid(rows):
    assert len(rows) == (4 * T + 2) * 3
    assert len({(r["rho"], r["prior"], r["b"], r["world"]) for r in rows}) == len(rows)
    for rho, crossing in [(Q(0), None), (HALF, 40), (Q(3, 4), 18), (Q(1), 10)]:
        curves = count_curve(rho)
        means = [r for r in rows if (r["rho"], r["prior"], r["world"]) ==
                 (str(rho), "1/2", "mean")]
        assert [r["b"] for r in means] == list(range(1, T + 1))
        for r in means:
            b = r["b"]
            # Index each request by its last complete release, including a short last batch.
            first, second, optional, uses = [sum(c[t - t % b] for t in range(T)) for c in curves]
            assert r["one_error"] == first and r["add_error"] == second
            assert r["skip_bill"] == optional and r["skip_reads"] == T + uses
            assert r["skip_fee_bill"] == optional + FEE
            assert r["updates"] == len({t // b for t in range(T)}) - 1
            assert r["break_even_fee"] == first - second - T * PRICE
            assert r["one_minus_add"] == first - second - T * PRICE - FEE
            assert 0 <= first - second <= ceiling(T, b, HALF) <= b * HALF
            assert (first - second == ceiling(T, b, HALF)) == (rho == 1)
            assert r["result"] == ("buy" if crossing and b >= crossing else "keep")
            assert (r["add_minus_skip_fee"] == 0) == (rho > 0 and b == T)
            if rho == 1:
                assert first - second == sum(Q(1, 4 * 2**(t - t % b)) for t in range(T))
    alt = {r["prior"]: r["one_minus_add"] for r in rows
           if r["prior"] != "1/2" and r["world"] == "mean"}
    assert alt == {"5/8": Q(41, 16), "7/8": Q(-31, 16)}


def raw_costs(rho, batch, world, horizon):
    """Exhaust raw histories without reducing the released triples to a count."""
    def probability(triple, w):
        x, z, y = triple
        return (1 + rho * y * (x if w == "I" else z)) / 8

    sums = {arm: [Q(0), Q(0)] for arm in ("One", "Add", "Skip", "SkipFee")}
    mass = Q(0)
    triples = list(product((-1, 1), repeat=3))
    for path in product(triples, repeat=horizon):
        weight = prod(probability(triple, world) for triple in path)
        if not weight:
            continue
        mass += weight
        for t, (x, z, y) in enumerate(path):
            released = path[:t - t % batch]
            i, s = [prod((probability(v, w) for v in released), start=Q(1)) for w in ("I", "S")]
            p = i / (i + s)
            single = rho * (x * p if i >= s else z * (1 - p))
            dual = rho * (x * p + z * (1 - p))
            take = rho**2 * min(i, s)**2 > PRICE * (i + s)**2
            for arm in sums:
                both = arm == "Add" or (arm.startswith("Skip") and take)
                sums[arm][0] += weight * (y - (dual if both else single)) ** 2
                sums[arm][1] += weight * both
    assert mass == 1
    return sums


def check_book(table):
    assert len(table) == 510
    for (rho, pi, d), decisions in table.items():
        p = policy.posterior(rho, pi, d)
        one = decisions["One"]
        assert list(one) == (["X"] if p >= HALF else ["Z"])
        assert set(decisions["Add"]) == {"X", "Z"}
        assert decisions["Skip"] == decisions["SkipFee"]
        assert policy.decisions(rho, p, (rho * min(p, 1 - p))**2)["Skip"] == one
        for weights in decisions.values():
            assert sum(abs(w) for w in weights.values()) <= 1
            for x, z in product((-1, 1), repeat=2):
                assert sum(w * {"X": x, "Z": z}[k] for k, w in weights.items()) == (
                    rho * (p * x * ("X" in weights) + (1 - p) * z * ("Z" in weights)))
    for rho, world in product((Q(0), HALF, Q(3, 4), Q(1)), ("I", "S")):
        curve = score.profile(table, rho, HALF, world, 3)
        for b in (1, 2, 3):
            assert raw_costs(rho, b, world, 3) == score.deployment(curve, b, 3)


def check_clock_example():
    # Start at (+1,-1), second row of the matrices in score.PAIRS order.
    copy, swap = (score.transition(Q(3, 4), s) for s in (False, True))
    assert copy[1] == [Q(x, 64) for x in (7, 49, 1, 7)]
    assert swap[1] == [Q(x, 64) for x in (7, 1, 49, 7)]
    assert score.square(copy) == score.square(swap)
    assert score.square(copy)[1] == [Q(x, 1024) for x in (175, 625, 49, 175)]


def main():
    table = score.verified()
    rows = list(score.grid(table))
    check_clock_example()
    check_book(table)
    check_grid(rows)
    check_variance()
    out = StringIO()
    score.write(rows, out)
    assert out.getvalue().encode("ascii") == (policy.ROOT / "grid.csv").read_bytes()
    print("PASS: decision seal, 510 summaries, 24 raw-history checks, 256 batch comparisons,")
    print("two alternate priors, all crossings and ties, 2,080 ceiling checks and 774 ledger rows.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
