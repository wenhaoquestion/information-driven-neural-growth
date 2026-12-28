"""Standalone verification of the four-probe example. No import of check.py."""
import csv
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "results"
HALF = Q(1, 2)
A = Q(1, 4)
PRICE = Q(1, 1024)  # normalized by A^2


def select(file, n, price=None):
    with (ROOT / file).open(encoding="ascii") as f:
        row, = (r for r in csv.DictReader(f)
                if (r["d"], r["r"], r["m"], r["n"]) == ("1/2", "1", "8", str(n))
                and (price is None or Q(r["price"]) == price))
    return {k: Q(v) for k, v in row.items()}


def probability(bits, world):
    # r=1. Conditional on the initial sign, matching it has probability 3/4.
    n = len(bits)
    ones = sum(bits)
    if world == 0:
        return Q(1, 2**n)
    return Q(3**ones + 3**(n-ones), 2*4**n)


def service(world, coefficient):
    # X2 cancels on squaring. Compute the error against Z2 given Z1.
    return sum(probability((z1, z2), world) *
               (coefficient*(2*z1-1) - (2*z2-1))**2
               for z1, z2 in product((0, 1), repeat=2))


def run():
    for n in (3, 4):
        ratio = probability((1,)*n, 1) / probability((1,)*n, 0)
        assert ratio == select("thresholds.csv", n)["max_LR"]
        print("length", n, "ratio", ratio, "residual", ratio**2-2*ratio-1)
    gross = count = free = mass = Q(0)
    for bits in product((0, 1), repeat=4):
        k = next((j+1 for j in range(1, 4) if bits[j] != bits[0]), 4)
        prefix = bits[:k]
        alt = probability(prefix, 1)
        posterior = alt / (alt + probability(prefix, 0))
        buy = all(z == bits[0] for z in bits)
        for world in (0, 1):
            weight = HALF * probability(bits, world)
            error = service(world, posterior*A)
            gross += weight*(1-error-A*A/2)*buy
            free += weight*(1-error)
            count += weight*k
            mass += weight
    assert mass == 1
    normalized = gross/(A*A)
    critical = select("thresholds.csv", 4)
    assert normalized/4 == critical["fixed_price"]
    assert normalized/count == critical["adaptive_price"]
    result = select("policies.csv", 4, PRICE)
    assert normalized/4 < PRICE and result["fixed"] == 0
    assert count == result["adaptive_count"]
    assert normalized - PRICE*count == result["adaptive"] > 0
    assert free/(A*A) - PRICE*count == result["adaptive_free"]
    print("gross / a^2", normalized, "expected probes", count)
    print("fixed and sequential prices / a^2", normalized/4, normalized/count)
    print("net / a^2", result["adaptive"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    run()
