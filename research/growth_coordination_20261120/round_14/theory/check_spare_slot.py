"""Conditional finite-window nuisance ranking with exact binomial multiplicities."""

from decimal import Decimal as D, getcontext
from fractions import Fraction
from itertools import combinations, product
from math import comb, prod
from pathlib import Path
import sys

import numpy as np


sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"round_13/theory"))
from check_gate import growth_power


getcontext().prec = 60
GRID = 10**12
N = 256
DSTEP = D(".5")
HALF_RANK_BUFFER = D("1e-8")  # larger than one full 10-decimal rank unit


def psi(t):
    return (1+t.exp()).ln()


def coefficients(eta, y):
    up, down = psi(eta+DSTEP), psi(eta-DSTEP)
    return (up+down)/2-psi(eta), DSTEP*y-(up-down)/2


def algebra_and_character_checks():
    rows = np.array(list(product((-1, 1), repeat=12)), dtype=int)
    vertices = [i for i in range(12) if i != 4]
    edges = [e for e in combinations(vertices, 2) if e != (1, 2)]
    assert len(edges) == 54
    for warm, target in product((-1, 1), repeat=2):
        z = rows[(rows[:, 0] == warm) & (-rows[:, 3]*rows[:, 4] == target)]
        stars = z[:, :1]*z[:, vertices[1:]]
        assert len(np.unique(stars, axis=0)) == len(stars) == 1024
        i, j = np.array(edges).T
        words = z[:, i]*z[:, j]
        assert np.all(words.sum(axis=0) == 0)
        np.testing.assert_array_equal(words.T @ words, 1024*np.eye(54, dtype=int))
    for eta, y, w in product(map(D, ("-2.05","-.05",".75","1.25")), (0, 1), (-1, 1)):
        k, a = coefficients(eta, y)
        gain = psi(eta)-psi(eta+DSTEP*w)+DSTEP*w*y
        assert abs(gain-(-k+w*a)) < D("1e-57")


def balanced_panel():
    # Each of eight logits has 32 rows. Positive/negative counterpart strata
    # have complementary counts, so absolute Rademacher weights occur in pairs.
    groups = []
    curvature = D(0)
    for eta in map(D, (".05",".75","1.25","2.05")):
        major = int((32/(1+(-eta).exp())).to_integral_value())
        k, a1 = coefficients(eta, 1)
        _, a0 = coefficients(eta, 0)
        curvature += 64*k
        for weight, count in ((abs(a1), 2*major), (abs(a0), 2*(32-major))):
            g = int((GRID*weight).to_integral_value())
            assert abs(D(g)/GRID-weight) < 1/D(GRID)
            groups.append((g, count))
    assert sum(m for _, m in groups) == N
    return groups, curvature


def half_distribution(groups):
    values = np.array([0], dtype=np.int64)
    counts = np.array([1], dtype=object)
    for weight, n in groups:
        k = np.arange(n+1)
        values = (values[:, None]+weight*(2*k-n)).ravel()
        coefficient = np.array([comb(n, j) for j in range(n+1)], dtype=object)
        counts = (counts[:, None]*coefficient).ravel()
    return values, counts


def survivor_counter(groups):
    """Count right-half sums by binary search with an exact integer prefix sum."""
    indices = range(len(groups))
    def size(ids):
        return prod(groups[i][1]+1 for i in ids)
    left_ids = min(combinations(indices, 4), key=lambda ids: max(size(ids), size(set(indices)-set(ids))))
    left, mass = half_distribution([groups[i] for i in left_ids])
    right, other_mass = half_distribution([groups[i] for i in indices if i not in left_ids])
    order = np.argsort(right)
    right = right[order]
    prefix = np.r_[np.array([0], dtype=object), np.cumsum(other_mass[order], dtype=object)]
    assert sum(mass)*prefix[-1] == 2**N
    def above(threshold):
        skip = np.searchsorted(right, threshold-left, side="right")
        return sum(mass*(prefix[-1]-prefix[skip]))
    return above


def fourth_moment_upper(q):
    # K_11 minus the (1,2) edge: 9 triangles and 9*8 four-cycles use it.
    m = comb(11,2)-1
    triangles = comb(11,3)-9
    cycles = 3*comb(11,4)-9*8
    with_triangle = triangles*(m-3)
    assert (m, triangles, cycles) == (54, 156, 918)
    major = lambda n: Fraction((n-4)*(n-5)*(n-8)*(n-9), 4*5*8*9)
    coeff = [sum((-1)**(k-i)*comb(k,i)*major(i) for i in range(k+1)) for k in range(5)]
    for n in range(m+1):
        assert sum(c*comb(n,k) for k,c in enumerate(coeff)) == major(n) >= int(n == 0)
    upper = []
    for triangle_joint in (0, q**2):
        for cycle_joint in (0, q**3):
            choose3 = (comb(m,3)-triangles)*q**3+triangles*triangle_joint
            choose4 = ((comb(m,4)-with_triangle-cycles)*q**4
                       + with_triangle*q*triangle_joint + cycles*cycle_joint)
            moments = (1, m*q, comb(m,2)*q*q, choose3, choose4)
            upper.append(sum(c*t for c,t in zip(coeff, moments)))
    return max(upper)


