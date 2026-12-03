"""Sharp pass probabilities for a fresh 64-case test under three dependence assumptions."""

from fractions import Fraction
from math import comb, exp, log, log1p


def log_gain(k, n, delta):
    # All n rows have incumbent logit 0 and challenger logit delta.
    return delta*k - n*(log1p(exp(delta)) - log(2))


def pass_threshold(n, delta):
    return next(k for k in range(n+1) if log_gain(k, n, delta) >= log(10))


def check_count_law(distribution, n, cutoff, pairwise):
    def expectation(f):
        return sum(p*f(k) for k, p in distribution.items())

    assert expectation(lambda k: 1) == 1
    assert expectation(lambda k: Fraction(k, n)) == Fraction(1, 2)
    if pairwise:
        assert expectation(lambda k: Fraction(k*(k-1), n*(n-1))) == Fraction(1, 4)
    return expectation(lambda k: int(k >= cutoff))


if __name__ == "__main__":
    n = 64
    k0 = pass_threshold(n, 1)
    assert k0 == 42 and log_gain(41,n,1) < log(10) < log_gain(42,n,1)
    print("First passing count:", k0, "log gains at 41 and 42:", log_gain(41,n,1), log_gain(42,n,1))

    product_law = {k: Fraction(comb(n, k), 2**n) for k in range(n+1)}
    iid = check_count_law(product_law, n, k0, True)

    # Given K, choose a uniformly random subset of K success positions.
    pair_law = {30: Fraction(1, 2), 31: Fraction(4, 11), 42: Fraction(3, 22)}
    pair_pass = check_count_law(pair_law, n, k0, True)
    assert all(Fraction((k-30)*(k-31), 132) >= int(k >= k0) for k in range(n+1))
    assert pair_pass == sum(Fraction((k-30)*(k-31), 132)*p for k, p in product_law.items())

    marginal_law = {0: Fraction(5, 21), 42: Fraction(16, 21)}
    marginal_pass = check_count_law(marginal_law, n, k0, False)
    assert all(Fraction(k, k0) >= int(k >= k0) for k in range(n+1))
    assert marginal_pass == Fraction(n, 2*k0)
    print(f"IID: {float(iid):.10f}; pairwise-independent maximum: {pair_pass}; "
          f"calibrated-marginal maximum: {marginal_pass}")
