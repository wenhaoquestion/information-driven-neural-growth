"""Exact certificate for protected use of a linked record, printed as CSV."""
import csv
import sys
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "101-theory"))
from field import Root, root  # arithmetic in Q(sqrt(10)) from the released study


def certificate():
    m, n = Q(24, 25), Q(3, 4)
    P = Q(25, 128)
    A = 18*(P*m*m+n*n/2)

    def excess_single(y):
        return Q(5, 2)-9*(1-y)**2

    def g(r):
        return (A*r*r+P*max(0, excess_single(m*r))
                + Q(1, 2)*max(0, excess_single(n*r)))

    D = g(Q(1))
    L = (1-Root(0, Q(1, 6)))/m
    B = P*18*m*(1-m*L)
    w = (D-2*A*L)/B
    c = D*L-g(L)
    assert excess_single(m*L) == 0 and excess_single(n*L) < 0
    assert D == Q(62443, 6400) and 0 < L < Q(1, 2) < w < 1

    # The linked vote product has absolute slope 9/128 on each extreme.
    # Set the conditional decline means to 0, z and 1 in increasing order.
    d = Q(9, 128)
    z = (w-Q(1, 8)-d*L)*Q(4, 3)
    assert 0 < z < 1
    assert Q(3, 4)*z+Q(1, 8)+d*L == w
    G = B*d
    assert D > 2*G*L and A > 2*G > 0  # worst population, then worst retention
    gain = G*L**2
    optimum = c-gain
    assert 0 < optimum < c
    assert optimum > c-G*(1-L)**2
    for r in (0, L, L*m/n, 1):
        gap = g(r)+c-D*r-G*(r-L)**2
        assert 0 <= gap <= optimum and (gap == 0) == (r == L)
    assert w.b/L.b > d  # impossible contact for a rational response kernel

    # Vary the neutral coin by up to eps using the first historical
    # vote and current orientation. The full perturbation is safe, but
    # loses minimax optimality at full retention. Half retains both.
    eps = Q(1, 100)
    assert 0 < z-eps < z+eps < 1
    penalty = B*eps*Q(3, 16)*(1-L*m*m)/m
    split = Q(3, 4)
    assert L < split and 0 < penalty < min(D*(1-split), G*(split-L)**2)
    # For fixed imbalance the objective is convex in retention.
    # At r=0 the fair mix remains worst. At r=1 check q=1.
    assert D-2*G*L-penalty > 0
    slack = G*(1-2*L)
    cutoff = eps*slack/penalty
    assert eps/2 < cutoff < eps
    assert optimum > c-G*(1-L)**2+penalty/2
    assert optimum < c-G*(1-L)**2+penalty
    witness = (L-Q(1, 4))*Q(4, 3)  # q = 3/4
    assert 0 < witness < 1 and witness+(1-witness)/4 == L

    # A small upward perturbation on all neutral records still ties at
    # contact but violates protection on its left at the fair population.
    bad_r = L-Q(1, 100)
    bad_gain = B*(bad_r-L)*(d*(bad_r-L)+Q(3, 4)*eps)
    assert 0 < bad_r < L and bad_gain < 0
    return dict(contact=L, baseline_decline=w, baseline=c, switch_two=L*m/n,
                tie_slope=B, max_test_slope=d, neutral_decline=z,
                gain_coefficient=G, gain_zero=gain, gain_one=G*(1-L)**2,
                gain_half=G*(Q(1, 2)-L)**2, protected=optimum,
                rational_required_slope=w.b/L.b, penalty_coefficient=penalty,
                witness_retention=witness, witness_harm=penalty/4,
                perturbed_retention=bad_r, perturbed_harm=-bad_gain,
                asymmetric_cutoff=cutoff, optimal_witness_harm=penalty/8,
                full_penalty_excess=penalty-slack)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    output = csv.writer(sys.stdout, lineterminator="\n")
    output.writerow(("quantity", "constant", "sqrt10", "lower", "upper"))
    for name, value in certificate().items():
        v = root(value)
        output.writerow((name, v.a, v.b, *v.bounds()))