def bound():
    groups, curvature = balanced_panel()
    above = survivor_counter(groups)
    # Rounding all weights to the integer grid changes the signed sum by <N
    # grid units. One extra unit covers final threshold conversion.
    lower_cut = int(curvature*GRID)-N-1
    upper_cut = int((curvature+HALF_RANK_BUFFER)*GRID)+N+1
    numerator = 2*above(upper_cut)
    assert numerator == 2*above(lower_cut)
    exact = Fraction(numerator, 2**N)
    qlo = qhi = D(numerator)/D(2**N)
    ten_lo, ten_hi = (1-qhi)**10, (1-qlo)**10
    # On 54 pairwise independent edges, the integer-polynomial majorant
    # bounds no successes using only the first two factorial moments.
    m = 54
    upper_and_j = []
    for j in range(1, m+1):
        def majorant(q):
            return 1-2*m*q/(j+1)+m*(m-1)*q*q/(j*(j+1))
        upper_and_j.append((max(majorant(qlo),majorant(qhi)),j))
    upper, j = min(upper_and_j)
    print(f"Conditional curvature {curvature:.12f}; selected half-offset edges {m}")
    print(f"Single-edge two-sided win probability [{qlo:.12f}, {qhi:.12f}]")
    print(f"Survive ten independent comparisons [{ten_lo:.12f}, {ten_hi:.12f}]")
    print(f"Survive 54 pairwise independent comparisons <= {upper:.12f}, j={j}")
    quartic = fourth_moment_upper(exact)
    print(f"Survive 54 comparisons using cycles <= {float(quartic):.12f}")
    assert upper < D(".17") and ten_hi < D(".42") and quartic < Fraction(628,10000)


def fresh_atoms(d, flip):
    # A match contributes zero. At a mismatch, the direction of the swap
    # is an independent fair sign. Fold eta and -eta by complementing Y.
    mismatch = D(1) if flip else D(".5")
    atoms = [] if flip else [(0., .5)]
    for eta in map(D, (".05",".75","1.25","2.05")):
        q = 1/(1+(-eta).exp())
        for y, prob in ((1,q), (0,1-q)):
            gain = 2*d*y-psi(eta+d)+psi(eta-d)
            for sign in (-1,1):
                atoms.append((float(sign*gain), float(mismatch*prob/8)))
    return atoms


def fresh_cube_check(d):
    cube = np.array(list(product((-1,1), repeat=12)), dtype=int)
    z = np.tile(cube, (2,1))
    eta = np.repeat((-.4,.4), len(cube))+.65*z[:,0]-z[:,3]*z[:,4]
    truth = 1/(1+np.exp(-eta))
    # Disjoint, shared endpoint without triangle, triangle in both orientations,
    # and a sign flip. Include an edge containing the warm main-effect coordinate.
    examples = (((1,2),(5,6),1), ((0,1),(0,2),-1), ((3,5),(4,5),1),
                ((3,5),(4,5),-1), ((1,2),(1,2),-1))
    for old, new, sign in examples:
        incumbent = eta+float(d)*z[:,old[0]]*z[:,old[1]]
        nominee = eta+float(d)*sign*z[:,new[0]]*z[:,new[1]]
        observed = {}
        for y, mass in ((1,truth), (0,1-truth)):
            gain = np.logaddexp(0., (1-2*y)*incumbent)-np.logaddexp(0., (1-2*y)*nominee)
            for g in np.unique(np.round(gain, 11)):
                key = float(g)
                observed[key] = observed.get(key,0.)+mass[np.round(gain,11) == g].sum()/len(z)
        expected = {}
        for g, p in fresh_atoms(d, old == new):
            key = round(g,11)
            expected[key] = expected.get(key,0.)+p
        assert expected.keys() == observed.keys()
        assert max(abs(p-observed[k]) for k,p in expected.items()) < 1e-13


def fresh_swap_bounds():
    for d, grid in ((D(".5"),11842), (D("1"),15454)):
        fresh_cube_check(d)
        for flip in (False, True):
            atoms = fresh_atoms(d, flip)
            assert abs(sum(g*p for g,p in atoms)) < 1e-15
            assert abs(sum(p for _,p in atoms)-1) < 1e-14
            lo, hi = growth_power(atoms, grid, rows=64)
            assert hi-lo < .0001
            print(f"Fresh 64-row pass d={d}, same-pair flip={flip}: [{lo:.9f}, {hi:.9f}]")


if __name__ == "__main__":
    algebra_and_character_checks()
    bound()
    fresh_swap_bounds()
