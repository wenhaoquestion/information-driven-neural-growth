"""Exact tests for one-bit functions. No floating point is used."""
from fractions import Fraction as F
from functools import lru_cache
from math import comb

# Log intervals in units of 1/Q. With z <= 1/3 the tail after J
# terms is at most 2 z^(2J+1) / (1 - z^2), less than one unit.
Q = 1 << 880
J = 281
assert 9*Q < 4*3**(2*J+1)


def ceildiv(a, b):
    return -(-a//b)


def series(a, b):
    # ln(a/b) = 2 atanh((a-b)/(a+b)).
    assert b <= a <= 2*b
    x, y = a-b, a+b
    if not x:
        return 0, 0
    lo, hi = Q*x//y, ceildiv(Q*x, y)
    x, y = x*x, y*y
    left = right = 0
    for j in range(J):
        left += 2*lo//(2*j+1)
        right += ceildiv(2*hi, 2*j+1)
        lo, hi = lo*x//y, ceildiv(hi*x, y)
    return left, right+1


LN2 = series(2, 1)
assert 3*series(7, 4)[1]+6*LN2[1] < 585*Q//100


@lru_cache(None)
def logint(a):
    b = a.bit_length()-1
    lo, hi = series(a, 1 << b)
    return lo+b*LN2[0], hi+b*LN2[1]


def divergence(a, b, z):
    # From Bernoulli(a/z) to Bernoulli(b/z). Units 1/(Q*z).
    if a == b:
        return 0, 0
    assert 0 < a < z and 0 < b < z
    lo = hi = 0
    for u, v in [(a, b), (z-a, z-b)]:
        assert v <= 343*u and u <= 343*v
        lo += u*(logint(u)[0]-logint(v)[1])
        hi += u*(logint(u)[1]-logint(v)[0])
    assert 0 < lo <= hi
    assert hi*a*(z-a) <= 5*Q*z*(a-b)**2
    return lo, hi


def six(lo, hi, z):
    r = round(F(lo*10**6, Q*z))
    assert r == round(F(hi*10**6, Q*z))
    return f"{r//10**6}.{r%10**6:06d}"


def gram(d):
    v = F(36, 7)
    row = sum(comb(3, k)*comb(d-3, 3-k)*((1+v)**k-1) for k in range(4))
    assert row == comb(d, 3)*(9*v/d+18*v**2/(d*(d-1))+6*v**3/(d*(d-1)*(d-2)))
    return row


def words(d):
    return [i for i in range(1 << d) if i.bit_count() == 3]


def law(d, i):
    return [7**(d-(i ^ y).bit_count()) for y in range(1 << d)]


def exhaustive():
    d = 4
    z = 8**d
    full = (1 << (1 << d))-1
    alts = words(d)
    laws = [law(d, i) for i in [0]+alts]
    assert all(sum(p) == z for p in laws)
    scores = [[343*(u-w)//w for u, w in zip(p, laws[0])] for p in laws[1:]]
    for v, p in zip(scores, laws[1:]):
        assert all(w*t == 343*(u-w) for w, u, t in zip(laws[0], p, v))
    for i, v in zip(alts, scores):
        row = []
        for j, u in zip(alts, scores):
            g = F(sum(w*a*b for w, a, b in zip(laws[0], v, u)), z*343**2)
            assert g == F(43, 7)**(i & j).bit_count()-1
            row.append(g)
        assert sum(row) == gram(d)

    # Walk all truth tables, changing one output at a time.
    prev = 0
    totals = [0]*len(laws)
    rank = {}
    best_chi = best_gap = -1
    for i in range(full+1):
        table = i ^ (i >> 1)
        if i:
            change = table ^ prev
            y = change.bit_length()-1
            sign = 1 if table & change else -1
            for j, p in enumerate(laws):
                totals[j] += sign*p[y]
        prev = table
        a, *bs = totals
        assert (a in (0, z)) == (table in (0, full))
        chi = F(sum((b-a)**2 for b in bs), a*(z-a)) if 0 < a < z else F(0)
        assert chi <= gram(d)
        if chi > best_chi:
            best_chi, top_chi = chi, []
        if chi == best_chi:
            top_chi.append(table)
        gap = sum(bs)-len(bs)*a
        if gap > best_gap:
            best_gap, top_gap = gap, []
        if gap == best_gap:
            top_gap.append(table)
        # Permuting alternatives or complementing output preserves KL.
        key = min((a, tuple(sorted(bs))), (z-a, tuple(sorted(z-b for b in bs))))
        if key not in rank:
            terms = [divergence(a, b, z) for b in bs]
            lo, hi = map(sum, zip(*terms))
            assert hi <= 5*Q*z*chi
            rank[key] = (lo, hi, [])
        rank[key][2].append(table)
    key = max(rank, key=lambda k: rank[k][0])
    lo, hi, tables = rank[key]
    assert sum(len(v[2]) for v in rank.values()) == full+1
    assert all(h < lo for k, (_, h, _) in rank.items() if k != key)
    print("All", full+1, "truth tables at d=4. Gram row", gram(d))
    print("Max KL", six(lo, hi, z), "counts", key, "tables", sorted(tables))
    print("Max chi squared", best_chi, "tables", sorted(top_chi))
    print("Max decision gap", F(best_gap, z*len(alts)), "tables", sorted(top_gap))
    return F(best_gap, z*len(alts)), sorted(top_gap)


def weight_laws(d):
    base = [comb(d, k)*7**(d-k) for k in range(d+1)]
    alt = [sum(comb(3, j)*7**j*comb(d-3, k-j)*7**(d-3-k+j)
               for j in range(4) if 0 <= k-j <= d-3) for k in range(d+1)]
    assert sum(base) == sum(alt) == 8**d
    assert all(alt[k+1]*base[k] > base[k+1]*alt[k] for k in range(d))
    return base, alt


def decide(d, result):
    z, n, size = 8**d, 1 << d, comb(d, 3)
    base, alt = weight_laws(d)
    threshold = next(k for k, (a, b) in enumerate(zip(base, alt)) if b > a)
    a, b = sum(base[threshold:]), sum(alt[threshold:])
    gap = F(b-a, z)
    if d == 4:
        assert result == (gap, [sum(1 << y for y in range(n) if y.bit_count() >= threshold)])

    # For each subset width the raw parity changes exactly when an odd
    # number of the three changed positions fall in the subset.
    parities = {}
    single = divergence(z//8, z*7//8, z)
    for w in range(1, d+1):
        hits = w*comb(d-w, 2)+comb(w, 3)
        bias = F(3, 4)**w
        parities[w] = bias*hits/size
        off = (z-(6**w)*(8**(d-w)))//2
        low, high = divergence(off, z-off, z)
        assert F(hits*(z-2*off)**2, off*(z-off)) <= gram(d)
        if w > 1:
            assert w*high < single[0]
        if d <= 8:
            mask = (1 << w)-1
            ys = [y for y in range(n) if (y & mask).bit_count() % 2]
            zero = law(d, 0)
            assert sum(zero[y] for y in ys) == off
            assert sum((i & mask).bit_count() % 2 for i in words(d)) == hits
    best = max(parities.values())
    widths = [k for k, v in parities.items() if v == best]
    assert gap >= best
    assert gap**2 <= gram(d)/size/4
    print("d", d, "alternatives", size, "Gram row", gram(d))
    print("  Boolean threshold", threshold, "base", F(a, z), "alt", F(b, z))
    print("  Boolean success", (1+gap)/2, "bill", 1+n*(1-gap))
    print("  Parity widths", widths, "success", (1+best)/2, "bill", 1+n*(1-best))
    print("  Success in millionths", round((1+gap)*500000), round((1+best)*500000))
    kl = {}
    tail_a = tail_b = 0
    for k in range(d+1, -1, -1):
        if k <= d:
            tail_a += base[k]
            tail_b += alt[k]
        if 0 < k <= d:
            assert F(size*(tail_a-tail_b)**2, tail_a*(z-tail_a)) <= gram(d)
        else:
            assert tail_a == tail_b
        lo, hi = divergence(tail_a, tail_b, z)
        assert (lo, hi) == divergence(z-tail_a, z-tail_b, z)
        kl[k] = (size*lo, size*hi)
    top = max(kl, key=lambda k: kl[k][0])
    assert all(kl[k][1] < kl[top][0] for k in kl if k != top)
    count = comb(d-1, 2)
    print("  KL sums singleton", six(count*single[0], count*single[1], z),
          "decision", six(*kl[threshold], z), "best threshold", top, six(*kl[top], z))
    print("  Rare endpoints. Nonzero", six(*kl[1], z), "all ones", six(*kl[d], z),
          "positive lower bounds", kl[1][0] > 0 and kl[d][0] > 0)
    if d == 8:
        # Directly test all 256 observations and 56 alternatives.
        rows = [law(d, i) for i in words(d)]
        p = law(d, 0)
        winners = [y for y in range(n) if sum(r[y] for r in rows) > size*p[y]]
        assert winners == [y for y in range(n) if y.bit_count() >= threshold]
        assert sum(p[y] for y in winners) == a
        assert all(sum(r[y] for y in winners) == b for r in rows)
        print("Public example", (1+gap)/2, (1+best)/2, widths, F(a, z), F(b, z),
              six(*kl[threshold], z))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    result = exhaustive()
    for depth in (4, 8, 16, 64, 256):
        decide(depth, result)
    print("All finite compression checks passed")
