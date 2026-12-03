"""Numerically evaluate the finite-horizon certificate using the standard library."""
import math


def main():
    j, b, m, n = 16, 4, 64, 4096
    p = 1 / (1 + math.exp(-2))
    entropy = -p * math.log(p) - (1 - p) * math.log1p(-p)
    info = math.log(2) - entropy

    def tail_bound(multiplier):
        terms = []
        for matches in range(m + 1):
            prob = math.comb(m, matches) * p**matches * (1-p)**(m-matches)
            log_ratio = matches * math.log(2*p) + (m-matches) * math.log(2*(1-p))
            terms.append(prob * min(1, multiplier * math.exp(-log_ratio)))
        return math.fsum(terms)

    miss = tail_bound(10 * 25)
    eviction = tail_bound(25 / 10)
    first_test_end = (j + 1) * m
    reviews = n // m
    occupancy = ((1-b/j) * (n-first_test_end)
                 * max(0, 1-miss-reviews*eviction))
    segments = 1 + (n-1) // m
    adaptive_upper = (n*math.log(2) - occupancy*info + math.log(25) + math.log(5)
                      + segments * math.log(2*(b-1)))
    fixed_lower = n * (math.log(2) - b/j * info)

    missed_visits = sum(max(0, 1 - (b-1 + (t-1)//m)/j) for t in range(1, n+1))
    warm_per_side = 128
    kernels = [math.cosh(g/2)**(-warm_per_side) for g in range(-2, 3)]
    side_mass = kernels[0] / sum(kernels)
    full_price = math.log(2*j) - 2 * math.log(side_mass)
    excess_floor = missed_visits*info - full_price
    print(f"Admission miss bound          {miss:.9f}")
    print(f"First eviction per block      {eviction:.9f}")
    print(f"Comparator useful visits >=   {occupancy:.6f}")
    print(f"E[adaptive loss] <=           {adaptive_upper:.6f}")
    print(f"E[fixed subset loss] >=       {fixed_lower:.6f}")
    print(f"E[adaptive - fixed] <=        {adaptive_upper-fixed_lower:.6f}")
    print(f"Before discovery, misses >=   {missed_visits:.0f}")
    print(f"Full true-component price     {full_price:.6f}")
    print(f"E[adaptive - full] >=         {excess_floor:.6f}")
    print(f"E[adaptive - full]/N >=       {excess_floor/n:.9f}")
    assert adaptive_upper - fixed_lower < -249 and excess_floor/n > 0.001


if __name__ == "__main__":
    main()
