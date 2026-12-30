"""Implement the refined allocation. read(j) returns True for a paid positive clue."""
from fractions import Fraction as F
from itertools import product

from law import C, FEE, ROWS, extra, one
from refined import optional


def posterior(i, answer):
    if answer is None:
        return F(i, 100)
    a = 18 if answer else 7
    return F(a*i, a*i+(25-a)*(100-i))


def allocate(scores, k, read):
    """Integer percentages, number of spares, causal callback. Return counts/signs."""
    assert all(1 <= i <= 99 for i in scores) and 0 <= k <= len(scores)
    rows = [ROWS[min(i, 100-i)-1] for i in scores]
    prob = [F(i, 100) for i in scores]
    available, pending = [], []
    for j, r in enumerate(rows):
        if optional(r):
            pending.append(j)
        else:
            if not r.fee:
                prob[j] = posterior(scores[j], read(j))
            available.append(extra(prob[j]))
    for j in sorted(pending, key=lambda j: (-rows[j].high, j)):
        if sum(x >= rows[j].high for x in available) >= k:
            break
        prob[j] = posterior(scores[j], read(j))
        available.append(extra(prob[j]))
    ordered = sorted(range(len(scores)), key=lambda j: (-extra(prob[j]), j))
    twins = set(ordered[:k])
    return [(2, None) if j in twins else (1, 1 if p >= F(1, 2) else -1)
            for j, p in enumerate(prob)]


def check_case(scores, k):
    """Integrate the actual stopping decisions over every potential answer string."""
    rows = [ROWS[min(i, 100-i)-1] for i in scores]
    direct = predicted = reads = F(0)
    for bits in product((True, False), repeat=len(scores)):
        z = []
        mass = F(1)
        for i, r, bit in zip(scores, rows, bits):
            surprise = bit == (i <= 50)
            mass *= r.t if surprise else 1-r.t
            if optional(r):
                z.append(r.high if surprise else r.l)
            elif r.fee:
                z.append(r.x)
            else:
                z.append(r.h if surprise else r.l)
        bought = set()

        def read(j):
            assert j not in bought
            bought.add(j)
            return bits[j]

        deployed = allocate(scores, k, read)
        assert sum(count-1 for count, _ in deployed) == k
        observed = k*C+len(bought)*FEE
        for j, (count, sign) in enumerate(deployed):
            p = posterior(scores[j], bits[j] if j in bought else None)
            assert count == 2 or sign == (1 if p >= F(1, 2) else -1)
            observed += one(p)-(count-1)*extra(p)
        direct += mass*observed
        predicted += mass*(sum(r.base for r in rows)+k*C-sum(sorted(z, reverse=True)[:k]))
        reads += mass*len(bought)
    assert direct == predicted
    return direct, reads


if __name__ == '__main__':
    cases = [(28, 28), (20, 76, 50), (28, 39, 72, 1), (24, 25, 38, 39, 69),
             (10, 11, 70, 69, 50, 6), (31, 7, 45, 16, 83, 17, 24)]
    tests = 0
    for case in cases:
        for k in range(len(case)+1):
            check_case(case, k)
            tests += 1
    print(f'Actual acquisition and assignment agree with the formula in {tests} cases.')
    bill, buys = check_case((28, 28), 1)
    print(f'Equal 28% priors, one spare, refined policy {float(bill):.14f}, reads {buys}')
