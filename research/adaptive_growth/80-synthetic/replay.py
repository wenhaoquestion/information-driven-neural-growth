"""Price verified maps by summing raw sign triples, without the Bellman kernel."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import product

import plan

M = 32**64
Q = 1 << 232
MOVES = {F(7)**i * F(4)**j: (i, j) for i, j in product(range(-1, 2), repeat=2)}


@cache
def observation(code):
    """Group triples only by the signs actually delivered and the outcome."""
    groups = defaultdict(lambda: [0, 0])
    rows = []
    paid = [0, 0]
    for x, z, y in product((-1, 1), repeat=3):
        l, r = (7 if x == y else 1), (7 if z == y else 1)
        u = x if code < 4 or code == 8 else 0
        v = z if code >= 4 else 0
        rows.append((u, v, y, l, r))
        use = code == 8 or bool(code & (1 if u+v == y else 2))
        if use:
            paid[0] += l
            paid[1] += r
        event = (x, z, y) if use else (u, v, y)
        groups[event][0] += l
        groups[event][1] += r
    moves = defaultdict(lambda: [0, 0])
    for l, r in groups.values():
        move = MOVES[F(l, r)]
        moves[move][0] += l
        moves[move][1] += r
    assert tuple(map(sum, zip(*moves.values()))) == (32, 32)
    return rows, paid, [(i, j, l, r) for (i, j), (l, r) in moves.items()]


@cache
def score(a, b, code):
    # Integrate before disclosing any audited sign in the next state.
    m = a+b
    num = sum((a*l+b*r)*(4*m*y-3*(a*u+b*v))**2
              for u, v, y, l, r in observation(code)[0])
    return num*Q//(32*m*(4*m)**2)


def price(prior, arm, tables, states, indices):
    w, v = prior.numerator, prior.denominator-prior.numerator
    denom = (w+v)*M
    prepaid = arm in ("Live", "Select")
    installs = [denom*prepaid]+[0]*63
    counts = loss = 0
    # State masses conditional on each world. Distinguish installed histories.
    current = {(0, prepaid): [M, M]}
    for t, layer in enumerate(tables):
        nxt = defaultdict(lambda: [0, 0])
        for (k, active), (left, right) in current.items():
            i, j = states[k]
            odds_i = 7**max(i, 0)*4**max(j, 0)
            odds_s = 7**max(-i, 0)*4**max(-j, 0)
            assert left*odds_s == right*odds_i and left % 32 == right % 32 == 0
            policy = "Live" if active and arm != "Select" else arm
            order, code = divmod(layer[plan.ARMS.index(policy)][k], 16)
            mass = w*left + v*right
            if order:
                assert order == 1 and not active and arm in ("Order1", "Adaptive0", "Adaptive1")
                installs[t] += mass
            if code == 8:
                assert arm != "Select" and (active or (order and arm == "Adaptive0"))
            elif code not in (0, 4):
                assert arm == "Select" and 0 < code < 8 and t < 63
            if arm == "Order1":
                assert order == (t == 0)
            loss += mass*score(w*odds_i, v*odds_s, code)
            _, paid, moves = observation(code)
            counts += (w*left*paid[0]+v*right*paid[1])//32
            for di, dj, l, r in moves:
                dest = nxt[indices[i+di, j+dj], active or bool(order)]
                dest[0] += left//32*l
                dest[1] += right//32*r
        assert tuple(map(sum, zip(*nxt.values()))) == (M, M)
        assert sum(w*l+v*r for (_, on), (l, r) in nxt.items() if on) == sum(installs)
        current = nxt
    err, uses = F(loss, Q*denom), F(counts, denom)
    prob, first = F(sum(installs), denom), F(installs[0], denom)
    assert 0 <= first <= prob <= 1 and uses <= 64*prob
    bill = err+prob/2+uses*5/32
    return err, prob, first, uses, prob/2, uses*5/32, bill


def main():
    (states, _, indices, _), panels = plan.verify()
    assert plan.T == 64 and plan.U == 1 << 256
    print("Prior | Policy | Squared error | P(pay) | P(pay at outset) | Extra reads | "
          "Access fee | Use fees | Bill")
    for p, (tables, roots) in panels.items():
        score.cache_clear()
        costs = {}
        for arm in plan.ARMS:
            row = price(p, arm, tables, states, indices)
            costs[arm] = row[-1]
            assert abs(row[-1]-F(roots[arm], plan.U)) < F(1, 10**65)
            print(p, arm, *(f"{float(x):.12f}" for x in row), sep=" | ")
            if p == 1:
                assert row[:4] == (28, int(arm in ("Live", "Order1", "Select")), row[1], 0)
        if p == F(1, 2):
            for key, old in (("Never", "30.545112331734"), ("Live", "30.479394253354"),
                             ("Select", "30.800265670175")):
                assert abs(costs[key]-F(old)) <= F(1, 10**12)
        for delay, fixed in enumerate(("Live", "Order1")):
            gain = min(costs["Never"], costs[fixed])-costs[f"Adaptive{delay}"]
            assert gain >= 0 and (gain == 0 or gain > F(1, 10**64))
            print(f"  timing saving D{delay} = {float(gain):.12g}")


if __name__ == "__main__":
    main()
