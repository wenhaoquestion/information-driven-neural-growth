"""Exhaustive expected bills for one and two simultaneous installations."""
from fractions import Fraction as F
from itertools import product
import json

from law import C, COMPUTE, E, FEE, R, V, LATE, verify


def cells(i):
    # Joint sign counts for erased, positive and negative diagnostic states.
    cases = ((25*i, 25*(100-i)), (18*i, 7*(100-i)), (7*i, 18*(100-i)))
    out = []
    for a, b in cases:
        u, v = V[F(a, a+b)], V[F(b, a+b)]
        # Conditional bills without installed capacity or purchase fees.
        out.append((F(a+b, 2500), (2-max(u, v)+R+COMPUTE, 2-u-v+COMPUTE)))
    return out


GRID = [cells(i) for i in range(1, 51)]


def solve(data, k):
    # At any information state either stop and choose assignments or
    # pay for any one remaining label, with optimal continuation.
    def visit(state):
        bills = [table[s][1] for table, s in zip(data, state)]
        stop = [sum(b[x] for b, x in zip(bills, use))
                for use in product((0, 1), repeat=len(data)) if sum(use) <= k]
        candidates = [(min(stop), ())]
        for j, s in enumerate(state):
            if s:
                continue
            cost = FEE
            trace = []
            for u in (1, 2):
                nxt = state[:j]+(u,)+state[j+1:]
                future, policy = visit(nxt)
                cost += data[j][u][0]*future
                trace.append(policy)
            candidates.append((cost, (j+1, *trace)))
        return min(candidates)

    bill, policy = visit((0,)*len(data))
    return bill+(len(data)+k)*C, policy


def exact(n):
    total = [F(0)]*(n+1)
    for ids in product(range(50), repeat=n):
        weight = F(2**sum(i < 49 for i in ids), 99**n)
        for k in range(n+1):
            total[k] += weight*solve([GRID[i] for i in ids], k)[0]/n
    best = min(total)
    assert sorted(total)[1]-best > 10*E
    return dict(per_item=[float(v) for v in total], best_k=total.index(best),
                gap=float(best-LATE))


if __name__ == '__main__':
    verify()
    bill, policy = solve([GRID[27], GRID[27]], 1)
    assert policy == (1, (), ())
    print(json.dumps(dict(one=exact(1), two=exact(2),
                          pair28=dict(total=float(bill), policy=policy)), indent=2))
